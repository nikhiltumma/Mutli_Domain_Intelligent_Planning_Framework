import json
import urllib.request
import urllib.error

from urllib.parse import urlencode
from statistics import pstdev


BASE_URL = "http://127.0.0.1:8000"

ALLOCATION_DATE = "2026-12-26"

DEPARTMENT = "radiology"


# --------------------------------------------------
# HEALTHCARE GOAL
# --------------------------------------------------

GOAL_DATA = {
    "title": "Optimize Daily Radiology Department Operations",
    "domain": "healthcare",
    "description": (
        "Synthetic demonstration of healthcare "
        "staff workload allocation."
    ),
    "current_state": (
        "Operational activities require manual "
        "staff allocation."
    ),
    "target_state": (
        "Distribute operational activities across "
        "eligible staff without exceeding capacity."
    ),
}


# --------------------------------------------------
# DEMONSTRATION ACTIVITIES
# --------------------------------------------------

ACTIVITIES = [
    {
        "title": "Report review batch A",
        "required_role": "radiologist",
        "required_equipment_type": None,
        "duration_minutes": 120,
        "priority": 1,
    },
    {
        "title": "Report review batch B",
        "required_role": "radiologist",
        "required_equipment_type": None,
        "duration_minutes": 120,
        "priority": 1,
    },
    {
        "title": "Documentation review",
        "required_role": "radiologist",
        "required_equipment_type": None,
        "duration_minutes": 90,
        "priority": 2,
    },
    {
        "title": "MRI preparation",
        "required_role": "mri technician",
        "required_equipment_type": "mri",
        "duration_minutes": 60,
        "priority": 1,
    },
    {
        "title": "CT preparation",
        "required_role": "ct technician",
        "required_equipment_type": "ct",
        "duration_minutes": 60,
        "priority": 2,
    },
    {
        "title": "Department documentation",
        "required_role": "nurse",
        "required_equipment_type": None,
        "duration_minutes": 90,
        "priority": 2,
    },
    {
        "title": "Inventory documentation",
        "required_role": "nurse",
        "required_equipment_type": None,
        "duration_minutes": 120,
        "priority": 3,
    },
    {
        "title": "MRI operational inspection",
        "required_role": "mri technician",
        "required_equipment_type": "mri",
        "duration_minutes": 90,
        "priority": 3,
    },
    {
        "title": "Extended report review",
        "required_role": "radiologist",
        "required_equipment_type": None,
        "duration_minutes": 450,
        "priority": 4,
    },
    {
        "title": "Pharmacy inventory review",
        "required_role": "pharmacist",
        "required_equipment_type": None,
        "duration_minutes": 30,
        "priority": 5,
    },
]


# --------------------------------------------------
# HTTP COMMUNICATION
# --------------------------------------------------

def api_request(path, data=None):

    request = urllib.request.Request(
        url=f"{BASE_URL}{path}",
        data=(
            json.dumps(data).encode("utf-8")
            if data is not None
            else None
        ),
        headers={
            "Content-Type": "application/json"
        },
        method="POST" if data is not None else "GET",
    )

    try:

        with urllib.request.urlopen(
            request,
            timeout=15,
        ) as response:

            return json.load(response)

    except urllib.error.HTTPError as exc:

        detail = exc.read().decode("utf-8")

        raise RuntimeError(
            f"HTTP {exc.code} for {path}: {detail}"
        ) from exc

    except urllib.error.URLError as exc:

        raise RuntimeError(
            "Cannot connect to FastAPI. "
            "Make sure the backend is running."
        ) from exc


# --------------------------------------------------
# GOAL CREATION
# --------------------------------------------------

def get_or_create_goal():

    goals = api_request("/goals")

    matches = [
        goal
        for goal in goals
        if goal["title"] == GOAL_DATA["title"]
        and goal["domain"] == "healthcare"
    ]

    if len(matches) > 1:

        raise RuntimeError(
            "Multiple demonstration goals found."
        )

    if matches:

        goal = matches[0]

        if goal.get("description") != GOAL_DATA["description"]:
            raise RuntimeError(
                "A different goal already uses this title."
            )

        print("SKIPPED: Healthcare goal already exists")

        return goal

    goal = api_request(
        "/goals",
        GOAL_DATA,
    )

    print("CREATED: Healthcare goal")

    return goal


# --------------------------------------------------
# TASK AND ACTIVITY CREATION
# --------------------------------------------------

def seed_activities(goal_id):

    tasks = api_request(
        f"/goals/{goal_id}/tasks"
    )

    activities = api_request(
        f"/healthcare/goals/{goal_id}/activities"
    )

    task_map = {
        task["title"]: task
        for task in tasks
    }

    if len(task_map) != len(tasks):
        raise RuntimeError(
            "Duplicate task titles found in demo goal."
        )

    activity_map = {
        activity["task_id"]: activity
        for activity in activities
    }

    created_tasks = 0
    created_activities = 0

    for item in ACTIVITIES:

        title = item["title"]

        task = task_map.get(title)

        if task is None:

            task = api_request(
                f"/goals/{goal_id}/tasks",
                {"title": title},
            )

            task_map[title] = task

            created_tasks += 1

            print("TASK CREATED:", title)

        else:

            print("TASK SKIPPED:", title)

        task_id = task["id"]

        payload = {
            "task_id": task_id,
            "required_role": item["required_role"],
            "required_equipment_type": (
                item["required_equipment_type"]
            ),
            "duration_minutes": item["duration_minutes"],
            "priority": item["priority"],
        }

        existing = activity_map.get(task_id)

        if existing is not None:

            if any(
                existing.get(key) != value
                for key, value in payload.items()
            ):
                raise RuntimeError(
                    f"Conflicting activity data: {title}"
                )

            print("ACTIVITY SKIPPED:", title)

            continue

        activity = api_request(
            "/healthcare/activities",
            payload,
        )

        activity_map[task_id] = activity

        created_activities += 1

        print("ACTIVITY CREATED:", title)

    print("\nTasks created:", created_tasks)
    print("Activities created:", created_activities)

    return {
        activity["id"]: title
        for title, task in task_map.items()
        if (activity := activity_map.get(task["id"])) is not None
    }


# --------------------------------------------------
# ALLOCATION PREVIEW
# --------------------------------------------------

def get_preview(goal_id, baseline):

    params = urlencode({
        "allocation_date": ALLOCATION_DATE,
        "department": DEPARTMENT,
        "baseline": str(baseline).lower(),
    })

    return api_request(
        f"/healthcare/goals/{goal_id}"
        f"/allocation-preview?{params}"
    )


# --------------------------------------------------
# PERFORMANCE METRICS
# --------------------------------------------------

def evaluate(result):

    workloads = result["workloads"]

    utilizations = [
        row["total_minutes"]
        / row["capacity_minutes"] * 100
        for row in workloads
    ]

    total_capacity = sum(
        row["capacity_minutes"]
        for row in workloads
    )

    allocated_minutes = sum(
        row["proposed_minutes"]
        for row in workloads
    )

    violations = sum(
        row["total_minutes"] > row["capacity_minutes"]
        for row in workloads
    )

    total = result["total_activities"]

    return {
        "total": total,
        "allocated": result["allocated_count"],
        "unassigned": result["unassigned_count"],
        "allocation_rate": (
            result["allocated_count"] / total * 100
            if total else 0
        ),
        "allocated_minutes": allocated_minutes,
        "total_capacity": total_capacity,
        "imbalance": (
            max(utilizations) - min(utilizations)
            if utilizations else 0
        ),
        "standard_deviation": (
            pstdev(utilizations)
            if utilizations else 0
        ),
        "capacity_violations": violations,
    }


# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

def display_result(result, titles):

    print("\n" + "=" * 65)

    print(
        "ALGORITHM:",
        result["algorithm"].upper()
    )

    print("=" * 65)

    staff_codes = {
        row["staff_id"]: row["staff_code"]
        for row in result["workloads"]
    }

    print("\nPROPOSED ALLOCATIONS")

    for proposal in result["proposals"]:

        activity_id = proposal["activity_id"]

        staff_id = proposal["staff_id"]

        print(
            titles.get(activity_id, activity_id),
            "->",
            staff_codes[staff_id],
            "|",
            proposal["minutes"],
            "minutes",
        )

    print("\nUNASSIGNED ACTIVITIES")

    for item in result["unassigned"]:

        print(
            titles.get(
                item["activity_id"],
                item["activity_id"],
            ),
            "->",
            item["reason"],
        )

    print("\nSTAFF WORKLOAD")

    for row in result["workloads"]:

        print(
            row["staff_code"],
            "|",
            row["total_minutes"],
            "/",
            row["capacity_minutes"],
            "minutes",
            "|",
            f"{row['utilization_percentage']:.2f}%",
        )


# --------------------------------------------------
# MAIN EXECUTION
# --------------------------------------------------

def main():

    print("\nHEALTHCARE ACTIVITY DATASET")
    print("=" * 60)

    goal = get_or_create_goal()

    goal_id = goal["id"]

    print("Goal ID:", goal_id)

    titles = seed_activities(goal_id)

    baseline = get_preview(
        goal_id,
        baseline=True,
    )

    proposed = get_preview(
        goal_id,
        baseline=False,
    )

    display_result(baseline, titles)

    display_result(proposed, titles)

    base_metrics = evaluate(baseline)

    proposed_metrics = evaluate(proposed)

    print("\n" + "=" * 65)
    print("FINAL PERFORMANCE COMPARISON")
    print("=" * 65)

    print(
        f"{'METRIC':<30}"
        f"{'BASELINE':>14}"
        f"{'PROPOSED':>14}"
    )

    for metric in base_metrics:

        print(
            f"{metric:<30}"
            f"{base_metrics[metric]:>14.2f}"
            f"{proposed_metrics[metric]:>14.2f}"
        )

    original = base_metrics["imbalance"]

    improved = proposed_metrics["imbalance"]

    if original > 0:

        reduction = (
            (original - improved)
            / original * 100
        )

        print(
            "\nRelative imbalance reduction:",
            f"{reduction:.2f}%",
        )

    assert proposed_metrics["total"] == 10

    assert proposed_metrics["allocated"] == 8

    assert proposed_metrics["unassigned"] == 2

    assert proposed_metrics["capacity_violations"] == 0

    assert proposed_metrics["allocated_minutes"] == 750

    print("\nAll demonstration checks PASSED")

    print("\nAllocation preview URL:")

    print(
        f"{BASE_URL}/healthcare/goals/{goal_id}"
        f"/allocation-preview"
        f"?allocation_date={ALLOCATION_DATE}"
    )


if __name__ == "__main__":
    main()