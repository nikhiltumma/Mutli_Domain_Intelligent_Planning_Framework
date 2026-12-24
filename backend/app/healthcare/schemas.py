from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


# --------------------------------------------------
# COMMON HEALTHCARE RESOURCE
# --------------------------------------------------

class HealthcareResourceBase(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    name: str = Field(
        min_length=1,
        max_length=150,
    )

    department: str = Field(
        min_length=1,
        max_length=100,
    )

    daily_capacity_minutes: int = Field(
        ge=1,
        le=1440,
        strict=True,
    )

    @field_validator("department")
    @classmethod
    def normalize_department(cls, value: str) -> str:
        return value.lower()


# --------------------------------------------------
# HEALTHCARE STAFF
# --------------------------------------------------

class HealthcareStaffCreate(HealthcareResourceBase):

    staff_code: str = Field(
        min_length=1,
        max_length=50,
        pattern=r"^[A-Za-z0-9_-]+$",
    )

    role: str = Field(
        min_length=1,
        max_length=80,
    )

    is_active: bool = Field(
        default=True,
        strict=True,
    )

    @field_validator("staff_code")
    @classmethod
    def normalize_staff_code(cls, value: str) -> str:
        return value.upper()

    @field_validator("role")
    @classmethod
    def normalize_role(cls, value: str) -> str:
        return value.lower()


class HealthcareStaffResponse(HealthcareStaffCreate):

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    created_at: datetime


# --------------------------------------------------
# HEALTHCARE EQUIPMENT
# --------------------------------------------------

class HealthcareEquipmentCreate(HealthcareResourceBase):

    equipment_code: str = Field(
        min_length=1,
        max_length=50,
        pattern=r"^[A-Za-z0-9_-]+$",
    )

    equipment_type: str = Field(
        min_length=1,
        max_length=100,
    )

    is_operational: bool = Field(
        default=True,
        strict=True,
    )

    @field_validator("equipment_code")
    @classmethod
    def normalize_equipment_code(cls, value: str) -> str:
        return value.upper()

    @field_validator("equipment_type")
    @classmethod
    def normalize_equipment_type(cls, value: str) -> str:
        return value.lower()


class HealthcareEquipmentResponse(
    HealthcareEquipmentCreate
):

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    created_at: datetime