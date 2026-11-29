from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field, ConfigDict, field_validator, model_validator
from app.schemas.athlete import AthleteRead


def _validate_password_strength(value: str) -> str:
    lower = value.strip().lower()
    if len(set(lower)) < 3:
        raise ValueError("Password must contain at least 3 distinct characters.")
    return value


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128, description="Password must be 8-128 characters")
    name: Optional[str] = Field(None, max_length=100)
    preferred_sports: Optional[List[str]] = Field(default=None, max_length=20)

    @field_validator("preferred_sports")
    @classmethod
    def clean_preferred_sports(cls, v: Optional[List[str]]) -> Optional[List[str]]:
        if v is None:
            return None
        cleaned = [s.strip()[:40] for s in v if isinstance(s, str) and s.strip()]
        return list(dict.fromkeys(cleaned)) or None

    @field_validator("password")
    @classmethod
    def check_password_strength(cls, v: str) -> str:
        return _validate_password_strength(v)

    @model_validator(mode="after")
    def check_password_not_email(self) -> "RegisterRequest":
        local_part = str(self.email).split("@")[0].strip().lower()
        if len(local_part) >= 4 and local_part in self.password.lower():
            raise ValueError("Password cannot contain your email username.")
        return self


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str = Field(..., min_length=10, max_length=2048)
    new_password: str = Field(..., min_length=8, max_length=128, description="Password must be 8-128 characters")

    @field_validator("new_password")
    @classmethod
    def check_password_strength(cls, v: str) -> str:
        return _validate_password_strength(v)


class MessageResponse(BaseModel):
    message: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = Field(..., description="Access token expiration in seconds")
    athlete: AthleteRead

    model_config = ConfigDict(from_attributes=True)
