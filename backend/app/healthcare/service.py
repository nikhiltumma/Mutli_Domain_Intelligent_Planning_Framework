from .document_reader import (
    read_document,
)

from .document_extraction import (
    extract_healthcare_document,
)

from .document_schemas import (
    HealthcareDocumentAnalysisResponse,
)

from ..core.config import settings

from .scheduling import generate_schedule

from .schemas import (
    SchedulePreviewResponse,
    EquipmentWorkloadResponse,
)

from datetime import date, datetime, time, timedelta, timezone
from math import ceil

from .allocation import preview_staff

from .models import HealthcareActivity

from .schemas import (
    HealthcareActivityCreate,
    HealthcareActivityResponse,
    AllocationPreviewResponse,
    StaffWorkloadResponse,
)

from .exceptions import (
    InvalidHealthcareGoalError,
    CompletedTaskError,
)
import logging

from sqlalchemy.exc import (
    IntegrityError,
    SQLAlchemyError,
)
from sqlalchemy.orm import Session

from .models import (
    HealthcareStaff,
    HealthcareEquipment,
)

from .schemas import (
    HealthcareStaffCreate,
    HealthcareEquipmentCreate,
)

from .repository import HealthcareRepository

from .exceptions import (
    DuplicateResourceError,
    ResourceNotFoundError,
    HealthcarePersistenceError,
)


logger = logging.getLogger(__name__)


class HealthcareService:
    """Business logic for healthcare resource management."""

    def __init__(self, db: Session):
        self.db = db
        self.repository = HealthcareRepository(db)

    # --------------------------------------------------
    # STAFF OPERATIONS
    # --------------------------------------------------

    def create_staff(
        self,
        data: HealthcareStaffCreate,
    ) -> HealthcareStaff:

        try:
            existing_staff = (
                self.repository.get_staff_by_code(
                    data.staff_code
                )
            )

            if existing_staff is not None:
                raise DuplicateResourceError(
                    "Staff code already exists."
                )

            staff = HealthcareStaff(
                **data.model_dump()
            )

            self.repository.add_staff(staff)

            self.db.flush()
            self.db.refresh(staff)
            self.db.commit()

            return staff

        except DuplicateResourceError:
            self.db.rollback()
            raise

        except IntegrityError as exc:
            self.db.rollback()

            if getattr(exc.orig, "sqlstate", None) == "23505":
                raise DuplicateResourceError(
                    "Staff code already exists."
                ) from exc

            raise HealthcarePersistenceError(
                "Unable to save staff record."
            ) from exc

        except SQLAlchemyError as exc:
            self.db.rollback()

            logger.error("Staff registration failed.")

            raise HealthcarePersistenceError(
                "Unable to save staff record."
            ) from exc

    def get_staff(
        self,
        staff_id: int,
    ) -> HealthcareStaff:

        try:
            staff = self.repository.get_staff_by_id(
                staff_id
            )

        except SQLAlchemyError as exc:
            self.db.rollback()

            raise HealthcarePersistenceError(
                "Unable to retrieve staff record."
            ) from exc

        if staff is None:
            raise ResourceNotFoundError(
                "Staff member not found."
            )

        return staff

    def list_staff(
        self,
        offset: int = 0,
        limit: int = 50,
    ) -> list[HealthcareStaff]:

        try:
            return self.repository.list_staff(
                offset=offset,
                limit=limit,
            )

        except SQLAlchemyError as exc:
            self.db.rollback()

            raise HealthcarePersistenceError(
                "Unable to retrieve staff records."
            ) from exc

    # --------------------------------------------------
    # EQUIPMENT OPERATIONS
    # --------------------------------------------------

    def create_equipment(
        self,
        data: HealthcareEquipmentCreate,
    ) -> HealthcareEquipment:

        try:
            existing_equipment = (
                self.repository.get_equipment_by_code(
                    data.equipment_code
                )
            )

            if existing_equipment is not None:
                raise DuplicateResourceError(
                    "Equipment code already exists."
                )

            equipment = HealthcareEquipment(
                **data.model_dump()
            )

            self.repository.add_equipment(equipment)

            self.db.flush()
            self.db.refresh(equipment)
            self.db.commit()

            return equipment

        except DuplicateResourceError:
            self.db.rollback()
            raise

        except IntegrityError as exc:
            self.db.rollback()

            if getattr(exc.orig, "sqlstate", None) == "23505":
                raise DuplicateResourceError(
                    "Equipment code already exists."
                ) from exc

            raise HealthcarePersistenceError(
                "Unable to save equipment record."
            ) from exc

        except SQLAlchemyError as exc:
            self.db.rollback()

            logger.error("Equipment registration failed.")

            raise HealthcarePersistenceError(
                "Unable to save equipment record."
            ) from exc

    def get_equipment(
        self,
        equipment_id: int,
    ) -> HealthcareEquipment:

        try:
            equipment = (
                self.repository.get_equipment_by_id(
                    equipment_id
                )
            )

        except SQLAlchemyError as exc:
            self.db.rollback()

            raise HealthcarePersistenceError(
                "Unable to retrieve equipment record."
            ) from exc

        if equipment is None:
            raise ResourceNotFoundError(
                "Equipment not found."
            )

        return equipment

    def list_equipment(
        self,
        offset: int = 0,
        limit: int = 50,
    ) -> list[HealthcareEquipment]:

        try:
            return self.repository.list_equipment(
                offset=offset,
                limit=limit,
            )

        except SQLAlchemyError as exc:
            self.db.rollback()

            raise HealthcarePersistenceError(
                "Unable to retrieve equipment records."
            ) from exc
        # --------------------------------------------------
    # HEALTHCARE GOAL VALIDATION
    # --------------------------------------------------

    def validate_healthcare_goal(
        self,
        goal_id: int,
    ):

        goal = self.repository.get_goal(goal_id)

        if goal is None:
            raise ResourceNotFoundError(
                "Goal not found."
            )

        if goal.domain != "healthcare":
            raise InvalidHealthcareGoalError(
                "Goal must belong to the healthcare domain."
            )

        return goal

    # --------------------------------------------------
    # ACTIVITY MANAGEMENT
    # --------------------------------------------------

    def create_activity(
        self,
        data: HealthcareActivityCreate,
    ) -> HealthcareActivityResponse:

        try:

            task = self.repository.get_task(
                data.task_id
            )

            if task is None:
                raise ResourceNotFoundError(
                    "Task not found."
                )

            self.validate_healthcare_goal(
                task.goal_id
            )

            if task.completed:
                raise CompletedTaskError(
                    "Cannot create an activity for a completed task."
                )

            existing = (
                self.repository.get_activity_by_task(
                    data.task_id
                )
            )

            if existing is not None:
                raise DuplicateResourceError(
                    "Healthcare activity already exists for this task."
                )

            activity = HealthcareActivity(
                **data.model_dump()
            )

            self.repository.add_activity(activity)

            self.db.flush()

            self.db.refresh(activity)

            response = HealthcareActivityResponse.model_validate(
                activity
            )

            self.db.commit()

            return response

        except (
            ResourceNotFoundError,
            InvalidHealthcareGoalError,
            CompletedTaskError,
            DuplicateResourceError,
        ):
            self.db.rollback()
            raise

        except IntegrityError as exc:

            self.db.rollback()

            if getattr(exc.orig, "sqlstate", None) == "23505":
                raise DuplicateResourceError(
                    "Healthcare activity already exists for this task."
                ) from exc

            if getattr(exc.orig, "sqlstate", None) == "23503":
                raise ResourceNotFoundError(
                    "Referenced task no longer exists."
                ) from exc

            raise HealthcarePersistenceError(
                "Unable to save healthcare activity."
            ) from exc

        except SQLAlchemyError as exc:

            self.db.rollback()

            raise HealthcarePersistenceError(
                "Unable to save healthcare activity."
            ) from exc

    def list_goal_activities(
        self,
        goal_id: int,
    ) -> list[HealthcareActivity]:

        try:

            self.validate_healthcare_goal(goal_id)

            return self.repository.list_goal_activities(
                goal_id
            )

        except SQLAlchemyError as exc:

            self.db.rollback()

            raise HealthcarePersistenceError(
                "Unable to retrieve healthcare activities."
            ) from exc
        # --------------------------------------------------
    # DAILY WORKLOAD CALCULATION
    # --------------------------------------------------

    @staticmethod
    def calculate_existing_workload(
        assignments,
        day_start: datetime,
        day_end: datetime,
    ) -> dict[int, int]:

        workload_seconds = {}

        start_utc = day_start.astimezone(timezone.utc)

        end_utc = day_end.astimezone(timezone.utc)

        for assignment in assignments:

            effective_start = max(
                assignment.start_time.astimezone(
                    timezone.utc
                ),
                start_utc,
            )

            effective_end = min(
                assignment.end_time.astimezone(
                    timezone.utc
                ),
                end_utc,
            )

            if effective_end <= effective_start:
                continue

            seconds = (
                effective_end - effective_start
            ).total_seconds()

            staff_id = assignment.staff_id

            workload_seconds[staff_id] = (
                workload_seconds.get(staff_id, 0)
                + seconds
            )

        return {
            staff_id: ceil(seconds / 60)
            for staff_id, seconds
            in workload_seconds.items()
        }

    # --------------------------------------------------
    # INTELLIGENT STAFF ALLOCATION PREVIEW
    # --------------------------------------------------

    def generate_allocation_preview(
        self,
        goal_id: int,
        allocation_date: date,
        department: str = "radiology",
        baseline: bool = False,
    ) -> AllocationPreviewResponse:

        try:

            self.validate_healthcare_goal(goal_id)

            department = department.strip().lower()

            # Current demonstration uses Indian Standard Time
            ist = timezone(
                timedelta(hours=5, minutes=30)
            )

            day_start = datetime.combine(
                allocation_date,
                time.min,
                tzinfo=ist,
            )

            day_end = day_start + timedelta(days=1)

            # Retrieve available resources
            staff = (
                self.repository
                .list_active_staff_by_department(
                    department
                )
            )

            # Retrieve incomplete and unassigned activities
            activities = (
                self.repository.list_pending_activities(
                    goal_id
                )
            )

            # Retrieve existing assignments
            assignments = (
                self.repository
                .list_department_assignments(
                    department,
                    day_start,
                    day_end,
                )
            )

            # Calculate existing daily workload
            existing_workload = (
                self.calculate_existing_workload(
                    assignments,
                    day_start,
                    day_end,
                )
            )

            # Execute allocation algorithm
            result = preview_staff(
                staff=staff,
                activities=activities,
                used_minutes=existing_workload,
                baseline=baseline,
            )

            # Prepare individual staff analytics
            workloads = []

            for member in staff:

                existing = existing_workload.get(
                    member.id,
                    0,
                )

                total = result["load_minutes"].get(
                    member.id,
                    0,
                )

                proposed = total - existing

                capacity = member.daily_capacity_minutes

                remaining = capacity - total

                utilization = round(
                    (total / capacity) * 100,
                    2,
                )

                workloads.append(
                    StaffWorkloadResponse(
                        staff_id=member.id,
                        staff_code=member.staff_code,
                        name=member.name,
                        role=member.role,
                        capacity_minutes=capacity,
                        existing_minutes=existing,
                        proposed_minutes=proposed,
                        total_minutes=total,
                        remaining_minutes=remaining,
                        utilization_percentage=utilization,
                    )
                )

            return AllocationPreviewResponse(
                goal_id=goal_id,
                department=department,
                allocation_date=allocation_date,
                algorithm=(
                    "first_eligible"
                    if baseline
                    else "workload_aware_greedy"
                ),
                total_activities=len(activities),
                allocated_count=len(result["proposals"]),
                unassigned_count=len(result["unassigned"]),
                proposals=result["proposals"],
                unassigned=result["unassigned"],
                workloads=workloads,
            )

        except SQLAlchemyError as exc:

            self.db.rollback()

            raise HealthcarePersistenceError(
                "Unable to generate allocation preview."
            ) from exc
        # --------------------------------------------------
    # INTELLIGENT SCHEDULE PREVIEW
    # --------------------------------------------------

    def generate_schedule_preview(
        self,
        goal_id: int,
        allocation_date: date,
        department: str = "radiology",
    ) -> SchedulePreviewResponse:

        try:

            self.validate_healthcare_goal(goal_id)

            department = department.strip().lower()

            # Indian Standard Time
            ist = timezone(
                timedelta(hours=5, minutes=30)
            )

            # Demonstration working window
            work_start = datetime.combine(
                allocation_date,
                time(9, 0),
                tzinfo=ist,
            )

            work_end = datetime.combine(
                allocation_date,
                time(17, 0),
                tzinfo=ist,
            )

            day_start = datetime.combine(
                allocation_date,
                time.min,
                tzinfo=ist,
            )

            day_end = day_start + timedelta(days=1)

            # ------------------------------------------
            # Retrieve staff
            # ------------------------------------------

            staff = (
                self.repository
                .list_active_staff_by_department(
                    department
                )
            )

            # ------------------------------------------
            # Retrieve equipment
            # ------------------------------------------

            equipment = (
                self.repository
                .list_department_equipment(
                    department
                )
            )

            # ------------------------------------------
            # Retrieve pending activities
            # ------------------------------------------

            activities = (
                self.repository.list_pending_activities(
                    goal_id
                )
            )

            titles = (
                self.repository.get_activity_titles(
                    goal_id
                )
            )

            # ------------------------------------------
            # Retrieve existing bookings
            # ------------------------------------------

            staff_ids = [
                member.id
                for member in staff
            ]

            equipment_ids = [
                machine.id
                for machine in equipment
            ]

            bookings = (
                self.repository.list_resource_bookings(
                    staff_ids=staff_ids,
                    equipment_ids=equipment_ids,
                    day_start=day_start,
                    day_end=day_end,
                )
            )

            # ------------------------------------------
            # Execute scheduling engine
            # ------------------------------------------

            result = generate_schedule(
                staff=staff,
                equipment=equipment,
                activities=activities,
                work_start=work_start,
                work_end=work_end,
                existing_assignments=bookings,
            )

            # ------------------------------------------
            # Add activity titles
            # ------------------------------------------

            scheduled = [
                {
                    **item,
                    "activity_title": titles[
                        item["activity_id"]
                    ],
                }
                for item in result["scheduled"]
            ]

            unscheduled = [
                {
                    **item,
                    "activity_title": titles[
                        item["activity_id"]
                    ],
                }
                for item in result["unscheduled"]
            ]

            # ------------------------------------------
            # Calculate scheduling metrics
            # ------------------------------------------

            total = result["total_activities"]

            scheduled_count = result["scheduled_count"]

            success_rate = (
                round(
                    scheduled_count / total * 100,
                    2,
                )
                if total else 0.0
            )

            total_staff_minutes = sum(
                item["duration_minutes"]
                for item in scheduled
            )

            total_equipment_minutes = sum(
                item["duration_minutes"]
                for item in scheduled
                if item["equipment_id"] is not None
            )

            # ------------------------------------------
            # Equipment utilization
            # ------------------------------------------

            equipment_workloads = []

            working_minutes = int(
                (work_end - work_start).total_seconds()
                / 60
            )

            for machine in equipment:

                capacity = (
                    min(
                        machine.daily_capacity_minutes,
                        working_minutes,
                    )
                    if machine.is_operational
                    else 0
                )

                # Count only proposed bookings
                # within this preview window.

                scheduled_minutes = sum(
                    item["duration_minutes"]
                    for item in scheduled
                    if item["equipment_id"] == machine.id
                )

                utilization = (
                    round(
                        scheduled_minutes / capacity * 100,
                        2,
                    )
                    if capacity > 0
                    else None
                )

                equipment_workloads.append(
                    EquipmentWorkloadResponse(
                        equipment_id=machine.id,
                        equipment_code=machine.equipment_code,
                        name=machine.name,
                        equipment_type=machine.equipment_type,
                        is_operational=machine.is_operational,
                        capacity_minutes=capacity,
                        scheduled_minutes=scheduled_minutes,
                        remaining_minutes=(
                            capacity - scheduled_minutes
                        ),
                        utilization_percentage=utilization,
                    )
                )

            # ------------------------------------------
            # Return read-only preview
            # ------------------------------------------

            return SchedulePreviewResponse(
                goal_id=goal_id,
                department=department,
                allocation_date=allocation_date,
                algorithm="constraint_aware_greedy",
                work_start=work_start,
                work_end=work_end,
                total_activities=total,
                scheduled_count=scheduled_count,
                unscheduled_count=result[
                    "unscheduled_count"
                ],
                scheduling_success_rate=success_rate,
                total_staff_minutes=total_staff_minutes,
                total_equipment_minutes=(
                    total_equipment_minutes
                ),
                scheduled=scheduled,
                unscheduled=unscheduled,
                equipment_workloads=equipment_workloads,
            )

        except SQLAlchemyError as exc:

            self.db.rollback()

            raise HealthcarePersistenceError(
                "Unable to generate healthcare schedule."
            ) from exc
        # --------------------------------------------------
    # HEALTHCARE DOCUMENT INTELLIGENCE
    # --------------------------------------------------

    def analyze_goal_document(
        self,
        goal_id: int,
        document_id: int,
    ) -> HealthcareDocumentAnalysisResponse:

        try:

            goal = self.repository.get_goal(
                goal_id
            )

            if goal is None:
                raise ResourceNotFoundError(
                    "Goal not found."
                )

            if goal.domain != "healthcare":
                raise InvalidHealthcareGoalError(
                    "Document analysis requires a healthcare goal."
                )

            document = self.repository.get_goal_document(
                goal_id=goal_id,
                document_id=document_id,
            )

            if document is None:
                raise ResourceNotFoundError(
                    "Document not found for this goal."
                )

            file_name = document.file_name
            storage_path = document.storage_path

        except SQLAlchemyError as exc:

            self.db.rollback()

            logger.exception(
                "Healthcare document retrieval failed."
            )

            raise HealthcarePersistenceError(
                "Unable to retrieve healthcare document."
            ) from exc

        pages = read_document(
            storage_path
        )

        extraction = extract_healthcare_document(
            pages
        )

        return HealthcareDocumentAnalysisResponse(
            goal_id=goal_id,
            document_id=document_id,
            file_name=file_name,
            model_name=settings.ollama_model,
            pages_processed=len(pages),
            extracted_at=datetime.now(timezone.utc),
            staff_count=len(extraction.staff),
            equipment_count=len(extraction.equipment),
            activity_count=len(extraction.activities),
            source_quotations_verified=True,
            review_status="pending_review",
            extraction=extraction,
        )