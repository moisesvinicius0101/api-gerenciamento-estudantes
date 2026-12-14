

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from models.users import UserRole
from schemas.validation import validate_permanent_email, validate_strong_password

class GoogleIn(BaseModel):
    credential: str


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def email_must_be_permanent(cls, value: EmailStr) -> str:
        return validate_permanent_email(str(value))

    @field_validator("password")
    @classmethod
    def password_must_be_strong(cls, value: str) -> str:
        return validate_strong_password(value)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    role: UserRole

class UserRoleUpdate(BaseModel):
    role: UserRole

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"