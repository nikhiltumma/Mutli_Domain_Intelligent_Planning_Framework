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