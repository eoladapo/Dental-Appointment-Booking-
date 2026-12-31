from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import joinedload
from typing import List

from backend.database import get_db
from backend.models.doctor import Doctor
from backend.models.specialization import Specialization
from backend.models.user import User
from backend.schemas.doctor import DoctorCreate, DoctorResponse, DoctorUpdate
from backend.core.dependencies import get_user_or_agent, get_current_doctor
from backend.models.appointment import Appointment
from backend.schemas.appointment import AppointmentResponse

router = APIRouter()


@router.get("/", response_model=List[DoctorResponse])
async def list_doctors(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_user_or_agent)
):
    """List all doctors with their specializations."""
    query = select(Doctor).options(
        joinedload(Doctor.specialization)
    ).offset(skip).limit(limit).order_by(Doctor.name)
    
    result = await db.execute(query)
    doctors = result.scalars().all()
    
    response = []
    for doctor in doctors:
        doctor_dict = DoctorResponse.model_validate(doctor)
        doctor_dict.specialization_name = doctor.specialization.name if doctor.specialization else None
        response.append(doctor_dict)
    
    return response


# Doctor-specific endpoints (authenticated doctor only)

@router.get("/me/profile", response_model=DoctorResponse)
async def get_my_profile(
    current_doctor: Doctor = Depends(get_current_doctor),
    db: AsyncSession = Depends(get_db)
):
    """Get current doctor's profile."""
    result = await db.execute(
        select(Doctor)
        .options(joinedload(Doctor.specialization))
        .where(Doctor.id == current_doctor.id)
    )
    doctor = result.scalar_one()
    
    doctor_dict = DoctorResponse.model_validate(doctor)
    doctor_dict.specialization_name = doctor.specialization.name if doctor.specialization else None
    
    return doctor_dict


@router.get("/me/appointments", response_model=List[AppointmentResponse])
async def get_my_appointments(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status_filter: str = Query(None, description="Filter by status: scheduled, completed, cancelled"),
    current_doctor: Doctor = Depends(get_current_doctor),
    db: AsyncSession = Depends(get_db)
):
    """Get current doctor's appointments."""
    query = select(Appointment).options(
        joinedload(Appointment.patient),
        joinedload(Appointment.doctor)
    ).where(Appointment.doctor_id == current_doctor.id)
    
    if status_filter:
        query = query.where(Appointment.status == status_filter.lower())
    
    query = query.order_by(Appointment.date.desc(), Appointment.time.desc()).offset(skip).limit(limit)
    
    result = await db.execute(query)
    appointments = result.scalars().all()
    
    return [AppointmentResponse.model_validate(appt) for appt in appointments]


@router.put("/me/profile", response_model=DoctorResponse)
async def update_my_profile(
    update_data: DoctorUpdate,
    current_doctor: Doctor = Depends(get_current_doctor),
    db: AsyncSession = Depends(get_db)
):
    """Update current doctor's profile."""
    # Update only provided fields
    if update_data.name is not None:
        current_doctor.name = update_data.name
    if update_data.phone is not None:
        current_doctor.phone = update_data.phone
    if update_data.email is not None:
        # Check if email already exists for another doctor
        result = await db.execute(
            select(Doctor).where(
                Doctor.email == update_data.email,
                Doctor.id != current_doctor.id
            )
        )
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered to another doctor"
            )
        current_doctor.email = update_data.email
        current_doctor.email_verified = False  # Require re-verification
    
    await db.commit()
    await db.refresh(current_doctor)
    
    result = await db.execute(
        select(Doctor)
        .options(joinedload(Doctor.specialization))
        .where(Doctor.id == current_doctor.id)
    )
    doctor = result.scalar_one()
    
    doctor_dict = DoctorResponse.model_validate(doctor)
    doctor_dict.specialization_name = doctor.specialization.name if doctor.specialization else None
    
    return doctor_dict


@router.get("/{doctor_id}", response_model=DoctorResponse)
async def get_doctor(
    doctor_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_user_or_agent)
):
    """Get a specific doctor by ID."""
    result = await db.execute(
        select(Doctor)
        .options(joinedload(Doctor.specialization))
        .where(Doctor.id == doctor_id)
    )
    doctor = result.scalar_one_or_none()
    
    if not doctor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doctor not found"
        )
    
    doctor_dict = DoctorResponse.model_validate(doctor)
    doctor_dict.specialization_name = doctor.specialization.name if doctor.specialization else None
    
    return doctor_dict


@router.get("/specialization/{specialization_name}", response_model=List[DoctorResponse])
async def get_doctors_by_specialization(
    specialization_name: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_user_or_agent)
):
    """Get all doctors with a specific specialization."""
    spec_name = specialization_name.lower().strip()
    
    result = await db.execute(
        select(Specialization).where(Specialization.name == spec_name)
    )
    specialization = result.scalar_one_or_none()
    
    if not specialization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Specialization '{specialization_name}' not found"
        )
    
    result = await db.execute(
        select(Doctor)
        .options(joinedload(Doctor.specialization))
        .where(Doctor.specialization_id == specialization.id)
        .order_by(Doctor.name)
    )
    doctors = result.scalars().all()
    
    response = []
    for doctor in doctors:
        doctor_dict = DoctorResponse.model_validate(doctor)
        doctor_dict.specialization_name = specialization.name
        response.append(doctor_dict)
    
    return response
