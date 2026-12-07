from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional


class FeedbackRequest(BaseModel):
    client_name: str = Field(..., min_length=1, max_length=200)
    phone: Optional[str] = Field(None, max_length=50)
    email: EmailStr

    @field_validator("client_name")
    @classmethod
    def name_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("client_name must not be blank")
        return v.strip()

    @field_validator("phone")
    @classmethod
    def phone_optional_clean(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        return v.strip() or None


class FeedbackResponse(BaseModel):
    status: str
    message: str
    task_id: Optional[str] = None
    deduplicated: bool = False