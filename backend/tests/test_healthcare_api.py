import unittest

from datetime import datetime, timezone
from unittest.mock import MagicMock

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.healthcare.router import (
    router,
    get_healthcare_service,
)

from app.healthcare.service import HealthcareService

from app.healthcare.exceptions import (
    DuplicateResourceError,
    ResourceNotFoundError,
    HealthcarePersistenceError,
)


class TestHealthcareAPI(unittest.TestCase):

    def setUp(self):

        self.app = FastAPI()

        self.app.include_router(router)

        self.service = MagicMock(
            spec=HealthcareService
        )

        self.app.dependency_overrides[
            get_healthcare_service
        ] = lambda: self.service

        self.client = TestClient(self.app)

        self.staff_data = {
            "staff_code": "RAD001",
            "name": "Doctor A",
            "role": "radiologist",
            "department": "radiology",
            "daily_capacity_minutes": 480,
            "is_active": True,
        }

        self.equipment_data = {
            "equipment_code": "MRI001",
            "name": "MRI Machine 1",
            "equipment_type": "mri",
            "department": "radiology",
            "daily_capacity_minutes": 600,
            "is_operational": True,
        }

        self.staff_record = {
            **self.staff_data,
            "id": 1,
            "created_at": datetime.now(timezone.utc),
        }

        self.equipment_record = {
            **self.equipment_data,
            "id": 1,
            "created_at": datetime.now(timezone.utc),
        }

    def tearDown(self):

        self.client.close()

        self.app.dependency_overrides.clear()

    # --------------------------------------------------
    # STAFF API TESTS
    # --------------------------------------------------

    def test_create_staff(self):

        self.service.create_staff.return_value = (
            self.staff_record
        )

        response = self.client.post(
            "/healthcare/staff",
            json=self.staff_data,
        )

        self.assertEqual(response.status_code, 201)

        self.assertEqual(
            response.json()["staff_code"],
            "RAD001",
        )

        self.service.create_staff.assert_called_once()

    def test_list_staff(self):

        self.service.list_staff.return_value = [
            self.staff_record
        ]

        response = self.client.get(
            "/healthcare/staff"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

        self.service.list_staff.assert_called_once_with(
            offset=0,
            limit=50,
        )

    def test_get_staff(self):

        self.service.get_staff.return_value = (
            self.staff_record
        )

        response = self.client.get(
            "/healthcare/staff/1"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["id"], 1)

        self.service.get_staff.assert_called_once_with(1)

    def test_duplicate_staff(self):

        self.service.create_staff.side_effect = (
            DuplicateResourceError(
                "Staff code already exists."
            )
        )

        response = self.client.post(
            "/healthcare/staff",
            json=self.staff_data,
        )

        self.assertEqual(response.status_code, 409)

        self.assertEqual(
            response.json()["detail"],
            "Staff code already exists.",
        )

    def test_staff_not_found(self):

        self.service.get_staff.side_effect = (
            ResourceNotFoundError(
                "Staff member not found."
            )
        )

        response = self.client.get(
            "/healthcare/staff/999"
        )

        self.assertEqual(response.status_code, 404)

    def test_invalid_staff_capacity(self):

        self.staff_data["daily_capacity_minutes"] = -1

        response = self.client.post(
            "/healthcare/staff",
            json=self.staff_data,
        )

        self.assertEqual(response.status_code, 422)

        self.service.create_staff.assert_not_called()

    def test_invalid_staff_id(self):

        response = self.client.get(
            "/healthcare/staff/0"
        )

        self.assertEqual(response.status_code, 422)

        self.service.get_staff.assert_not_called()

    def test_staff_pagination(self):

        self.service.list_staff.return_value = []

        response = self.client.get(
            "/healthcare/staff?offset=10&limit=20"
        )

        self.assertEqual(response.status_code, 200)

        self.service.list_staff.assert_called_once_with(
            offset=10,
            limit=20,
        )

    def test_invalid_staff_pagination(self):

        for query in [
            "offset=-1",
            "limit=0",
            "limit=101",
        ]:

            with self.subTest(query=query):

                response = self.client.get(
                    f"/healthcare/staff?{query}"
                )

                self.assertEqual(
                    response.status_code,
                    422,
                )

        self.service.list_staff.assert_not_called()

    def test_staff_database_failure(self):

        self.service.create_staff.side_effect = (
            HealthcarePersistenceError(
                "Internal database details"
            )
        )

        response = self.client.post(
            "/healthcare/staff",
            json=self.staff_data,
        )

        self.assertEqual(response.status_code, 500)

        self.assertNotIn(
            "Internal database details",
            response.text,
        )

    # --------------------------------------------------
    # EQUIPMENT API TESTS
    # --------------------------------------------------

    def test_create_equipment(self):

        self.service.create_equipment.return_value = (
            self.equipment_record
        )

        response = self.client.post(
            "/healthcare/equipment",
            json=self.equipment_data,
        )

        self.assertEqual(response.status_code, 201)

        self.assertEqual(
            response.json()["equipment_code"],
            "MRI001",
        )

        self.service.create_equipment.assert_called_once()

    def test_list_equipment(self):

        self.service.list_equipment.return_value = [
            self.equipment_record
        ]

        response = self.client.get(
            "/healthcare/equipment"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

        self.service.list_equipment.assert_called_once_with(
            offset=0,
            limit=50,
        )

    def test_get_equipment(self):

        self.service.get_equipment.return_value = (
            self.equipment_record
        )

        response = self.client.get(
            "/healthcare/equipment/1"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["id"], 1)

        self.service.get_equipment.assert_called_once_with(1)

    def test_duplicate_equipment(self):

        self.service.create_equipment.side_effect = (
            DuplicateResourceError(
                "Equipment code already exists."
            )
        )

        response = self.client.post(
            "/healthcare/equipment",
            json=self.equipment_data,
        )

        self.assertEqual(response.status_code, 409)

    def test_equipment_not_found(self):

        self.service.get_equipment.side_effect = (
            ResourceNotFoundError(
                "Equipment not found."
            )
        )

        response = self.client.get(
            "/healthcare/equipment/999"
        )

        self.assertEqual(response.status_code, 404)

    def test_invalid_equipment_capacity(self):

        self.equipment_data["daily_capacity_minutes"] = 1500

        response = self.client.post(
            "/healthcare/equipment",
            json=self.equipment_data,
        )

        self.assertEqual(response.status_code, 422)

        self.service.create_equipment.assert_not_called()

    def test_invalid_equipment_id(self):

        response = self.client.get(
            "/healthcare/equipment/-1"
        )

        self.assertEqual(response.status_code, 422)

        self.service.get_equipment.assert_not_called()

    def test_equipment_pagination(self):

        self.service.list_equipment.return_value = []

        response = self.client.get(
            "/healthcare/equipment?offset=5&limit=10"
        )

        self.assertEqual(response.status_code, 200)

        self.service.list_equipment.assert_called_once_with(
            offset=5,
            limit=10,
        )

    def test_invalid_equipment_pagination(self):

        for query in [
            "offset=-1",
            "limit=0",
            "limit=101",
        ]:

            with self.subTest(query=query):

                response = self.client.get(
                    f"/healthcare/equipment?{query}"
                )

                self.assertEqual(
                    response.status_code,
                    422,
                )

        self.service.list_equipment.assert_not_called()

    def test_equipment_database_failure(self):

        self.service.create_equipment.side_effect = (
            HealthcarePersistenceError(
                "Internal database details"
            )
        )

        response = self.client.post(
            "/healthcare/equipment",
            json=self.equipment_data,
        )

        self.assertEqual(response.status_code, 500)

        self.assertNotIn(
            "Internal database details",
            response.text,
        )


if __name__ == "__main__":
    unittest.main()