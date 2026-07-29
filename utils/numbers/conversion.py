from typing import Any

from fio1.typedefs import NUMERIC
from fio1.utils.regex import RE_FLOAT


def find_float(value: str) -> str | None:
    match = RE_FLOAT.search(value)
    if not match:
        return None
    result = match.group()
    if result.startswith("(") and result.endswith(")"):
        result = f"-{result[1:-1]}"
    return result


def to_float(value: Any, default: float = 0.0) -> float:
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
    return int(to_float(value, default))
