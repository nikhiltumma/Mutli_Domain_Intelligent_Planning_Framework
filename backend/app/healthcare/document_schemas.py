from datetime import datetime
from typing import Literal  

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)


class ExtractionBase(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        strict=True,
    )


class SourceEvidence(ExtractionBase):

    page_number: int = Field(
        ge=1,
        le=20,
    )

    quotation: str = Field(
        min_length=5,
        max_length=500,
    )


class ExtractedStaff(ExtractionBase):

    role: str = Field(
        min_length=1,
        max_length=80,
    )

    available_count: int | None = Field(
        ge=0,
    )

    evidence: SourceEvidence


class ExtractedEquipment(ExtractionBase):

    name: str = Field(
        min_length=1,
        max_length=150,
    )

    is_operational: bool | None

    reason: str | None = Field(
        min_length=1,
        max_length=300,
    )

    evidence: SourceEvidence


class ExtractedActivity(ExtractionBase):

    title: str = Field(
        min_length=1,
        max_length=200,
    )

    duration_minutes: int | None = Field(
        ge=1,
        le=1440,
    )

    required_role: str | None = Field(
        min_length=1,
        max_length=80,
    )

    required_equipment_type: str | None = Field(
        min_length=1,
        max_length=100,
    )

    evidence: SourceEvidence


class HealthcareDocumentExtraction(ExtractionBase):

    staff: list[ExtractedStaff] = Field(
        max_length=50,
    )

    equipment: list[ExtractedEquipment] = Field(
        max_length=50,
    )

    activities: list[ExtractedActivity] = Field(
        max_length=100,
    )

class HealthcareDocumentAnalysisResponse(ExtractionBase):

    goal_id: int = Field(gt=0)

    document_id: int = Field(gt=0)

    file_name: str

    model_name: str

    pages_processed: int = Field(
        ge=1,
        le=20,
    )

    extracted_at: datetime

    staff_count: int = Field(ge=0)

    equipment_count: int = Field(ge=0)

    activity_count: int = Field(ge=0)

    source_quotations_verified: bool

    review_status: Literal["pending_review"]

    extraction: HealthcareDocumentExtraction