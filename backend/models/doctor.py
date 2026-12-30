from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List
from .base import Base, TimestampMixin


class Doctor(Base, TimestampMixin):
    """
    Doctor model representing dental practitioners.
    Each doctor has a specialization and can have multiple appointments.
    """
    __tablename__ = "doctors"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=True)
    phone: Mapped[str] = mapped_column(String(20), nullable=True)
    specialization_id: Mapped[int] = mapped_column(
        ForeignKey("specializations.id", ondelete="RESTRICT"),
        nullable=False
    )

    # Relationships
    specialization: Mapped["Specialization"] = relationship("Specialization", back_populates="doctors")
    appointments: Mapped[List["Appointment"]] = relationship(
        "Appointment",
        back_populates="doctor",
        cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Doctor(id={self.id}, name='{self.name}')>"
