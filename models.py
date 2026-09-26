"""Shared Pydantic model helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import BaseModel as _BaseModel
from typing_extensions import Self

from .types import PathLike


class BaseModel(_BaseModel):
    """Pydantic model with file loading and normalized serialization helpers."""

    @classmethod
    def from_file(cls, file: PathLike) -> Self:
        """Create a model from a JSON or YAML file.

        Parameters
        ----------
        file : str or pathlib.Path
            JSON or YAML file containing model data.

        Returns
        -------
        Self
            Validated model instance.

        Raises
        ------
        ValueError
            If the file suffix is unsupported or its data is invalid.
        """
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
        """Serialize the model as formatted JSON.

        Returns
        -------
        str
            JSON representation of the model.
        """
        from .files import json_str

        return json_str(self.as_dict())

    def as_dict(self) -> dict[str, Any]:
        """Return normalized model fields as a dictionary.

        Returns
        -------
        dict[str, Any]
            Normalized field mapping.
        """
        from .text import normalize

        return normalize(self.model_dump())

    def keys(self) -> list[str]:
        """Return model field names.

        Returns
        -------
        list[str]
            Model field names.
        """
        return list(self.as_dict().keys())

    def values(self) -> list[Any]:
        """Return normalized model field values.

        Returns
        -------
        list[Any]
            Model field values.
        """
        return list(self.as_dict().values())

    def __hash__(self):
        return hash(id(self))
