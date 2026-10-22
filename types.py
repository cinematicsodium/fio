"""Shared runtime validators and type aliases."""

from pathlib import Path
from typing import Annotated, Any, TypeAlias

from pydantic import BeforeValidator, StringConstraints


def _resolve_none(value: Any) -> Any:
    """Replace ``None`` with an empty string.

    Parameters
    ----------
    value : Any
        Value to normalize.

    Returns
    -------
    Any
        Original value or an empty string.
    """
    return "" if value is None else value.strip() if isinstance(value, str) else value


def _fmt_int_str(value: Any) -> str:
    """Format a value as an integer string when possible.

    Parameters
    ----------
    value : Any
        Value to format.

    Returns
    -------
    str
        Integer-formatted or original string value.
    """
    from .regex import RE_FLOAT_INT

    if not (value := _resolve_none(value)):
        return ""
    if isinstance(value, (float, int)):
        return str(int(float(value)))
    str_val = str(value)
    if match := RE_FLOAT_INT.match(str_val):
        return str(int(float(match.group())))
    return str_val


def _fmt_email_str(value: Any) -> str:
    """Extract and normalize an email string.

    Parameters
    ----------
    value : Any
        Value containing an email address.

    Returns
    -------
    str
        Extracted email or fallback string.
    """
    from .regex.transforms import find_email

    value = _resolve_none(value)
    return str(find_email(value, error_mode="ignore", default=str(value)))


_UpperConstraints = StringConstraints(strip_whitespace=True, to_upper=True)
_LowerConstraints = StringConstraints(strip_whitespace=True, to_lower=True)
_NoneValidator = BeforeValidator(_resolve_none)

UpperStr = Annotated[str, _UpperConstraints, _NoneValidator]
LowerStr = Annotated[str, _LowerConstraints, _NoneValidator]
EmailStr = Annotated[LowerStr, BeforeValidator(_fmt_email_str)]
IntStr = Annotated[str, BeforeValidator(_fmt_int_str)]

PathLike: TypeAlias = str | Path
AbsolutePath: TypeAlias = Path
FilePath: TypeAlias = Path
FolderPath: TypeAlias = Path
FileStr: TypeAlias = str
FolderStr: TypeAlias = str

ScalarType: TypeAlias = bool | float | str | int | None
SCALAR = (bool, float, str, int, type(None))
NUMERIC = (int, float)
