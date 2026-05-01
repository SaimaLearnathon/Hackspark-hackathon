import re
from datetime import date, datetime

from fastapi import HTTPException


def parse_date(value: str, field_name: str):
    value = (value or "").strip()
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"{field_name} must be a valid YYYY-MM-DD date")


def rental_date(value: str):
    return datetime.fromisoformat(value.replace("Z", "+00:00")).date()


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
