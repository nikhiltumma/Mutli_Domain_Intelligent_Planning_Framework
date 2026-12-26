from .document_reader import DocumentReadError

from .document_schemas import (
    HealthcareDocumentAnalysisResponse,
)

from ..core.exceptions import AIServiceError

from ..core.error_handlers import translate_ai_error

from .schemas import SchedulePreviewResponse
from datetime import date

from .schemas import (
    HealthcareActivityCreate,
    HealthcareActivityResponse,
    AllocationPreviewResponse,
)

from .exceptions import (
    InvalidHealthcareGoalError,
    CompletedTaskError,
)
from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
    Query,
    status,
)

from sqlalchemy.orm import Session

from ..database import get_db

from .service import HealthcareService

from .schemas import (
    HealthcareStaffCreate,
    HealthcareStaffResponse,
    HealthcareEquipmentCreate,
    HealthcareEquipmentResponse,
)

from .exceptions import (
    HealthcareError,
    DuplicateResourceError,
    ResourceNotFoundError,
)


# --------------------------------------------------
# HEALTHCARE ROUTER
# --------------------------------------------------

router = APIRouter(
    prefix="/healthcare",
    tags=["Healthcare"],
)


# --------------------------------------------------
# DEPENDENCY INJECTION
# --------------------------------------------------

def get_healthcare_service(
    db: Annotated[Session, Depends(get_db)],
) -> HealthcareService:

    return HealthcareService(db)


ServiceDependency = Annotated[
    HealthcareService,
    Depends(get_healthcare_service),
]


# --------------------------------------------------
# EXCEPTION TRANSLATION
# --------------------------------------------------

def translate_healthcare_error(
    exc: HealthcareError,
) -> HTTPException:

    if isinstance(exc, DuplicateResourceError):

        return HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )

    if isinstance(exc, ResourceNotFoundError):

        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )

    if isinstance(exc, InvalidHealthcareGoalError):

        return HTTPException(
            status_code=422,
            detail=str(exc),
        )

    if isinstance(exc, CompletedTaskError):

        return HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )

    return HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Healthcare database operation failed.",
    )


# --------------------------------------------------
# STAFF ENDPOINTS
# --------------------------------------------------

@router.post(
    "/staff",
    response_model=HealthcareStaffResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_staff(
    data: HealthcareStaffCreate,
    service: ServiceDependency,
):

    try:
        return service.create_staff(data)

    except HealthcareError as exc:
        raise translate_healthcare_error(exc) from exc


@router.get(
    "/staff",
    response_model=list[HealthcareStaffResponse],
)
def list_staff(
    service: ServiceDependency,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
):

    try:
        return service.list_staff(
            offset=offset,
            limit=limit,
        )

    except HealthcareError as exc:
        raise translate_healthcare_error(exc) from exc


@router.get(
    "/staff/{staff_id}",
    response_model=HealthcareStaffResponse,
)
def get_staff(
    staff_id: Annotated[int, Path(gt=0)],
    service: ServiceDependency,
):

    try:
        return service.get_staff(staff_id)

    except HealthcareError as exc:
        raise translate_healthcare_error(exc) from exc


# --------------------------------------------------
# EQUIPMENT ENDPOINTS
# --------------------------------------------------

@router.post(
    "/equipment",
    response_model=HealthcareEquipmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_equipment(
    data: HealthcareEquipmentCreate,
    service: ServiceDependency,
):

    try:
        return service.create_equipment(data)

    except HealthcareError as exc:
        raise translate_healthcare_error(exc) from exc


@router.get(
    "/equipment",
    response_model=list[HealthcareEquipmentResponse],
)
def list_equipment(
    service: ServiceDependency,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
):

    try:
        return service.list_equipment(
            offset=offset,
            limit=limit,
        )

    except HealthcareError as exc:
        raise translate_healthcare_error(exc) from exc


@router.get(
    "/equipment/{equipment_id}",
    response_model=HealthcareEquipmentResponse,
)
def get_equipment(
    equipment_id: Annotated[int, Path(gt=0)],
    service: ServiceDependency,
):

    try:
        return service.get_equipment(equipment_id)

    except HealthcareError as exc:
        raise translate_healthcare_error(exc) from exc

# --------------------------------------------------
# HEALTHCARE ACTIVITY ENDPOINTS
# --------------------------------------------------

@router.post(
    "/activities",
    response_model=HealthcareActivityResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_activity(
    data: HealthcareActivityCreate,
    service: ServiceDependency,
):

    try:

        return service.create_activity(data)

    except HealthcareError as exc:

        raise translate_healthcare_error(exc) from exc


@router.get(
    "/goals/{goal_id}/activities",
    response_model=list[HealthcareActivityResponse],
)
def list_goal_activities(
    goal_id: Annotated[int, Path(gt=0)],
    service: ServiceDependency,
):

    try:

        return service.list_goal_activities(
            goal_id
        )

    except HealthcareError as exc:

        raise translate_healthcare_error(exc) from exc


# --------------------------------------------------
# STAFF ALLOCATION PREVIEW
# --------------------------------------------------

@router.get(
    "/goals/{goal_id}/allocation-preview",
    response_model=AllocationPreviewResponse,
)
def allocation_preview(
    goal_id: Annotated[int, Path(gt=0)],
    allocation_date: date,
    service: ServiceDependency,
    department: Annotated[
        str,
        Query(
            min_length=1,
            max_length=100,
            pattern=r".*\S.*",
        ),
    ] = "radiology",
    baseline: bool = False,
):

    try:

        return service.generate_allocation_preview(
            goal_id=goal_id,
            allocation_date=allocation_date,
            department=department,
            baseline=baseline,
        )

    except HealthcareError as exc:

        raise translate_healthcare_error(exc) from exc

# --------------------------------------------------
# HEALTHCARE SCHEDULE PREVIEW
# --------------------------------------------------

@router.get(
    "/goals/{goal_id}/schedule-preview",
    response_model=SchedulePreviewResponse,
)
def schedule_preview(
    goal_id: Annotated[int, Path(gt=0)],
    allocation_date: date,
    service: ServiceDependency,
    department: Annotated[
        str,
        Query(
            min_length=1,
            max_length=100,
            pattern=r".*\S.*",
        ),
    ] = "radiology",
):

    try:

        return service.generate_schedule_preview(
            goal_id=goal_id,
            allocation_date=allocation_date,
            department=department,
        )

    except HealthcareError as exc:

        raise translate_healthcare_error(exc) from exc

# --------------------------------------------------
# HEALTHCARE DOCUMENT ANALYSIS
# --------------------------------------------------

@router.post(
    "/goals/{goal_id}/documents/{document_id}/analyze",
    response_model=HealthcareDocumentAnalysisResponse,
    summary="Analyze a healthcare operations document",
)
def analyze_healthcare_document(
    goal_id: Annotated[int, Path(gt=0)],
    document_id: Annotated[int, Path(gt=0)],
    service: ServiceDependency,
):

    try:

        return service.analyze_goal_document(
            goal_id=goal_id,
            document_id=document_id,
        )

    except HealthcareError as exc:

        raise translate_healthcare_error(
            exc
        ) from exc

    except DocumentReadError as exc:

        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    except AIServiceError as exc:

        raise translate_ai_error(
            exc
        ) from exc