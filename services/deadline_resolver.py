
import re
from datetime import datetime, timedelta


WEEKDAYS = {
    "monday": 0,
    "tuesday": 1,
    "wednesday": 2,
    "thursday": 3,
    "friday": 4,
    "saturday": 5,
    "sunday": 6
}


def resolve_single_deadline(expression, reference_date):

    if not expression or not expression.strip():
        return None

    expression = expression.lower().strip()

    # Today
    if expression in ["today", "today eod"]:
        return reference_date

    # Tomorrow
    if "tomorrow" in expression:
        return reference_date + timedelta(days=1)

    # End of this week (Sunday)
    if "end of this week" in expression:
        days = 6 - reference_date.weekday()
        return reference_date + timedelta(days=days)

    # In N days
    match = re.search(r"in\s+(\d+)\s+days?", expression)

    if match:
        return reference_date + timedelta(days=int(match.group(1)))

    # In N weeks
    match = re.search(r"in\s+(\d+)\s+weeks?", expression)

    if match:
        return reference_date + timedelta(weeks=int(match.group(1)))

    # Next weekday / weekday
    for day_name, day_number in WEEKDAYS.items():

        if day_name in expression:

            days_ahead = (
                day_number - reference_date.weekday()
            ) % 7

            if "next" in expression:

                if days_ahead == 0:
                    days_ahead = 7

            elif days_ahead == 0:
                return reference_date

            return reference_date + timedelta(days=days_ahead)

    # By the 15th, by the 20th, etc.
    match = re.search(
        r"(?:by\s+)?(\d{1,2})(?:st|nd|rd|th)?",
        expression
    )

    if match:

        day = int(match.group(1))

        if 1 <= day <= 31:

            year = reference_date.year
            month = reference_date.month

            try:
                candidate = datetime(year, month, day).date()

                if candidate < reference_date:
                    if month == 12:
                        year += 1
                        month = 1
                    else:
                        month += 1

                    candidate = datetime(year, month, day).date()

                return candidate

            except ValueError:
                return None

    return None


def resolve_deadlines(action_items, reference_date):

    resolved_actions = []

    for action in action_items:

        updated_action = action.copy()

        original_deadline = (
            action.get("original_deadline")
            or action.get("deadline")
        )

        resolved_date = resolve_single_deadline(
            original_deadline,
            reference_date
        )

        updated_action["original_deadline"] = original_deadline

        if resolved_date:

            updated_action["resolved_deadline"] = (
                resolved_date.isoformat()
            )

            updated_action["deadline_status"] = "Resolved"

        else:

            updated_action["resolved_deadline"] = None

            updated_action["deadline_status"] = (
                "Unspecified" if not original_deadline
                else "Requires Review"
            )

        resolved_actions.append(updated_action)

    return resolved_actions
