from datetime import datetime, timezone, UTC

from app.database import Base
from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column


class PatientAssignment(Base):
    __tablename__ = "patient_assignments"

    __table_args__ = (
        UniqueConstraint(
            "patient_id",
            "user_sub",
            name="uq_patient_assignment_user",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    patient_id: Mapped[int] = mapped_column(
        ForeignKey("patients.id"),
        nullable=False,
    )

    user_sub: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    assigned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )