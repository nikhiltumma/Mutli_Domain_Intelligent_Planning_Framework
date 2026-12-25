import unittest

from types import SimpleNamespace

from datetime import datetime, timedelta, timezone

from app.healthcare.allocation import preview_staff

from app.healthcare.service import HealthcareService


class TestHealthcareAllocation(unittest.TestCase):

    def setUp(self):

        self.staff = [
            SimpleNamespace(
                id=1,
                role="radiologist",
                daily_capacity_minutes=480,
                is_active=True,
            ),
            SimpleNamespace(
                id=2,
                role="radiologist",
                daily_capacity_minutes=360,
                is_active=True,
            ),
        ]

    @staticmethod
    def activity(
        activity_id=1,
        role="radiologist",
        duration=60,
        priority=2,
    ):

        return SimpleNamespace(
            id=activity_id,
            required_role=role,
            duration_minutes=duration,
            priority=priority,
        )

    def test_valid_allocation(self):

        result = preview_staff(
            self.staff,
            [self.activity()],
            {},
        )

        self.assertEqual(len(result["proposals"]), 1)
        self.assertEqual(len(result["unassigned"]), 0)

    def test_empty_activities(self):

        result = preview_staff(
            self.staff,
            [],
            {},
        )

        self.assertEqual(result["proposals"], [])
        self.assertEqual(result["unassigned"], [])

    def test_empty_staff(self):

        result = preview_staff(
            [],
            [self.activity()],
            {},
        )

        self.assertEqual(
            result["unassigned"][0]["reason"],
            "no_active_role",
        )

    def test_inactive_staff(self):

        self.staff[0].is_active = False

        result = preview_staff(
            self.staff,
            [self.activity()],
            {},
        )

        self.assertEqual(
            result["proposals"][0]["staff_id"],
            2,
        )

    def test_all_staff_inactive(self):

        for member in self.staff:
            member.is_active = False

        result = preview_staff(
            self.staff,
            [self.activity()],
            {},
        )

        self.assertEqual(len(result["proposals"]), 0)

        self.assertEqual(
            result["unassigned"][0]["reason"],
            "no_active_role",
        )

    def test_missing_role(self):

        result = preview_staff(
            self.staff,
            [self.activity(role="pharmacist")],
            {},
        )

        self.assertEqual(
            result["unassigned"][0]["reason"],
            "no_active_role",
        )

    def test_role_normalization(self):

        result = preview_staff(
            self.staff,
            [self.activity(role=" RADIOLOGIST ")],
            {},
        )

        self.assertEqual(len(result["proposals"]), 1)

    def test_capacity_exceeded(self):

        result = preview_staff(
            self.staff,
            [self.activity(duration=500)],
            {},
        )

        self.assertEqual(
            result["unassigned"][0]["reason"],
            "capacity_exceeded",
        )

    def test_exact_capacity(self):

        result = preview_staff(
            self.staff,
            [self.activity(duration=480)],
            {},
        )

        self.assertEqual(
            result["load_minutes"][1],
            480,
        )

    def test_existing_workload(self):

        result = preview_staff(
            self.staff,
            [self.activity(duration=120)],
            {1: 240, 2: 90},
        )

        self.assertEqual(
            result["proposals"][0]["staff_id"],
            2,
        )

        self.assertEqual(
            result["load_minutes"][2],
            210,
        )

    def test_remaining_capacity_protection(self):

        result = preview_staff(
            self.staff,
            [self.activity(duration=60)],
            {1: 450, 2: 330},
        )

        self.assertEqual(len(result["proposals"]), 0)

        self.assertEqual(
            result["unassigned"][0]["reason"],
            "capacity_exceeded",
        )

    def test_priority_sorting(self):

        activities = [
            self.activity(1, priority=4),
            self.activity(2, priority=1),
            self.activity(3, priority=2),
        ]

        result = preview_staff(
            self.staff,
            activities,
            {},
        )

        order = [
            item["activity_id"]
            for item in result["proposals"]
        ]

        self.assertEqual(order, [2, 3, 1])

    def test_priority_tie_breaking(self):

        activities = [
            self.activity(3),
            self.activity(1),
            self.activity(2),
        ]

        result = preview_staff(
            self.staff,
            activities,
            {},
        )

        order = [
            item["activity_id"]
            for item in result["proposals"]
        ]

        self.assertEqual(order, [1, 2, 3])

    def test_staff_tie_breaking(self):

        self.staff[1].daily_capacity_minutes = 480

        result = preview_staff(
            list(reversed(self.staff)),
            [self.activity()],
            {},
        )

        self.assertEqual(
            result["proposals"][0]["staff_id"],
            1,
        )

    def test_duplicate_activity(self):

        with self.assertRaises(ValueError):

            preview_staff(
                self.staff,
                [
                    self.activity(1),
                    self.activity(1),
                ],
                {},
            )

    def test_invalid_duration(self):

        for value in [0, -30]:

            with self.subTest(duration=value):

                with self.assertRaises(ValueError):

                    preview_staff(
                        self.staff,
                        [self.activity(duration=value)],
                        {},
                    )

    def test_invalid_workload(self):

        with self.assertRaises(ValueError):

            preview_staff(
                self.staff,
                [self.activity()],
                {1: -10},
            )

    def test_invalid_capacity(self):

        self.staff[0].daily_capacity_minutes = 0

        with self.assertRaises(ValueError):

            preview_staff(
                self.staff,
                [self.activity()],
                {},
            )

    def test_input_preservation(self):

        original = {1: 240, 2: 90}

        preview_staff(
            self.staff,
            [self.activity()],
            original,
        )

        self.assertEqual(
            original,
            {1: 240, 2: 90},
        )

    def test_baseline_strategy(self):

        result = preview_staff(
            self.staff,
            [self.activity(duration=120)],
            {1: 240, 2: 90},
            baseline=True,
        )

        self.assertEqual(
            result["proposals"][0]["staff_id"],
            1,
        )

    def test_workload_balancing(self):

        activities = [
            self.activity(1, duration=120),
            self.activity(2, duration=120),
        ]

        used = {1: 240, 2: 90}

        baseline = preview_staff(
            self.staff,
            activities,
            used,
            baseline=True,
        )

        proposed = preview_staff(
            self.staff,
            activities,
            used,
        )

        self.assertEqual(
            baseline["load_minutes"],
            {1: 480, 2: 90},
        )

        self.assertEqual(
            proposed["load_minutes"],
            {1: 360, 2: 210},
        )

    def test_deterministic_output(self):

        activities = [
            self.activity(1),
            self.activity(2),
        ]

        first = preview_staff(
            self.staff,
            activities,
            {},
        )

        second = preview_staff(
            self.staff,
            activities,
            {},
        )

        self.assertEqual(first, second)

    def test_no_capacity_violations(self):

        activities = [
            self.activity(i, duration=60)
            for i in range(1, 21)
        ]

        result = preview_staff(
            self.staff,
            activities,
            {},
        )

        for member in self.staff:

            self.assertLessEqual(
                result["load_minutes"][member.id],
                member.daily_capacity_minutes,
            )

        self.assertEqual(len(result["proposals"]), 14)
        self.assertEqual(len(result["unassigned"]), 6)


class TestDailyWorkload(unittest.TestCase):

    def setUp(self):

        self.start = datetime(
            2026, 12, 26,
            tzinfo=timezone.utc,
        )

        self.end = self.start + timedelta(days=1)

    def calculate(self, assignments):

        return HealthcareService.calculate_existing_workload(
            assignments,
            self.start,
            self.end,
        )

    def test_empty_workload(self):

        self.assertEqual(
            self.calculate([]),
            {},
        )

    def test_previous_day_clipping(self):

        assignment = SimpleNamespace(
            staff_id=1,
            start_time=self.start - timedelta(minutes=30),
            end_time=self.start + timedelta(minutes=45),
        )

        self.assertEqual(
            self.calculate([assignment]),
            {1: 45},
        )

    def test_next_day_clipping(self):

        assignment = SimpleNamespace(
            staff_id=1,
            start_time=self.end - timedelta(minutes=60),
            end_time=self.end + timedelta(minutes=30),
        )

        self.assertEqual(
            self.calculate([assignment]),
            {1: 60},
        )

    def test_outside_interval(self):

        assignment = SimpleNamespace(
            staff_id=1,
            start_time=self.end,
            end_time=self.end + timedelta(minutes=60),
        )

        self.assertEqual(
            self.calculate([assignment]),
            {},
        )

    def test_workload_aggregation(self):

        assignments = [
            SimpleNamespace(
                staff_id=1,
                start_time=self.start,
                end_time=self.start + timedelta(minutes=30),
            ),
            SimpleNamespace(
                staff_id=1,
                start_time=self.start + timedelta(hours=2),
                end_time=self.start + timedelta(hours=3),
            ),
        ]

        self.assertEqual(
            self.calculate(assignments),
            {1: 90},
        )


if __name__ == "__main__":
    unittest.main()