"""Date and datetime parsing utilities."""

from datetime import date, datetime
from typing import Any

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


def now() -> datetime:
    """Return the current local date and time.

    Returns
    -------
    datetime.datetime
        Current local date and time.
    """
    return datetime.now()  # ruff: ignore[DTZ005]


def find_datetime(
    value: Any, operation: RegexOp | str, error_mode: ErrorMode | str
) -> str | None:
    """Extract a datetime-like substring from a value.

    Parameters
    ----------
    value : Any
        Value searched by the datetime regular expression.
    operation : {"match", "search", "iter"}
        Regular-expression operation to perform.
    error_mode : {"strict", "ignore"}
        Whether a failed match raises an error or returns ``None``.

    Returns
    -------
    str or None
        Matching datetime text, or ``None`` when ignored.

    Raises
    ------
    ValueError
        If no match is found in strict mode.
    """
    return resolve("RE_DATETIME", RE_DATETIME, value, operation, error_mode)


def to_datetime(
    value: Any,
    operation: RegexOp | str = "match",
    error_mode: ErrorMode | str = "ignore",
    default: datetime | None = None,
) -> datetime | None:
    """Convert a supported value to a datetime.

    Parameters
    ----------
    value : Any
        Date, datetime, pandas timestamp, or text to convert.
    operation : {"match", "search", "iter"}, default="match"
        Regular-expression operation used to locate datetime text.
    error_mode : {"strict", "ignore"}, default="ignore"
        Whether a failed match raises an error or returns the default.
    default : datetime.datetime or None, default=None
        Value returned when conversion is not possible.

    Returns
    -------
    datetime.datetime or None
        Converted datetime or the supplied default.

    Raises
    ------
    ValueError
        If no datetime text is found in strict mode.
    """
    if isinstance(value, (datetime, date)) or (
        hasattr(value, "isoformat") and callable(value.isoformat)
    ):
        return datetime.fromisoformat(str(value.isoformat()))
    if not isinstance(value, str):
        return default
    dt_str = find_datetime(value, operation, error_mode)
    if dt_str:
        try:
            return datetime.fromisoformat(dt_str)
        except ValueError:
            pass
        formats = (
            DATETIME_FORMATS[len(DATE_FORMATS) :] if ":" in dt_str else DATE_FORMATS
        )
        for dt_format in formats:
            try:
                return datetime.strptime(dt_str, dt_format)  # ruff: ignore[DTZ007]
            except ValueError:
                pass
    return default
