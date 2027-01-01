"""
LangChain tools that use direct database access (SQLAlchemy).
These tools are used when the agent runs inside the FastAPI backend.
Much faster than HTTP-based tools since no serialization/network overhead.
"""
from langchain_core.tools import tool
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Dict
from datetime import datetime, date, timedelta

from backend.models.doctor import Doctor
from backend.models.patient import Patient
from backend.models.appointment import Appointment
from backend.models.specialization import Specialization


def _parse_date_slot(date_slot: str) -> tuple:
    """
    Parse date_slot string (M/D/YYYY H:MM) into date and time strings.
    Returns: (date_str: YYYY-MM-DD, time_str: HH:MM:SS)
    """
    try:
        dt = datetime.strptime(date_slot, "%m/%d/%Y %H:%M")
        date_str = dt.strftime("%Y-%m-%d")
        time_str = dt.strftime("%H:%M:%S")
        return date_str, time_str
    except ValueError as e:
        raise ValueError(f"Invalid date_slot format '{date_slot}'. Expected M/D/YYYY H:MM (e.g., 5/10/2026 9:00)")


def _format_date_slot(date_str: str, time_str: str) -> str:
    """
    Format date and time back to M/D/YYYY H:MM format.
    Args:
        date_str: YYYY-MM-DD
        time_str: HH:MM:SS
    Returns: M/D/YYYY H:MM
    """
    try:
        dt = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M:%S")
        return dt.strftime("%-m/%-d/%Y %-H:%M")
    except ValueError:
        return f"{date_str} {time_str}"


class DatabaseTools:
    """
    Container for database tools. Initialized with AsyncSession.
    """
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_available_slots(
        self,
        specialization: str = "",
        doctor_name: str = "",
        date_filter: str = "",
    ) -> list:
        """
        Return available appointment slots from the database.
        
        Args:
            specialization: Filter by specialization, e.g. 'orthodontist'. Leave empty to skip.
            doctor_name: Filter by doctor name (case-insensitive), e.g. 'emily johnson'. Leave empty to skip.
            date_filter: Filter by date string M/D/YYYY, e.g. '5/10/2026'. Leave empty to skip.
        
        Returns:
            List of dicts with keys: date_slot, specialization, doctor_name, doctor_id.
            Returns at most 20 rows to keep response concise.
        """
        try:
            # Get all scheduled appointments to find booked slots
            result = await self.db.execute(
                select(Appointment).where(Appointment.status == "scheduled")
            )
            all_appointments = result.scalars().all()
            booked_slots = {
                (appt.doctor_id, str(appt.date), str(appt.time)): True
                for appt in all_appointments
            }
            
            # Get doctors (filtered by specialization if provided)
            query = select(Doctor).join(Specialization)
            
            if specialization:
                query = query.where(Specialization.name == specialization.lower().strip())
            
            result = await self.db.execute(query)
            doctors = result.scalars().all()
            
            # Filter by doctor name if provided
            if doctor_name:
                doctors = [d for d in doctors if d.name.lower() == doctor_name.lower().strip()]
            
            # Generate available slots for next 30 days, 9am-5pm, hourly
            available_slots = []
            start_date = date.today()
            
            for doctor in doctors:
                for day_offset in range(30):  # Next 30 days
                    current_date = start_date + timedelta(days=day_offset)
                    date_str = current_date.strftime("%Y-%m-%d")
                    
                    # Apply date filter if provided
                    if date_filter:
                        try:
                            filter_date = datetime.strptime(date_filter, "%m/%d/%Y").date()
                            if current_date != filter_date:
                                continue
                        except ValueError:
                            pass
                    
                    # Generate hourly slots 9am-5pm
                    for hour in range(9, 17):  # 9am to 4pm (last slot at 4pm)
                        time_str = f"{hour:02d}:00:00"
                        
                        # Check if this slot is booked
                        if (doctor.id, date_str, time_str) not in booked_slots:
                            # Get specialization name
                            spec_result = await self.db.execute(
                                select(Specialization).where(Specialization.id == doctor.specialization_id)
                            )
                            spec = spec_result.scalar_one_or_none()
                            
                            available_slots.append({
                                "date_slot": _format_date_slot(date_str, time_str),
                                "specialization": spec.name if spec else "",
                                "doctor_name": doctor.name,
                                "doctor_id": doctor.id
                            })
                            
                            # Limit to 20 results
                            if len(available_slots) >= 20:
                                return available_slots
            
            return available_slots[:20]
        
        except Exception as e:
            return [{"error": f"Failed to fetch available slots: {str(e)}"}]
    
    async def get_patient_appointments(self, patient_id: str) -> list:
        """
        Return all booked appointments for a given patient ID.
        
        Args:
            patient_id: Numeric patient ID string, e.g. '1'.
        
        Returns:
            List of dicts with keys: date_slot, specialization, doctor_name, patient_name, status, appointment_id.
        """
        try:
            pid = int(patient_id.strip())
            
            # Query appointments with joins
            result = await self.db.execute(
                select(Appointment, Doctor, Patient, Specialization)
                .join(Doctor, Appointment.doctor_id == Doctor.id)
                .join(Patient, Appointment.patient_id == Patient.id)
                .join(Specialization, Doctor.specialization_id == Specialization.id)
                .where(Appointment.patient_id == pid)
                .order_by(Appointment.date.desc(), Appointment.time.desc())
            )
            
            appointments_data = result.all()
            
            result_list = []
            for appt, doctor, patient, spec in appointments_data:
                result_list.append({
                    "date_slot": _format_date_slot(str(appt.date), str(appt.time)),
                    "specialization": spec.name,
                    "doctor_name": doctor.name,
                    "patient_name": patient.name,
                    "status": appt.status,
                    "appointment_id": appt.id
                })
            
            return result_list
        
        except ValueError:
            return [{"error": f"Invalid patient_id format: {patient_id}"}]
        except Exception as e:
            return [{"error": f"Failed to fetch patient appointments: {str(e)}"}]
    
    async def check_slot_availability(self, doctor_name: str, date_slot: str) -> dict:
        """
        Check if a specific doctor slot is available.
        
        Args:
            doctor_name: Doctor name, e.g. 'emily johnson'.
            date_slot: Slot string in M/D/YYYY H:MM format, e.g. '5/10/2026 9:00'.
        
        Returns:
            Dict with keys: found (bool), is_available (bool), doctor_id (int), patient_name (str).
        """
        try:
            # Parse date_slot
            date_str, time_str = _parse_date_slot(date_slot)
            
            # Find doctor by name
            result = await self.db.execute(
                select(Doctor).where(Doctor.name.ilike(f"%{doctor_name.strip()}%"))
            )
            doctor = result.scalar_one_or_none()
            
            if not doctor:
                return {
                    "found": False,
                    "is_available": False,
                    "doctor_id": None,
                    "patient_name": ""
                }
            
            # Check if there's an appointment at this time
            result = await self.db.execute(
                select(Appointment, Patient)
                .outerjoin(Patient, Appointment.patient_id == Patient.id)
                .where(
                    Appointment.doctor_id == doctor.id,
                    Appointment.date == date_str,
                    Appointment.time == time_str,
                    Appointment.status != "cancelled"
                )
            )
            
            appointment_data = result.first()
            
            if appointment_data:
                appt, patient = appointment_data
                return {
                    "found": True,
                    "is_available": False,
                    "doctor_id": doctor.id,
                    "patient_name": patient.name if patient else ""
                }
            else:
                return {
                    "found": True,
                    "is_available": True,
                    "doctor_id": doctor.id,
                    "patient_name": ""
                }
        
        except ValueError as e:
            return {"found": False, "is_available": False, "error": str(e)}
        except Exception as e:
            return {"found": False, "is_available": False, "error": f"Database error: {str(e)}"}
    
    async def list_doctors_by_specialization(self, specialization: str) -> list:
        """
        Return distinct doctor names for a given specialization.
        
        Args:
            specialization: e.g. 'orthodontist'.
        
        Returns:
            Sorted list of doctor name strings.
        """
        try:
            result = await self.db.execute(
                select(Doctor)
                .join(Specialization)
                .where(Specialization.name == specialization.lower().strip())
                .order_by(Doctor.name)
            )
            doctors = result.scalars().all()
            return [d.name for d in doctors]
        except Exception as e:
            return [f"Error: {str(e)}"]
    
    async def book_appointment(self, patient_id: str, doctor_name: str, date_slot: str) -> dict:
        """
        Book an appointment by creating it in the database.
        
        Args:
            patient_id: Numeric patient ID string, e.g. '1'.
            doctor_name: Doctor name (case-insensitive), e.g. 'emily johnson'.
            date_slot: Slot in M/D/YYYY H:MM format, e.g. '5/10/2026 9:00'.
        
        Returns:
            Dict with keys: success (bool), message (str), appointment_id (int).
        """
        try:
            # Parse inputs
            pid = int(patient_id.strip())
            date_str, time_str = _parse_date_slot(date_slot)
            
            # Find doctor
            result = await self.db.execute(
                select(Doctor).where(Doctor.name.ilike(f"%{doctor_name.strip()}%"))
            )
            doctor = result.scalar_one_or_none()
            
            if not doctor:
                return {
                    "success": False,
                    "message": f"Doctor '{doctor_name}' not found."
                }
            
            # Check availability first
            result = await self.db.execute(
                select(Appointment)
                .where(
                    Appointment.doctor_id == doctor.id,
                    Appointment.date == date_str,
                    Appointment.time == time_str,
                    Appointment.status != "cancelled"
                )
            )
            existing = result.scalar_one_or_none()
            
            if existing:
                return {
                    "success": False,
                    "message": "Slot is already booked."
                }
            
            # Create appointment
            new_appointment = Appointment(
                patient_id=pid,
                doctor_id=doctor.id,
                date=date_str,
                time=time_str,
                status="scheduled",
                notes="Booked via agent"
            )
            
            self.db.add(new_appointment)
            await self.db.commit()
            await self.db.refresh(new_appointment)
            
            return {
                "success": True,
                "message": f"Appointment booked for patient {patient_id} with {doctor_name} at {date_slot}.",
                "appointment_id": new_appointment.id
            }
        
        except ValueError as e:
            await self.db.rollback()
            return {"success": False, "message": str(e)}
        except Exception as e:
            await self.db.rollback()
            return {"success": False, "message": f"Booking failed: {str(e)}"}
    
    async def cancel_appointment(self, patient_id: str, date_slot: str) -> dict:
        """
        Cancel an appointment by setting its status to 'cancelled'.
        
        Args:
            patient_id: Patient whose appointment to cancel.
            date_slot: Slot in M/D/YYYY H:MM format to cancel.
        
        Returns:
            Dict with keys: success (bool), message (str).
        """
        try:
            pid = int(patient_id.strip())
            date_str, time_str = _parse_date_slot(date_slot)
            
            # Find the appointment
            result = await self.db.execute(
                select(Appointment)
                .where(
                    Appointment.patient_id == pid,
                    Appointment.date == date_str,
                    Appointment.time == time_str,
                    Appointment.status == "scheduled"
                )
            )
            target_appt = result.scalar_one_or_none()
            
            if not target_appt:
                return {
                    "success": False,
                    "message": f"No scheduled appointment found for patient {patient_id} at {date_slot}."
                }
            
            # Cancel the appointment
            target_appt.status = "cancelled"
            await self.db.commit()
            
            return {
                "success": True,
                "message": f"Appointment at {date_slot} for patient {patient_id} has been cancelled."
            }
        
        except ValueError as e:
            await self.db.rollback()
            return {"success": False, "message": str(e)}
        except Exception as e:
            await self.db.rollback()
            return {"success": False, "message": f"Cancellation failed: {str(e)}"}
    
    async def reschedule_appointment(
        self,
        patient_id: str,
        current_date_slot: str,
        new_date_slot: str,
        doctor_name: str,
    ) -> dict:
        """
        Reschedule by updating the existing appointment's date and time.
        
        Args:
            patient_id: Patient whose appointment to reschedule.
            current_date_slot: Existing booked slot to vacate (M/D/YYYY H:MM).
            new_date_slot: Desired new slot (M/D/YYYY H:MM).
            doctor_name: Doctor name (must match the booking's doctor).
        
        Returns:
            Dict with keys: success (bool), message (str).
        """
        try:
            pid = int(patient_id.strip())
            current_date, current_time = _parse_date_slot(current_date_slot)
            new_date, new_time = _parse_date_slot(new_date_slot)
            
            # Find the existing appointment
            result = await self.db.execute(
                select(Appointment, Doctor)
                .join(Doctor, Appointment.doctor_id == Doctor.id)
                .where(
                    Appointment.patient_id == pid,
                    Appointment.date == current_date,
                    Appointment.time == current_time,
                    Appointment.status == "scheduled"
                )
            )
            appointment_data = result.first()
            
            if not appointment_data:
                return {
                    "success": False,
                    "message": f"No existing booking found for patient {pid} at {current_date_slot}."
                }
            
            target_appt, doctor = appointment_data
            
            # Verify doctor matches
            if doctor.name.lower() != doctor_name.lower().strip():
                return {
                    "success": False,
                    "message": f"Doctor mismatch. Appointment is with {doctor.name}, not {doctor_name}."
                }
            
            # Check if new slot is available
            result = await self.db.execute(
                select(Appointment)
                .where(
                    Appointment.doctor_id == target_appt.doctor_id,
                    Appointment.date == new_date,
                    Appointment.time == new_time,
                    Appointment.status != "cancelled",
                    Appointment.id != target_appt.id
                )
            )
            conflicting_appt = result.scalar_one_or_none()
            
            if conflicting_appt:
                return {
                    "success": False,
                    "message": f"Slot {new_date_slot} is already taken."
                }
            
            # Update the appointment
            target_appt.date = new_date
            target_appt.time = new_time
            await self.db.commit()
            
            return {
                "success": True,
                "message": f"Appointment for patient {pid} rescheduled from {current_date_slot} to {new_date_slot} with {doctor_name}."
            }
        
        except ValueError as e:
            await self.db.rollback()
            return {"success": False, "message": str(e)}
        except Exception as e:
            await self.db.rollback()
            return {"success": False, "message": f"Rescheduling failed: {str(e)}"}
