from datetime import datetime, timedelta, timezone
from database import supabase
from security.refresh_handler import (
    create_refresh_token,
    hash_refresh_token
)

REFRESH_TOKEN_EXPIRE_DAYS=7

def create_refresh_session(user_id:int):
    token=create_refresh_token()
    token_hash=hash_refresh_token(token)
    expires_at=datetime.now(timezone.utc)+timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)

    supabase.table("refresh_sessions").insert({
        "user_id":user_id,
        "token_hash":token_hash,
        "expires_at":expires_at.isoformat()
    }).execute()
    return token

def rotate_refresh_session(token:str):

    now=datetime.now(timezone.utc)
    old_hash=hash_refresh_token(token)

    result=(
        supabase.table("refresh_sessions")
        .update({
            "revoked_at": now.isoformat()
        }).eq("token_hash", old_hash)
        .is_("revoked_at", "null")
        .gt("expires_at", now.isoformat())
        .select("user_id")
        .execute()
    )
    if not result.data:
        return None
    user_id = result.data[0]["user_id"]
    new_token=create_refresh_session(user_id)
    return{
        "user_id": user_id,
        "refresh_token": new_token
    }

def revoke_refresh_session(token:str):
    now =datetime.now(timezone.utc)
    token_hash= hash_refresh_token(token)
    result= (supabase.table("refresh_sessions")
        .update({
            "revoked_at": now.isoformat()
        })
        .eq("token_hash",token_hash)
        .is_("revoked_at","null")
        .execute()
    )
    return bool(result.data)
