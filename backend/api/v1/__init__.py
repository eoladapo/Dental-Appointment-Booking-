from fastapi import APIRouter
from .auth import router as auth_router
from .doctor_auth import router as doctor_auth_router
from .appointments import router as appointments_router
from .doctors import router as doctors_router
from .patients import router as patients_router
from .agent import router as agent_router

api_router = APIRouter()

api_router.include_router(auth_router, prefix="/auth", tags=["Authentication"])
api_router.include_router(doctor_auth_router, prefix="/auth/doctor", tags=["Doctor Authentication"])
api_router.include_router(appointments_router, prefix="/appointments", tags=["Appointments"])
api_router.include_router(doctors_router, prefix="/doctors", tags=["Doctors"])
api_router.include_router(patients_router, prefix="/patients", tags=["Patients"])
api_router.include_router(agent_router, prefix="/agent", tags=["Agent"])
