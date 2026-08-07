import json
from pathlib import Path
from typing import Any, Iterable
import yaml
from ..constants import fiopath
from .tools import json_str, yaml_str
from .typedefs import PathLike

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
    text = data if isinstance(data, str) else json_str(data)
    path = Path(file)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
    path.write_text(text, encoding="utf-8", errors="ignore")
    return text


def load_lines(
    file: PathLike = TXT_FILE,
    *,
    strip: bool = False,
    remove_empty: bool = False,
    unique: bool = False,
    sort: bool = False,
    all: bool = False,
) -> list[str]:
    if all:
        strip, remove_empty, unique, sort = True, True, True, True
    text = read_text(file)
    lines: list[str] = []
    seen: set[str] = set()
    for line in text.splitlines():
        if strip:
            line = line.strip()
        if remove_empty and not line:
            continue
        if unique:
            if line in seen:
                continue
            seen.add(line)
        lines.append(line)
    if sort:
        lines.sort()
    return lines


def save_lines(
    lines: Iterable[Any],
    file: PathLike = TXT_FILE,
    remove_empty: bool = False,
    sort: bool = False,
) -> list[str]:
    strings = list(map(str, lines))
    if remove_empty:
        strings = [string for string in strings if string]
    if sort:
        strings.sort()
    if strings:
        text = "\n".join(strings)
        write_text(text, file)
    return strings


def load_json(file: PathLike = JSON_FILE) -> dict[Any, Any] | list[Any] | None:
    return json.loads(read_text(file).strip())


def save_json(data: Any, file: PathLike = JSON_FILE, sort_keys=False) -> str:
    text = json_str(data, sort_keys=sort_keys)
    return write_text(text, file)


def load_yaml(file: PathLike = YAML_FILE) -> dict | list | None:
    text = read_text(file).strip()
    data = yaml.safe_load(text)
    return data


def save_yaml(data: Any, file: PathLike = YAML_FILE, sort_keys=False) -> str:
    text = yaml_str(data, sort_keys=sort_keys)
    return write_text(text, file)
