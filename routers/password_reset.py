
from datetime import datetime, timedelta, timezone
import os

from fastapi import APIRouter, HTTPException
from dotenv import load_dotenv

from database import supabase
from models.password_reset import (
    ForgotPasswordRequest,
    ResetPasswordRequest
)
from security.password_reset_handler import (
    generate_reset_token,
    hash_reset_token
)
from security.email_service import send_reset_email
from security.hashing import hash_password

load_dotenv()

router = APIRouter(prefix="/auth", tags=["Password Reset"])

RESET_EXPIRE_MINUTES = 15


# 1. Request password reset
@router.post("/forgot-password")
def forgot_password(request: ForgotPasswordRequest):

    # Always return the same message to avoid revealing
    # whether an email address is registered.
    generic_message = {
        "message": "If the account exists, a password reset link will be sent."
    }

    result = (
        supabase.table("users")
        .select("id, email")
        .eq("email", str(request.email))
        .limit(1)
        .execute()
    )

    if not result.data:
        return generic_message

    user = result.data[0]

    raw_token = generate_reset_token()
    token_hash = hash_reset_token(raw_token)

    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=RESET_EXPIRE_MINUTES)

    # Invalidate previous unused reset tokens for this user
    (
        supabase.table("password_reset_tokens")
        .update({"used_at": now.isoformat()})
        .eq("user_id", user["id"])
        .is_("used_at", "null")
        .execute()
    )

    supabase.table("password_reset_tokens").insert({
        "user_id": user["id"],
        "token_hash": token_hash,
        "expires_at": expires_at.isoformat()
    }).execute()

    frontend_url = os.getenv("FRONTEND_RESET_URL")

    if not frontend_url:
        raise HTTPException(
            status_code=500,
            detail="Password reset email is not configured"
        )

    reset_link = f"{frontend_url}?token={raw_token}"

    try:
        send_reset_email(user["email"], reset_link)
    except Exception as e:
        # Do not expose SMTP details to the client. 
        print("SMTP ERROR", repr(e))
        raise HTTPException(
            status_code=503,
            detail="Unable to send reset email. Please try again later."
        )

    return generic_message


# 2. Reset password using a valid token
@router.post("/reset-password")
def reset_password(request: ResetPasswordRequest):

    token_hash = hash_reset_token(request.token)
    now = datetime.now(timezone.utc)

    # Consume the token once, only if it is unused and unexpired.
    result = (
        supabase.table("password_reset_tokens")
        .update({"used_at": now.isoformat()})
        .eq("token_hash", token_hash)
        .is_("used_at", "null")
        .gt("expires_at", now.isoformat())
        .select("user_id")
        .execute()
    )

    if not result.data:
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired password reset link"
        )

    user_id = result.data[0]["user_id"]
    new_hash = hash_password(request.new_password)

    supabase.table("users").update({
        "password_hash": new_hash
    }).eq("id", user_id).execute()

    # Revoke all refresh sessions for this user
    (
        supabase.table("refresh_sessions")
        .update({"revoked_at": now.isoformat()})
        .eq("user_id", user_id)
        .is_("revoked_at", "null")
        .execute()
    )

    return {
        "message": "Password reset successful. Please log in again."
    }
