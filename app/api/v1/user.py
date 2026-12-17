from fastapi import APIRouter, Depends
from app.api.v1.deps import get_current_user, require_admin


router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    return {
        "username": current_user.get("username"),
        "email": current_user.get("email"),
        "full_name": current_user.get("full_name"),
        "role": current_user.get("role", "customer"),
    }
@router.get("/admin")
async def get_admin_data(current_user: dict = Depends(require_admin)):
    return {"message": "Chao mung admin!"}