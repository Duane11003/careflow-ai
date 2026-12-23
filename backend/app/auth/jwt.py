import jwt
from app.config import (
    COGNITO_CLIENT_ID,
    COGNITO_ISSUER,
    COGNITO_JWKS_URL,
)
from fastapi import HTTPException, status
from jwt import PyJWKClient

jwks_client = PyJWKClient(COGNITO_JWKS_URL)

def verify_access_token(token: str) -> dict:
    try:
        signing_key = jwks_client.get_signing_key_from_jwt(token)
        payload = jwt.decode(
            token,
            key=signing_key.key,
            algorithms=["RS256"],
            issuer=COGNITO_ISSUER,
            options={"verify_aud": False,"require": ["exp", "iss"],},
        )

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    except jwt.PyJWKClientError:
        raise HTTPException(
            status_code=401,
            detail="Unable to verify access token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    if payload.get("token_use") != "access" or payload.get("client_id") != COGNITO_CLIENT_ID:
        raise HTTPException(status_code=401, detail="Invalid access token", headers={"WWW-Authenticate": "Bearer"})
        
    return payload