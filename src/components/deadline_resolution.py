import calendar
import re
from datetime import date, datetime, timedelta

from schemas import ResolvedDeadline

WEEKDAYS = {
    "monday": 0,
    "tuesday": 1,
    "wednesday": 2,
    "thursday": 3,
    "friday": 4,
    "saturday": 5,
    "sunday": 6,
}


def _format_date(d: date) -> str:
    return d.strftime("%d %B %Y")


def resolve_deadline(original_deadline: str | None, reference_date: date) -> ResolvedDeadline:
    """
    Component 4: Deterministically convert relative and ordinal deadline expressions
    into calendar dates anchored to reference_date.
    """
    if not original_deadline or not original_deadline.strip():
        return ResolvedDeadline(
            original_expression="Unspecified",
            resolved_date="Unspecified",
            resolution_status="Unspecified")

    raw = original_deadline.strip()
    norm = raw.lower()
    cleaned = re.sub(r"\b(eod|end of day|cob|close of business|morning|afternoon|evening|by)\b", "", norm)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" .,")

    # 1. Today / Tonight
    if cleaned in {"today", "tonight", "end of today"}:
        return ResolvedDeadline(
            original_expression=raw,
            resolved_date=_format_date(reference_date),
            resolution_status="Resolved")

    # 2. Tomorrow
    if cleaned == "tomorrow":
        return ResolvedDeadline(
            original_expression=raw,
            resolved_date=_format_date(reference_date + timedelta(days=1)),
            resolution_status="Resolved")

    # 3. End of this week / EOW (Friday of current Mon-Sun week)
    if cleaned in {"end of this week", "end of week", "eow", "this week"}:
        days_until_friday = 4 - reference_date.weekday()
        if days_until_friday < 0:
            return ResolvedDeadline(
                original_expression=raw,
                resolved_date="Requires Review (Reference date is on a weekend)",
                resolution_status="Requires Review")
        
        return ResolvedDeadline(
            original_expression=raw,
            resolved_date=_format_date(reference_date + timedelta(days=days_until_friday)),
            resolution_status="Resolved")

    # 4. In N days / weeks
    in_days_match = re.fullmatch(r"in (\d+) days?", cleaned)
    if in_days_match:
        days = int(in_days_match.group(1))
        return ResolvedDeadline(
            original_expression=raw,
            resolved_date=_format_date(reference_date + timedelta(days=days)),
            resolution_status="Resolved")

    in_weeks_match = re.fullmatch(r"in (\d+) weeks?", cleaned)
    if in_weeks_match:
        weeks = int(in_weeks_match.group(1))
        return ResolvedDeadline(
            original_expression=raw,
            resolved_date=_format_date(reference_date + timedelta(weeks=weeks)),
            resolution_status="Resolved")

    # 5. Ordinal day of month (e.g., "by the 15th", "15th")
    ordinal_match = re.fullmatch(r"(?:on\s+)?(?:the\s+)?(\d{1,2})(?:st|nd|rd|th)", cleaned)
    if ordinal_match:
        day_num = int(ordinal_match.group(1))
        if 1 <= day_num <= 31:
            year, month = reference_date.year, reference_date.month
            if day_num < reference_date.day:
                month += 1
                if month > 12:
                    month = 1
                    year += 1
            max_day = calendar.monthrange(year, month)[1]
            if day_num <= max_day:
                return ResolvedDeadline(
                    original_expression=raw,
                    resolved_date=_format_date(date(year, month, day_num)),
                    resolution_status="Resolved")

    # 6. Specific weekday: "Monday", "Friday", "this Friday", "next Tuesday", "next Friday"
    weekday_match = re.fullmatch(
        r"(?:(this|next)\s+)?(monday|tuesday|wednesday|thursday|friday|saturday|sunday)",
        cleaned)
    if weekday_match:
        modifier = weekday_match.group(1)
        target_wd = WEEKDAYS[weekday_match.group(2)]
        current_wd = reference_date.weekday()

        if modifier == "next":
            days_until_next_monday = 7 - current_wd
            target_date = reference_date + timedelta(days=days_until_next_monday + target_wd)
        else:
            days_ahead = (target_wd - current_wd) % 7
            if days_ahead == 0:
                days_ahead = 7
            target_date = reference_date + timedelta(days=days_ahead)

        return ResolvedDeadline(
            original_expression=raw,
            resolved_date=_format_date(target_date),
            resolution_status="Resolved")

    # 7. Explicit calendar date (e.g., 2026-12-18 or Dec 18, 2026)
    for fmt in ("%Y-%m-%d", "%d %B %Y", "%B %d, %Y", "%b %d, %Y", "%d %b %Y"):
        try:
            parsed_dt = datetime.strptime(cleaned, fmt).date()
            return ResolvedDeadline(
                original_expression=raw,
                resolved_date=_format_date(parsed_dt),
                resolution_status="Resolved")
        except ValueError:
            continue

    # 8. Vague or ambiguous expressions ("next week", "next sprint", "ASAP")
    return ResolvedDeadline(
        original_expression=raw,
        resolved_date="Requires Review",
        resolution_status="Requires Review")