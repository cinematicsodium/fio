"""Format JSON and YAML for text output and console display."""

import json
from collections.abc import Callable
from typing import Any

import yaml

from ..richlib import print
from ..text import normalize
from ..types import SCALAR


class FallbackDumper(yaml.SafeDumper):
    def represent_undefined(self, data):
        return self.represent_scalar(
            "tag:yaml.org,2002:str",
            str(data),
        )


def json_str(data: Any, sort_keys: bool = False, normalize_data: bool = True) -> str:
    """Serialize an object as formatted JSON.

    Parameters
    ----------
    data : Any
        Data to serialize.
    sort_keys : bool, default=False
        Whether to sort mapping keys.
    normalize_data : bool, default=True
        Whether to normalize the data before serialization.

    Returns
    -------
    str
        Formatted JSON text.
    """
    normalized = normalize(data, sort_keys=sort_keys) if normalize_data else data
    return json.dumps(
        normalized, ensure_ascii=False, indent=4, default=str, sort_keys=sort_keys
    )


def yaml_str(data: Any, sort_keys: bool = False, normalize_data: bool = True) -> str:
    """Serialize an object as formatted YAML.

    Parameters
    ----------
    data : Any
        Data to serialize.
    sort_keys : bool, default=False
        Whether to sort mapping keys.
    normalize_data : bool, default=True
        Whether to normalize the data before serialization.

    Returns
    -------
    str
        Formatted YAML text.
    """
    normalized = normalize(data, sort_keys=sort_keys) if normalize_data else data

    text = yaml.dump(
        normalized,
        indent=4,
        allow_unicode=True,
        sort_keys=sort_keys,
        Dumper=FallbackDumper,
    )
    return text


def _to_str(obj: Any, func: Callable[[Any], str]) -> str:
    """Format a value with a fallback string conversion.

    Parameters
    ----------
    obj : Any
        Value to format.
    func : collections.abc.Callable[[Any], str]
        Formatter to apply to non-scalar values.

    Returns
    -------
    str
        Formatted or fallback string.
    """
    if isinstance(obj, SCALAR):
        return str(obj)
    try:
        return func(obj)
    except (TypeError, ValueError):
        return str(obj)


def jprint(*objs: Any) -> None:
    """Print an object as JSON when possible.

    Parameters
    ----------
    *objs : Any
        Objects to print.
    """
    fmt = lambda x: json_str(x, normalize_data=False)
    print(*(_to_str(obj, fmt) for obj in objs))


def yprint(*objs: Any) -> None:
    """Print an object as YAML when possible.

    Parameters
    ----------
    *objs : Any
        Objects to print.
    """
    fmt = lambda x: yaml_str(x, normalize_data=False)
    print(*(_to_str(obj, fmt) for obj in objs))
