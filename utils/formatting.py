import json
from enum import Enum
from pathlib import Path
from string import whitespace
from typing import Any, Collection, Mapping

import yaml
from rich import print as rprint

from fio1.typedefs import SCALAR, ScalarType

from .path import format_path, is_path
from .regex import RE_ALNUM, RE_CAMEL_CASE, RE_ORDINAL, RE_WORD


def extract_alnums(value: str) -> list[str]:
    return RE_ALNUM.findall(value)


def extract_words(value: str) -> list[str]:
    return RE_WORD.findall(value)


def split_camel(value: str) -> str:
    return RE_CAMEL_CASE.sub(r"\1 \2", value)


def clean_ordinals(value: str) -> str:
    return RE_ORDINAL.sub(r"\g<number>\g<indicator>", value)


def to_snake_case(value: Any) -> str:
    """Convert a value to snake_case."""
    string: str = str(value)
    camel: str = split_camel(string)
    alnums: list[str] = RE_ALNUM.findall(camel)
    filtered = [stripped for alnum in alnums if (stripped := alnum.strip())]
    snake_case: str = "_".join(filtered).lower()
    ordinals: str = clean_ordinals(snake_case)
    return ordinals


def clean_scalar(obj: ScalarType):
    if not isinstance(obj, str):
        return obj
    if is_path(obj):
        return format_path(obj)
    return obj


def format_scalar(obj: ScalarType):
    fmt = clean_scalar(obj)
    if not isinstance(fmt, str):
        return str(fmt)
    if fmt not in whitespace:
        return f"'{fmt}'"
    return fmt


def normalize(obj: Any, sort_keys: bool = False) -> Any:
    if isinstance(obj, SCALAR):
        return clean_scalar(obj)
    if isinstance(obj, Path):
        return format_path(obj)
    if isinstance(obj, Enum):
        return obj.value
    _n = normalize
    if isinstance(obj, Mapping):
        normalized = {_n(key): _n(value, sort_keys) for key, value in obj.items()}
        return _sort_items(normalized, sort_keys)
    if isinstance(obj, Collection):
        normalized = [_n(i, sort_keys) for i in obj]
        return _sort_items(normalized, sort_keys)
    return str(obj)


def _sort_items(items: Mapping | Collection, sort_keys: bool = False):
    if not sort_keys:
        return items
    if isinstance(items, Mapping):
        return dict(sorted(items.items(), key=lambda item: str(item[0])))
    if isinstance(items, Collection):
        return sorted(items, key=lambda item: str(item))
    raise TypeError(f"Unsupported type for sorting: {type(items).__name__}")


def to_json(obj: Any, sort_keys: bool = False):
    normalized = normalize(obj, sort_keys=sort_keys)
    json_str = json.dumps(
        normalized,
        ensure_ascii=False,
        indent=4,
        default=str,
    )
    return json_str


def to_yaml(obj: Any, sort_keys: bool = False) -> str:
    normalized = normalize(obj, sort_keys=sort_keys)
    yaml_str = yaml.safe_dump(
        normalized,
        indent=4,
        allow_unicode=True,
    )
    return yaml_str


def pprint(*args: Any, sep=", ", **kwargs: Any):
    args = list(args) + [{key: to_json(value)} for key, value in kwargs.items()]
    try:
        rprint(*args, sep=sep)
    except Exception:
        print(*args, sep=sep)


def pp(*args: Any, sep=", ", **kwargs):
    pprint(*args, sep=sep, **kwargs)
