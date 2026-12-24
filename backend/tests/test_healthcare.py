import unittest

from datetime import datetime, timezone

from pydantic import ValidationError

from sqlalchemy import (
    CheckConstraint,
    UniqueConstraint,
)

from app.healthcare.models import (
    HealthcareStaff,
    HealthcareEquipment,
)

from app.healthcare.schemas import (
    HealthcareStaffCreate,
    HealthcareStaffResponse,
    HealthcareEquipmentCreate,
    HealthcareEquipmentResponse,
)


class TestHealthcareStaff(unittest.TestCase):

    def setUp(self):
        self.data = {
            "staff_code": "DOC001",
            "name": "Doctor A",
            "role": "doctor",
            "department": "cardiology",
            "daily_capacity_minutes": 480,
        }

    def test_valid_staff(self):
        staff = HealthcareStaffCreate(**self.data)

        self.assertEqual(staff.staff_code, "DOC001")
        self.assertEqual(staff.name, "Doctor A")
        self.assertEqual(staff.daily_capacity_minutes, 480)

    def test_default_active_status(self):
        staff = HealthcareStaffCreate(**self.data)

        self.assertTrue(staff.is_active)

    def test_inactive_staff(self):
        staff = HealthcareStaffCreate(
            **self.data,
            is_active=False,
        )

        self.assertFalse(staff.is_active)

    def test_staff_normalization(self):
        self.data.update({
            "staff_code": " doc001 ",
            "name": " Doctor A ",
            "role": " DOCTOR ",
            "department": " CARDIOLOGY ",
        })

        staff = HealthcareStaffCreate(**self.data)

        self.assertEqual(staff.staff_code, "DOC001")
        self.assertEqual(staff.name, "Doctor A")
        self.assertEqual(staff.role, "doctor")
        self.assertEqual(staff.department, "cardiology")

    def test_invalid_staff_code(self):
        for code in ["", " ", "DOC@1", "DOC 001"]:
            with self.subTest(code=code):
                self.data["staff_code"] = code

                with self.assertRaises(ValidationError):
                    HealthcareStaffCreate(**self.data)

    def test_blank_staff_fields(self):
        for field in ["name", "role", "department"]:
            with self.subTest(field=field):

                data = {**self.data, field: "   "}

                with self.assertRaises(ValidationError):
                    HealthcareStaffCreate(**data)

    def test_invalid_staff_capacity(self):
        for capacity in [-1, 0, 1441, "480", True, 5.5]:
            with self.subTest(capacity=capacity):

                self.data["daily_capacity_minutes"] = capacity

                with self.assertRaises(ValidationError):
                    HealthcareStaffCreate(**self.data)

    def test_staff_capacity_boundaries(self):
        for capacity in [1, 1440]:
            with self.subTest(capacity=capacity):

                self.data["daily_capacity_minutes"] = capacity

                staff = HealthcareStaffCreate(**self.data)

                self.assertEqual(
                    staff.daily_capacity_minutes,
                    capacity,
                )

    def test_extra_staff_fields(self):
        self.data["is_admin"] = True

        with self.assertRaises(ValidationError):
            HealthcareStaffCreate(**self.data)

    def test_invalid_active_status(self):
        self.data["is_active"] = "yes"

        with self.assertRaises(ValidationError):
            HealthcareStaffCreate(**self.data)

    def test_staff_response(self):
        record = HealthcareStaff(
            **self.data,
            id=1,
            is_active=True,
            created_at=datetime.now(timezone.utc),
        )

        response = HealthcareStaffResponse.model_validate(
            record
        )

        self.assertEqual(response.id, 1)
        self.assertEqual(response.staff_code, "DOC001")
        self.assertTrue(response.is_active)


class TestHealthcareEquipment(unittest.TestCase):

    def setUp(self):
        self.data = {
            "equipment_code": "MRI001",
            "name": "MRI Machine",
            "equipment_type": "mri",
            "department": "radiology",
            "daily_capacity_minutes": 600,
        }

    def test_valid_equipment(self):
        equipment = HealthcareEquipmentCreate(**self.data)

        self.assertEqual(equipment.equipment_code, "MRI001")
        self.assertEqual(equipment.equipment_type, "mri")

    def test_default_operational_status(self):
        equipment = HealthcareEquipmentCreate(**self.data)

        self.assertTrue(equipment.is_operational)

    def test_non_operational_equipment(self):
        equipment = HealthcareEquipmentCreate(
            **self.data,
            is_operational=False,
        )

        self.assertFalse(equipment.is_operational)

    def test_equipment_normalization(self):
        self.data.update({
            "equipment_code": " mri001 ",
            "equipment_type": " MRI ",
            "department": " RADIOLOGY ",
        })

        equipment = HealthcareEquipmentCreate(**self.data)

        self.assertEqual(equipment.equipment_code, "MRI001")
        self.assertEqual(equipment.equipment_type, "mri")
        self.assertEqual(equipment.department, "radiology")

    def test_invalid_equipment_code(self):
        for code in ["", " ", "MRI@1", "MRI 001"]:
            with self.subTest(code=code):

                self.data["equipment_code"] = code

                with self.assertRaises(ValidationError):
                    HealthcareEquipmentCreate(**self.data)

    def test_blank_equipment_fields(self):
        for field in [
            "name",
            "department",
            "equipment_type",
        ]:
            with self.subTest(field=field):

                data = {**self.data, field: "   "}

                with self.assertRaises(ValidationError):
                    HealthcareEquipmentCreate(**data)

    def test_invalid_equipment_capacity(self):
        for capacity in [-1, 0, 1441, "600", True, 2.5]:
            with self.subTest(capacity=capacity):

                self.data["daily_capacity_minutes"] = capacity

                with self.assertRaises(ValidationError):
                    HealthcareEquipmentCreate(**self.data)

    def test_equipment_capacity_boundaries(self):
        for capacity in [1, 1440]:
            with self.subTest(capacity=capacity):

                self.data["daily_capacity_minutes"] = capacity

                equipment = HealthcareEquipmentCreate(
                    **self.data
                )

                self.assertEqual(
                    equipment.daily_capacity_minutes,
                    capacity,
                )

    def test_invalid_operational_status(self):
        self.data["is_operational"] = "yes"

        with self.assertRaises(ValidationError):
            HealthcareEquipmentCreate(**self.data)

    def test_equipment_response(self):
        record = HealthcareEquipment(
            **self.data,
            id=1,
            is_operational=True,
            created_at=datetime.now(timezone.utc),
        )

        response = HealthcareEquipmentResponse.model_validate(
            record
        )

        self.assertEqual(response.id, 1)
        self.assertEqual(response.equipment_code, "MRI001")
        self.assertTrue(response.is_operational)


class TestHealthcareModels(unittest.TestCase):

    def test_staff_table_name(self):
        self.assertEqual(
            HealthcareStaff.__tablename__,
            "healthcare_staff",
        )

    def test_equipment_table_name(self):
        self.assertEqual(
            HealthcareEquipment.__tablename__,
            "healthcare_equipment",
        )

    def test_primary_keys(self):
        for model in [HealthcareStaff, HealthcareEquipment]:
            with self.subTest(model=model.__name__):

                self.assertTrue(
                    model.__table__.c.id.primary_key
                )

    def test_unique_constraints(self):
        resources = [
            (HealthcareStaff, "staff_code"),
            (HealthcareEquipment, "equipment_code"),
        ]

        for model, code in resources:
            with self.subTest(model=model.__name__):

                constraints = [
                    constraint
                    for constraint in model.__table__.constraints
                    if isinstance(constraint, UniqueConstraint)
                ]

                self.assertTrue(
                    any(
                        list(c.columns.keys()) == [code]
                        for c in constraints
                    )
                )

    def test_check_constraints(self):
        for model in [HealthcareStaff, HealthcareEquipment]:
            with self.subTest(model=model.__name__):

                constraints = [
                    constraint
                    for constraint in model.__table__.constraints
                    if isinstance(constraint, CheckConstraint)
                ]

                self.assertEqual(len(constraints), 5)

    def test_non_nullable_columns(self):
        for model in [HealthcareStaff, HealthcareEquipment]:
            with self.subTest(model=model.__name__):

                for column in model.__table__.columns:
                    self.assertFalse(column.nullable)


if __name__ == "__main__":
    unittest.main()