"""Extract and normalize text with regular expressions."""

from typing import Any, Literal, overload

from ..types import LowerStr
from .patterns import (
    RE_ALNUM,
    RE_ALPHA,
    RE_CAMEL_CASE,
    RE_DIGITS,
    RE_EMAIL,
    RE_FLOAT_INT,
    RE_ORDINAL,
    RE_WORD,
    ErrorMode,
    RegexOp,
    _resolve,
)


@overload
def extract_alnums(
    value: str, joined: Literal[False] = False, *, sep: str = " "
) -> list[str]: ...


@overload
def extract_alnums(value: str, joined: Literal[True], *, sep: str = " ") -> str: ...


@overload
def extract_alnums(value: str, joined: bool, *, sep: str = " ") -> list[str] | str: ...


def extract_alnums(
    value: str, joined: bool = False, *, sep: str = " "
) -> list[str] | str:
    """Extract alphabetic and numeric runs."""
    items = RE_ALNUM.findall(value)
    return sep.join(items) if joined else items


@overload
def extract_alphas(
    value: str, joined: Literal[False] = False, *, sep: str = " "
) -> list[str]: ...


@overload
def extract_alphas(value: str, joined: Literal[True], *, sep: str = " ") -> str: ...


@overload
def extract_alphas(value: str, joined: bool, *, sep: str = " ") -> list[str] | str: ...


def extract_alphas(
    value: str, joined: bool = False, *, sep: str = " "
) -> list[str] | str:
    """Extract alphabetic runs."""
    items = RE_ALPHA.findall(value)
    return sep.join(items) if joined else items


@overload
def extract_digits(
    value: str, joined: Literal[False] = False, *, sep: str = " "
) -> list[str]: ...


@overload
def extract_digits(value: str, joined: Literal[True], *, sep: str = " ") -> str: ...


@overload
def extract_digits(value: str, joined: bool, *, sep: str = " ") -> list[str] | str: ...


def extract_digits(
    value: str, joined: bool = False, *, sep: str = " "
) -> list[str] | str:
    """Extract digit runs."""
    items = RE_DIGITS.findall(value)
    return sep.join(items) if joined else items


@overload
def extract_words(
    value: str, joined: Literal[False] = False, *, sep: str = " "
) -> list[str]: ...


@overload
def extract_words(value: str, joined: Literal[True], *, sep: str = " ") -> str: ...


@overload
def extract_words(value: str, joined: bool, *, sep: str = " ") -> list[str] | str: ...


def extract_words(
    value: str, joined: bool = False, *, sep: str = " "
) -> list[str] | str:
    """Extract word-character runs."""
    items = RE_WORD.findall(value)
    return sep.join(items) if joined else items


def extract_float(value: Any):
    """Convert a number or numeric text prefix to a float.

    Parameters
    ----------
    value : Any
        Value containing a number.

    Returns
    -------
    float or None
        Parsed numeric value, or None if parsing fails or the input compares
        equal to an empty string, True, False, or None (including 0 and 1).
    """
    if isinstance(value, bool) or value in ("", None):
        return None
    if isinstance(value, (float, int)):
        return float(value)
    m = RE_FLOAT_INT.match(str(value))
    if m:
        try:
            return float(m.group())  # type: ignore
        except ValueError:
            return None
    return None


def find_email(
    value: str,
    operation: RegexOp | str = "search",
    error_mode: ErrorMode | str = "strict",
    default: str | None = None,
) -> str | None:
    """Find an email address in text.

    Parameters
    ----------
    value : str
        Text to search.
    operation : {"match", "search", "iter"}, default="search"
        Regular-expression operation to perform.
    error_mode : {"strict", "ignore"}, default="strict"
        Whether a failed match raises an error or returns the default.
    default : str or None, default=None
        Value returned when no email is found and errors are ignored.

    Returns
    -------
    str or None
        Matched email address or the supplied default.

    Raises
    ------
    ValueError
        If no email is found in strict mode.
    """
    match = _resolve("RE_EMAIL", RE_EMAIL, value, operation, error_mode)
    return match or default


def _format_camel(value: str) -> str:
    """Insert spaces at camel-case boundaries.

    Parameters
    ----------
    value : str
        Text to format.

    Returns
    -------
    str
        Text with camel-case boundaries separated.
    """
    return RE_CAMEL_CASE.sub(r"\1 \2", value)


def clean_ordinals(value: str) -> str:
    """Remove underscores between numbers and ordinal indicators.

    Parameters
    ----------
    value : str
        Text containing ordinal values.

    Returns
    -------
    str
        Text with normalized ordinals.
    """
    return RE_ORDINAL.sub(r"\g<number>\g<indicator>", value)


def to_snake_case(value: Any) -> LowerStr:
    """Convert a value to snake case.

    Parameters
    ----------
    value : Any
        Value to convert.

    Returns
    -------
    str
        Lowercase, underscore-delimited text.
    """
    string: str = str(value)
    camel: str = _format_camel(string)
    words: list[str] = extract_words(camel)
    filtered = [stripped for word in words if (stripped := word.strip())]
    snake_case: str = "_".join(filtered).lower()
    ordinals: str = clean_ordinals(snake_case)
    return ordinals
