from __future__ import annotations
from pathlib import Path
from typing import Any

from pydantic import BaseModel as _BaseModel
from typing_extensions import Self

from .types import PathLike


class BaseModel(_BaseModel):
    @classmethod
    def from_file(cls, file: PathLike) -> Self:
        from .files import load_json, load_yaml

        file_operations = {
            ".json": load_json,
            ".yaml": load_yaml,
        }
        path = Path(file)
        reader = file_operations.get(path.suffix.lower())
        if not reader:
            tmpl = f"File suffix must be either of {list(file_operations)!r}"
            raise ValueError(tmpl)
        data = reader(file)
        return cls.model_validate(data)

    def as_json(self) -> str:
        from .files import json_str

        return json_str(self.as_dict())

    def as_dict(self) -> dict:
        from .text import normalize

        return normalize(self.__dict__)

    def keys(self) -> list[str]:
        return list(self.as_dict().keys())

    def values(self) -> list[Any]:
        return list(self.as_dict().values())
