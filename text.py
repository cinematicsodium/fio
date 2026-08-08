from __future__ import annotations

import uuid
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Collection, Iterable, Mapping

from .paths import format_path, is_path
from .regex import RE_ALNUM
from .types import SCALAR, K, ScalarType, T, UpperStr

NAMESPACE = uuid.NAMESPACE_DNS


def normalize(obj: Any, sort_keys: bool = False) -> Any:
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
    return format_path(obj) if isinstance(obj, str) and is_path(obj) else obj


def sort_dict(mapping: Mapping[K, Any]) -> dict[K, Any]:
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
    items: Iterable[T],
    *,
    key: Callable[[T], K] | None = None,
    reverse: bool = False,
) -> list[T]:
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
    uuid5 = uuid.uuid5(NAMESPACE, str(value))
    cleaned = "".join(RE_ALNUM.findall(str(uuid5))).upper()
    return (cleaned if max_chars is None else cleaned[:max_chars]).upper()


def unique(items: Iterable[T]) -> list[T]:
    try:
        result = set(items)
    except Exception:
        result = {hash(repr(item)): item for item in items}.values()
    return list(result)


def sorted_unique(
    items: Iterable[T],
    *,
    key: Callable[[T], K] | None = None,
    reverse: bool = False,
) -> tuple[T, ...]:
    return tuple(sort_items(unique(items), key=key, reverse=reverse))
