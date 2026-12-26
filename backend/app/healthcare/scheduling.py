from collections import defaultdict
from datetime import datetime, timedelta, timezone
from fractions import Fraction


# --------------------------------------------------
# TIMEZONE NORMALIZATION
# --------------------------------------------------

def utc(value: datetime) -> datetime:
    """Convert a timezone-aware timestamp to UTC."""

    if value.utcoffset() is None:

        raise ValueError(
            "Timezone information is required."
        )

    return value.astimezone(timezone.utc)


# --------------------------------------------------
# INTERVAL VALIDATION
# --------------------------------------------------

def interval(
    start: datetime,
    end: datetime,
) -> tuple[datetime, datetime]:
    """Validate and normalize a time interval."""

    start_utc = utc(start)

    end_utc = utc(end)

    if start_utc >= end_utc:

        raise ValueError(
            "End time must be after start time."
        )

    return start_utc, end_utc


# --------------------------------------------------
# INTERVAL OVERLAP DETECTION
# --------------------------------------------------

def overlaps(
    first: tuple[datetime, datetime],
    second: tuple[datetime, datetime],
) -> bool:
    """Return True when two time intervals overlap."""

    start1, end1 = interval(*first)

    start2, end2 = interval(*second)

    return (
        start1 < end2
        and start2 < end1
    )


# --------------------------------------------------
# EARLIEST FEASIBLE TIME SLOT
# --------------------------------------------------

def earliest_slot(
    start: datetime,
    end: datetime,
    minutes: int,
    staff_busy=(),
    equipment_busy=(),
) -> tuple[datetime, datetime] | None:

    """
    Find the earliest common available interval
    for a staff member and optional equipment.
    """

    # Validate duration
    if type(minutes) is not int or minutes <= 0:

        raise ValueError(
            "Duration must be a positive integer."
        )

    # Normalize the scheduling window
    cursor, limit = interval(start, end)

    duration = timedelta(minutes=minutes)

    # Combine and sort existing bookings
    busy = sorted(
        interval(*booking)
        for booking in (
            *staff_busy,
            *equipment_busy,
        )
    )

    # Search for the earliest available gap
    for busy_start, busy_end in busy:

        # Activity fits before the next booking
        if cursor + duration <= busy_start:
            break

        # Move past conflicting or overlapping bookings
        cursor = max(
            cursor,
            busy_end,
        )

    # Check working day boundary
    if cursor + duration > limit:
        return None

    # Return original scheduling timezone
    return (
        cursor.astimezone(start.tzinfo),
        (cursor + duration).astimezone(start.tzinfo),
    )

# --------------------------------------------------
# RESOURCE SCHEDULING ENGINE
# --------------------------------------------------

def generate_schedule(
    staff,
    equipment,
    activities,
    work_start: datetime,
    work_end: datetime,
    existing_assignments=(),
):
    """
    Generate a read-only schedule for one department
    and one local calendar day.

    Inputs must contain pending, unassigned activities
    and all relevant existing resource bookings.
    """

    # --------------------------------------------------
    # STEP 1: Validate scheduling window
    # --------------------------------------------------

    interval(work_start, work_end)

    local_end = work_end.astimezone(work_start.tzinfo)

    if work_start.date() != local_end.date():
        raise ValueError(
            "Working window must be within one day."
        )

    day_start = work_start.replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0,
    )

    day_end = day_start + timedelta(days=1)

    day_start_utc = utc(day_start)
    day_end_utc = utc(day_end)

    # --------------------------------------------------
    # STEP 2: Initialize resource maps
    # --------------------------------------------------

    staff_groups = defaultdict(list)

    equipment_groups = defaultdict(list)

    staff_bookings = defaultdict(list)

    equipment_bookings = defaultdict(list)

    staff_load = defaultdict(timedelta)

    equipment_load = defaultdict(timedelta)

    scheduled = []

    unscheduled = []

    seen_activities = set()

    # --------------------------------------------------
    # STEP 3: Group active staff
    # --------------------------------------------------

    for member in staff:

        if not member.is_active:
            continue

        if member.daily_capacity_minutes <= 0:
            raise ValueError(
                "Invalid staff capacity."
            )

        role = member.role.strip().lower()

        staff_groups[role].append(member)

    # --------------------------------------------------
    # STEP 4: Group operational equipment
    # --------------------------------------------------

    for machine in equipment:

        if not machine.is_operational:
            continue

        if machine.daily_capacity_minutes <= 0:
            raise ValueError(
                "Invalid equipment capacity."
            )

        equipment_type = (
            machine.equipment_type.strip().lower()
        )

        equipment_groups[equipment_type].append(machine)

    # --------------------------------------------------
    # STEP 5: Load existing bookings
    # --------------------------------------------------

    for assignment in existing_assignments:

        start, end = interval(
            assignment.start_time,
            assignment.end_time,
        )

        effective_start = max(
            start,
            day_start_utc,
        )

        effective_end = min(
            end,
            day_end_utc,
        )

        if effective_end <= effective_start:
            continue

        duration = effective_end - effective_start

        staff_id = assignment.staff_id

        staff_bookings[staff_id].append(
            (start, end)
        )

        staff_load[staff_id] += duration

        if assignment.equipment_id is not None:

            equipment_id = assignment.equipment_id

            equipment_bookings[equipment_id].append(
                (start, end)
            )

            equipment_load[equipment_id] += duration

    # --------------------------------------------------
    # STEP 6: Sort activities by priority
    # --------------------------------------------------

    ordered_activities = sorted(
        activities,
        key=lambda activity: (
            activity.priority,
            activity.id,
        ),
    )

    # --------------------------------------------------
    # STEP 7: Process each activity
    # --------------------------------------------------

    for activity in ordered_activities:

        if activity.id in seen_activities:
            raise ValueError(
                "Duplicate activity ID."
            )

        seen_activities.add(activity.id)

        minutes = activity.duration_minutes

        if type(minutes) is not int or minutes <= 0:

            raise ValueError(
                "Invalid activity duration."
            )

        duration = timedelta(minutes=minutes)

        required_role = (
            activity.required_role.strip().lower()
        )

        required_equipment = (
            activity.required_equipment_type
        )

        candidates = staff_groups.get(
            required_role,
            [],
        )

        # --------------------------------------------------
        # STEP 8: Verify staff eligibility
        # --------------------------------------------------

        if not candidates:

            unscheduled.append({
                "activity_id": activity.id,
                "reason": "no_active_role",
            })

            continue

        # --------------------------------------------------
        # STEP 9: Verify equipment eligibility
        # --------------------------------------------------

        if required_equipment is None:

            machines = [None]

        else:

            equipment_type = (
                required_equipment.strip().lower()
            )

            machines = equipment_groups.get(
                equipment_type,
                [],
            )

            if not machines:

                unscheduled.append({
                    "activity_id": activity.id,
                    "reason": "no_operational_equipment",
                })

                continue

        best_choice = None
        best_score = None

        staff_capacity_available = False
        pair_capacity_available = False

        # --------------------------------------------------
        # STEP 10: Evaluate resource combinations
        # --------------------------------------------------

        for member in candidates:

            staff_capacity = timedelta(
                minutes=member.daily_capacity_minutes
            )

            projected_staff_load = (
                staff_load[member.id] + duration
            )

            if projected_staff_load > staff_capacity:
                continue

            staff_capacity_available = True

            for machine in machines:

                equipment_id = None

                machine_bookings = []

                if machine is not None:

                    equipment_id = machine.id

                    machine_capacity = timedelta(
                        minutes=machine.daily_capacity_minutes
                    )

                    projected_machine_load = (
                        equipment_load[machine.id]
                        + duration
                    )

                    if projected_machine_load > machine_capacity:
                        continue

                    machine_bookings = (
                        equipment_bookings[machine.id]
                    )

                pair_capacity_available = True

                # Find common available time

                slot = earliest_slot(
                    start=work_start,
                    end=work_end,
                    minutes=minutes,
                    staff_busy=staff_bookings[member.id],
                    equipment_busy=machine_bookings,
                )

                if slot is None:
                    continue

                slot_start, slot_end = slot

                # Compare projected staff utilization
                utilization = Fraction(
                    projected_staff_load
                    // timedelta(microseconds=1),

                    staff_capacity
                    // timedelta(microseconds=1),
                )

                score = (
                    utilization,
                    utc(slot_start),
                    member.id,
                    equipment_id or 0,
                )

                if best_score is None or score < best_score:

                    best_score = score

                    best_choice = (
                        member,
                        machine,
                        slot_start,
                        slot_end,
                    )

        # --------------------------------------------------
        # STEP 11: Handle infeasible activities
        # --------------------------------------------------

        if best_choice is None:

            if not staff_capacity_available:

                reason = "staff_capacity_exceeded"

            elif not pair_capacity_available:

                reason = "equipment_capacity_exceeded"

            else:

                reason = "no_common_time_slot"

            unscheduled.append({
                "activity_id": activity.id,
                "reason": reason,
            })

            continue

        # --------------------------------------------------
        # STEP 12: Reserve time in memory
        # --------------------------------------------------

        member, machine, slot_start, slot_end = best_choice

        booking = (slot_start, slot_end)

        staff_bookings[member.id].append(booking)

        staff_load[member.id] += duration

        if machine is not None:

            equipment_bookings[machine.id].append(
                booking
            )

            equipment_load[machine.id] += duration

        # --------------------------------------------------
        # STEP 13: Store proposed assignment
        # --------------------------------------------------

        scheduled.append({
            "activity_id": activity.id,
            "staff_id": member.id,
            "staff_code": member.staff_code,
            "staff_name": member.name,
            "equipment_id": (
                machine.id if machine is not None else None
            ),
            "equipment_code": (
                machine.equipment_code
                if machine is not None
                else None
            ),
            "start_time": slot_start,
            "end_time": slot_end,
            "duration_minutes": minutes,
            "priority": activity.priority,
        })

    # --------------------------------------------------
    # STEP 14: Return proposed schedule
    # --------------------------------------------------

    scheduled.sort(
        key=lambda item: (
            utc(item["start_time"]),
            item["activity_id"],
        )
    )

    return {
        "total_activities": len(ordered_activities),
        "scheduled_count": len(scheduled),
        "unscheduled_count": len(unscheduled),
        "scheduled": scheduled,
        "unscheduled": unscheduled,

        "staff_load_minutes": {
            resource_id: duration.total_seconds() / 60
            for resource_id, duration in staff_load.items()
        },

        "equipment_load_minutes": {
            resource_id: duration.total_seconds() / 60
            for resource_id, duration in equipment_load.items()
        },
    }