"""
Dental appointment agent tools.
Now using FastAPI backend instead of CSV files.
"""
from dental_agent.tools.api_tools import (
    get_available_slots,
    get_patient_appointments,
    check_slot_availability,
    list_doctors_by_specialization,
    book_appointment,
    cancel_appointment,
    reschedule_appointment,
)

__all__ = [
    "get_available_slots",
    "get_patient_appointments",
    "check_slot_availability",
    "list_doctors_by_specialization",
    "book_appointment",
    "cancel_appointment",
    "reschedule_appointment",
]
