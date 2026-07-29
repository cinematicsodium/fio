import json
from pathlib import Path
from typing import Any

import yaml

from fio1.constants import fiopath
from fio1.typedefs import PathLike

from .formatting import to_json, to_yaml

TXT_FILE = fiopath.txt_file
JSON_FILE = fiopath.json_file
YAML_FILE = fiopath.yaml_file


def load(file: PathLike) -> str:
    return read_text(file)


def save(data: Any, file: PathLike) -> str:
    return write_text(data, file)


def read_text(file: PathLike = TXT_FILE) -> str:
    return Path(file).read_text(encoding="utf-8", errors="ignore")


def write_text(data: Any, file: PathLike = TXT_FILE) -> str:
    text = data if isinstance(data, str) else to_json(data)
    path = Path(file)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
    path.write_text(text, encoding="utf-8", errors="ignore")
    return text


def read_lines(
    file: PathLike = TXT_FILE,
    strip: bool = False,
    remove_empty: bool = False,
    unique: bool = False,
    sort_lines: bool = False,
) -> list[str]:
    text = read_text(file)
    lines: list[str] = []
    for line in text.splitlines():
        if strip:
            line = line.strip()
        if remove_empty and not line:
            continue
        if unique and lines.count(line):
            continue
        lines.append(line)
    if sort_lines:
        lines.sort()
    return lines


def save_lines(
    lines: list[Any],
    file: PathLike = TXT_FILE,
    remove_empty: bool = False,
    sort: bool = False,
) -> list[str]:
    strings = list(map(str, lines))
    if lines:
        if remove_empty:
            strings = [string for string in strings if string]
        if sort:
            strings.sort()
        text = "\n".join(strings)
        write_text(text, file)
    return strings


def load_json(file: PathLike = JSON_FILE) -> dict | list | None:
    return json.loads(read_text(file).strip())


def save_json(data: Any, file: PathLike = JSON_FILE) -> str:
    text = to_json(data)
    return write_text(text, file)


def load_yaml(file: PathLike = YAML_FILE) -> dict | list | None:
    text = read_text(file).strip()
    data = yaml.safe_load(text)
    return data


def save_yaml(data: Any, file: PathLike = YAML_FILE) -> dict | list | None:
    text = to_yaml(data)
    return write_text(text, file)
