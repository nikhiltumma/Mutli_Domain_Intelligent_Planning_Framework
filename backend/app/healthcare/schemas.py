from datetime import date, datetime, timezone

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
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

# --------------------------------------------------
# HEALTHCARE ACTIVITY
# --------------------------------------------------

class HealthcareActivityCreate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    task_id: int = Field(
        gt=0,
        strict=True,
    )

    required_role: str = Field(
        min_length=1,
        max_length=80,
    )

    required_equipment_type: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
    )

    duration_minutes: int = Field(
        ge=1,
        le=1440,
        strict=True,
    )

    priority: int = Field(
        default=3,
        ge=1,
        le=5,
        strict=True,
    )

    @field_validator("required_role")
    @classmethod
    def normalize_role(cls, value: str) -> str:
        return value.lower()

    @field_validator("required_equipment_type")
    @classmethod
    def normalize_equipment_type(
        cls,
        value: str | None,
    ) -> str | None:

        if value is None:
            return None

        return value.lower()


class HealthcareActivityResponse(
    HealthcareActivityCreate
):

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    created_at: AwareDatetime

# --------------------------------------------------
# HEALTHCARE ASSIGNMENT
# --------------------------------------------------

class HealthcareAssignmentCreate(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
    )

    activity_id: int = Field(
        gt=0,
        strict=True,
    )

    staff_id: int = Field(
        gt=0,
        strict=True,
    )

    equipment_id: int | None = Field(
        default=None,
        gt=0,
        strict=True,
    )

    start_time: AwareDatetime

    end_time: AwareDatetime

    @model_validator(mode="after")
    def validate_time_interval(self):

        start_utc = self.start_time.astimezone(
            timezone.utc
        )

        end_utc = self.end_time.astimezone(
            timezone.utc
        )

        if end_utc <= start_utc:
            raise ValueError(
                "End time must be after start time."
            )

        return self


class HealthcareAssignmentResponse(
    HealthcareAssignmentCreate
):

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    created_at: AwareDatetime

# --------------------------------------------------
# STAFF ALLOCATION PREVIEW
# --------------------------------------------------

class StaffAllocationProposal(BaseModel):

    activity_id: int

    staff_id: int

    minutes: int


class UnassignedActivity(BaseModel):

    activity_id: int

    reason: str


class StaffWorkloadResponse(BaseModel):

    staff_id: int

    staff_code: str

    name: str

    role: str

    capacity_minutes: int

    existing_minutes: int

    proposed_minutes: int

    total_minutes: int

    remaining_minutes: int

    utilization_percentage: float


class AllocationPreviewResponse(BaseModel):

    goal_id: int

    department: str

    allocation_date: date

    algorithm: str

    total_activities: int

    allocated_count: int

    unassigned_count: int

    proposals: list[StaffAllocationProposal]

    unassigned: list[UnassignedActivity]

    workloads: list[StaffWorkloadResponse]

# --------------------------------------------------
# SCHEDULED ACTIVITY RESPONSE
# --------------------------------------------------

class ScheduledActivityResponse(BaseModel):

    activity_id: int

    activity_title: str

    staff_id: int

    staff_code: str

    staff_name: str

    equipment_id: int | None

    equipment_code: str | None

    start_time: AwareDatetime

    end_time: AwareDatetime

    duration_minutes: int

    priority: int


# --------------------------------------------------
# UNSCHEDULED ACTIVITY RESPONSE
# --------------------------------------------------

class UnscheduledActivityResponse(BaseModel):

    activity_id: int

    activity_title: str

    reason: str


# --------------------------------------------------
# EQUIPMENT WORKLOAD RESPONSE
# --------------------------------------------------

class EquipmentWorkloadResponse(BaseModel):

    equipment_id: int

    equipment_code: str

    name: str

    equipment_type: str

    is_operational: bool

    capacity_minutes: int

    scheduled_minutes: float

    remaining_minutes: float

    utilization_percentage: float | None


# --------------------------------------------------
# SCHEDULE PREVIEW RESPONSE
# --------------------------------------------------

class SchedulePreviewResponse(BaseModel):

    goal_id: int

    department: str

    allocation_date: date

    algorithm: str

    work_start: AwareDatetime

    work_end: AwareDatetime

    total_activities: int

    scheduled_count: int

    unscheduled_count: int

    scheduling_success_rate: float

    total_staff_minutes: int

    total_equipment_minutes: int

    scheduled: list[ScheduledActivityResponse]

    unscheduled: list[UnscheduledActivityResponse]

    equipment_workloads: list[EquipmentWorkloadResponse]