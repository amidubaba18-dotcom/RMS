"""Date and timezone helpers.

System timestamps are stored as naive UTC DATETIME values. Business dates are
plain DATE values. Display conversion uses the configured organisation timezone.
"""

from __future__ import annotations

from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo


def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def local_now(timezone_name: str) -> datetime:
    return datetime.now(ZoneInfo(timezone_name))


def today_local(timezone_name: str) -> date:
    return local_now(timezone_name).date()


def local_year(timezone_name: str) -> int:
    return today_local(timezone_name).year


def add_months(value: date, months: int) -> date:
    """Add calendar months, clamping the day to the target month's length."""
    if months < 0:
        raise ValueError("months must be non-negative")
    month_index = value.month - 1 + months
    year = value.year + month_index // 12
    month = month_index % 12 + 1
    # Clamp to the last valid day of the target month.
    for day in (value.day, 30, 29, 28):
        try:
            return date(year, month, day)
        except ValueError:
            continue
    raise ValueError("Could not calculate month offset")


def format_date(value: date | None) -> str:
    return value.strftime("%d %b %Y") if value else "—"


def format_datetime(value: datetime | None, timezone_name: str = "Africa/Accra") -> str:
    if value is None:
        return "—"
    aware = value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value
    return aware.astimezone(ZoneInfo(timezone_name)).strftime("%d %b %Y %H:%M")
