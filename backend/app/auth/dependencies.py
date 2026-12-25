from typing import Annotated

from app.auth.jwt import verify_access_token
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from app.auth.permissions import ROLE_PERMISSIONS

auth_scheme = HTTPBearer(auto_error=False)

def get_current_user(credentials: Annotated[HTTPAuthorizationCredentials | None,Depends(auth_scheme)]) -> dict:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Missing credentials", headers={"WWW-Authenticate": "Bearer"})

    payload = verify_access_token(credentials.credentials)

    return payload

def require_permission(permission: str):
    def check_permission(user: Annotated[dict, Depends(get_current_user)]) -> dict:

        user_groups = user.get("cognito:groups", [])
        has_permission = any(permission in ROLE_PERMISSIONS.get(group, set()) for group in user_groups)
        if not has_permission:
            raise HTTPException(status_code=403, detail="Not authorized" )

        return user
    return check_permission

