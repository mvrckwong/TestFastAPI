from typing import Any

from fastapi import APIRouter, status
from pydantic import BaseModel, EmailStr, Field, ValidationInfo, field_validator

from app.api.deps import SessionDep
from app.core.security import get_password_hash, validate_password_strength
from app.models import (
    User,
    UserPublic,
)

router = APIRouter(tags=["private"], prefix="/private")


class PrivateUserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    full_name: str = Field(min_length=1, max_length=255)
    is_verified: bool = False

    @field_validator("password")
    @classmethod
    def validate_password_field(cls, value: str, info: ValidationInfo) -> str:
        email = str(info.data.get("email", ""))
        full_name = str(info.data.get("full_name", ""))
        return validate_password_strength(
            value,
            user_inputs=[email, email.partition("@")[0], full_name],
        )


@router.post(
    "/users/", response_model=UserPublic, status_code=status.HTTP_201_CREATED
)
def create_user(user_in: PrivateUserCreate, session: SessionDep) -> Any:
    """
    Create a new user.
    """

    user = User(
        email=user_in.email,
        full_name=user_in.full_name,
        hashed_password=get_password_hash(user_in.password),
    )

    session.add(user)
    session.commit()

    return user

