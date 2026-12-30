from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class AppointmentCreate(BaseModel):
    """Schema for creating/booking an appointment."""
    doctor_id: int
    patient_id: str = Field(..., description="Patient ID string (e.g., '1000082')")
    date_slot: datetime
    notes: Optional[str] = None


class AppointmentUpdate(BaseModel):
    """Schema for updating an appointment."""
    notes: Optional[str] = None
    is_available: Optional[bool] = None


class AppointmentReschedule(BaseModel):
    """Schema for rescheduling an appointment."""
    appointment_id: int
    new_date_slot: datetime
    new_doctor_id: Optional[int] = None


class AppointmentResponse(BaseModel):
    """Schema for appointment response."""
    id: int
    date_slot: datetime
    doctor_id: int
    patient_id: Optional[int]
    is_available: bool
    notes: Optional[str]
    created_at: datetime
    
    # Nested relationships (optional)
    doctor_name: Optional[str] = None
    patient_name: Optional[str] = None
    specialization_name: Optional[str] = None

    class Config:
        from_attributes = True
