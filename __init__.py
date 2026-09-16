"""Convenience exports for file, text, date, and number utilities."""

from faker import Faker
from icecream import ic as ic
from rich import inspect as inspect
from rich import print as print
from rich.console import Console
from rich.status import Status

from . import regex as regex
from . import types as types
from .dates import find_datetime as find_datetime
from .dates import now as now
from .dates import to_datetime as to_datetime
from .excel import read_excel as read_excel
from .files import CSV_FILE as CSV_FILE
from .files import JSON_FILE as JSON_FILE
from .files import TXT_FILE as TXT_FILE
from .files import YAML_FILE as YAML_FILE
from .files import jprint as jprint
from .files import json_str as json_str
from .files import load as load
from .files import load_json as load_json
from .files import load_lines as load_lines
from .files import load_yaml as load_yaml
from .files import move_files as move_files
from .files import pp as pp
from .files import pprint as pprint
from .files import read_csv as read_csv
from .files import read_pdf as read_pdf
from .files import read_text as read_text
from .files import save as save
from .files import save_json as save_json
from .files import save_lines as save_lines
from .files import save_yaml as save_yaml
from .files import write_csv as write_csv
from .files import write_text as write_text
from .files import yaml_str as yaml_str
from .files import yprint as yprint
from .models import BaseModel as BaseModel
from .numbers import find_combinations as find_combinations
from .numbers import to_float as to_float
from .numbers import to_int as to_int
from .paths import fiopath as fiopath
from .paths import format_path as format_path
from .paths import is_path as is_path
from .paths import to_path as to_path
from .paths import unique_path as unique_path
from .regex import extract_alnums as extract_alnums
from .regex import extract_alphas as extract_alphas
from .regex import extract_digits as extract_digits
from .regex import extract_float as extract_float
from .regex import extract_words as extract_words
from .regex import find_email as find_email
from .regex import format_camel as format_camel
from .regex import to_snake_case as to_snake_case
from .sounds import play_notification as play_notification
from .text import normalize as normalize
from .text import sorted_unique as sorted_unique
from .text import uuid_str as uuid_str

__all__ = [
    "CSV_FILE",
    "JSON_FILE",
    "TXT_FILE",
    "YAML_FILE",
    "BaseModel",
    "Console",
    "Faker",
    "Status",
    "extract_alnums",
    "extract_alphas",
    "extract_digits",
    "extract_words",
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
    "load_yaml",
    "move_files",
    "normalize",
    "now",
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
    "unique_path",
    "uuid_str",
    "write_csv",
    "write_text",
    "yaml_str",
    "yprint",
]
