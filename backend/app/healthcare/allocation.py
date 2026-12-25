from collections import defaultdict
from fractions import Fraction


def preview_staff(
    staff,
    activities,
    used_minutes,
    *,
    baseline=False,
):
    """
    Generate proposed staff allocations for one day
    and one department.

    Activities must already be filtered to include
    pending, unassigned activities.

    This function does not modify the database.
    """

    # ----------------------------------------------
    # STEP 1: Initialize resource maps
    # ----------------------------------------------

    groups = defaultdict(list)

    load = dict(used_minutes)

    for member in sorted(
        staff,
        key=lambda s: s.id,
    ):

        if not member.is_active:
            continue

        used = load.setdefault(member.id, 0)

        if used < 0 or member.daily_capacity_minutes <= 0:
            raise ValueError(
                "Invalid workload or capacity"
            )

        role = member.role.strip().lower()

        groups[role].append(member)

    # ----------------------------------------------
    # STEP 2: Initialize results
    # ----------------------------------------------

    proposals = []

    skipped = []

    seen = set()

    # ----------------------------------------------
    # STEP 3: Priority-based sorting
    # ----------------------------------------------

    sorted_activities = sorted(
        activities,
        key=lambda a: (a.priority, a.id),
    )

    for job in sorted_activities:

        if job.id in seen or job.duration_minutes <= 0:
            raise ValueError(
                "Repeated activity or invalid duration"
            )

        seen.add(job.id)

        minutes = job.duration_minutes

        # ------------------------------------------
        # STEP 4: Find matching staff
        # ------------------------------------------

        required_role = job.required_role.strip().lower()

        group = groups.get(required_role, [])

        # ------------------------------------------
        # STEP 5: Capacity validation
        # ------------------------------------------

        eligible = [
            member
            for member in group
            if (
                load[member.id] + minutes
                <= member.daily_capacity_minutes
            )
        ]

        # ------------------------------------------
        # STEP 6: Handle infeasible activities
        # ------------------------------------------

        if not eligible:

            skipped.append({
                "activity_id": job.id,
                "reason": (
                    "capacity_exceeded"
                    if group
                    else "no_active_role"
                ),
            })

            continue

        # ------------------------------------------
        # STEP 7: Calculate projected utilization
        # ------------------------------------------

        def score(member):

            projected_load = (
                load[member.id] + minutes
            )

            return (
                Fraction(
                    projected_load,
                    member.daily_capacity_minutes,
                ),
                member.id,
            )

        # ------------------------------------------
        # STEP 8: Select staff
        # ------------------------------------------

        if baseline:

            chosen = eligible[0]

        else:

            chosen = min(
                eligible,
                key=score,
            )

        # ------------------------------------------
        # STEP 9: Update workload
        # ------------------------------------------

        load[chosen.id] += minutes

        proposals.append({
            "activity_id": job.id,
            "staff_id": chosen.id,
            "minutes": minutes,
        })

    # ----------------------------------------------
    # STEP 10: Return allocation preview
    # ----------------------------------------------

    return {
        "proposals": proposals,
        "unassigned": skipped,
        "load_minutes": load,
    }