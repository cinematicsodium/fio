"""Extract and convert numeric values."""

from typing import Any

from ..regex.patterns import RE_FLOAT_INT
from ..types import NUMERIC


def find_float(value: str) -> str | None:
    """Extract the first float-like substring.

    Parameters
    ----------
    value : str
        Text to search.

    Returns
    -------
    str or None
        Matching numeric text, with parentheses converted to a minus sign.
    """
    match = RE_FLOAT_INT.search(value)
    if not match:
        return None
    result = match.group()
    if result.startswith("(") and result.endswith(")"):
        result = f"-{result[1:-1]}"
    return result


def to_float(value: Any, default: float = 0.0) -> float:
    """Convert a value or its first numeric substring to a float.

    Parameters
    ----------
    value : Any
        Value to convert.
    default : float, default=0.0
        Value returned when conversion is not possible.

    Returns
    -------
    float
        Converted value or the default.
    """
    if isinstance(value, NUMERIC):
        return float(value)
    if not isinstance(value, str):
        return default
    match = find_float(value)
    if not match:
        return default
    try:
        return float(match)
    except ValueError:
        return default


def to_int(value: Any, default: int = 0) -> int:
    """Convert a value or its first numeric substring to an integer.

    Parameters
    ----------
    value : Any
        Value to convert.
    default : int, default=0
        Value used when conversion is not possible.

    Returns
    -------
    int
        Converted value or the default.
    """
    return int(to_float(value, default))
