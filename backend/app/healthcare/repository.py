from datetime import datetime

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from ..models import Goal, Task, GoalDocument

from .models import (
    HealthcareStaff,
    HealthcareEquipment,
    HealthcareActivity,
    HealthcareAssignment,
)


class HealthcareRepository:
    """Database operations for healthcare resources."""


    def __init__(self, db: Session):
        self.db = db

    # --------------------------------------------------
    # GOAL AND TASK OPERATIONS
    # --------------------------------------------------

    def get_goal(
        self,
        goal_id: int,
    ) -> Goal | None:

        return self.db.get(
            Goal,
            goal_id,
        )

    def get_task(
        self,
        task_id: int,
    ) -> Task | None:

        return self.db.get(
            Task,
            task_id,
        )

    # --------------------------------------------------
    # HEALTHCARE ACTIVITY OPERATIONS
    # --------------------------------------------------

    def add_activity(
        self,
        activity: HealthcareActivity,
    ) -> HealthcareActivity:

        self.db.add(activity)

        return activity

    def get_activity_by_task(
        self,
        task_id: int,
    ) -> HealthcareActivity | None:

        statement = select(
            HealthcareActivity
        ).where(
            HealthcareActivity.task_id == task_id
        )

        return self.db.scalar(statement)

    def list_goal_activities(
        self,
        goal_id: int,
    ) -> list[HealthcareActivity]:

        statement = (
            select(HealthcareActivity)
            .join(
                Task,
                HealthcareActivity.task_id == Task.id,
            )
            .where(
                Task.goal_id == goal_id,
            )
            .order_by(
                HealthcareActivity.priority.asc(),
                HealthcareActivity.id.asc(),
            )
        )

        return list(
            self.db.scalars(statement).all()
        )

    def list_pending_activities(
        self,
        goal_id: int,
    ) -> list[HealthcareActivity]:

        statement = (
            select(HealthcareActivity)
            .join(
                Task,
                HealthcareActivity.task_id == Task.id,
            )
            .outerjoin(
                HealthcareAssignment,
                HealthcareAssignment.activity_id
                == HealthcareActivity.id,
            )
            .where(
                Task.goal_id == goal_id,
                Task.completed.is_(False),
                HealthcareAssignment.id.is_(None),
            )
            .order_by(
                HealthcareActivity.priority.asc(),
                HealthcareActivity.id.asc(),
            )
        )

        return list(
            self.db.scalars(statement).all()
        )

    # --------------------------------------------------
    # ALLOCATION RESOURCE OPERATIONS
    # --------------------------------------------------

    def list_active_staff_by_department(
        self,
        department: str,
    ) -> list[HealthcareStaff]:

        statement = (
            select(HealthcareStaff)
            .where(
                HealthcareStaff.is_active.is_(True),
                HealthcareStaff.department
                == department.strip().lower(),
            )
            .order_by(HealthcareStaff.id.asc())
        )

        return list(
            self.db.scalars(statement).all()
        )

    def list_department_assignments(
        self,
        department: str,
        day_start: datetime,
        day_end: datetime,
    ) -> list[HealthcareAssignment]:

        statement = (
            select(HealthcareAssignment)
            .join(
                HealthcareStaff,
                HealthcareAssignment.staff_id
                == HealthcareStaff.id,
            )
            .where(
                HealthcareStaff.department
                == department.strip().lower(),

                HealthcareAssignment.start_time
                < day_end,

                HealthcareAssignment.end_time
                > day_start,
            )
            .order_by(
                HealthcareAssignment.start_time.asc()
            )
        )

        return list(
            self.db.scalars(statement).all()
        )

    # --------------------------------------------------
    # STAFF OPERATIONS
    # --------------------------------------------------

    def add_staff(
        self,
        staff: HealthcareStaff,
    ) -> HealthcareStaff:

        self.db.add(staff)

        return staff

    def get_staff_by_id(
        self,
        staff_id: int,
    ) -> HealthcareStaff | None:

        return self.db.get(
            HealthcareStaff,
            staff_id,
        )

    def get_staff_by_code(
        self,
        staff_code: str,
    ) -> HealthcareStaff | None:

        statement = select(
            HealthcareStaff
        ).where(
            HealthcareStaff.staff_code == staff_code
        )

        return self.db.scalar(statement)

    def list_staff(
        self,
        offset: int = 0,
        limit: int = 50,
    ) -> list[HealthcareStaff]:

        statement = (
            select(HealthcareStaff)
            .order_by(HealthcareStaff.id.asc())
            .offset(offset)
            .limit(limit)
        )

        return list(
            self.db.scalars(statement).all()
        )

    # --------------------------------------------------
    # EQUIPMENT OPERATIONS
    # --------------------------------------------------

    def add_equipment(
        self,
        equipment: HealthcareEquipment,
    ) -> HealthcareEquipment:

        self.db.add(equipment)

        return equipment

    def get_equipment_by_id(
        self,
        equipment_id: int,
    ) -> HealthcareEquipment | None:

        return self.db.get(
            HealthcareEquipment,
            equipment_id,
        )

    def get_equipment_by_code(
        self,
        equipment_code: str,
    ) -> HealthcareEquipment | None:

        statement = select(
            HealthcareEquipment
        ).where(
            HealthcareEquipment.equipment_code
            == equipment_code
        )

        return self.db.scalar(statement)

    def list_equipment(
        self,
        offset: int = 0,
        limit: int = 50,
    ) -> list[HealthcareEquipment]:

        statement = (
            select(HealthcareEquipment)
            .order_by(HealthcareEquipment.id.asc())
            .offset(offset)
            .limit(limit)
        )

        return list(
            self.db.scalars(statement).all()
        )

        # --------------------------------------------------
    # SCHEDULING RESOURCE OPERATIONS
    # --------------------------------------------------

    def list_department_equipment(
        self,
        department: str,
    ) -> list[HealthcareEquipment]:

        statement = (
            select(HealthcareEquipment)
            .where(
                HealthcareEquipment.department
                == department.strip().lower()
            )
            .order_by(
                HealthcareEquipment.id.asc()
            )
        )

        return list(
            self.db.scalars(statement).all()
        )

    def get_activity_titles(
        self,
        goal_id: int,
    ) -> dict[int, str]:

        statement = (
            select(
                HealthcareActivity.id,
                Task.title,
            )
            .join(
                Task,
                HealthcareActivity.task_id == Task.id,
            )
            .where(
                Task.goal_id == goal_id
            )
        )

        rows = self.db.execute(statement).all()

        return {
            activity_id: title
            for activity_id, title in rows
        }

    def list_resource_bookings(
        self,
        staff_ids: list[int],
        equipment_ids: list[int],
        day_start: datetime,
        day_end: datetime,
    ) -> list[HealthcareAssignment]:

        statement = (
            select(HealthcareAssignment)
            .where(
                or_(
                    HealthcareAssignment.staff_id.in_(
                        staff_ids
                    ),
                    HealthcareAssignment.equipment_id.in_(
                        equipment_ids
                    ),
                ),

                HealthcareAssignment.start_time
                < day_end,

                HealthcareAssignment.end_time
                > day_start,
            )
            .order_by(
                HealthcareAssignment.start_time.asc()
            )
        )

        return list(
            self.db.scalars(statement).all()
        )
        # --------------------------------------------------
    # DOCUMENT OPERATIONS
    # --------------------------------------------------

    def get_goal_document(
        self,
        goal_id: int,
        document_id: int,
    ) -> GoalDocument | None:

        statement = (
            select(GoalDocument)
            .where(
                GoalDocument.id == document_id,
                GoalDocument.goal_id == goal_id,
            )
        )

        return self.db.scalar(statement)