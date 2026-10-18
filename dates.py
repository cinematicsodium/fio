"""Date and datetime parsing utilities."""

from datetime import date, datetime
from typing import Any

from .regex.patterns import RE_DATETIME, ErrorMode, RegexOp, _resolve

DATE_SEPARATORS = ("-", ".", "/")
DATETIME_SEPARATORS = (" ", "T", " T")
DATE_FORMATS = [
    *[f"%Y{s1}%m{s1}%d" for s1 in DATE_SEPARATORS],
    *[f"%m{s1}%d{s1}%Y" for s1 in DATE_SEPARATORS],
    *[f"%m{s1}%d{s1}%y" for s1 in DATE_SEPARATORS],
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


def _find_datetime(
    value: Any, operation: RegexOp | str, errors: ErrorMode | str | None = None
) -> str | None:
    """Extract a datetime-like substring from a value.

    Parameters
    ----------
    value : Any
        Value searched by the datetime regular expression.
    operation : {"match", "search", "iter"}
        Regular-expression operation to perform.
    errors : {"strict", "ignore"}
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
    errors = errors if errors is not None else "strict"
    return _resolve("RE_DATETIME", RE_DATETIME, value, operation, errors)


def to_datetime(
    value: Any,
    operation: RegexOp | str = "search",
    errors: ErrorMode | str = "ignore",
    default: datetime | None = None,
) -> datetime | None:
    """Convert a supported value to a datetime.

    Parameters
    ----------
    value : Any
        Date, datetime, pandas timestamp, or text to convert.
    operation : {"match", "search", "iter"}, default="serach"
        Regular-expression operation used to locate datetime text.
    errors : {"strict", "ignore"}, default="ignore"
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
        If no match is found in strict mode or the value cannot be converted.
    """
    if isinstance(value, (datetime, date)) or (
        hasattr(value, "isoformat") and callable(value.isoformat)
    ):
        return datetime.fromisoformat(str(value.isoformat()))

    if not isinstance(value, str):
        if errors == "strict":
            raise ValueError(
                f"Cannot convert {value!r} of type {type(value).__name__} to datetime."
            )
        return default

    dt_str = _find_datetime(value, operation, errors)

    if not dt_str:
        if errors == "strict":
            raise ValueError(f"Cannot convert {value!r} to datetime.")
        return default

    try:
        return datetime.fromisoformat(dt_str)
    except ValueError:
        pass

    if ":" in value:
        formats = DATETIME_FORMATS[len(DATE_FORMATS) :]
    else:
        formats = DATE_FORMATS

    for fmt_str in formats:
        try:
            return datetime.strptime(dt_str, fmt_str)
        except ValueError:
            pass
    return default
