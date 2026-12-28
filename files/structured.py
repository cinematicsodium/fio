"""Read and write JSON and YAML files."""

import json
from typing import Any, TypeVar, cast, overload

import yaml

from ..paths import JSON_FILE, YAML_FILE
from ..types import PathLike
from .serialization import json_str, yaml_str
from .text import read_text, write_text

_T = TypeVar("_T")


@overload
def read_json(
    file: PathLike = JSON_FILE, *, type_hint: None = None
) -> dict[Any, Any] | list[Any]: ...


@overload
def read_json(file: PathLike = JSON_FILE, *, type_hint: type[_T]) -> _T: ...


def read_json(
    file: PathLike = JSON_FILE, *, type_hint: type[_T] | None = None
) -> _T | dict[Any, Any] | list[Any]:
    """Load JSON data from a file.

    Parameters
    ----------
    file : str or pathlib.Path, optional
        JSON file to read.
    type_hint : type, optional
        Return type for static checking only. No validation or conversion occurs.

    Returns
    -------
    object
        Decoded JSON value.
    """
    data = json.loads(read_text(file).strip())
    return cast(_T, data) if type_hint is not None else data


def write_json(
    data: Any,
    file: PathLike = JSON_FILE,
    sort_keys: bool = False,
    normalize_data: bool = True,
) -> str:
    """Serialize data to a JSON file.

    Parameters
    ----------
    data : Any
        Data to serialize.
    file : str or pathlib.Path, optional
        Destination JSON file.
    sort_keys : bool, default=False
        Whether to sort mapping keys.
    normalize_data : bool, default=True
        Whether to normalize the data before serialization.

    Returns
    -------
    str
        JSON text written to the file.
    """
    text = json_str(data, sort_keys=sort_keys, normalize_data=normalize_data)
    return write_text(text, file)


@overload
def read_yaml(
    file: PathLike = YAML_FILE, *, type_hint: None = None
) -> dict | list | None: ...


@overload
def read_yaml(file: PathLike = YAML_FILE, *, type_hint: type[_T]) -> _T: ...


def read_yaml(
    file: PathLike = YAML_FILE, *, type_hint: type[_T] | None = None
) -> _T | dict | list | None:
    """Load YAML data from a file.

    Parameters
    ----------
    file : str or pathlib.Path, optional
        YAML file to read.
    type_hint : type, optional
        Return type for static checking only. No validation or conversion occurs.

    Returns
    -------
    object
        Decoded YAML value.
    """
    data = yaml.safe_load(read_text(file).strip())
    return cast(_T, data) if type_hint is not None else data


def write_yaml(
    data: Any,
    file: PathLike = YAML_FILE,
    sort_keys: bool = False,
    normalize_data: bool = True,
) -> str:
    """Serialize data to a YAML file.

    Parameters
    ----------
    data : Any
        Data to serialize.
    file : str or pathlib.Path, optional
        Destination YAML file.
    sort_keys : bool, default=False
        Whether to sort mapping keys.
    normalize_data : bool, default=True
        Whether to normalize the data before serialization.

    Returns
    -------
    str
        YAML text written to the file.
    """
    text = yaml_str(data, sort_keys=sort_keys, normalize_data=normalize_data)
    return write_text(text, file)
