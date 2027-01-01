"""
LangChain tools that use the FastAPI backend instead of CSV files.
These tools replace csv_reader.py and csv_writer.py functionality.
"""
from langchain_core.tools import tool
from typing import List, Dict
from datetime import datetime
from dental_agent.tools.api_client import get_api_client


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


@tool
def get_available_slots(
    specialization: str = "",
    doctor_name: str = "",
    date_filter: str = "",
) -> list:
    """
    Return available appointment slots from the backend API.
    
    Args:
        specialization: Filter by specialization, e.g. 'orthodontist'. Leave empty to skip.
        doctor_name: Filter by doctor name (case-insensitive), e.g. 'emily johnson'. Leave empty to skip.
        date_filter: Filter by date string M/D/YYYY, e.g. '5/10/2026'. Leave empty to skip.
    
    Returns:
        List of dicts with keys: date_slot, specialization, doctor_name, doctor_id.
        Returns at most 20 rows to keep response concise.
    """
    client = get_api_client()
    
    try:
        # Get all appointments with status=scheduled to find booked slots
        all_appointments = client.list_appointments(limit=1000, status="scheduled")
        booked_slots = {
            (appt["doctor_id"], appt["date"], appt["time"]): True
            for appt in all_appointments
        }
        
        # Get doctors (filtered by specialization if provided)
        if specialization:
            doctors = client.get_doctors_by_specialization(specialization.lower().strip())
        else:
            doctors = client.list_doctors(limit=1000)
        
        # Filter by doctor name if provided
        if doctor_name:
            doctors = [d for d in doctors if d["name"].lower() == doctor_name.lower().strip()]
        
        # Generate available slots for next 30 days, 9am-5pm, hourly
        available_slots = []
        for doctor in doctors:
            # Generate time slots for this doctor
            from datetime import date, time, timedelta
            start_date = date.today()
            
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
                    if (doctor["id"], date_str, time_str) not in booked_slots:
                        available_slots.append({
                            "date_slot": _format_date_slot(date_str, time_str),
                            "specialization": doctor.get("specialization_name", ""),
                            "doctor_name": doctor["name"],
                            "doctor_id": doctor["id"]
                        })
                        
                        # Limit to 20 results
                        if len(available_slots) >= 20:
                            return available_slots
        
        return available_slots[:20]
    
    except Exception as e:
        return [{"error": f"Failed to fetch available slots: {str(e)}"}]


@tool
def get_patient_appointments(patient_id: str) -> list:
    """
    Return all booked appointments for a given patient ID.
    
    Args:
        patient_id: Numeric patient ID string, e.g. '1000082'.
    
    Returns:
        List of dicts with keys: date_slot, specialization, doctor_name, patient_name, status.
    """
    client = get_api_client()
    
    try:
        pid = int(patient_id.strip())
        appointments = client.list_appointments(patient_id=pid, limit=1000)
        
        result = []
        for appt in appointments:
            result.append({
                "date_slot": _format_date_slot(appt["date"], appt["time"]),
                "specialization": appt.get("doctor_specialization", ""),
                "doctor_name": appt.get("doctor_name", ""),
                "patient_name": appt.get("patient_name", ""),
                "status": appt["status"],
                "appointment_id": appt["id"]
            })
        
        return result
    
    except ValueError:
        return [{"error": f"Invalid patient_id format: {patient_id}"}]
    except Exception as e:
        return [{"error": f"Failed to fetch patient appointments: {str(e)}"}]


@tool
def check_slot_availability(doctor_name: str, date_slot: str) -> dict:
    """
    Check if a specific doctor slot is available.
    
    Args:
        doctor_name: Doctor name, e.g. 'emily johnson'.
        date_slot: Slot string in M/D/YYYY H:MM format, e.g. '5/10/2026 9:00'.
    
    Returns:
        Dict with keys: found (bool), is_available (bool), doctor_id (int), patient_name (str).
    """
    client = get_api_client()
    
    try:
        # Parse date_slot
        date_str, time_str = _parse_date_slot(date_slot)
        
        # Find doctor by name
        doctors = client.list_doctors(limit=1000)
        doctor = next((d for d in doctors if d["name"].lower() == doctor_name.lower().strip()), None)
        
        if not doctor:
            return {
                "found": False,
                "is_available": False,
                "doctor_id": None,
                "patient_name": ""
            }
        
        # Check if there's an appointment at this time
        appointments = client.list_appointments(doctor_id=doctor["id"], limit=1000)
        booked_appt = next(
            (a for a in appointments if a["date"] == date_str and a["time"] == time_str and a["status"] != "cancelled"),
            None
        )
        
        if booked_appt:
            return {
                "found": True,
                "is_available": False,
                "doctor_id": doctor["id"],
                "patient_name": booked_appt.get("patient_name", "")
            }
        else:
            return {
                "found": True,
                "is_available": True,
                "doctor_id": doctor["id"],
                "patient_name": ""
            }
    
    except ValueError as e:
        return {"found": False, "is_available": False, "error": str(e)}
    except Exception as e:
        return {"found": False, "is_available": False, "error": f"API error: {str(e)}"}


@tool
def list_doctors_by_specialization(specialization: str) -> list:
    """
    Return distinct doctor names for a given specialization.
    
    Args:
        specialization: e.g. 'orthodontist'.
    
    Returns:
        Sorted list of doctor name strings.
    """
    client = get_api_client()
    
    try:
        doctors = client.get_doctors_by_specialization(specialization.lower().strip())
        return sorted([d["name"] for d in doctors])
    except Exception as e:
        return [f"Error: {str(e)}"]


@tool
def book_appointment(patient_id: str, doctor_name: str, date_slot: str) -> dict:
    """
    Book an appointment by creating it in the database.
    
    Args:
        patient_id: Numeric patient ID string, e.g. '1000082'.
        doctor_name: Doctor name (case-insensitive), e.g. 'emily johnson'.
        date_slot: Slot in M/D/YYYY H:MM format, e.g. '5/10/2026 9:00'.
    
    Returns:
        Dict with keys: success (bool), message (str), appointment_id (int).
    """
    client = get_api_client()
    
    try:
        # Parse inputs
        pid = int(patient_id.strip())
        date_str, time_str = _parse_date_slot(date_slot)
        
        # Find doctor
        doctors = client.list_doctors(limit=1000)
        doctor = next((d for d in doctors if d["name"].lower() == doctor_name.lower().strip()), None)
        
        if not doctor:
            return {
                "success": False,
                "message": f"Doctor '{doctor_name}' not found."
            }
        
        # Check availability first
        appointments = client.list_appointments(doctor_id=doctor["id"], limit=1000)
        is_booked = any(
            a["date"] == date_str and a["time"] == time_str and a["status"] != "cancelled"
            for a in appointments
        )
        
        if is_booked:
            return {
                "success": False,
                "message": "Slot is already booked."
            }
        
        # Create appointment
        appointment = client.create_appointment(
            patient_id=pid,
            doctor_id=doctor["id"],
            date=date_str,
            time=time_str,
            notes="Booked via agent"
        )
        
        return {
            "success": True,
            "message": f"Appointment booked for patient {patient_id} with {doctor_name} at {date_slot}.",
            "appointment_id": appointment["id"]
        }
    
    except ValueError as e:
        return {"success": False, "message": str(e)}
    except Exception as e:
        return {"success": False, "message": f"Booking failed: {str(e)}"}


@tool
def cancel_appointment(patient_id: str, date_slot: str) -> dict:
    """
    Cancel an appointment by setting its status to 'cancelled'.
    
    Args:
        patient_id: Patient whose appointment to cancel.
        date_slot: Slot in M/D/YYYY H:MM format to cancel.
    
    Returns:
        Dict with keys: success (bool), message (str).
    """
    client = get_api_client()
    
    try:
        pid = int(patient_id.strip())
        date_str, time_str = _parse_date_slot(date_slot)
        
        # Find the appointment
        appointments = client.list_appointments(patient_id=pid, limit=1000)
        target_appt = next(
            (a for a in appointments if a["date"] == date_str and a["time"] == time_str and a["status"] == "scheduled"),
            None
        )
        
        if not target_appt:
            return {
                "success": False,
                "message": f"No scheduled appointment found for patient {patient_id} at {date_slot}."
            }
        
        # Cancel the appointment
        client.cancel_appointment(target_appt["id"])
        
        return {
            "success": True,
            "message": f"Appointment at {date_slot} for patient {patient_id} has been cancelled."
        }
    
    except ValueError as e:
        return {"success": False, "message": str(e)}
    except Exception as e:
        return {"success": False, "message": f"Cancellation failed: {str(e)}"}


@tool
def reschedule_appointment(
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
    client = get_api_client()
    
    try:
        pid = int(patient_id.strip())
        current_date, current_time = _parse_date_slot(current_date_slot)
        new_date, new_time = _parse_date_slot(new_date_slot)
        
        # Find the existing appointment
        appointments = client.list_appointments(patient_id=pid, limit=1000)
        target_appt = next(
            (a for a in appointments if a["date"] == current_date and a["time"] == current_time and a["status"] == "scheduled"),
            None
        )
        
        if not target_appt:
            return {
                "success": False,
                "message": f"No existing booking found for patient {pid} at {current_date_slot}."
            }
        
        # Verify doctor matches
        if target_appt["doctor_name"].lower() != doctor_name.lower().strip():
            return {
                "success": False,
                "message": f"Doctor mismatch. Appointment is with {target_appt['doctor_name']}, not {doctor_name}."
            }
        
        # Check if new slot is available
        doctor_appointments = client.list_appointments(doctor_id=target_appt["doctor_id"], limit=1000)
        new_slot_taken = any(
            a["date"] == new_date and a["time"] == new_time and a["status"] != "cancelled" and a["id"] != target_appt["id"]
            for a in doctor_appointments
        )
        
        if new_slot_taken:
            return {
                "success": False,
                "message": f"Slot {new_date_slot} is already taken."
            }
        
        # Update the appointment
        client.update_appointment(
            appointment_id=target_appt["id"],
            date=new_date,
            time=new_time
        )
        
        return {
            "success": True,
            "message": f"Appointment for patient {pid} rescheduled from {current_date_slot} to {new_date_slot} with {doctor_name}."
        }
    
    except ValueError as e:
        return {"success": False, "message": str(e)}
    except Exception as e:
        return {"success": False, "message": f"Rescheduling failed: {str(e)}"}
