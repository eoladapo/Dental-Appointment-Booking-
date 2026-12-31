from sqlalchemy import String, Boolean, DateTime, Index
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from .base import Base, TimestampMixin


class LoginOTP(Base, TimestampMixin):
    """
    One-Time Password model for doctor email authentication.
    OTP codes expire after 5 minutes and can only be used once.
    """
    __tablename__ = "login_otps"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    otp_code: Mapped[str] = mapped_column(String(6), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    is_used: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    
    # Track usage
    used_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    ip_address: Mapped[str] = mapped_column(String(45), nullable=True)  # IPv6 support

    # Composite index for fast lookups
    __table_args__ = (
        Index("ix_login_otps_email_code", "email", "otp_code"),
    )

    def __repr__(self) -> str:
        return f"<LoginOTP(email='{self.email}', is_used={self.is_used}, expires_at='{self.expires_at}')>"
