from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import (
    HealthcareStaff,
    HealthcareEquipment,
)


class HealthcareRepository:
    """Database operations for healthcare resources."""

    def __init__(self, db: Session):
        self.db = db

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