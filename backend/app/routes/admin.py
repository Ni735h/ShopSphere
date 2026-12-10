
from fastapi import APIRouter, Depends

from app.models.user import User
from app.services.security import get_admin_user

router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)


@router.get("/dashboard")
def admin_dashboard(
    admin: User = Depends(get_admin_user)
):
    return {
        "message": "Welcome to ShopSphere Admin Dashboard",
        "admin_id": admin.id,
        "admin_name": admin.name,
        "role": admin.role
    }
