from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import joinedload
from typing import List
from datetime import datetime

from backend.database import get_db
from backend.models.patient import Patient
from backend.models.appointment import Appointment
from backend.models.doctor import Doctor
from backend.models.user import User
from backend.schemas.patient import PatientCreate, PatientResponse
from backend.schemas.appointment import AppointmentResponse
from backend.core.dependencies import get_user_or_agent

router = APIRouter()


@router.get("/", response_model=List[PatientResponse])
async def list_patients(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_user_or_agent)
):
    """List all patients."""
    query = select(Patient).offset(skip).limit(limit).order_by(Patient.name)
    result = await db.execute(query)
    patients = result.scalars().all()
    return [PatientResponse.model_validate(patient) for patient in patients]


@router.get("/{patient_id}", response_model=PatientResponse)
async def get_patient(
    patient_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_user_or_agent)
):
    """Get a specific patient by their patient ID."""
    result = await db.execute(
        select(Patient).where(Patient.patient_id == patient_id)
    )
    patient = result.scalar_one_or_none()
    
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Patient with ID '{patient_id}' not found"
        )
    
    return PatientResponse.model_validate(patient)


@router.get("/{patient_id}/appointments", response_model=List[AppointmentResponse])
async def get_patient_appointments(
    patient_id: str,
    include_past: bool = Query(False),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_user_or_agent)
):
    """Get all appointments for a specific patient."""
    result = await db.execute(
        select(Patient).where(Patient.patient_id == patient_id)
    )
    patient = result.scalar_one_or_none()
    
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Patient with ID '{patient_id}' not found"
        )
    
    query = select(Appointment).options(
        joinedload(Appointment.doctor).joinedload(Doctor.specialization)
    ).where(Appointment.patient_id == patient.id)
    
    if not include_past:
        query = query.where(Appointment.date_slot >= datetime.utcnow())
    
    query = query.order_by(Appointment.date_slot)
    result = await db.execute(query)
    appointments = result.scalars().all()
    
    response = []
    for apt in appointments:
        apt_dict = AppointmentResponse.model_validate(apt)
        apt_dict.doctor_name = apt.doctor.name if apt.doctor else None
        apt_dict.patient_name = patient.name
        apt_dict.specialization_name = apt.doctor.specialization.name if apt.doctor and apt.doctor.specialization else None
        response.append(apt_dict)
    
    return response


@router.post("/", response_model=PatientResponse, status_code=status.HTTP_201_CREATED)
async def create_patient(
    patient_data: PatientCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_user_or_agent)
):
    """Create a new patient."""
    result = await db.execute(
        select(Patient).where(Patient.patient_id == patient_data.patient_id)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Patient with ID '{patient_data.patient_id}' already exists"
        )
    
    if patient_data.email:
        result = await db.execute(
            select(Patient).where(Patient.email == patient_data.email)
        )
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
    
    patient = Patient(
        patient_id=patient_data.patient_id,
        name=patient_data.name,
        email=patient_data.email,
        phone=patient_data.phone,
        date_of_birth=patient_data.date_of_birth
    )
    
    db.add(patient)
    await db.commit()
    await db.refresh(patient)
    
    return PatientResponse.model_validate(patient)
