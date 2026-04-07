from sqlalchemy import Date, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDMixin


class Patient(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "patients"

    first_name: Mapped[str] = mapped_column(String(100))
    last_name: Mapped[str] = mapped_column(String(100))
    date_of_birth: Mapped[str] = mapped_column(Date)
    medical_record_number: Mapped[str] = mapped_column(
        String(50), unique=True, index=True
    )
    sex: Mapped[str] = mapped_column(String(10))
    genetic_profile: Mapped[dict] = mapped_column(JSONB, default=dict)

    analyses = relationship("Analysis", back_populates="patient", lazy="selectin")
