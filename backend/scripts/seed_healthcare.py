import json
import urllib.request
import urllib.error


BASE_URL = "http://127.0.0.1:8000/healthcare"


STAFF_DATA = [
    {
        "staff_code": "RAD001",
        "name": "Doctor A",
        "role": "radiologist",
        "department": "radiology",
        "daily_capacity_minutes": 480,
        "is_active": True,
    },
    {
        "staff_code": "RAD002",
        "name": "Doctor B",
        "role": "radiologist",
        "department": "radiology",
        "daily_capacity_minutes": 360,
        "is_active": True,
    },
    {
        "staff_code": "TEC001",
        "name": "Technician A",
        "role": "mri technician",
        "department": "radiology",
        "daily_capacity_minutes": 480,
        "is_active": True,
    },
    {
        "staff_code": "TEC002",
        "name": "Technician B",
        "role": "ct technician",
        "department": "radiology",
        "daily_capacity_minutes": 480,
        "is_active": True,
    },
    {
        "staff_code": "NUR001",
        "name": "Nurse A",
        "role": "nurse",
        "department": "radiology",
        "daily_capacity_minutes": 480,
        "is_active": True,
    },
    {
        "staff_code": "NUR002",
        "name": "Nurse B",
        "role": "nurse",
        "department": "radiology",
        "daily_capacity_minutes": 360,
        "is_active": True,
    },
]


EQUIPMENT_DATA = [
    {
        "equipment_code": "MRI001",
        "name": "MRI Machine 1",
        "equipment_type": "mri",
        "department": "radiology",
        "daily_capacity_minutes": 600,
        "is_operational": True,
    },
    {
        "equipment_code": "MRI002",
        "name": "MRI Machine 2",
        "equipment_type": "mri",
        "department": "radiology",
        "daily_capacity_minutes": 480,
        "is_operational": False,
    },
    {
        "equipment_code": "CT001",
        "name": "CT Scanner 1",
        "equipment_type": "ct",
        "department": "radiology",
        "daily_capacity_minutes": 600,
        "is_operational": True,
    },
    {
        "equipment_code": "USG001",
        "name": "Ultrasound Machine 1",
        "equipment_type": "ultrasound",
        "department": "radiology",
        "daily_capacity_minutes": 480,
        "is_operational": True,
    },
]


def get_resources(endpoint):
    resources = []
    offset = 0

    while True:
        url = (
            f"{BASE_URL}/{endpoint}"
            f"?offset={offset}&limit=100"
        )

        with urllib.request.urlopen(
            url,
            timeout=10,
        ) as response:
            batch = json.load(response)

        resources.extend(batch)

        if len(batch) < 100:
            break

        offset += 100

    return resources


def create_resource(endpoint, data):

    request = urllib.request.Request(
        url=f"{BASE_URL}/{endpoint}",
        data=json.dumps(data).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(
            request,
            timeout=10,
        ) as response:

            if response.status != 201:
                raise RuntimeError(
                    f"Unexpected status: {response.status}"
                )

            return json.load(response)

    except urllib.error.HTTPError as exc:
        raise RuntimeError(
            f"Registration failed with HTTP {exc.code}"
        ) from exc


def seed_resources(endpoint, records, code_field):

    existing = {
        record[code_field]: record
        for record in get_resources(endpoint)
    }

    created = 0
    skipped = 0

    for record in records:

        code = record[code_field]

        if code in existing:

            current = existing[code]

            if any(
                current.get(key) != value
                for key, value in record.items()
            ):
                raise RuntimeError(
                    f"{code} exists with different data."
                )

            print(f"SKIPPED: {code} already exists")

            skipped += 1
            continue

        saved = create_resource(endpoint, record)

        existing[code] = saved

        print(f"CREATED: {code}")

        created += 1

    return created, skipped


def main():

    print("\nHEALTHCARE DATABASE SEEDING")
    print("=" * 45)

    print("\nSTAFF REGISTRATION")

    staff_created, staff_skipped = seed_resources(
        "staff",
        STAFF_DATA,
        "staff_code",
    )

    print("\nEQUIPMENT REGISTRATION")

    equipment_created, equipment_skipped = seed_resources(
        "equipment",
        EQUIPMENT_DATA,
        "equipment_code",
    )

    print("\nSEEDING SUMMARY")
    print("=" * 45)

    print("Staff created:", staff_created)
    print("Staff skipped:", staff_skipped)

    print("Equipment created:", equipment_created)
    print("Equipment skipped:", equipment_skipped)

    print("\nHealthcare seeding completed successfully")


if __name__ == "__main__":
    main()