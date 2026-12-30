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
    created_at: datetime

    class Config:
        from_attributes = True
