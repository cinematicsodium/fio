import rich
from icecream import ic as _ic

from . import regex, types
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
from .text import (
    clean_name,
    normalize,
    parse_first_last,
    parse_last_first,
    parse_name,
    sorted_unique,
    uuid_str,
)

ic = _ic
inspect = rich.inspect
rprint = rich.print
__all__ = [
    "clean_name",
    "extract_alnums",
    "extract_alphas",
    "extract_digits",
    "extract_words",
    "find_combinations",
    "BaseModel",
    "find_datetime",
    "find_email",
    "format_camel",
    "format_path",
    "ic",
    "inspect",
    "is_path",
    "jprint",
    "JSON_FILE",
    "json_str",
    "load_json",
    "load_records",
    "load_yaml",
    "load",
    "normalize",
    "now",
    "parse_first_last",
    "parse_last_first",
    "parse_name",
    "pp",
    "pprint",
    "load_lines",
    "read_text",
    "regex",
    "rprint",
    "save_json",
    "save_lines",
    "save_yaml",
    "save",
    "sorted_unique",
    "to_datetime",
    "to_float",
    "to_int",
    "to_path",
    "to_snake_case",
    "TXT_FILE",
    "types",
    "uuid_str",
    "write_text",
    "YAML_FILE",
    "yaml_str",
    "yprint",
]
