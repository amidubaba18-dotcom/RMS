"""Date, timezone and retention arithmetic tests."""

from __future__ import annotations

from datetime import date, datetime

from app.utils.dates import (
    add_months,
    format_date,
    format_datetime,
    local_year,
    today_local,
    utcnow,
)


def test_add_months_clamps_to_the_end_of_the_month():
    assert add_months(date(2026, 1, 31), 1) == date(2026, 2, 28)
    assert add_months(date(2028, 1, 31), 1) == date(2028, 2, 29)
    assert add_months(date(2026, 3, 31), 1) == date(2026, 4, 30)


def test_add_months_crosses_years():
    assert add_months(date(2026, 11, 15), 3) == date(2027, 2, 15)
    assert add_months(date(2026, 11, 15), 12) == date(2027, 11, 15)
    assert add_months(date(2026, 11, 15), 84) == date(2033, 11, 15)


def test_utcnow_is_naive_utc():
    value = utcnow()
    assert value.tzinfo is None
    assert abs((datetime.utcnow() - value).total_seconds()) < 5


def test_local_clock_uses_the_configured_timezone():
    assert today_local("Africa/Accra") <= date.today()
    assert local_year("Africa/Accra") >= 2026


def test_display_formatting():
    assert format_date(date(2026, 11, 21)) == "21 Nov 2026"
    assert format_date(None) == "—"
    assert format_datetime(None) == "—"
    # 12:00 UTC is 12:00 in Accra (UTC+0).
    assert format_datetime(datetime(2026, 11, 21, 12, 0)) == "21 Nov 2026 12:00"
