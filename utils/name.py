from __future__ import annotations

from rich import print

from .basemodel import BaseModel
from .regex import RE_NAME, RE_NAME_LAST_FIRST_MIDDLE

_COMMA = ","


class NameData(BaseModel):
    full_name: str
    first_name: str = ""
    middle_name: str = ""
    last_name: str = ""

    @classmethod
    def default(cls, full_name: str = "") -> NameData:
        return cls(full_name)

    def update(self, data: dict[str, str]):
        for key, value in data.items():
            setattr(self, key, value)

    def is_valid(self):
        return self.first_name and self.last_name


def clean_name(name: str):
    return " ".join(map(str, RE_NAME.findall(name)))


def parse_name(name: str) -> NameData:
    cleaned = clean_name(name)
    if is_last_first(cleaned):
        return parse_last_first(cleaned)
    return parse_first_last(cleaned)


def is_last_first(name: str):
    single_comma = name.count(_COMMA) == 1
    valid_positions = 0 < name.index(_COMMA) < (len(name) - 1)
    return single_comma and valid_positions


def parse_last_first(name: str) -> NameData:
    data = NameData.default(name)
    result = RE_NAME_LAST_FIRST_MIDDLE.match(name)
    if result:
        data.update(result.groupdict())
    return check_name(data)


def parse_first_last(name: str) -> NameData | None:
    data = NameData(name)
    names = RE_NAME.findall(name)
    if len(names) > 1:
        data.first_name = names.pop(0)
        data.last_name = names.pop()
        if names:
            data.middle_name = " ".join(names)
    return check_name(data)


def check_name(data: NameData):
    if data.is_valid():
        return data
    raise ValueError(f"Invalid NameData: {data}")


def last_first(name: str):
    namedata = parse_name(name)
    return f"{namedata.last_name}, {namedata.first_name}"


if __name__ == "__main__":
    print(__file__)
    name = "John Franklin Roosevelt Alvarez-Gutierrez"
    data = parse_name(name)
    formatted = last_first(name)
    print(f"/n{name=}/n{data=}/n{formatted=}/n")
