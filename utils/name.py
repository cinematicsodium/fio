from __future__ import annotations
from pydantic import ConfigDict, field_validator
from .basemodel import BaseModel
from .regex import (
    RE_ENCLOSED,
    RE_NAME,
    RE_NAME_COMMA_SEPARATED,
    RE_NAME_LAST_FIRST_MIDDLE,
)
from .typedefs import UpperStr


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
