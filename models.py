"""Shared Pydantic model helpers."""

from __future__ import annotations

from collections.abc import Callable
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
        from .files import read_json, read_yaml

        file_operations: dict[str, Callable[[PathLike], object]] = {
            ".json": read_json,
            ".yaml": read_yaml,
        }
        path = Path(file)
        reader = file_operations.get(path.suffix.lower())
        if not reader:
            tmpl = f"File suffix must be either of {list(file_operations)!r}"
            raise ValueError(tmpl)
        data = reader(file)
        return cls.model_validate(data)

    def to_json(self) -> str:
        """Serialize the model as formatted JSON.

        Returns
        -------
        str
            JSON representation of the model.
        """
        from .files import json_str

        return json_str(self.to_dict(), normalize_data=False)

    def to_dict(self) -> dict[str, Any]:
        """Return model fields as a dictionary.

        Returns
        -------
        dict[str, Any]
            Field mapping.
        """
        return self.model_dump()
