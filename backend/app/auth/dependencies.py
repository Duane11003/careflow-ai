from typing import Annotated

from app.auth.jwt import verify_access_token
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

auth_scheme = HTTPBearer(auto_error=False)

def get_current_user(credentials: Annotated[HTTPAuthorizationCredentials | None,Depends(auth_scheme)]) -> dict:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Missing credentials", headers={"WWW-Authenticate": "Bearer"})

    request_token = verify_access_token(credentials.credentials)

    return request_token