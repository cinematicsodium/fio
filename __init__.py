"""Convenience exports for file, text, date, and number utilities."""

from datetime import datetime
from pathlib import Path

from faker import Faker
from icecream import ic
from rich import inspect, print
from rich.console import Console
from rich.progress import Progress
from rich.status import Status
from tabulate import tabulate

from . import regex, types
from .analysis import analyze_sets
from .dates import find_datetime, now, to_datetime
from .excel import inspect_workbook, read_excel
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
    pp,
    pprint,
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
from .sounds import play_notification
from .text import normalize, sorted_unique, uuid_str

__all__ = [
    "CSV_FILE",
    "JSON_FILE",
    "TXT_FILE",
    "YAML_FILE",
    "BaseModel",
    "Console",
    "Faker",
    "Progress",
    "Status",
    "datetime",
    "analyze_sets",
    "extract_alnums",
    "extract_alphas",
    "extract_digits",
    "extract_float",
    "extract_words",
    "find_combinations",
    "find_datetime",
    "find_email",
    "fiopath",
    "format_camel",
    "format_path",
    "ic",
    "inspect",
    "inspect_workbook",
    "is_path",
    "hyperlink",
    "jprint",
    "json_str",
    "load",
    "load_json",
    "load_lines",
    "load_yaml",
    "move_files",
    "normalize",
    "now",
    "Path",
    "play_notification",
    "pp",
    "pprint",
    "print",
    "read_excel",
    "read_pdf",
    "read_text",
    "regex",
    "save",
    "save_json",
    "save_lines",
    "save_yaml",
    "sorted_unique",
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
