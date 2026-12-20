
import unittest

from types import SimpleNamespace
from unittest.mock import MagicMock

from app.progress import calculate_goal_progress


class TestProgress(unittest.TestCase):

    def create_mock_database(self, statuses):

        db = MagicMock()

        tasks = [
            SimpleNamespace(completed=status)
            for status in statuses
        ]

        db.scalars.return_value.all.return_value = tasks

        return db

    def test_partial_progress(self):

        db = self.create_mock_database(
            [True, False, False, False]
        )

        result = calculate_goal_progress(db, 1)

        self.assertEqual(result["percentage"], 25.0)
        self.assertEqual(result["completed_tasks"], 1)
        self.assertEqual(result["total_tasks"], 4)

    def test_no_completed_tasks(self):

        db = self.create_mock_database(
            [False, False, False]
        )

        result = calculate_goal_progress(db, 1)

        self.assertEqual(result["percentage"], 0.0)
        self.assertEqual(result["completed_tasks"], 0)

    def test_all_tasks_completed(self):

        db = self.create_mock_database(
            [True, True, True]
        )

        result = calculate_goal_progress(db, 1)

        self.assertEqual(result["percentage"], 100.0)
        self.assertEqual(result["completed_tasks"], 3)

    def test_no_tasks(self):

        db = self.create_mock_database([])

        result = calculate_goal_progress(db, 1)

        self.assertEqual(result["percentage"], 0.0)
        self.assertEqual(result["total_tasks"], 0)
        self.assertEqual(result["completed_tasks"], 0)

    def test_rounding_one_third(self):

        db = self.create_mock_database(
            [True, False, False]
        )

        result = calculate_goal_progress(db, 1)

        self.assertEqual(result["percentage"], 33.33)

    def test_rounding_two_thirds(self):

        db = self.create_mock_database(
            [True, True, False]
        )

        result = calculate_goal_progress(db, 1)

        self.assertEqual(result["percentage"], 66.67)

    def test_goal_id_preserved(self):

        db = self.create_mock_database([True])

        result = calculate_goal_progress(db, 101)

        self.assertEqual(result["goal_id"], 101)

    def test_database_query_called(self):

        db = self.create_mock_database([True])

        calculate_goal_progress(db, 1)

        db.scalars.assert_called_once()
        db.scalars.return_value.all.assert_called_once()


if __name__ == "__main__":
    unittest.main()
