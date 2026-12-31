from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from sqlalchemy.orm import joinedload
from typing import List, Optional
from datetime import datetime

from backend.database import get_db
from backend.models.appointment import Appointment
from backend.models.doctor import Doctor
from backend.models.patient import Patient
from backend.models.user import User
from backend.schemas.appointment import (
    AppointmentCreate,
    AppointmentUpdate,
    AppointmentResponse,
    AppointmentReschedule,
)
from backend.core.dependencies import get_user_or_agent

router = APIRouter()


@router.get("/", response_model=List[AppointmentResponse])
async def list_appointments(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    is_available: Optional[bool] = None,
    doctor_id: Optional[int] = None,
    patient_id: Optional[int] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_user_or_agent)
):
    """
    List appointments with optional filters.
    
    - **skip**: Number of records to skip (pagination)
    - **limit**: Maximum number of records to return
    - **is_available**: Filter by availability status
    - **doctor_id**: Filter by doctor ID
    - **patient_id**: Filter by patient ID
    - **date_from**: Filter appointments from this date
    - **date_to**: Filter appointments until this date
    """
    query = select(Appointment).options(
        joinedload(Appointment.doctor).joinedload(Doctor.specialization),
        joinedload(Appointment.patient)
    )
    
    # Apply filters
    conditions = []
    if is_available is not None:
        conditions.append(Appointment.is_available == is_available)
    if doctor_id:
        conditions.append(Appointment.doctor_id == doctor_id)
    if patient_id:
        conditions.append(Appointment.patient_id == patient_id)
    if date_from:
        conditions.append(Appointment.date_slot >= date_from)
    if date_to:
        conditions.append(Appointment.date_slot <= date_to)
    
    if conditions:
        query = query.where(and_(*conditions))
    
    query = query.offset(skip).limit(limit).order_by(Appointment.date_slot)
    
    result = await db.execute(query)
    appointments = result.scalars().all()
    
    # Enrich response with related data
    response = []
    for apt in appointments:
        apt_dict = AppointmentResponse.model_validate(apt)
        apt_dict.doctor_name = apt.doctor.name if apt.doctor else None
        apt_dict.patient_name = apt.patient.name if apt.patient else None
        apt_dict.specialization_name = apt.doctor.specialization.name if apt.doctor and apt.doctor.specialization else None
        response.append(apt_dict)
    
    return response


@router.get("/available", response_model=List[AppointmentResponse])
async def get_available_slots(
    specialization: Optional[str] = None,
    doctor_id: Optional[int] = None,
    doctor_name: Optional[str] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_user_or_agent)
):
    """
    Get available appointment slots.
    
    - **specialization**: Filter by specialization name (e.g., 'general_dentist')
    - **doctor_id**: Filter by doctor ID
    - **doctor_name**: Filter by doctor name (case-insensitive)
    - **date_from**: Show slots from this date
    - **date_to**: Show slots until this date
    - **limit**: Maximum number of slots to return (default: 20)
    """
    query = select(Appointment).options(
        joinedload(Appointment.doctor).joinedload(Doctor.specialization)
    ).where(Appointment.is_available == True)
    
    # Join with doctor if we need to filter by specialization or name
    if specialization or doctor_name:
        query = query.join(Appointment.doctor)
        
        if specialization:
            query = query.join(Doctor.specialization).where(
                Doctor.specialization.has(name=specialization.lower())
            )
        
        if doctor_name:
            query = query.where(Doctor.name.ilike(f"%{doctor_name}%"))
    
    if doctor_id:
        query = query.where(Appointment.doctor_id == doctor_id)
    if date_from:
        query = query.where(Appointment.date_slot >= date_from)
    if date_to:
        query = query.where(Appointment.date_slot <= date_to)
    
    query = query.order_by(Appointment.date_slot).limit(limit)
    
    result = await db.execute(query)
    appointments = result.scalars().all()
    
    # Enrich response
    response = []
    for apt in appointments:
        apt_dict = AppointmentResponse.model_validate(apt)
        apt_dict.doctor_name = apt.doctor.name if apt.doctor else None
        apt_dict.specialization_name = apt.doctor.specialization.name if apt.doctor and apt.doctor.specialization else None
        response.append(apt_dict)
    
    return response


@router.get("/{appointment_id}", response_model=AppointmentResponse)
async def get_appointment(
    appointment_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_user_or_agent)
):
    """
    Get a specific appointment by ID.
    """
    result = await db.execute(
        select(Appointment)
        .options(
            joinedload(Appointment.doctor).joinedload(Doctor.specialization),
            joinedload(Appointment.patient)
        )
        .where(Appointment.id == appointment_id)
    )
    appointment = result.scalar_one_or_none()
    
    if not appointment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found"
        )
    
    apt_dict = AppointmentResponse.model_validate(appointment)
    apt_dict.doctor_name = appointment.doctor.name if appointment.doctor else None
    apt_dict.patient_name = appointment.patient.name if appointment.patient else None
    apt_dict.specialization_name = appointment.doctor.specialization.name if appointment.doctor and appointment.doctor.specialization else None
    
    return apt_dict


@router.post("/", response_model=AppointmentResponse, status_code=status.HTTP_201_CREATED)
async def book_appointment(
    appointment_data: AppointmentCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_user_or_agent)
):
    """
    Book a new appointment.
    
    - **doctor_id**: ID of the doctor
    - **patient_id**: Patient ID string (e.g., '1000082')
    - **date_slot**: Appointment date and time
    - **notes**: Optional notes
    """
    # Check if doctor exists
    result = await db.execute(select(Doctor).where(Doctor.id == appointment_data.doctor_id))
    doctor = result.scalar_one_or_none()
    if not doctor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Doctor with ID {appointment_data.doctor_id} not found"
        )
    
    # Get or create patient
    result = await db.execute(select(Patient).where(Patient.patient_id == appointment_data.patient_id))
    patient = result.scalar_one_or_none()
    
    if not patient:
        # Create patient with minimal info
        patient = Patient(
            patient_id=appointment_data.patient_id,
            name=f"Patient {appointment_data.patient_id}"
        )
        db.add(patient)
        await db.flush()
    
    # Check if slot is available
    result = await db.execute(
        select(Appointment).where(
            and_(
                Appointment.doctor_id == appointment_data.doctor_id,
                Appointment.date_slot == appointment_data.date_slot
            )
        )
    )
    existing = result.scalar_one_or_none()
    
    if existing:
        if not existing.is_available:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This time slot is already booked"
            )
        # Update existing slot
        existing.patient_id = patient.id
        existing.is_available = False
        existing.notes = appointment_data.notes
        await db.commit()
        await db.refresh(existing)
        return AppointmentResponse.model_validate(existing)
    
    # Create new appointment
    appointment = Appointment(
        date_slot=appointment_data.date_slot,
        doctor_id=appointment_data.doctor_id,
        patient_id=patient.id,
        is_available=False,
        notes=appointment_data.notes
    )
    
    db.add(appointment)
    await db.commit()
    await db.refresh(appointment)
    
    return AppointmentResponse.model_validate(appointment)


@router.put("/{appointment_id}", response_model=AppointmentResponse)
async def update_appointment(
    appointment_id: int,
    appointment_data: AppointmentUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_user_or_agent)
):
    """
    Update an appointment.
    
    - **notes**: Update notes
    - **is_available**: Change availability status
    """
    result = await db.execute(select(Appointment).where(Appointment.id == appointment_id))
    appointment = result.scalar_one_or_none()
    
    if not appointment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found"
        )
    
    # Update fields
    if appointment_data.notes is not None:
        appointment.notes = appointment_data.notes
    if appointment_data.is_available is not None:
        appointment.is_available = appointment_data.is_available
    
    await db.commit()
    await db.refresh(appointment)
    
    return AppointmentResponse.model_validate(appointment)


@router.delete("/{appointment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_appointment(
    appointment_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_user_or_agent)
):
    """
    Cancel an appointment (mark as available, clear patient).
    """
    result = await db.execute(select(Appointment).where(Appointment.id == appointment_id))
    appointment = result.scalar_one_or_none()
    
    if not appointment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found"
        )
    
    # Mark as available and clear patient
    appointment.is_available = True
    appointment.patient_id = None
    appointment.notes = None
    
    await db.commit()
    
    return None


@router.post("/reschedule", response_model=AppointmentResponse)
async def reschedule_appointment(
    reschedule_data: AppointmentReschedule,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_user_or_agent)
):
    """
    Reschedule an appointment to a new time slot.
    
    - **appointment_id**: ID of the appointment to reschedule
    - **new_date_slot**: New date and time
    - **new_doctor_id**: Optional new doctor ID
    """
    # Get existing appointment
    result = await db.execute(
        select(Appointment)
        .options(joinedload(Appointment.patient))
        .where(Appointment.id == reschedule_data.appointment_id)
    )
    old_appointment = result.scalar_one_or_none()
    
    if not old_appointment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found"
        )
    
    if old_appointment.is_available:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot reschedule an available slot"
        )
    
    new_doctor_id = reschedule_data.new_doctor_id or old_appointment.doctor_id
    
    # Check if new slot is available
    result = await db.execute(
        select(Appointment).where(
            and_(
                Appointment.doctor_id == new_doctor_id,
                Appointment.date_slot == reschedule_data.new_date_slot
            )
        )
    )
    new_slot = result.scalar_one_or_none()
    
    if new_slot and not new_slot.is_available:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New time slot is not available"
        )
    
    # Free up old slot
    old_appointment.is_available = True
    old_appointment.patient_id = None
    old_appointment.notes = None
    
    # Book new slot
    if new_slot:
        new_slot.patient_id = old_appointment.patient.id if old_appointment.patient else None
        new_slot.is_available = False
        new_slot.notes = old_appointment.notes
        await db.commit()
        await db.refresh(new_slot)
        return AppointmentResponse.model_validate(new_slot)
    else:
        # Create new slot if it doesn't exist
        new_appointment = Appointment(
            date_slot=reschedule_data.new_date_slot,
            doctor_id=new_doctor_id,
            patient_id=old_appointment.patient.id if old_appointment.patient else None,
            is_available=False,
            notes=old_appointment.notes
        )
        db.add(new_appointment)
        await db.commit()
        await db.refresh(new_appointment)
        return AppointmentResponse.model_validate(new_appointment)
