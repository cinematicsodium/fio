from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import BaseModel as _BaseModel
from typing_extensions import Self

from fio1.typedefs import PathLike

from .files import load_json, load_yaml, save_json, save_yaml
from .formatting import normalize, to_json

FILE_OPERATIONS = {
    ".json": (load_json, save_json),
    ".yaml": (load_yaml, save_yaml),
}


class BaseModel(_BaseModel):
    @classmethod
    def from_file(cls, file: PathLike) -> Self:
        path = Path(file)
        reader = FILE_OPERATIONS.get(path.suffix.lower(), (None,))[0]
        if not reader:
            tmpl = f"File suffix must be either of {list(FILE_OPERATIONS)!r}"
            raise ValueError(tmpl)
        data = reader(file)
        return cls.model_validate(data)

    def as_json(self) -> str:
        self.model_validate()
        return to_json(self.as_dict())

    def as_dict(self) -> dict:
        return normalize(self.model_dump())

    def keys(self) -> list[str]:
        return list(self.as_dict().keys())

    def values(self) -> list[Any]:
        return list(self.as_dict().values())
