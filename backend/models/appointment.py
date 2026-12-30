from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, String, Boolean, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional
from .base import Base, TimestampMixin


class Appointment(Base, TimestampMixin):
    """
    Appointment model representing scheduled dental appointments.
    Tracks appointment slots, availability, and patient assignments.
    """
    __tablename__ = "appointments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    
    # Appointment timing
    date_slot: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True
    )
    
    # Doctor and patient references
    doctor_id: Mapped[int] = mapped_column(
        ForeignKey("doctors.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    patient_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("patients.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    
    # Status
    is_available: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False, index=True)
    
    # Optional fields
    notes: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    
    # Relationships
    doctor: Mapped["Doctor"] = relationship("Doctor", back_populates="appointments")
    patient: Mapped[Optional["Patient"]] = relationship("Patient", back_populates="appointments")

    # Composite index for efficient queries
    __table_args__ = (
        Index("ix_appointments_doctor_date", "doctor_id", "date_slot"),
        Index("ix_appointments_available_date", "is_available", "date_slot"),
    )

    def __repr__(self) -> str:
        return (
            f"<Appointment(id={self.id}, date_slot='{self.date_slot}', "
            f"doctor_id={self.doctor_id}, is_available={self.is_available})>"
        )
