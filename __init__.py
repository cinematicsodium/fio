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
    write_excel,
)
from .files import (
    CSV_FILE,
    HTML_FILE,
    JSON_FILE,
    MD_FILE,
    TSV_FILE,
    TXT_FILE,
    XLSX_FILE,
    YAML_FILE,
    jprint,
    json_str,
    move_files,
    read_json,
    read_lines,
    read_markdown,
    read_pdf,
    read_text,
    read_yaml,
    write_json,
    write_lines,
    write_markdown,
    write_text,
    write_yaml,
    yaml_str,
    yprint,
)
from .models import BaseModel
from .numbers import find_combinations, to_float, to_int
from .paths import fiopath, rpath, rposix, unique_path
from .regex import (
    extract_alnums,
    extract_alphas,
    extract_digits,
    extract_float,
    extract_words,
    find_email,
    to_snake_case,
)
from .richlib import Progress, Status, get_console, inspect, pp, pprint, print
from .sounds import play_notification
from .text import normalize, uuid_str

__all__ = [
    "CSV_FILE",
    "HTML_FILE",
    "JSON_FILE",
    "MD_FILE",
    "TSV_FILE",
    "TXT_FILE",
    "XLSX_FILE",
    "YAML_FILE",
    "BaseModel",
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
    "get_console",
    "ic",
    "inspect",
    "inspect_workbook",
    "jprint",
    "json_str",
    "move_files",
    "normalize",
    "play_notification",
    "pp",
    "pprint",
    "print",
    "read_csv",
    "read_excel",
    "read_json",
    "read_lines",
    "read_markdown",
    "read_pdf",
    "read_text",
    "read_yaml",
    "regex",
    "rpath",
    "rposix",
    "save_csv",
    "tabulate",
    "to_datetime",
    "to_float",
    "to_int",
    "to_snake_case",
    "types",
    "unique_path",
    "uuid_str",
    "write_excel",
    "write_json",
    "write_lines",
    "write_markdown",
    "write_text",
    "write_yaml",
    "yaml_str",
    "yprint",
]
