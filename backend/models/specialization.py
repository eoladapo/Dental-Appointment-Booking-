from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List
from .base import Base, TimestampMixin


class Specialization(Base, TimestampMixin):
    """
    Specialization model for dental specialties.
    Examples: general_dentist, orthodontist, oral_surgeon, etc.
    """
    __tablename__ = "specializations"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=True)

    # Relationship
    doctors: Mapped[List["Doctor"]] = relationship("Doctor", back_populates="specialization")

    def __repr__(self) -> str:
        return f"<Specialization(id={self.id}, name='{self.name}')>"
