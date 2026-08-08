from __future__ import annotations

import uuid
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Collection, Iterable, Mapping

from pydantic import ConfigDict, field_validator

from .models import BaseModel
from .paths import format_path, is_path
from .regex import (
    RE_ALNUM,
    RE_ENCLOSED,
    RE_NAME,
    RE_NAME_COMMA_SEPARATED,
    RE_NAME_LAST_FIRST_MIDDLE,
)
from .types import K, SCALAR, T, ScalarType, UpperStr

NAMESPACE = uuid.NAMESPACE_DNS


class NameModel(BaseModel):
    model_config = ConfigDict(validate_assignment=True)
    full_name: UpperStr
    first_name: UpperStr = ""
    middle_name: UpperStr = ""
    last_name: UpperStr = ""

    @field_validator("middle_name", mode="before")
    @classmethod
    def strip_periods(cls, value: object) -> object:
        return value.replace(".", "") if isinstance(value, str) else value

    @property
    def is_structured(self):
        return (
            self.first_name
            and self.last_name
            and self.full_name.upper() != f"{self.first_name}.{self.last_name}".upper()
        )

    @property
    def alpha_key(self):
        return "".join(
            (
                char
                for char in (self.first_name + self.middle_name + self.last_name)
                if char.isalpha()
            )
        )

    def update(self, data: dict):
        for key, value in data.items():
            setattr(self, key, value)

    def __str__(self):
        if not self.is_structured:
            return self.full_name
        middle = f" {self.middle_name}" if self.middle_name else ""
        return f"{self.last_name}, {self.first_name}{middle}"


def clean_name(name: str):
    return RE_ENCLOSED.sub("", " ".join(map(str, RE_NAME.findall(name))))


def parse_name(name: str) -> NameModel:
    cleaned = clean_name(name)
    if is_last_first(cleaned):
        return parse_last_first(cleaned)
    return parse_first_last(cleaned)


def is_last_first(name: str):
    return bool(RE_NAME_COMMA_SEPARATED.search(name))


def parse_last_first(name: str) -> NameModel:
    namedata = NameModel(full_name=name)
    match = RE_NAME_LAST_FIRST_MIDDLE.match(name)
    if match:
        namedata.update(match.groupdict())
    return namedata


def parse_first_last(name: str) -> NameModel:
    namedata = NameModel(full_name=name)
    names = RE_NAME.findall(name)
    if len(names) > 1:
        namedata.first_name = names.pop(0)
        namedata.last_name = names.pop()
        if names:
            namedata.middle_name = " ".join(names).replace(".", "")
    return namedata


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
