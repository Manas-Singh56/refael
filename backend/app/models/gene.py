from sqlalchemy import String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDMixin


class Gene(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "genes"

    symbol: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(255))
    chromosome: Mapped[str] = mapped_column(String(10))
    known_variants: Mapped[dict] = mapped_column(JSONB, default=dict)
    clinical_significance: Mapped[str] = mapped_column(Text, default="")
