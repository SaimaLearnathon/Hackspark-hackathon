import calendar
import re
from datetime import date, datetime, timedelta

from fastapi import HTTPException


def parse_date(value: str, field_name: str):
    value = (value or "").strip()
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"{field_name} must be a valid YYYY-MM-DD date")


def parse_month(value: str, field_name: str):
    value = (value or "").strip()
    if not re.fullmatch(r"\d{4}-\d{2}", value or ""):
        raise HTTPException(status_code=400, detail=f"{field_name} must be a valid YYYY-MM string")

    year, month = map(int, value.split("-"))
    if month < 1 or month > 12:
        raise HTTPException(status_code=400, detail=f"{field_name} must be a valid YYYY-MM string")

    return year, month


def month_key(year: int, month: int):
    return year * 12 + month


def month_range(from_month: str, to_month: str):
    from_year, from_num = parse_month(from_month, "from")
    to_year, to_num = parse_month(to_month, "to")

    start = month_key(from_year, from_num)
    end = month_key(to_year, to_num)

    if start > end:
        raise HTTPException(status_code=400, detail="from must not be after to")
    if end - start + 1 > 12:
        raise HTTPException(status_code=400, detail="Max range is 12 months")

    months = []
    year = from_year
    month = from_num

    while month_key(year, month) <= end:
        months.append(f"{year:04d}-{month:02d}")
        month += 1
        if month == 13:
            month = 1
            year += 1

    return months


def dates_for_month(month_value: str):
    year, month = parse_month(month_value, "month")
    days = calendar.monthrange(year, month)[1]
    return [date(year, month, day) for day in range(1, days + 1)]


def dates_for_months(months):
    days = []
    for month in months:
        days.extend(dates_for_month(month))
    return days


def api_date(value: str):
    value = (value or "").strip()
    if "T" in value:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).date()
    return date.fromisoformat(value)


def seasonal_window(center: date, target_year: int):
    try:
        target = date(target_year, center.month, center.day)
    except ValueError:
        # Feb 29 has no matching day in non-leap years; use Feb 28 for the seasonal anchor.
        target = date(target_year, 2, 28)
    return target - timedelta(days=7), target + timedelta(days=7)
