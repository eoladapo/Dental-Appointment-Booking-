from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class DoctorCreate(BaseModel):
    """Schema for creating a doctor."""
    name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    specialization_id: int


class DoctorResponse(BaseModel):
    """Schema for doctor response."""
    id: int
    name: str
    email: Optional[str]
    phone: Optional[str]
    specialization_id: int
    specialization_name: Optional[str] = None
    is_active: bool = True
    email_verified: bool = False
    last_login: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class DoctorUpdate(BaseModel):
    """Schema for updating doctor profile."""
    name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
