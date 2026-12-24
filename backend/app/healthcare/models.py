from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Integer,
    String,
    func,
    true,
)

from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base


# --------------------------------------------------
# HEALTHCARE STAFF
# --------------------------------------------------

class HealthcareStaff(Base):
    __tablename__ = "healthcare_staff"

    __table_args__ = (
        CheckConstraint(
            "daily_capacity_minutes BETWEEN 1 AND 1440",
            name="ck_healthcare_staff_capacity",
        ),
        CheckConstraint(
            "length(trim(staff_code)) > 0",
            name="ck_healthcare_staff_code",
        ),
        CheckConstraint(
            "length(trim(name)) > 0",
            name="ck_healthcare_staff_name",
        ),
        CheckConstraint(
            "length(trim(role)) > 0",
            name="ck_healthcare_staff_role",
        ),
        CheckConstraint(
            "length(trim(department)) > 0",
            name="ck_healthcare_staff_department",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    staff_code: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    role: Mapped[str] = mapped_column(
        String(80),
        nullable=False,
    )

    department: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    daily_capacity_minutes: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default=true(),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )


# --------------------------------------------------
# HEALTHCARE EQUIPMENT
# --------------------------------------------------

class HealthcareEquipment(Base):
    __tablename__ = "healthcare_equipment"

    __table_args__ = (
        CheckConstraint(
            "daily_capacity_minutes BETWEEN 1 AND 1440",
            name="ck_healthcare_equipment_capacity",
        ),
        CheckConstraint(
            "length(trim(equipment_code)) > 0",
            name="ck_healthcare_equipment_code",
        ),
        CheckConstraint(
            "length(trim(name)) > 0",
            name="ck_healthcare_equipment_name",
        ),
        CheckConstraint(
            "length(trim(equipment_type)) > 0",
            name="ck_healthcare_equipment_type",
        ),
        CheckConstraint(
            "length(trim(department)) > 0",
            name="ck_healthcare_equipment_department",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    equipment_code: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    equipment_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    department: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    daily_capacity_minutes: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    is_operational: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default=true(),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )