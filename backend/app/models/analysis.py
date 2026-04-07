import uuid

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDMixin


class Analysis(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "analyses"

    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("patients.id"), index=True
    )
    drug_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("drugs.id"), index=True
    )
    status: Mapped[str] = mapped_column(String(20), default="PENDING")
    risk_level: Mapped[str] = mapped_column(String(20), default="LOW")
    recommendations: Mapped[str] = mapped_column(Text, nullable=True)
    affected_genes: Mapped[dict] = mapped_column(JSONB, nullable=True)
    llm_summary: Mapped[str] = mapped_column(Text, nullable=True)

    patient = relationship("Patient", back_populates="analyses", lazy="selectin")
    drug = relationship("Drug", lazy="selectin")
