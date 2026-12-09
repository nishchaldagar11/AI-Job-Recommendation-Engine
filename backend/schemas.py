
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from uuid import UUID
from datetime import datetime
from typing import Literal

class UserRegister(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserResponse(BaseModel):
    id: UUID    
    name: str
    email: EmailStr
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


from typing import Literal


class JobApplicationCreate(BaseModel):
    job_id: UUID


class JobApplicationStatusUpdate(BaseModel):
    status: Literal[
        "Applied",
        "Shortlisted",
        "Interview",
        "Rejected",
        "Selected"
    ]


class JobApplicationResponse(BaseModel):
    id: UUID
    user_id: UUID
    job_id: UUID
    status: str
    applied_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)