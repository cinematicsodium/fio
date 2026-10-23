"""Normalize, sort, deduplicate, and identify values."""

from __future__ import annotations

import uuid
from collections.abc import Collection, Iterable, Mapping
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, TypeVar

from .paths import format_path, is_path
from .regex import extract_alnums
from .types import SCALAR, ScalarType, UpperStr

K = TypeVar("K")
V = TypeVar("V")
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
        return obj.value
    if isinstance(obj, Path):
        return format_path(obj)
    if isinstance(obj, SCALAR):
        return clean_scalar(obj)
    if isinstance(obj, Mapping):
        items = sorted(obj.items() if sort_keys else obj.items())
        return {key: normalize(value) for key, value in items}
    if isinstance(obj, Collection):
        items = [normalize(item) for item in obj]
        if sort_keys:
            for key in (lambda x: x, lambda x: str(x)):
                try:
                    items.sort(key=key)
                except Exception:
                    continue
        return items
    if hasattr(obj, "isoformat") and callable(obj.isoformat):
        iso_value = obj.isoformat()
        try:
            return datetime.fromisoformat(iso_value).isoformat()  # type: ignore
        except (TypeError, ValueError):
            return iso_value
    return str(obj)


def clean_scalar(obj: ScalarType) -> ScalarType:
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


def sort_dict(
    mapping: Mapping[K, V],
    *,
    sort_values: bool = True,
) -> dict[K, Any]:
    """Recursively sort a mapping and its nested collections.

    Sort mapping keys in ascending order. Optionally sort the elements of
    Collection objects. Preserve lists and tuples, but convert sets and
    frozensets to lists.

    Parameters
    ----------
    mapping : Mapping[K, V]
        Mapping to sort recursively.
    sort_values : bool, default=True
        If True, sort the elements of nested collections.
        If False, preserve the order of lists and tuples.

    Returns
    -------
    dict[K, Any]
        New dictionary with sorted keys and recursively processed values.

    Raises
    ------
    TypeError
        If mapping keys or collection elements cannot be compared.

    Notes
    -----
    The function does not modify the input mapping or its collections.
    Collection objects are converted to lists because they do not
    preserve a sorted order. Their elements are always sorted when
    ``sort_values`` is True.

    Examples
    --------
    >>> data = {"z": [3, 1, 2], "a": {"y": [5, 4], "x": (9, 7)}}
    >>> sort_dict(data)
    {'a': {'x': [7, 9], 'y': [4, 5]}, 'z': [1, 2, 3]}

    >>> sort_dict(data, sort_values=False)
    {'a': {'x': [9, 7], 'y': [5, 4]}, 'z': [3, 1, 2]}
    """

    def sort_item(value: Any) -> Any:
        if isinstance(value, SCALAR):
            return value
        if isinstance(value, Mapping):
            return {key: sort_item(item) for key, item in sorted(value.items())}
        if isinstance(value, Collection):
            items = [sort_item(item) for item in list(value)]
            if sort_values:
                try:
                    items.sort()
                except Exception:
                    items.sort(key=lambda x: str(x))
            return items

        return value

    return {key: sort_item(value) for key, value in sorted(mapping.items())}


def uuid_str(value: Any = None) -> UpperStr:
    """Generate an uppercase alphanumeric UUID string.

    Generate a random UUID4 if `value` is None. Otherwise, generate a
    deterministic UUID5 from the specified value and `NAMESPACE`.
    Convert iterable values, except strings and bytes, to a string by
    concatenating their elements.

    Parameters
    ----------
    value : Any, optional
        Value used to generate a UUID5. If None, generate a random UUID4.
        The default is None.

    Returns
    -------
    UpperStr
        Uppercase UUID string with all non-alphanumeric characters removed.

    Notes
    -----
    UUID4 values are random and typically differ between calls.
    UUID5 values are deterministic for the same namespace and input string.
    The output contains 32 uppercase hexadecimal characters without hyphens.

    Examples
    --------
    >>> result = uuid_str()
    >>> len(result)
    32

    >>> uuid_str("example") == uuid_str("example")
    True

    >>> uuid_str(["a", "b", "c"]) == uuid_str("abc")
    True
    """

    def clean(val: Any) -> UpperStr:
        return extract_alnums(str(val), out=str, sep="").upper()

    if value is None:
        return clean(uuid.uuid4())

    if isinstance(value, Iterable):
        value = value if isinstance(value, (str, bytes)) else "".join(map(str, value))

    return clean(uuid.uuid5(NAMESPACE, str(value)))
