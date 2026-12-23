
from unittest.mock import MagicMock, patch

import jwt
import pytest
from app.auth.jwt import verify_access_token
from app.config import COGNITO_CLIENT_ID, COGNITO_ISSUER
from fastapi import HTTPException


@pytest.fixture
def valid_payload():
    return {
        "sub": "test-user-123",
        "token_use": "access",
        "client_id": COGNITO_CLIENT_ID,
        "iss": COGNITO_ISSUER,
        "exp": 9999999999,
    }


def test_verify_valid_access_token(valid_payload):
    with patch(
        "app.auth.jwt.jwks_client.get_signing_key_from_jwt"
    ) as mock_key, patch(
        "app.auth.jwt.jwt.decode"
    ) as mock_decode:

        mock_key.return_value = MagicMock(key="fake-public-key")
        mock_decode.return_value = valid_payload

        result = verify_access_token("fake-token")

        assert result == valid_payload

        mock_key.assert_called_once_with("fake-token")

        mock_decode.assert_called_once_with(
            "fake-token",
            key="fake-public-key",
            algorithms=["RS256"],
            issuer=COGNITO_ISSUER,
            options={
                "verify_aud": False,
                "require": ["exp", "iss"],
            },
        )


@pytest.mark.parametrize(
    "jwt_error",
    [
        jwt.ExpiredSignatureError("Token expired"),
        jwt.InvalidSignatureError("Invalid signature"),
        jwt.InvalidIssuerError("Invalid issuer"),
    ],
)
def test_rejects_invalid_jwt(jwt_error):
    with patch(
        "app.auth.jwt.jwks_client.get_signing_key_from_jwt"
    ) as mock_key, patch(
        "app.auth.jwt.jwt.decode"
    ) as mock_decode:

        mock_key.return_value = MagicMock(key="fake-public-key")
        mock_decode.side_effect = jwt_error

        with pytest.raises(HTTPException) as exc_info:
            verify_access_token("fake-token")

        assert exc_info.value.status_code == 401
        assert exc_info.value.detail == "Invalid or expired access token"


def test_rejects_id_token(valid_payload):
    invalid_payload = {
        **valid_payload,
        "token_use": "id",
    }

    with patch(
        "app.auth.jwt.jwks_client.get_signing_key_from_jwt"
    ) as mock_key, patch(
        "app.auth.jwt.jwt.decode"
    ) as mock_decode:

        mock_key.return_value = MagicMock(key="fake-public-key")
        mock_decode.return_value = invalid_payload

        with pytest.raises(HTTPException) as exc_info:
            verify_access_token("fake-token")

        assert exc_info.value.status_code == 401


def test_rejects_incorrect_client_id(valid_payload):
    invalid_payload = {
        **valid_payload,
        "client_id": "wrong-client-id",
    }

    with patch(
        "app.auth.jwt.jwks_client.get_signing_key_from_jwt"
    ) as mock_key, patch(
        "app.auth.jwt.jwt.decode"
    ) as mock_decode:

        mock_key.return_value = MagicMock(key="fake-public-key")
        mock_decode.return_value = invalid_payload

        with pytest.raises(HTTPException) as exc_info:
            verify_access_token("fake-token")

        assert exc_info.value.status_code == 401


@pytest.mark.parametrize(
    "missing_claim",
    ["token_use", "client_id"],
)
def test_rejects_missing_cognito_claims(valid_payload, missing_claim):
    invalid_payload = {
        key: value
        for key, value in valid_payload.items()
        if key != missing_claim
    }

    with patch(
        "app.auth.jwt.jwks_client.get_signing_key_from_jwt"
    ) as mock_key, patch(
        "app.auth.jwt.jwt.decode"
    ) as mock_decode:

        mock_key.return_value = MagicMock(key="fake-public-key")
        mock_decode.return_value = invalid_payload

        with pytest.raises(HTTPException) as exc_info:
            verify_access_token("fake-token")

        assert exc_info.value.status_code == 401


def test_rejects_signing_key_lookup_failure():
    with patch(
        "app.auth.jwt.jwks_client.get_signing_key_from_jwt"
    ) as mock_key:

        mock_key.side_effect = jwt.PyJWKClientError(
            "Unable to find signing key"
        )

        with pytest.raises(HTTPException) as exc_info:
            verify_access_token("fake-token")

        assert exc_info.value.status_code == 401
        assert exc_info.value.detail == "Unable to verify access token"
