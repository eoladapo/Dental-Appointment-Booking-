from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class PatientCreate(BaseModel):
    """Schema for creating a patient."""
    patient_id: str
    name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    date_of_birth: Optional[str] = None


class PatientResponse(BaseModel):
    """Schema for patient response."""
    id: int
    patient_id: str
    name: str
    email: Optional[str]
    phone: Optional[str]
    date_of_birth: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
