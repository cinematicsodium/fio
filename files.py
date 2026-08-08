import json
import shutil
from pathlib import Path
from pprint import pprint as _pprint
from typing import Any, Callable, Iterable

import yaml
from rich import print, prompt

from .constants import fiopath
from .models import BaseModel
from .text import normalize
from .types import SCALAR, PathLike

TXT_FILE = fiopath.txt_file
JSON_FILE = fiopath.json_file
YAML_FILE = fiopath.yaml_file
DRY_RUN = True
SOURCE_DIR: Path | str = Path()
DEST_DIR: Path | str = "fio"
TARGET_SUFFIXES = {".py"}


class TransferResults(BaseModel):
    total: int = 0
    skipped: int = 0
    moved: int = 0
    errors: int = 0


def json_str(obj: Any, sort_keys: bool = False):
    normalized = normalize(obj, sort_keys=sort_keys)
    return json.dumps(
        normalized, ensure_ascii=False, indent=4, default=str, sort_keys=sort_keys
    )


def yaml_str(obj: Any, sort_keys: bool = False) -> str:
    normalized = normalize(obj, sort_keys=sort_keys)
    return yaml.safe_dump(normalized, indent=4, allow_unicode=True, sort_keys=sort_keys)


def _fmt_str(obj: Any, func: Callable[[Any], str]) -> str:
    if isinstance(obj, SCALAR):
        return str(obj)
    try:
        return func(obj)
    except (TypeError, ValueError):
        return str(obj)


def pprint(*objs: Any, sort_keys: bool = False):
    for obj in objs:
        _pprint(obj, indent=4, sort_dicts=sort_keys)


def pp(*objs: Any, sort_keys: bool = False):
    pprint(*objs, sort_keys=sort_keys)


def jprint(obj: Any) -> None:
    print(_fmt_str(obj, json_str))


def yprint(obj: Any) -> None:
    print(_fmt_str(obj, yaml_str))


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


def confirm():
    if DRY_RUN:
        return True
    return prompt.Confirm.ask(f"{DRY_RUN=}. Continue?")


def validate_dirs(src_dir: PathLike, dest_dir: PathLike):
    src_dir = Path(src_dir).absolute()
    dest_dir = Path(dest_dir).absolute()
    if src_dir == dest_dir:
        raise ValueError(
            f"Source and destination directories must be different: {src_dir}"
        )
    if not src_dir.is_dir():
        raise NotADirectoryError(
            f"Source directory does not exist or is not a directory: {src_dir}"
        )
    if not dest_dir.exists():
        try:
            dest_dir.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            raise OSError(
                f"Could not create destination directory {dest_dir}: {exc}"
            ) from exc
    elif not dest_dir.is_dir():
        raise NotADirectoryError(
            f"Destination path exists but is not a directory: {dest_dir}"
        )
    return src_dir, dest_dir


def validate_suffixes(target_suffixes: Iterable[str]):
    suffixes = [str(sfx).lower() for sfx in target_suffixes if sfx]
    if not suffixes:
        raise ValueError("At least one non-empty target file suffix must be provided.")
    return suffixes


def find_files(src_dir: Path, target_suffixes: Iterable[str]):
    suffixes = validate_suffixes(target_suffixes)
    files = [
        file
        for file in src_dir.rglob("*.*")
        if file.is_file() and file.suffix.lower() in suffixes
    ]
    if not files:
        raise FileNotFoundError(
            f"No files with suffixes {suffixes!r} were found in {src_dir}."
        )
    return files


def valid_file(file: Path):
    text = str(file)
    return "__" not in text and "pycache" not in text


def _move(file: Path, dest: Path):
    try:
        if DRY_RUN:
            return True
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(file, dest)
        return True
    except Exception as exc:
        print(f"Failed to transfer {file!s} to {dest!s}: {exc}")
        return False


def move_files(
    src_dir: Path | str, dest_dir: Path | str, target_suffixes: Iterable[str]
):
    print("Moving files...")
    if not confirm():
        raise KeyboardInterrupt
    src_path, dest_path = validate_dirs(src_dir, dest_dir)
    print(
        f"src_dir={str(src_path)!r}\ndest_dir={str(dest_path)!r}\n{target_suffixes=!r}"
    )
    files = find_files(src_path, target_suffixes)
    results = TransferResults(total=len(files))
    for file in files:
        rel = file.relative_to(src_path)
        dest = dest_path / rel
        if not valid_file(file):
            print(f"Skipping invalid source file: {file}")
            results.skipped += 1
        elif _move(file, dest):
            results.moved += 1
        else:
            results.errors += 1
    return results


def main():
    try:
        results = move_files(SOURCE_DIR, DEST_DIR, TARGET_SUFFIXES)
        print(results.as_json())
    except Exception as exc:
        print(f"An error occurred: {exc}")
    except KeyboardInterrupt:
        print("Operation cancelled by user.")


if __name__ == "__main__":
    main()
