from fastapi import APIRouter, Depends, status

from app.core.dependencies import get_current_user
from app.database.engine import get_session
from app.models.user import UserModel
from app.models.auth import AccessRole
from app.core.jwt import create_access_token
from app.core.config import JWTConfig


jwt_config = JWTConfig()
router = APIRouter()


@router.get("/test-current-user", response_model=dict)
def сurrent_user_endpoint(current_user: UserModel = Depends(get_current_user)):
    return {
        "id": str(current_user.id),
        "username": current_user.username
    }


def test_get_current_user(client, users, session):
    user = users[0]

    access_token = create_access_token(
        user.id,
        AccessRole.USER,
        jwt_config.access_token_expire_minutes,
        jwt_config.algorithm
    )

    response = client.request(
        "GET", 
        "/test-current-user", 
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["id"] == str(user.id)
    assert response.json()["username"] == user.username
    assert "hashed_password" not in response.json()
