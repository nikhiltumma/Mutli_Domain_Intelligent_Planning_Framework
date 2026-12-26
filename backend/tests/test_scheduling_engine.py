import unittest

from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from app.healthcare.scheduling import (
    utc,
    interval,
    overlaps,
    earliest_slot,
    generate_schedule,
)


IST = timezone(timedelta(hours=5, minutes=30))


def t(hour, minute=0):

    return datetime(
        2026, 12, 26,
        hour, minute,
        tzinfo=IST,
    )


def staff(
    staff_id=1,
    role="mri technician",
    capacity=480,
    active=True,
):

    return SimpleNamespace(
        id=staff_id,
        staff_code=f"TEC{staff_id:03}",
        name=f"Technician {staff_id}",
        role=role,
        daily_capacity_minutes=capacity,
        is_active=active,
    )


def machine(
    equipment_id=1,
    equipment_type="mri",
    capacity=480,
    operational=True,
):

    return SimpleNamespace(
        id=equipment_id,
        equipment_code=f"MRI{equipment_id:03}",
        equipment_type=equipment_type,
        daily_capacity_minutes=capacity,
        is_operational=operational,
    )


def activity(
    activity_id=1,
    role="mri technician",
    equipment_type="mri",
    minutes=60,
    priority=1,
):

    return SimpleNamespace(
        id=activity_id,
        required_role=role,
        required_equipment_type=equipment_type,
        duration_minutes=minutes,
        priority=priority,
    )


def booking(
    staff_id,
    equipment_id,
    start,
    end,
):

    return SimpleNamespace(
        staff_id=staff_id,
        equipment_id=equipment_id,
        start_time=start,
        end_time=end,
    )


# --------------------------------------------------
# INTERVAL TESTING
# --------------------------------------------------

class TestSchedulingIntervals(unittest.TestCase):

    def test_partial_overlap(self):

        self.assertTrue(
            overlaps(
                (t(9), t(11)),
                (t(10), t(12)),
            )
        )

    def test_adjacent_intervals(self):

        self.assertFalse(
            overlaps(
                (t(9), t(10)),
                (t(10), t(11)),
            )
        )

    def test_identical_intervals(self):

        self.assertTrue(
            overlaps(
                (t(9), t(10)),
                (t(9), t(10)),
            )
        )

    def test_contained_interval(self):

        self.assertTrue(
            overlaps(
                (t(9), t(12)),
                (t(10), t(11)),
            )
        )

    def test_separate_intervals(self):

        self.assertFalse(
            overlaps(
                (t(9), t(10)),
                (t(11), t(12)),
            )
        )

    def test_invalid_interval(self):

        with self.assertRaises(ValueError):
            interval(t(12), t(10))

    def test_equal_interval(self):

        with self.assertRaises(ValueError):
            interval(t(10), t(10))

    def test_timezone_required(self):

        with self.assertRaises(ValueError):
            utc(datetime(2026, 12, 26, 9))

    def test_mixed_timezones(self):

        start_utc = datetime(
            2026, 12, 26,
            4, 0,
            tzinfo=timezone.utc,
        )

        end_utc = start_utc + timedelta(minutes=30)

        self.assertTrue(
            overlaps(
                (t(9), t(10)),
                (start_utc, end_utc),
            )
        )


# --------------------------------------------------
# EARLIEST SLOT TESTING
# --------------------------------------------------

class TestEarliestSlot(unittest.TestCase):

    def test_empty_bookings(self):

        self.assertEqual(
            earliest_slot(t(9), t(17), 60),
            (t(9), t(10)),
        )

    def test_staff_busy(self):

        result = earliest_slot(
            t(9), t(17), 60,
            staff_busy=[(t(9), t(11))],
        )

        self.assertEqual(result, (t(11), t(12)))

    def test_equipment_busy(self):

        result = earliest_slot(
            t(9), t(17), 60,
            equipment_busy=[(t(9), t(12))],
        )

        self.assertEqual(result, (t(12), t(13)))

    def test_combined_conflicts(self):

        result = earliest_slot(
            t(9), t(17), 60,
            staff_busy=[(t(9), t(10))],
            equipment_busy=[
                (t(10, 30), t(11, 30))
            ],
        )

        self.assertEqual(
            result,
            (t(11, 30), t(12, 30)),
        )

    def test_no_available_slot(self):

        result = earliest_slot(
            t(9), t(17), 60,
            staff_busy=[(t(9), t(17))],
        )

        self.assertIsNone(result)

    def test_exact_gap(self):

        result = earliest_slot(
            t(9), t(17), 60,
            staff_busy=[
                (t(9), t(10)),
                (t(11), t(17)),
            ],
        )

        self.assertEqual(result, (t(10), t(11)))

    def test_exact_working_day(self):

        result = earliest_slot(
            t(9), t(17), 480,
        )

        self.assertEqual(result, (t(9), t(17)))

    def test_exceeds_working_day(self):

        self.assertIsNone(
            earliest_slot(t(9), t(17), 481)
        )

    def test_unsorted_bookings(self):

        result = earliest_slot(
            t(9), t(17), 60,
            staff_busy=[
                (t(13), t(14)),
                (t(9), t(10)),
            ],
        )

        self.assertEqual(result, (t(10), t(11)))

    def test_overlapping_existing_bookings(self):

        result = earliest_slot(
            t(9), t(17), 60,
            staff_busy=[(t(9), t(12))],
            equipment_busy=[(t(10), t(11))],
        )

        self.assertEqual(result, (t(12), t(13)))

    def test_invalid_duration(self):

        for duration in [0, -1, True, 30.5, "60"]:

            with self.subTest(duration=duration):

                with self.assertRaises(ValueError):

                    earliest_slot(
                        t(9), t(17), duration
                    )


# --------------------------------------------------
# RESOURCE SCHEDULING TESTING
# --------------------------------------------------

class TestResourceScheduling(unittest.TestCase):

    def setUp(self):

        self.staff = [staff()]

        self.equipment = [machine()]

        self.activities = [activity()]

    def schedule(self, existing=()):

        return generate_schedule(
            staff=self.staff,
            equipment=self.equipment,
            activities=self.activities,
            work_start=t(9),
            work_end=t(17),
            existing_assignments=existing,
        )

    def test_successful_schedule(self):

        result = self.schedule()

        self.assertEqual(result["scheduled_count"], 1)

        item = result["scheduled"][0]

        self.assertEqual(item["start_time"], t(9))
        self.assertEqual(item["end_time"], t(10))
        self.assertEqual(item["equipment_id"], 1)

    def test_empty_activities(self):

        self.activities = []

        result = self.schedule()

        self.assertEqual(result["scheduled_count"], 0)
        self.assertEqual(result["unscheduled_count"], 0)

    def test_inactive_staff(self):

        self.staff = [staff(active=False)]

        result = self.schedule()

        self.assertEqual(
            result["unscheduled"][0]["reason"],
            "no_active_role",
        )

    def test_missing_role(self):

        self.activities = [
            activity(role="pharmacist")
        ]

        result = self.schedule()

        self.assertEqual(
            result["unscheduled"][0]["reason"],
            "no_active_role",
        )

    def test_non_operational_equipment(self):

        self.equipment = [
            machine(operational=False)
        ]

        result = self.schedule()

        self.assertEqual(
            result["unscheduled"][0]["reason"],
            "no_operational_equipment",
        )

    def test_missing_equipment_type(self):

        self.equipment = [
            machine(equipment_type="ct")
        ]

        result = self.schedule()

        self.assertEqual(
            result["unscheduled"][0]["reason"],
            "no_operational_equipment",
        )

    def test_optional_equipment(self):

        self.equipment = []

        self.activities = [
            activity(equipment_type=None)
        ]

        result = self.schedule()

        self.assertEqual(result["scheduled_count"], 1)

        self.assertIsNone(
            result["scheduled"][0]["equipment_id"]
        )

    def test_alternative_equipment(self):

        self.equipment = [
            machine(1, operational=False),
            machine(2, operational=True),
        ]

        result = self.schedule()

        self.assertEqual(
            result["scheduled"][0]["equipment_id"],
            2,
        )

    def test_alternative_busy_equipment(self):

        self.equipment = [
            machine(1),
            machine(2),
        ]

        existing = [
            booking(99, 1, t(9), t(12))
        ]

        result = self.schedule(existing)

        item = result["scheduled"][0]

        self.assertEqual(item["equipment_id"], 2)
        self.assertEqual(item["start_time"], t(9))

    def test_staff_capacity_exceeded(self):

        self.staff = [staff(capacity=30)]

        result = self.schedule()

        self.assertEqual(
            result["unscheduled"][0]["reason"],
            "staff_capacity_exceeded",
        )

    def test_equipment_capacity_exceeded(self):

        self.equipment = [machine(capacity=30)]

        result = self.schedule()

        self.assertEqual(
            result["unscheduled"][0]["reason"],
            "equipment_capacity_exceeded",
        )

    def test_existing_staff_booking(self):

        existing = [
            booking(1, None, t(9), t(10))
        ]

        result = self.schedule(existing)

        self.assertEqual(
            result["scheduled"][0]["start_time"],
            t(10),
        )

    def test_existing_equipment_booking(self):

        existing = [
            booking(99, 1, t(9), t(11))
        ]

        result = self.schedule(existing)

        self.assertEqual(
            result["scheduled"][0]["start_time"],
            t(11),
        )

    def test_same_employee_no_overlap(self):

        self.activities = [
            activity(1),
            activity(2),
        ]

        result = self.schedule()

        first, second = result["scheduled"]

        self.assertFalse(
            overlaps(
                (first["start_time"], first["end_time"]),
                (second["start_time"], second["end_time"]),
            )
        )

    def test_shared_equipment_no_overlap(self):

        self.staff = [
            staff(1),
            staff(2),
        ]

        self.activities = [
            activity(1),
            activity(2),
        ]

        result = self.schedule()

        first, second = result["scheduled"]

        self.assertEqual(
            first["equipment_id"],
            second["equipment_id"],
        )

        self.assertFalse(
            overlaps(
                (first["start_time"], first["end_time"]),
                (second["start_time"], second["end_time"]),
            )
        )

    def test_parallel_independent_resources(self):

        self.staff = [
            staff(1),
            staff(2),
        ]

        self.equipment = [
            machine(1),
            machine(2),
        ]

        self.activities = [
            activity(1),
            activity(2),
        ]

        result = self.schedule()

        first, second = result["scheduled"]

        self.assertEqual(
            first["start_time"],
            second["start_time"],
        )

        self.assertNotEqual(
            first["staff_id"],
            second["staff_id"],
        )

        self.assertNotEqual(
            first["equipment_id"],
            second["equipment_id"],
        )

    def test_priority_order(self):

        self.activities = [
            activity(1, priority=5),
            activity(2, priority=1),
        ]

        result = self.schedule()

        self.assertEqual(
            result["scheduled"][0]["activity_id"],
            2,
        )

    def test_no_common_time_slot(self):

        self.activities = [
            activity(minutes=120)
        ]

        existing = [
            booking(1, None, t(10), t(11)),
            booking(1, None, t(12), t(13)),
            booking(1, None, t(14), t(15)),
            booking(1, None, t(16), t(17)),
        ]

        result = self.schedule(existing)

        self.assertEqual(
            result["unscheduled"][0]["reason"],
            "no_common_time_slot",
        )

    def test_duplicate_activity(self):

        self.activities = [
            activity(1),
            activity(1),
        ]

        with self.assertRaises(ValueError):
            self.schedule()

    def test_workload_calculation(self):

        self.activities = [
            activity(1, minutes=60),
            activity(2, minutes=90),
        ]

        result = self.schedule()

        self.assertEqual(
            result["staff_load_minutes"][1],
            150,
        )

        self.assertEqual(
            result["equipment_load_minutes"][1],
            150,
        )

    def test_deterministic_schedule(self):

        first = self.schedule()

        second = self.schedule()

        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()