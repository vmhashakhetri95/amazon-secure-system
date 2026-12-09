from fastapi import APIRouter, Depends

from database import supabase
from security.permissions import require_roles

router= APIRouter(prefix="/admin",tags=["Admin"])

@router.get("/users")
def get_all_users(
    admin: dict=Depends(require_roles("admin"))
):
    result=(
        supabase.table("users")
        .select("id, name, email,role, created_at")
        .execute()
    )
    return result.data