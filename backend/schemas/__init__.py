from .user import UserCreate, UserLogin, UserResponse, Token, TokenData
from .appointment import (
    AppointmentCreate,
    AppointmentUpdate,
    AppointmentResponse,
    AppointmentReschedule,
)
from .doctor import DoctorCreate, DoctorResponse
from .patient import PatientCreate, PatientResponse
from .otp import OTPRequest, OTPVerify, OTPResponse

__all__ = [
    "UserCreate",
    "UserLogin",
    "UserResponse",
    "Token",
    "TokenData",
    "AppointmentCreate",
    "AppointmentUpdate",
    "AppointmentResponse",
    "AppointmentReschedule",
    "DoctorCreate",
    "DoctorResponse",
    "PatientCreate",
    "PatientResponse",
    "OTPRequest",
    "OTPVerify",
    "OTPResponse",
]
