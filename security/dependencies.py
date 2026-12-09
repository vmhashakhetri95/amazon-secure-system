from fastapi import Depends, HTTPException,status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jwt.exceptions import InvalidTokenError

from database import supabase
from security.jwt_handler import verify_access_token

bearer_scheme=HTTPBearer(auto_error=False)

def get_current_user(credentials: HTTPAuthorizationCredentials| None=Depends(bearer_scheme)):
    # check token exist or not
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication, required",
            headers={"WWW-Authenticate": "Bearer"}
        )
    try:
        #verify jwt
        payload=verify_access_token(credentials.credentials)

        user_id=int(payload["sub"])

    except(InvalidTokenError, ValueError, KeyError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Token",
            headers={"WWW-Authenticate": "Bearer"}
        )
    # Get user details from database
    result=(
        supabase.table("users")
        .select("id, name, email, role")
        .eq("id", user_id)
        .limit(1).execute()
    )
    if not result.data:
        raise HTTPException(
            status_code=status_401_UNAUTHORIZED,
            detail="User not found"
        )
    return result.data[0]