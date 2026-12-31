from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import joinedload
from typing import List

from backend.database import get_db
from backend.models.doctor import Doctor
from backend.models.specialization import Specialization
from backend.models.user import User
from backend.schemas.doctor import DoctorCreate, DoctorResponse
from backend.core.dependencies import get_user_or_agent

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
