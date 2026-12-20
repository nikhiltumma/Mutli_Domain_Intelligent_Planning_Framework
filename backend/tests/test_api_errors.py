
import unittest

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from app.main import app
from app.database import get_db

from app.core.exceptions import (
    AIServiceUnavailableError,
    AIServiceTimeoutError,
    AIResponseError,
)


class TestAPIErrors(unittest.TestCase):

    def setUp(self):

        self.db = MagicMock()

        self.previous_overrides = (
            app.dependency_overrides.copy()
        )

        app.dependency_overrides[get_db] = (
            lambda: self.db
        )

        self.client = TestClient(app)

        self.addCleanup(self.restore_dependencies)
        self.addCleanup(self.client.close)

        self.journal = SimpleNamespace(
            content="I want to learn Python"
        )

        self.goal = SimpleNamespace(
            domain="education",
            title="Learn Python",
            description="Learn programming",
            current_state="Beginner",
            target_state="Intermediate",
            timeline_value=1,
            timeline_unit="months",
            resources="2 hours daily",
        )

    def restore_dependencies(self):

        app.dependency_overrides.clear()

        app.dependency_overrides.update(
            self.previous_overrides
        )

    def assert_no_database_writes(self):

        self.db.add.assert_not_called()
        self.db.add_all.assert_not_called()
        self.db.commit.assert_not_called()
        self.db.flush.assert_not_called()
        self.db.execute.assert_not_called()

    def check_error(
        self, path, service, record,
        exception, expected_status, expected_detail
    ):

        self.db.get.return_value = record

        with patch(
            service,
            side_effect=exception
        ) as mock_service:

            response = self.client.post(path)

        self.assertEqual(
            response.status_code,
            expected_status
        )

        self.assertEqual(
            response.json(),
            {"detail": expected_detail}
        )

        mock_service.assert_called_once()

        self.assert_no_database_writes()

    def test_extraction_unavailable(self):

        self.check_error(
            "/journal/1/extract",
            "app.main.extract_journal",
            self.journal,
            AIServiceUnavailableError(
                "Service unavailable"
            ),
            503,
            "Service unavailable",
        )

    def test_extraction_timeout(self):

        self.check_error(
            "/journal/1/extract",
            "app.main.extract_journal",
            self.journal,
            AIServiceTimeoutError("Timed out"),
            504,
            "Timed out",
        )

    def test_extraction_invalid_response(self):

        self.check_error(
            "/journal/1/extract",
            "app.main.extract_journal",
            self.journal,
            AIResponseError("Invalid response"),
            502,
            "Invalid response",
        )

    def test_planning_unavailable(self):

        self.check_error(
            "/goals/1/generate-plan",
            "app.main.generate_plan",
            self.goal,
            AIServiceUnavailableError(
                "Service unavailable"
            ),
            503,
            "Service unavailable",
        )

    def test_planning_timeout(self):

        self.check_error(
            "/goals/1/generate-plan",
            "app.main.generate_plan",
            self.goal,
            AIServiceTimeoutError("Timed out"),
            504,
            "Timed out",
        )

    def test_planning_invalid_response(self):

        self.check_error(
            "/goals/1/generate-plan",
            "app.main.generate_plan",
            self.goal,
            AIResponseError("Invalid response"),
            502,
            "Invalid response",
        )

    def test_generic_runtime_error(self):

        self.check_error(
            "/goals/1/generate-plan",
            "app.main.generate_plan",
            self.goal,
            RuntimeError("Internal technical details"),
            502,
            "AI processing failed.",
        )

    @patch("app.main.extract_journal")
    def test_journal_not_found(self, mock_service):

        self.db.get.return_value = None

        response = self.client.post(
            "/journal/999/extract"
        )

        self.assertEqual(response.status_code, 404)

        mock_service.assert_not_called()

        self.assert_no_database_writes()

    @patch("app.main.generate_plan")
    def test_goal_not_found(self, mock_service):

        self.db.get.return_value = None

        response = self.client.post(
            "/goals/999/generate-plan"
        )

        self.assertEqual(response.status_code, 404)

        mock_service.assert_not_called()

        self.assert_no_database_writes()


if __name__ == "__main__":
    unittest.main()
