from datetime import date, datetime
from typing import Any
from pandas import Timestamp
from ..regex.patterns import RE_DATETIME, ErrorMode, RegexOp, resolve
from .formats import DATETIME_FORMATS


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
