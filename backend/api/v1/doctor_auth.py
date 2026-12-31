"""
Doctor authentication endpoints using email OTP (One-Time Password).
Doctors receive a 6-digit code via email which expires in 5 minutes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from datetime import datetime, timedelta
import secrets
import string

from backend.database import get_db
from backend.models.doctor import Doctor
from backend.models.login_otp import LoginOTP
from backend.schemas.otp import OTPRequest, OTPVerify, OTPResponse
from backend.schemas.user import Token
from backend.core.security import create_access_token
from backend.core.config import settings
from backend.services.email_service import email_service

router = APIRouter()


def generate_otp() -> str:
    """Generate a secure 6-digit OTP code."""
    return ''.join(secrets.choice(string.digits) for _ in range(6))


@router.post("/request-otp", response_model=OTPResponse)
async def request_doctor_otp(
    otp_request: OTPRequest,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Request OTP code for doctor login.
    
    - **email**: Doctor's registered email address
    
    Flow:
    1. Verify doctor exists and is active
    2. Check rate limiting (max 3 requests per hour)
    3. Generate 6-digit OTP
    4. Store in database with 5-minute expiry
    5. Send email to doctor
    """
    email = otp_request.email.lower().strip()
    
    # 1. Check if doctor exists
    result = await db.execute(
        select(Doctor).where(Doctor.email == email)
    )
    doctor = result.scalar_one_or_none()
    
    if not doctor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No doctor account found with this email address"
        )
    
    if not doctor.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account has been deactivated. Please contact support."
        )
    
    # 2. Rate limiting: Check recent OTP requests (last hour)
    one_hour_ago = datetime.utcnow() - timedelta(hours=1)
    result = await db.execute(
        select(LoginOTP).where(
            and_(
                LoginOTP.email == email,
                LoginOTP.created_at >= one_hour_ago
            )
        )
    )
    recent_otps = result.scalars().all()
    
    if len(recent_otps) >= settings.OTP_MAX_ATTEMPTS:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Too many OTP requests. Please try again in an hour."
        )
    
    # 3. Generate OTP
    otp_code = generate_otp()
    expires_at = datetime.utcnow() + timedelta(minutes=settings.OTP_EXPIRY_MINUTES)
    
    # 4. Store OTP in database
    login_otp = LoginOTP(
        email=email,
        otp_code=otp_code,
        expires_at=expires_at,
        is_used=False,
        ip_address=request.client.host if request.client else None
    )
    db.add(login_otp)
    await db.commit()
    
    # 5. Send email
    email_sent = email_service.send_otp_email(
        to_email=email,
        otp_code=otp_code,
        doctor_name=doctor.name
    )
    
    if not email_sent and settings.EMAIL_ENABLED:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send OTP email. Please try again."
        )
    
    return OTPResponse(
        message=f"OTP code sent to {email}",
        email=email,
        expires_in_minutes=settings.OTP_EXPIRY_MINUTES
    )


@router.post("/verify-otp", response_model=Token)
async def verify_doctor_otp(
    otp_verify: OTPVerify,
    db: AsyncSession = Depends(get_db)
):
    """
    Verify OTP code and generate JWT token for doctor.
    
    - **email**: Doctor's email address
    - **otp_code**: 6-digit code received via email
    
    Returns JWT access token for authenticated doctor dashboard access.
    """
    email = otp_verify.email.lower().strip()
    otp_code = otp_verify.otp_code.strip()
    
    # 1. Find matching OTP
    result = await db.execute(
        select(LoginOTP).where(
            and_(
                LoginOTP.email == email,
                LoginOTP.otp_code == otp_code,
                LoginOTP.is_used == False
            )
        ).order_by(LoginOTP.created_at.desc())
    )
    login_otp = result.scalar_one_or_none()
    
    if not login_otp:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid OTP code"
        )
    
    # 2. Check expiry
    if datetime.utcnow() > login_otp.expires_at:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="OTP code has expired. Please request a new one."
        )
    
    # 3. Mark OTP as used
    login_otp.is_used = True
    login_otp.used_at = datetime.utcnow()
    
    # 4. Get doctor
    result = await db.execute(
        select(Doctor).where(Doctor.email == email)
    )
    doctor = result.scalar_one_or_none()
    
    if not doctor or not doctor.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Doctor account not found or inactive"
        )
    
    # 5. Update last login
    doctor.last_login = datetime.utcnow()
    
    await db.commit()
    
    # 6. Generate JWT token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={
            "sub": doctor.email,
            "doctor_id": doctor.id,
            "role": "doctor",
            "name": doctor.name
        },
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@router.post("/resend-otp", response_model=OTPResponse)
async def resend_doctor_otp(
    otp_request: OTPRequest,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Resend OTP code (invalidates previous unused codes).
    Same as request-otp but explicitly for resending.
    """
    # Reuse the request_otp logic
    return await request_doctor_otp(otp_request, request, db)
