from typing import Any
from ..typedefs import LowerStr
from .patterns import (
    RE_ALNUM,
    RE_ALPHA,
    RE_CAMEL_CASE,
    RE_DIGITS,
    RE_EMAIL,
    RE_ORDINAL,
    RE_WORD,
    ErrorMode,
    RegexOp,
    resolve,
)


def _filter(items: list[Any]) -> list[str]:
    return [str(i) for i in items if i]


def extract_alnums(value: str) -> list[str]:
    return _filter(RE_ALNUM.findall(value))


def extract_alphas(value: str) -> list[str]:
    return _filter(RE_ALPHA.findall(value))


def extract_digits(value: str) -> list[str]:
    return _filter(RE_DIGITS.findall(value))


def extract_words(value: str) -> list[str]:
    return _filter(RE_WORD.findall(value))


def find_email(
    value: str,
    operation: RegexOp | str = "search",
    error_mode: ErrorMode | str = "strict",
    default: Any = None,
) -> LowerStr | None:
    match = resolve("RE_EMAIL", RE_EMAIL, value, operation, error_mode)
    return match or default


def format_camel(value: str) -> str:
    return RE_CAMEL_CASE.sub(r"\1 \2", value)


def clean_ordinals(value: str) -> str:
    return RE_ORDINAL.sub(r"\g<number>\g<indicator>", value)


def to_snake_case(value: Any) -> str:
    """Convert a value to snake_case."""
    string: str = str(value)
    camel: str = format_camel(string)
    alnums: list[str] = RE_ALNUM.findall(camel)
    filtered = [stripped for alnum in alnums if (stripped := alnum.strip())]
    snake_case: str = "_".join(filtered).lower()
    ordinals: str = clean_ordinals(snake_case)
    return ordinals
