
import json
import unittest
import urllib.error

from unittest.mock import patch

from app.planning import generate_plan

from app.core.exceptions import (
    AIServiceUnavailableError,
    AIServiceTimeoutError,
    AIResponseError,
)


class TestPlanning(unittest.TestCase):

    def setUp(self):

        self.goal = {
            "domain": "education",
            "title": "Learn Python",
            "description": "Learn programming",
            "current_state": "Beginner",
            "target_state": "Intermediate",
            "timeline_value": 1,
            "timeline_unit": "months",
            "resources": "2 hours daily",
        }

        self.valid_plan = {
            "summary": "Learn Python in one month",
            "milestones": [
                {
                    "title": "Python fundamentals",
                    "month": 1,
                    "objective": "Understand Python basics",
                    "weekly_targets": [
                        {
                            "week": week,
                            "tasks": [
                                "Study concepts",
                                "Practice problems",
                            ],
                        }
                        for week in range(1, 5)
                    ],
                }
            ],
        }

    def mock_response(self, mock_urlopen, payload):

        response = (
            mock_urlopen.return_value
            .__enter__.return_value
        )

        response.read.return_value = json.dumps(
            payload
        ).encode("utf-8")

    def mock_plan(self, mock_urlopen, plan):

        self.mock_response(
            mock_urlopen,
            {
                "response": json.dumps(plan),
                "done_reason": "stop",
            },
        )

    @patch("app.planning.urllib.request.urlopen")
    def test_valid_plan(self, mock_urlopen):

        self.mock_plan(mock_urlopen, self.valid_plan)

        result = generate_plan(self.goal)

        self.assertEqual(result, self.valid_plan)
        mock_urlopen.assert_called_once()

    @patch("app.planning.urllib.request.urlopen")
    def test_invalid_timeline(self, mock_urlopen):

        for value in [0, -1, "one", None]:

            with self.subTest(value=value):

                self.goal["timeline_value"] = value

                with self.assertRaises(ValueError):
                    generate_plan(self.goal)

        mock_urlopen.assert_not_called()

    @patch("app.planning.urllib.request.urlopen")
    def test_unsupported_timeline_unit(self, mock_urlopen):

        self.goal["timeline_unit"] = "days"

        with self.assertRaises(ValueError):
            generate_plan(self.goal)

        mock_urlopen.assert_not_called()

    @patch("app.planning.urllib.request.urlopen")
    def test_invalid_json(self, mock_urlopen):

        self.mock_response(
            mock_urlopen,
            {"response": "Invalid JSON"},
        )

        with self.assertRaises(AIResponseError):
            generate_plan(self.goal)

    @patch("app.planning.urllib.request.urlopen")
    def test_missing_summary(self, mock_urlopen):

        self.valid_plan.pop("summary")

        self.mock_plan(mock_urlopen, self.valid_plan)

        with self.assertRaises(AIResponseError):
            generate_plan(self.goal)

    @patch("app.planning.urllib.request.urlopen")
    def test_incorrect_milestone_count(self, mock_urlopen):

        self.valid_plan["milestones"] = []

        self.mock_plan(mock_urlopen, self.valid_plan)

        with self.assertRaises(AIResponseError):
            generate_plan(self.goal)

    @patch("app.planning.urllib.request.urlopen")
    def test_incorrect_month_number(self, mock_urlopen):

        self.valid_plan["milestones"][0]["month"] = 2

        self.mock_plan(mock_urlopen, self.valid_plan)

        with self.assertRaises(AIResponseError):
            generate_plan(self.goal)

    @patch("app.planning.urllib.request.urlopen")
    def test_incorrect_week_count(self, mock_urlopen):

        weeks = self.valid_plan["milestones"][0][
            "weekly_targets"
        ]

        weeks.pop()

        self.mock_plan(mock_urlopen, self.valid_plan)

        with self.assertRaises(AIResponseError):
            generate_plan(self.goal)

    @patch("app.planning.urllib.request.urlopen")
    def test_incorrect_week_number(self, mock_urlopen):

        weeks = self.valid_plan["milestones"][0][
            "weekly_targets"
        ]

        weeks[0]["week"] = 5

        self.mock_plan(mock_urlopen, self.valid_plan)

        with self.assertRaises(AIResponseError):
            generate_plan(self.goal)

    @patch("app.planning.urllib.request.urlopen")
    def test_insufficient_tasks(self, mock_urlopen):

        weeks = self.valid_plan["milestones"][0][
            "weekly_targets"
        ]

        weeks[0]["tasks"] = ["Study Python"]

        self.mock_plan(mock_urlopen, self.valid_plan)

        with self.assertRaises(AIResponseError):
            generate_plan(self.goal)

    @patch("app.planning.urllib.request.urlopen")
    def test_invalid_task(self, mock_urlopen):

        weeks = self.valid_plan["milestones"][0][
            "weekly_targets"
        ]

        weeks[0]["tasks"] = ["Study Python", ""]

        self.mock_plan(mock_urlopen, self.valid_plan)

        with self.assertRaises(AIResponseError):
            generate_plan(self.goal)

    @patch("app.planning.urllib.request.urlopen")
    def test_truncated_response(self, mock_urlopen):

        self.mock_response(
            mock_urlopen,
            {
                "response": json.dumps(self.valid_plan),
                "done_reason": "length",
            },
        )

        with self.assertRaises(AIResponseError):
            generate_plan(self.goal)

    @patch("app.planning.urllib.request.urlopen")
    def test_connection_failure(self, mock_urlopen):

        mock_urlopen.side_effect = urllib.error.URLError(
            "Connection refused"
        )

        with self.assertRaises(AIServiceUnavailableError):
            generate_plan(self.goal)

    @patch("app.planning.urllib.request.urlopen")
    def test_direct_timeout(self, mock_urlopen):

        mock_urlopen.side_effect = TimeoutError()

        with self.assertRaises(AIServiceTimeoutError):
            generate_plan(self.goal)

    @patch("app.planning.urllib.request.urlopen")
    def test_wrapped_timeout(self, mock_urlopen):

        mock_urlopen.side_effect = urllib.error.URLError(
            TimeoutError()
        )

        with self.assertRaises(AIServiceTimeoutError):
            generate_plan(self.goal)


if __name__ == "__main__":
    unittest.main()
