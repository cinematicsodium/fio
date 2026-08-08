from datetime import date, datetime
from typing import Any

from pandas import Timestamp

from .regex.patterns import RE_DATETIME, ErrorMode, RegexOp, resolve

DATE_SEPARATORS = ("-", ".", "/")
DATETIME_SEPARATORS = (" ", "T", " T")
DATE_FORMATS = [
    *[f"%Y{s1}%m{s2}%d" for s1 in DATE_SEPARATORS for s2 in DATE_SEPARATORS],
    *[f"%m{s1}%d{s2}%Y" for s1 in DATE_SEPARATORS for s2 in DATE_SEPARATORS],
    *[f"%m{s1}%d{s2}%y" for s1 in DATE_SEPARATORS for s2 in DATE_SEPARATORS],
    "%m/%d",
]
TIME_FORMATS = [
    "%H:%M:%S",
    "%H:%M:%S.%f",
    "%H:%M:%S%z",
    "%H:%M:%S.%f%z",
]
DATETIME_FORMATS = [
    *DATE_FORMATS,
    *[
        f"{date_format}{datetime_separator}{time_format}"
        for date_format in DATE_FORMATS
        if date_format != "%m/%d"
        for datetime_separator in DATETIME_SEPARATORS
        for time_format in TIME_FORMATS
    ],
]


def now():
    return datetime.now()


def find_datetime(value: Any, operation: RegexOp | str, error_mode: ErrorMode | str):
    return resolve("RE_DATETIME", RE_DATETIME, value, operation, error_mode)


def to_datetime(
    value: Any,
    operation: RegexOp | str = "match",
    error_mode: ErrorMode | str = "ignore",
    default: datetime | None = None,
) -> datetime | None:
    if isinstance(value, (datetime, date, Timestamp)):
        return datetime.fromisoformat(value.isoformat())
    if not isinstance(value, str):
        return default
    dt_str = find_datetime(value, operation, error_mode)
    if dt_str:
        for dt_format in DATETIME_FORMATS:
            try:
                return datetime.strptime(dt_str, dt_format)
            except ValueError:
                pass
    return default
