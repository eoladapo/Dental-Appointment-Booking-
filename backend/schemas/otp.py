from pydantic import BaseModel, EmailStr, Field


class OTPRequest(BaseModel):
    """Schema for requesting OTP code."""
    email: EmailStr = Field(..., description="Doctor's email address")


class OTPVerify(BaseModel):
    """Schema for verifying OTP code."""
    email: EmailStr = Field(..., description="Doctor's email address")
    otp_code: str = Field(..., min_length=6, max_length=6, description="6-digit OTP code")


class OTPResponse(BaseModel):
    """Schema for OTP request response."""
    message: str
    email: str
    expires_in_minutes: int = 5
