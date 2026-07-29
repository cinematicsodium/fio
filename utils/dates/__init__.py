from datetime import date, datetime
from typing import Literal

from fio1.utils.regex import RE_DATETIME

from .formats import DATETIME_FORMATS

ReMethod = Literal["match", "search", "iter"]


def find_datetime(value: str, method: ReMethod) -> str | None:
    if method == "match":
        match = RE_DATETIME.match(value)
    elif method == "search":
        match = RE_DATETIME.search(value)
    elif method == "iter":
        match = next(iter(RE_DATETIME.finditer(value)), None)
    else:
        raise ValueError(f"Invalid regex method for RE_DATETIME: {method}")
    return match.group() if match else None


def to_datetime(
    value: str | datetime | date,
    method: ReMethod = "match",
    default: datetime | None = None,
) -> datetime | None:
    if isinstance(value, (datetime, date)):
        return datetime.fromisoformat(value.isoformat())
    if not isinstance(value, str):
        return default
    dt_str = find_datetime(value, method)
    if dt_str:
        for dt_format in DATETIME_FORMATS:
            try:
                return datetime.strptime(dt_str, dt_format)
            except ValueError:
                pass
    return default
