from fastapi import APIRouter
from fastapi import APIRouter, Depends, status

from app.models.user import UserModel
from app.models.enums import AccessRole
from app.core.dependencies import get_current_user, require_role


router = APIRouter()


@router.get("/test-current-user", response_model=dict)
def current_user_endpoint(current_user: UserModel = Depends(get_current_user)):
    return {
        "id": str(current_user.id),
        "username": current_user.username
    }


@router.get("/test-admin", response_model=dict, status_code=status.HTTP_200_OK)
def admin_endpoint(
    current_user: UserModel = Depends(require_role(AccessRole.ADMIN, AccessRole.MANAGER))
):
    return {"message": "Access granted"}
