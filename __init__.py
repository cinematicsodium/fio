"""Convenience exports for file, text, date, and number utilities."""

import rich
from faker import Faker
from icecream import ic as _ic

from . import regex, types
from .constants import fiopath
from .dates import find_datetime, now, to_datetime
from .excel import load_records
from .files import (
    JSON_FILE,
    TXT_FILE,
    YAML_FILE,
    jprint,
    json_str,
    load,
    load_json,
    load_lines,
    load_yaml,
    pp,
    pprint,
    read_text,
    save,
    save_json,
    save_lines,
    save_yaml,
    write_text,
    yaml_str,
    yprint,
)
from .models import BaseModel
from .numbers import find_combinations, to_float, to_int
from .paths import format_path, is_path, to_path
from .regex import (
    extract_alnums,
    extract_alphas,
    extract_digits,
    extract_words,
    find_email,
    format_camel,
    to_snake_case,
)
from .text import normalize, sorted_unique, uuid_str

ic = _ic
inspect = rich.inspect
rprint = rich.print
random = fake = Faker()
__all__ = [
    "JSON_FILE",
    "TXT_FILE",
    "YAML_FILE",
    "BaseModel",
    "extract_alnums",
    "extract_alphas",
    "extract_digits",
    "extract_words",
    "fake",
    "find_combinations",
    "find_datetime",
    "find_email",
    "fiopath",
    "format_camel",
    "format_path",
    "ic",
    "inspect",
    "is_path",
    "jprint",
    "json_str",
    "load",
    "load_json",
    "load_lines",
    "load_records",
    "load_yaml",
    "normalize",
    "now",
    "pp",
    "pprint",
    "random",
    "read_text",
    "regex",
    "rprint",
    "save",
    "save_json",
    "save_lines",
    "save_yaml",
    "sorted_unique",
    "to_datetime",
    "to_float",
    "to_int",
    "to_path",
    "to_snake_case",
    "types",
    "uuid_str",
    "write_text",
    "yaml_str",
    "yprint",
]
