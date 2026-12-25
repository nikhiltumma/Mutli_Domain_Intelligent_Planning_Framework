from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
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

# --------------------------------------------------
# HEALTHCARE ACTIVITY
# --------------------------------------------------

class HealthcareActivity(Base):
    __tablename__ = "healthcare_activities"

    __table_args__ = (
        CheckConstraint(
            "duration_minutes BETWEEN 1 AND 1440",
            name="ck_healthcare_activity_duration",
        ),
        CheckConstraint(
            "priority BETWEEN 1 AND 5",
            name="ck_healthcare_activity_priority",
        ),
        CheckConstraint(
            "length(trim(required_role)) > 0",
            name="ck_healthcare_activity_role",
        ),
        CheckConstraint(
            "required_equipment_type IS NULL OR "
            "length(trim(required_equipment_type)) > 0",
            name="ck_healthcare_activity_equipment_type",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    task_id: Mapped[int] = mapped_column(
        ForeignKey(
            "tasks.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        unique=True,
    )

    required_role: Mapped[str] = mapped_column(
        String(80),
        nullable=False,
    )

    required_equipment_type: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    duration_minutes: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    priority: Mapped[int] = mapped_column(
        Integer,
        default=3,
        server_default="3",
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

# --------------------------------------------------
# HEALTHCARE ASSIGNMENT
# --------------------------------------------------

class HealthcareAssignment(Base):
    __tablename__ = "healthcare_assignments"

    __table_args__ = (
        CheckConstraint(
            "end_time > start_time",
            name="ck_healthcare_assignment_time",
        ),
        Index(
            "ix_healthcare_assignment_staff_time",
            "staff_id",
            "start_time",
            "end_time",
        ),
        Index(
            "ix_healthcare_assignment_equipment_time",
            "equipment_id",
            "start_time",
            "end_time",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    activity_id: Mapped[int] = mapped_column(
        ForeignKey(
            "healthcare_activities.id",
            ondelete="CASCADE",
        ),
        unique=True,
        nullable=False,
    )

    staff_id: Mapped[int] = mapped_column(
        ForeignKey(
            "healthcare_staff.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    equipment_id: Mapped[int | None] = mapped_column(
        ForeignKey(
            "healthcare_equipment.id",
            ondelete="RESTRICT",
        ),
        nullable=True,
    )

    start_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    end_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )