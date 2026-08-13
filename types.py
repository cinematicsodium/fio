"""Shared runtime validators and type aliases."""

from pathlib import Path
from typing import Annotated, Any, TypeAlias, TypeVar

from pydantic import AfterValidator, BeforeValidator, StringConstraints

T = TypeVar("T", covariant=True)
K = TypeVar("K")


def _resolve_none(value: Any) -> Any:
    if value is None:
        return ""
    return value


def _fmt_int_str(value: Any) -> str:
    value = _resolve_none(value)
    if isinstance(value, str):
        return value
    try:
        return str(int(float(value)))
    except Exception:
        return value


def _fmt_name_str(value: Any) -> str:
    from .text import parse_name

    value = _resolve_none(value)
    parsed = parse_name(value)
    return str(parsed) if parsed.is_structured else value


def _fmt_email_str(value: Any):
    from .regex.transforms import find_email

    value = _resolve_none(value)
    return find_email(value, error_mode="ignore", default=str(value))


_UpperConstraints = StringConstraints(strip_whitespace=True, to_upper=True)
_LowerConstraints = StringConstraints(strip_whitespace=True, to_lower=True)
_NoneValidator = BeforeValidator(_resolve_none)

UpperStr = Annotated[str, _UpperConstraints, _NoneValidator]
LowerStr = Annotated[str, _LowerConstraints, _NoneValidator]
NameStr = Annotated[UpperStr, AfterValidator(_fmt_name_str)]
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
