from fastapi import APIRouter, HTTPException, status
from fastapi import Depends
from database import supabase
from models.user import UserRegister, UserLogin
from security.hashing import hash_password, verify_password
from security.jwt_handler import create_access_token
from security.dependencies import get_current_user
from security.session_manager import create_refresh_session
from pydantic import BaseModel, Field
from security.session_manager import(
    rotate_refresh_session, 
    revoke_refresh_session
)
router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

class RefreshRequest(BaseModel):
    refresh_token:str =Field(min_length=20, max_length=200)



def register_user(user:UserRegister, role:str):
    email=str(user.email).lower()
    existing=(
        supabase.table("users").select("id")
        .eq("email",email)
        .execute()
    )
    if existing.data:
        raise HTTPException(
            status_code=409,
            detail="User with this email already exists"
        )

    #HAsh Password
    hashed_password=hash_password(user.password)

    #save user in database
    result=(supabase.table("users").insert(
        {
            "name":user.name,
            "email":email,
            "password_hash":hashed_password,
            "role":role
        }
    )
    .execute()
    )
    if not result.data:
        raise HTTPException(
            status_code=500,
            detail="Registration failed, Please try again"
        )
    created_user=result.data[0]
    return {
        "message": "User Registration Successfully",
        "user": {
            "id": created_user["id"],
            "name": created_user["name"],
            "email": created_user["email"],
            "role":created_user["role"]
        }
    }

#Customer Registration
@router.post("/register")
def register_customer(user:UserRegister):
    return register_user(user, "customer")

#Seller Registration
@router.post("/register-seller")
def register_seller(user:UserRegister):
    return register_user(user, "seller")

#User Login
@router.post("/login")
def login_user(user:UserLogin):
    email=str(user.email).lower()

    result=(
        supabase.table("users")
        .select("*")
        .eq("email",email)
        .limit(1)
        .execute()
    )
    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Email or Password"
        )
    db_user=result.data[0]


    #Verify Password

    if not verify_password(
        user.password,
        db_user["password_hash"]
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Email or Password"
        )
    #create access token
    access_token=create_access_token(
        user_id=str(db_user["id"]),
        role=db_user["role"]
    )
    refresh_token =create_refresh_session(
        db_user["id"]
    )
    return {
        "message":"Login successful",
        "access_token":access_token,
        "refresh_token":refresh_token,
        "token_type":"bearer",
        "expires_in":900,
        "user":{
            "id": db_user["id"],
            "name": db_user["name"],
            "email": db_user["email"],
            "role": db_user["role"]
        }

    }
@router.get("/me")
def get_my_profile(
    current_user:dict= Depends(get_current_user)):
    return {
        "message": "Profile found succefully",
        "user": current_user
    }

@router.post("/refresh")
def refresh_access_token(request:RefreshRequest):

    #rotate the refresh token
    result=rotate_refresh_session(request.refresh_token)

    if result is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid, expired or revoked refresh token"
        )

    user_id=result["user_id"]

    #get current user information
    user_result=(
        supabase.table("users")
        .select("id, name, email, role")
        .eq("id", user_id)
        .limit(1)
        .execute()
    )

    if not user_result.data:
        raise HTTPException(
            status_code=401,
            detail="User account not found"
        )
    user = user_result.data[0]

    #Genearate new access token

    new_access_token=create_access_token(
        user_id=str(user["id"]),
        role=user["role"]
    )
    return {
        "message": "Token refreshed sccessfully",
        "access_token":new_access_token,
        "refresh_token": result["refresh_token"],
        "token_type":"bearer",
        "expires_in":900
    }

@router.post("/logout")
def logout(request: RefreshRequest):
    revoked= revoke_refresh_session(request.refresh_token)

    if not revoked:
        raise HTTPException(
            status_code=401,
            detail="Invalid or already revoked refresh token"
        )
    return {
        "message": "Logout Successful"
    }