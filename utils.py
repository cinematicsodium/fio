import json
from pathlib import Path
from typing import Any, Iterable


class DataSerializer:
    @property
    def scalar_types(self) -> tuple[type, ...]:
        return (str, int, float, bool, type(None))

    def normalize(self, obj: object) -> dict | list | str | int | float | bool | None:
        if isinstance(obj, self.scalar_types):
            return obj
        if isinstance(obj, dict):
            return {key: self.normalize(value) for key, value in obj.items()}
        if isinstance(obj, Iterable):
            return [self.normalize(item) for item in obj]
        return str(obj)

    def validate(self, data: object) -> None:
        if not isinstance(data, (dict, list)):
            raise ValueError("Data must be a dictionary or a list.")

    def serialize(
        self, data: dict | list, sort_keys: bool = False, validate: bool = True
    ) -> str:
        if not data:
            return ""
        if validate:
            self.validate(data)
        normalized = self.normalize(data)
        return json.dumps(normalized, ensure_ascii=False, indent=4, sort_keys=sort_keys)


serializer = DataSerializer()


def normalize_data(obj: object) -> dict | list | str | int | float | bool | None:
    return serializer.normalize(obj)


def validate_data(data: object) -> None:
    serializer.validate(data)


def serialize_data(data: dict | list, sort_keys: bool = False) -> str:
    return serializer.serialize(data, sort_keys=sort_keys)


def jsonify(data: Any, sort_keys: bool = False) -> str:
    return serializer.serialize(data, sort_keys=sort_keys, validate=False)


def ensure_unique_path(path: Path):
    safe_path = ensure_safe_path(path)
    if not safe_path.exists():
        return safe_path

    base = safe_path.stem
    suffix = safe_path.suffix
    parent = safe_path.parent

    for counter in range(1, 1000):
        new_name = f"{base} [{counter:03d}]{suffix}"
        new_path = parent / new_name
        if not new_path.exists():
            return new_path
    raise FileExistsError(
        f"Could not find a unique name for {safe_path} after 999 attempts."
    )


def ensure_safe_path(path: Path):
    name = path.name
    invalid_chars = set(r'\/:*?"<>|')
    overlap = set(name) & invalid_chars
    if not overlap:
        return path
    for char in overlap:
        name = name.replace(char, " ")
    return path.with_name(" ".join(name.split()))
