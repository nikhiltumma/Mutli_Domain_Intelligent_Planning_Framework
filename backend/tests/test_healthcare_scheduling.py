import unittest

from datetime import datetime, timedelta, timezone

from pydantic import ValidationError

from sqlalchemy import (
    CheckConstraint,
    UniqueConstraint,
)

from app import models

from app.healthcare.models import (
    HealthcareActivity,
    HealthcareAssignment,
)

from app.healthcare.schemas import (
    HealthcareActivityCreate,
    HealthcareActivityResponse,
    HealthcareAssignmentCreate,
    HealthcareAssignmentResponse,
)


# --------------------------------------------------
# HEALTHCARE ACTIVITY TESTS
# --------------------------------------------------

class TestHealthcareActivity(unittest.TestCase):

    def setUp(self):

        self.data = {
            "task_id": 1,
            "required_role": "mri technician",
            "required_equipment_type": "mri",
            "duration_minutes": 30,
            "priority": 2,
        }

    def test_valid_activity(self):

        activity = HealthcareActivityCreate(**self.data)

        self.assertEqual(activity.task_id, 1)
        self.assertEqual(activity.duration_minutes, 30)
        self.assertEqual(activity.priority, 2)

    def test_activity_normalization(self):

        self.data.update({
            "required_role": " MRI Technician ",
            "required_equipment_type": " MRI ",
        })

        activity = HealthcareActivityCreate(**self.data)

        self.assertEqual(
            activity.required_role,
            "mri technician",
        )

        self.assertEqual(
            activity.required_equipment_type,
            "mri",
        )

    def test_default_priority(self):

        self.data.pop("priority")

        activity = HealthcareActivityCreate(**self.data)

        self.assertEqual(activity.priority, 3)

    def test_optional_equipment(self):

        self.data.pop("required_equipment_type")

        activity = HealthcareActivityCreate(**self.data)

        self.assertIsNone(
            activity.required_equipment_type
        )

    def test_invalid_task_id(self):

        for value in [0, -1, True, "1"]:

            with self.subTest(value=value):

                self.data["task_id"] = value

                with self.assertRaises(ValidationError):
                    HealthcareActivityCreate(**self.data)

    def test_invalid_role(self):

        for value in ["", "   ", "a" * 81]:

            with self.subTest(value=value):

                self.data["required_role"] = value

                with self.assertRaises(ValidationError):
                    HealthcareActivityCreate(**self.data)

    def test_invalid_equipment_type(self):

        for value in ["", "   ", "a" * 101]:

            with self.subTest(value=value):

                self.data["required_equipment_type"] = value

                with self.assertRaises(ValidationError):
                    HealthcareActivityCreate(**self.data)

    def test_invalid_duration(self):

        for value in [-30, 0, 1441, True, "30", 2.5]:

            with self.subTest(value=value):

                self.data["duration_minutes"] = value

                with self.assertRaises(ValidationError):
                    HealthcareActivityCreate(**self.data)

    def test_invalid_priority(self):

        for value in [0, 6, -1, True, "2"]:

            with self.subTest(value=value):

                self.data["priority"] = value

                with self.assertRaises(ValidationError):
                    HealthcareActivityCreate(**self.data)

    def test_duration_boundaries(self):

        for value in [1, 1440]:

            with self.subTest(value=value):

                self.data["duration_minutes"] = value

                activity = HealthcareActivityCreate(
                    **self.data
                )

                self.assertEqual(
                    activity.duration_minutes,
                    value,
                )

    def test_priority_boundaries(self):

        for value in [1, 5]:

            with self.subTest(value=value):

                self.data["priority"] = value

                activity = HealthcareActivityCreate(
                    **self.data
                )

                self.assertEqual(
                    activity.priority,
                    value,
                )

    def test_extra_fields(self):

        self.data["unknown_field"] = True

        with self.assertRaises(ValidationError):
            HealthcareActivityCreate(**self.data)

    def test_activity_response(self):

        record = HealthcareActivity(
            **self.data,
            id=1,
            created_at=datetime.now(timezone.utc),
        )

        response = HealthcareActivityResponse.model_validate(
            record
        )

        self.assertEqual(response.id, 1)
        self.assertEqual(response.task_id, 1)


# --------------------------------------------------
# HEALTHCARE ASSIGNMENT TESTS
# --------------------------------------------------

class TestHealthcareAssignment(unittest.TestCase):

    def setUp(self):

        self.start = datetime(
            2026, 12, 26,
            10, 0,
            tzinfo=timezone.utc,
        )

        self.data = {
            "activity_id": 1,
            "staff_id": 3,
            "equipment_id": 1,
            "start_time": self.start,
            "end_time": self.start + timedelta(minutes=30),
        }

    def test_valid_assignment(self):

        assignment = HealthcareAssignmentCreate(
            **self.data
        )

        self.assertEqual(assignment.staff_id, 3)
        self.assertEqual(assignment.activity_id, 1)
        self.assertEqual(assignment.equipment_id, 1)

    def test_optional_equipment(self):

        self.data.pop("equipment_id")

        assignment = HealthcareAssignmentCreate(
            **self.data
        )

        self.assertIsNone(assignment.equipment_id)

    def test_invalid_activity_id(self):

        for value in [0, -1, True, "1"]:

            with self.subTest(value=value):

                self.data["activity_id"] = value

                with self.assertRaises(ValidationError):
                    HealthcareAssignmentCreate(**self.data)

    def test_invalid_staff_id(self):

        for value in [0, -1, True, "3"]:

            with self.subTest(value=value):

                self.data["staff_id"] = value

                with self.assertRaises(ValidationError):
                    HealthcareAssignmentCreate(**self.data)

    def test_invalid_equipment_id(self):

        for value in [0, -1, True, "1"]:

            with self.subTest(value=value):

                self.data["equipment_id"] = value

                with self.assertRaises(ValidationError):
                    HealthcareAssignmentCreate(**self.data)

    def test_equal_start_and_end(self):

        self.data["end_time"] = self.start

        with self.assertRaises(ValidationError):
            HealthcareAssignmentCreate(**self.data)

    def test_end_before_start(self):

        self.data["end_time"] = (
            self.start - timedelta(minutes=10)
        )

        with self.assertRaises(ValidationError):
            HealthcareAssignmentCreate(**self.data)

    def test_missing_start_timezone(self):

        self.data["start_time"] = "2026-12-26T10:00:00"

        with self.assertRaises(ValidationError):
            HealthcareAssignmentCreate(**self.data)

    def test_missing_end_timezone(self):

        self.data["end_time"] = "2026-12-26T10:30:00"

        with self.assertRaises(ValidationError):
            HealthcareAssignmentCreate(**self.data)

    def test_invalid_timestamp(self):

        self.data["start_time"] = "invalid"

        with self.assertRaises(ValidationError):
            HealthcareAssignmentCreate(**self.data)

    def test_valid_mixed_timezones(self):

        self.data.update({
            "start_time": "2026-12-26T10:00:00+05:30",
            "end_time": "2026-12-26T05:00:00+00:00",
        })

        assignment = HealthcareAssignmentCreate(
            **self.data
        )

        duration = (
            assignment.end_time - assignment.start_time
        ).total_seconds()

        self.assertEqual(duration, 1800)

    def test_invalid_mixed_timezones(self):

        self.data.update({
            "start_time": "2026-12-26T10:00:00+05:30",
            "end_time": "2026-12-26T04:00:00+00:00",
        })

        with self.assertRaises(ValidationError):
            HealthcareAssignmentCreate(**self.data)

    def test_extra_fields(self):

        self.data["unexpected_field"] = "test"

        with self.assertRaises(ValidationError):
            HealthcareAssignmentCreate(**self.data)

    def test_assignment_response(self):

        record = HealthcareAssignment(
            **self.data,
            id=1,
            created_at=datetime.now(timezone.utc),
        )

        response = HealthcareAssignmentResponse.model_validate(
            record
        )

        self.assertEqual(response.id, 1)
        self.assertEqual(response.staff_id, 3)


# --------------------------------------------------
# SCHEDULING DATABASE MODEL TESTS
# --------------------------------------------------

class TestSchedulingModels(unittest.TestCase):

    def test_activity_foreign_key(self):

        table = HealthcareActivity.__table__

        keys = {
            fk.target_fullname: fk.ondelete
            for fk in table.foreign_keys
        }

        self.assertEqual(
            keys,
            {"tasks.id": "CASCADE"},
        )

    def test_assignment_foreign_keys(self):

        table = HealthcareAssignment.__table__

        keys = {
            fk.target_fullname: fk.ondelete
            for fk in table.foreign_keys
        }

        self.assertEqual(
            keys,
            {
                "healthcare_activities.id": "CASCADE",
                "healthcare_staff.id": "RESTRICT",
                "healthcare_equipment.id": "RESTRICT",
            },
        )

    def test_unique_relationships(self):

        resources = [
            (HealthcareActivity, "task_id"),
            (HealthcareAssignment, "activity_id"),
        ]

        for model, column in resources:

            with self.subTest(model=model.__name__):

                constraints = [
                    list(c.columns.keys())
                    for c in model.__table__.constraints
                    if isinstance(c, UniqueConstraint)
                ]

                self.assertIn([column], constraints)

    def test_check_constraints(self):

        resources = [
            (HealthcareActivity, 4),
            (HealthcareAssignment, 1),
        ]

        for model, count in resources:

            with self.subTest(model=model.__name__):

                checks = [
                    c for c in model.__table__.constraints
                    if isinstance(c, CheckConstraint)
                ]

                self.assertEqual(len(checks), count)

    def test_composite_indexes(self):

        table = HealthcareAssignment.__table__

        indexes = {
            index.name: list(index.columns.keys())
            for index in table.indexes
        }

        self.assertEqual(
            indexes["ix_healthcare_assignment_staff_time"],
            ["staff_id", "start_time", "end_time"],
        )

        self.assertEqual(
            indexes[
                "ix_healthcare_assignment_equipment_time"
            ],
            ["equipment_id", "start_time", "end_time"],
        )

    def test_equipment_nullable(self):

        table = HealthcareAssignment.__table__

        self.assertTrue(table.c.equipment_id.nullable)
        self.assertFalse(table.c.staff_id.nullable)


if __name__ == "__main__":
    unittest.main()