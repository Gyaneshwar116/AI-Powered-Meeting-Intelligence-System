from typing import Any

from schemas import EmployeeDetails


def build_employee_indexes(people_data: Any) -> dict[str, list[dict[str, str]]]:
    """
    Build deterministic lookup dictionaries (full name and first name) from people.json.
    Supports dictionary-keyed JSON ({'Full Name': {'email': ..., 'role': ...}})
    as well as list-based JSON ([{'name': ..., 'email': ..., 'role': ...}]).
    """
    records: list[dict[str, str]] = []

    if type(people_data) is dict:
        if "employees" in people_data and type(people_data["employees"]) is list:
            records = people_data["employees"]
        elif "people" in people_data and type(people_data["people"]) is list:
            records = people_data["people"]
        else:
            for key, val in people_data.items():
                if type(val) is dict:
                    entry = dict(val)
                    entry.setdefault("name", key)
                    records.append(entry)
    elif type(people_data) is list:
        records = people_data

    full_name_index: dict[str, list[dict[str, str]]] = {}
    first_name_index: dict[str, list[dict[str, str]]] = {}

    for emp in records:
        name = (emp.get("name") or emp.get("full_name") or "").strip()
        email = (emp.get("email") or emp.get("email_address") or "Not provided").strip()
        role = (emp.get("role") or emp.get("title") or emp.get("job_role") or "Not provided").strip()

        if not name:
            continue

        normalized = {"name": name, "email": email, "role": role}
        full_key = name.lower()
        first_key = name.split()[0].lower()

        full_name_index.setdefault(full_key, []).append(normalized)
        first_name_index.setdefault(first_key, []).append(normalized)

    return {"full": full_name_index, "first": first_name_index}


def map_employee(owner_name: str | None, indexes: dict[str, list[dict[str, str]]]) -> EmployeeDetails:
    """Component 3: Deterministically match extracted owner names against people.json."""
    if not owner_name or not owner_name.strip():
        return EmployeeDetails(
            full_name="Unassigned",
            email="N/A",
            role="N/A",
            lookup_status="Unassigned",
            lookup_note="No owner identified in the transcript.",
        )

    cleaned = owner_name.strip().lower()

    # 1. Exact full-name match
    full_matches = indexes["full"].get(cleaned, [])
    if len(full_matches) == 1:
        emp = full_matches[0]
        return EmployeeDetails(
            full_name=emp["name"],
            email=emp["email"],
            role=emp["role"],
            lookup_status="Matched",
            lookup_note="Matched by full name in directory.",
        )
    if len(full_matches) > 1:
        return EmployeeDetails(
            full_name=f"{owner_name.strip()} (Flagged for Review)",
            email="Requires Review",
            role="Requires Review",
            lookup_status="Needs Review",
            lookup_note=f"Multiple directory entries match '{owner_name.strip()}'.",
        )

    # 2. Unique first-name match
    first_token = cleaned.split()[0]
    first_matches = indexes["first"].get(first_token, [])
    if len(first_matches) == 1:
        emp = first_matches[0]
        return EmployeeDetails(
            full_name=emp["name"],
            email=emp["email"],
            role=emp["role"],
            lookup_status="Matched",
            lookup_note=f"Matched '{owner_name.strip()}' to unique first name in directory.",
        )
    if len(first_matches) > 1:
        candidates = ", ".join(m["name"] for m in first_matches)
        return EmployeeDetails(
            full_name=f"{owner_name.strip()} (Flagged for Review)",
            email="Requires Review",
            role="Requires Review",
            lookup_status="Needs Review",
            lookup_note=f"Ambiguous first name '{owner_name.strip()}'; matches: {candidates}.",
        )

    # 3. Unknown employee -> Flag for review instead of guessing
    return EmployeeDetails(
        full_name=f"{owner_name.strip()} (Flagged for Review)",
        email="Requires Review",
        role="Requires Review",
        lookup_status="Needs Review",
        lookup_note=f"Employee '{owner_name.strip()}' not found in people.json.")