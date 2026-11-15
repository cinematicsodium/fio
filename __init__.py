"""Convenience exports for file, text, date, and number utilities."""

from datetime import datetime
from pathlib import Path
from re import compile

from faker import Faker
from icecream import ic
from tabulate import tabulate

from . import regex, types
from .analysis import analyze_sets
from .dates import to_datetime
from .excel import (
    column_name_map,
    df_to_strings,
    inspect_workbook,
    read_csv,
    read_excel,
    save_csv,
    save_excel,
)
from .files import (
    CSV_FILE,
    JSON_FILE,
    TXT_FILE,
    YAML_FILE,
    hyperlink,
    jprint,
    json_str,
    load,
    load_json,
    load_lines,
    load_yaml,
    move_files,
    read_pdf,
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
from .paths import fiopath, format_path, is_path, to_path, unique_path
from .regex import (
    extract_alnums,
    extract_alphas,
    extract_digits,
    extract_float,
    extract_words,
    find_email,
    format_camel,
    to_snake_case,
)
from .richlib import Console, Progress, Status, get_console, inspect, pp, pprint, print
from .sounds import play_notification
from .text import normalize, uuid_str

__all__ = [
    "CSV_FILE",
    "JSON_FILE",
    "TXT_FILE",
    "YAML_FILE",
    "BaseModel",
    "Console",
    "Faker",
    "Path",
    "Progress",
    "Status",
    "analyze_sets",
    "column_name_map",
    "compile",
    "datetime",
    "df_to_strings",
    "extract_alnums",
    "extract_alphas",
    "extract_digits",
    "extract_float",
    "extract_words",
    "find_combinations",
    "find_email",
    "fiopath",
    "format_camel",
    "format_path",
    "get_console",
    "hyperlink",
    "ic",
    "inspect",
    "inspect_workbook",
    "is_path",
    "jprint",
    "json_str",
    "load",
    "load_json",
    "load_lines",
    "load_yaml",
    "move_files",
    "normalize",
    "play_notification",
    "pp",
    "pprint",
    "print",
    "read_csv",
    "read_excel",
    "read_pdf",
    "read_text",
    "regex",
    "save",
    "save_csv",
    "save_excel",
    "save_json",
    "save_lines",
    "save_yaml",
    "tabulate",
    "to_datetime",
    "to_float",
    "to_int",
    "to_path",
    "to_snake_case",
    "types",
    "unique_path",
    "uuid_str",
    "write_text",
    "yaml_str",
    "yprint",
]
