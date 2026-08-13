"""Normalize, sort, deduplicate, and identify values."""

from __future__ import annotations

import uuid
from collections.abc import Callable, Collection, Iterable, Mapping
from enum import Enum
from pathlib import Path
from typing import Any

from .paths import format_path, is_path
from .regex import RE_ALNUM
from .types import SCALAR, K, ScalarType, T_co, UpperStr

NAMESPACE = uuid.NAMESPACE_DNS


def normalize(obj: Any, sort_keys: bool = False) -> Any:
    """Convert an object to JSON- and YAML-friendly values.

    Parameters
    ----------
    obj : Any
        Object to normalize recursively.
    sort_keys : bool, default=False
        Accepted for serializer compatibility.

    Returns
    -------
    Any
        Normalized scalar, mapping, sequence, or string representation.
    """
    if isinstance(obj, Enum):
        return normalize(obj.value)
    if isinstance(obj, Path):
        return format_path(obj)
    if isinstance(obj, SCALAR):
        return clean_scalar(obj)
    if isinstance(obj, Mapping):
        return {key: normalize(value) for key, value in obj.items()}
    if isinstance(obj, Collection):
        return [normalize(item) for item in obj]
    return str(obj)


def clean_scalar(obj: ScalarType):
    """Format path-like strings while preserving other scalar values.

    Parameters
    ----------
    obj : bool, float, str, int, or None
        Scalar value to clean.

    Returns
    -------
    Any
        Formatted path string or the original scalar.
    """
    return format_path(obj) if isinstance(obj, str) and is_path(obj) else obj


def sort_dict(mapping: Mapping[K, Any]) -> dict[K, Any]:
    """Recursively sort a mapping and nested collections.

    Parameters
    ----------
    mapping : Mapping
        Mapping to sort.

    Returns
    -------
    dict
        Recursively sorted dictionary.
    """
    return {
        key: (
            sort_dict(value)
            if isinstance(value, Mapping)
            else (
                sort_items(value)
                if isinstance(value, Collection) and not isinstance(value, (str, bytes))
                else value
            )
        )
        for key, value in sorted(mapping.items())
    }


def sort_items(
    items: Iterable[T_co],
    *,
    key: Callable[[T_co], K] | None = None,
    reverse: bool = False,
) -> list[T_co]:
    """Sort items with a deterministic fallback for incomparable values.

    Parameters
    ----------
    items : Iterable[T]
        Values to sort.
    key : Callable or None, optional
        Optional function used to extract comparison keys.
    reverse : bool, default=False
        Whether to sort in descending order.

    Returns
    -------
    list[T]
        Sorted values.
    """
    values = list(items)
    try:
        return sorted(values, key=key, reverse=reverse)  # type: ignore
    except TypeError:
        return sorted(
            values,
            key=lambda item: (type(item).__name__, repr(item)),
            reverse=reverse,
        )


def uuid_str(value: Any, max_chars: int | None = None) -> UpperStr:
    """Create a deterministic uppercase identifier from a value.

    Parameters
    ----------
    value : Any
        Value used to generate a namespace UUID.
    max_chars : int or None, default=None
        Maximum number of alphanumeric characters to return.

    Returns
    -------
    str
        Deterministic uppercase identifier without punctuation.
    """
    uuid5 = uuid.uuid5(NAMESPACE, str(value))
    cleaned = "".join(RE_ALNUM.findall(str(uuid5))).upper()
    return (cleaned if max_chars is None else cleaned[:max_chars]).upper()


def unique(items: Iterable[T_co]) -> list[T_co]:
    """Return unique items, including unhashable values.

    Parameters
    ----------
    items : Iterable[T]
        Values to deduplicate.

    Returns
    -------
    list[T]
        Unique values.
    """
    try:
        result = set(items)
    except TypeError:
        result = {hash(repr(item)): item for item in items}.values()
    return list(result)


def sorted_unique(
    items: Iterable[T_co],
    *,
    key: Callable[[T_co], K] | None = None,
    reverse: bool = False,
) -> tuple[T_co, ...]:
    """Return unique items in sorted order.

    Parameters
    ----------
    items : Iterable[T]
        Values to deduplicate and sort.
    key : Callable or None, optional
        Optional function used to extract comparison keys.
    reverse : bool, default=False
        Whether to sort in descending order.

    Returns
    -------
    tuple[T, ...]
        Unique values in sorted order.
    """
    return tuple(sort_items(unique(items), key=key, reverse=reverse))
