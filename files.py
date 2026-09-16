"""Serialize, print, read, write, and transfer files."""

import csv
import json
import shutil
import warnings
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any, Literal

import yaml
from rich.console import Console

from .models import BaseModel
from .paths import fiopath
from .regex.transforms import to_snake_case
from .text import normalize
from .types import SCALAR, PathLike

warnings.filterwarnings("ignore", module=r"pymupdf(\..*)?")
warnings.filterwarnings("ignore", module=r"mupdf(\..*)?")
console = Console()

TXT_FILE = fiopath.txt_file
JSON_FILE = fiopath.json_file
YAML_FILE = fiopath.yaml_file
CSV_FILE = fiopath.csv_file

Seperator = Literal[",", "\t", ";"]


class TransferResults(BaseModel):
    """Counts produced by a file-transfer operation.

    Attributes
    ----------
    total : int
        Number of source files considered.
    skipped : int
        Number of invalid files skipped.
    moved : int
        Number of files transferred successfully.
    errors : int
        Number of transfer failures.
    """

    total: int = 0
    skipped: int = 0
    moved: int = 0
    errors: int = 0


def json_str(obj: Any, sort_keys: bool = False) -> str:
    """Serialize an object as formatted JSON.

    Parameters
    ----------
    obj : Any
        Object to serialize.
    sort_keys : bool, default=False
        Whether to sort mapping keys.

    Returns
    -------
    str
        Formatted JSON text.
    """
    normalized = normalize(obj, sort_keys=sort_keys)
    return json.dumps(
        normalized, ensure_ascii=False, indent=4, default=str, sort_keys=sort_keys
    )


def yaml_str(obj: Any, sort_keys: bool = False) -> str:
    """Serialize an object as formatted YAML.

    Parameters
    ----------
    obj : Any
        Object to serialize.
    sort_keys : bool, default=False
        Whether to sort mapping keys.

    Returns
    -------
    str
        Formatted YAML text.
    """
    normalized = normalize(obj, sort_keys=sort_keys)
    return yaml.safe_dump(normalized, indent=4, allow_unicode=True, sort_keys=sort_keys)


def _fmt_str(obj: Any, func: Callable[[Any], str]) -> str:
    """Format a value with a fallback string conversion.

    Parameters
    ----------
    obj : Any
        Value to format.
    func : collections.abc.Callable[[Any], str]
        Formatter to apply to non-scalar values.

    Returns
    -------
    str
        Formatted or fallback string.
    """
    if isinstance(obj, SCALAR):
        return str(obj)
    try:
        return func(obj)
    except (TypeError, ValueError):
        return str(obj)


def pprint(*objs: Any) -> None:
    """Pretty-print one or more objects.

    Parameters
    ----------
    *objs : Any
        Objects to print.
    """
    console.print(*objs)


def pp(*objs: Any) -> None:
    """Pretty-print one or more objects.

    Parameters
    ----------
    *objs : Any
        Objects to print.
    """
    console.print(*objs)


def jprint(*objs: Any) -> None:
    """Print an object as JSON when possible.

    Parameters
    ----------
    *objs : Any
        Objects to print.
    """
    console.print(*(_fmt_str(obj, json_str) for obj in objs))


def yprint(*objs: Any) -> None:
    """Print an object as YAML when possible.

    Parameters
    ----------
    *objs : Any
        Objects to print.
    """
    console.print(*(_fmt_str(obj, yaml_str) for obj in objs))


def load(file: PathLike) -> str:
    """Read text from a file.

    Parameters
    ----------
    file : str or pathlib.Path
        File to read.

    Returns
    -------
    str
        File contents.
    """
    return read_text(file)


def save(data: Any, file: PathLike) -> str:
    """Save data using the format implied by the file suffix.

    Parameters
    ----------
    data : Any
        Data to save.
    file : str or pathlib.Path
        Destination file. JSON and YAML suffixes select serialization;
        other suffixes use plain text.

    Returns
    -------
    str
        Text written to the file.
    """
    path = Path(file)
    ext = path.suffix.lower()
    if ext in (".yaml", ".yml"):
        return save_yaml(data, path)
    if ext == ".json":
        return save_json(data, path)
    return write_text(data, path)


def read_text(file: PathLike = TXT_FILE) -> str:
    """Read UTF-8 text from a file.

    Parameters
    ----------
    file : str or pathlib.Path, optional
        File to read.

    Returns
    -------
    str
        File contents.
    """
    return (
        Path(file).expanduser().resolve().read_text(encoding="utf-8", errors="ignore")
    )


def read_csv(file: PathLike = CSV_FILE, *, sep: Seperator = "\t") -> list[dict]:
    """Read a CSV file into row dictionaries.

    Parameters
    ----------
    file : str or pathlib.Path, optional
        CSV file to read.
    sep : {",", "\\t", ";"}, default="\\t"
        Column separator.

    Returns
    -------
    list[dict[str, str]]
        Rows keyed by the header values.
    """
    with (
        Path(file)
        .expanduser()
        .resolve()
        .open(encoding="utf-8", errors="ignore", newline="") as csv_file
    ):
        return list(csv.DictReader(csv_file, delimiter=sep))


def write_csv(
    data: list[dict] | dict[str, list],
    file: PathLike = CSV_FILE,
    *,
    sep: Seperator = "\t",
) -> None:
    """Write row- or column-oriented data to a CSV file.

    Parameters
    ----------
    data : list[dict] or dict[str, list]
        Row dictionaries or header-keyed columns. Column lists must be the
        same length.
    file : str or pathlib.Path, optional
        CSV destination.
    sep : {",", "\\t", ";"}, default="\\t"
        Column separator.

    Raises
    ------
    ValueError
        If column lists have unequal lengths.
    """
    rows = (
        [dict(zip(data, row)) for row in zip(*data.values(), strict=True)]
        if isinstance(data, dict)
        else data
    )
    fieldnames = list(dict.fromkeys(key for row in rows for key in row))
    path = Path(file)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames, delimiter=sep)
        writer.writeheader()
        writer.writerows(rows)


def write_text(data: Any, file: PathLike = TXT_FILE) -> str:
    """Write text or JSON-serialized data to a file.

    Parameters
    ----------
    data : Any
        Text or object to write.
    file : str or pathlib.Path, optional
        Destination file.

    Returns
    -------
    str
        Text written to the file.
    """
    text = data if isinstance(data, str) else json_str(data)
    path = Path(file)
    path.parent.mkdir(parents=True, exist_ok=True)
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
    """Read lines with optional cleanup and ordering.

    Parameters
    ----------
    file : str or pathlib.Path, optional
        File to read.
    strip : bool, default=False
        Whether to strip surrounding whitespace from each line.
    remove_empty : bool, default=False
        Whether to omit empty lines.
    unique : bool, default=False
        Whether to keep only the first occurrence of each line.
    sort : bool, default=False
        Whether to sort the result.
    all : bool, default=False
        Enable all cleanup options.

    Returns
    -------
    list[str]
        Processed lines.
    """
    text = read_text(file)
    lines: list[str] = []
    seen: set[str] = set()
    if all:
        strip, remove_empty, unique, sort = True, True, True, True
    for line in text.splitlines():
        if strip:
            line = line.strip()
        if (remove_empty) and not line:
            continue
        if (unique) and line in seen:
            continue
        lines.append(line)
        seen.add(line)
    if sort:
        lines.sort()
    return lines


def save_lines(
    lines: Iterable[Any],
    file: PathLike = TXT_FILE,
    remove_empty: bool = False,
    sort: bool = False,
) -> list[str]:
    """Write values as newline-separated text.

    Parameters
    ----------
    lines : Iterable[Any]
        Values to convert to strings and save.
    file : str or pathlib.Path, optional
        Destination file.
    remove_empty : bool, default=False
        Whether to omit empty strings.
    sort : bool, default=False
        Whether to sort strings before writing.

    Returns
    -------
    list[str]
        Strings prepared for writing.
    """
    strings = list(map(str, lines))
    if remove_empty:
        strings = [string for string in strings if string]
    if sort:
        strings.sort()
    if strings:
        text = "\n".join(strings)
        write_text(text, file)
    return strings


def load_json(file: PathLike = JSON_FILE) -> dict[Any, Any] | list[Any]:
    """Load JSON data from a file.

    Parameters
    ----------
    file : str or pathlib.Path, optional
        JSON file to read.

    Returns
    -------
    dict, list, or None
        Decoded JSON value.
    """
    return json.loads(read_text(file).strip())


def save_json(
    data: Any,
    file: PathLike = JSON_FILE,
    sort_keys: bool = False,
    normalized: bool = False,
) -> str:
    """Serialize data to a JSON file.

    Parameters
    ----------
    data : Any
        Data to serialize.
    file : str or pathlib.Path, optional
        Destination JSON file.
    sort_keys : bool, default=False
        Whether to sort mapping keys.

    Returns
    -------
    str
        JSON text written to the file.
    """
    if normalized:
        text = json.dumps(
            data, ensure_ascii=False, indent=4, default=str, sort_keys=sort_keys
        )
    else:
        text = json_str(data, sort_keys=sort_keys)
    return write_text(text, file)


def load_yaml(file: PathLike = YAML_FILE) -> dict | list | None:
    """Load YAML data from a file.

    Parameters
    ----------
    file : str or pathlib.Path, optional
        YAML file to read.

    Returns
    -------
    dict, list, or None
        Decoded YAML value.
    """
    text = read_text(file).strip()
    data = yaml.safe_load(text)
    return data


def save_yaml(data: Any, file: PathLike = YAML_FILE, sort_keys: bool = False) -> str:
    """Serialize data to a YAML file.

    Parameters
    ----------
    data : Any
        Data to serialize.
    file : str or pathlib.Path, optional
        Destination YAML file.
    sort_keys : bool, default=False
        Whether to sort mapping keys.

    Returns
    -------
    str
        YAML text written to the file.
    """
    text = yaml_str(data, sort_keys=sort_keys)
    return write_text(text, file)


def read_pdf(file: PathLike) -> dict[str, str | bool]:
    """Read form fields from a PDF.

    Parameters
    ----------
    file : str or pathlib.Path
        PDF file to read.

    Returns
    -------
    dict[str, str | bool]
        Normalized field names mapped to text or checkbox values. Invalid
        PDFs return an empty dictionary.
    """
    import pymupdf

    translations = {
        "yes": True,
        "no": False,
        "on": True,
        "off": False,
    }
    data: dict[str, str | bool] = {}
    try:
        with pymupdf.open(file) as pdf:
            for page in pdf:
                for widget in page.widgets():
                    name = to_snake_case(widget.field_name)  # type: ignore
                    value = str(widget.field_value or "").strip()  # type: ignore
                    data[name] = translations.get(value.lower(), value)
    except (OSError, RuntimeError, ValueError):
        pass
    return data


def validate_dirs(src_dir: PathLike, dest_dir: PathLike) -> tuple[Path, Path]:
    """Validate and resolve source and destination directories.

    Parameters
    ----------
    src_dir : str or pathlib.Path
        Existing source directory.
    dest_dir : str or pathlib.Path
        Destination directory, created when absent.

    Returns
    -------
    tuple[pathlib.Path, pathlib.Path]
        Absolute source and destination paths.

    Raises
    ------
    ValueError
        If source and destination resolve to the same path.
    NotADirectoryError
        If either path is not a directory.
    OSError
        If the destination cannot be created.
    """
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


def validate_suffixes(target_suffixes: Iterable[str]) -> list[str]:
    """Normalize and validate target file suffixes.

    Parameters
    ----------
    target_suffixes : Iterable[str]
        File suffixes to normalize.

    Returns
    -------
    list[str]
        Lowercase, non-empty suffixes.

    Raises
    ------
    ValueError
        If no non-empty suffix is supplied.
    """
    suffixes = [str(sfx).lower() for sfx in target_suffixes if sfx]
    if not suffixes:
        raise ValueError("At least one non-empty target file suffix must be provided.")
    return suffixes


def find_files(src_dir: Path, target_suffixes: Iterable[str]) -> list[Path]:
    """Find source files whose suffix matches a target suffix.

    Parameters
    ----------
    src_dir : pathlib.Path
        Directory searched recursively.
    target_suffixes : Iterable[str]
        File suffixes to include.

    Returns
    -------
    list[pathlib.Path]
        Matching files.

    Raises
    ------
    FileNotFoundError
        If no matching files are found.
    ValueError
        If no non-empty suffix is supplied.
    """
    suffixes = validate_suffixes(target_suffixes)
    suffix_set = set(suffixes)
    files = [
        file
        for file in src_dir.rglob("*.*")
        if file.is_file() and file.suffix.lower() in suffix_set
    ]
    if not files:
        raise FileNotFoundError(
            f"No files with suffixes {suffixes!r} were found in {src_dir}."
        )
    return files


def valid_file(file: Path) -> bool:
    """Return whether a file is eligible for transfer.

    Parameters
    ----------
    file : pathlib.Path
        File path to inspect.

    Returns
    -------
    bool
        Whether the path excludes cache and dunder names.
    """
    return "pycache" not in str(file)


def _move(file: Path, dest: Path) -> bool:
    """Move a file, creating its destination directory.

    Parameters
    ----------
    file : pathlib.Path
        Source file.
    dest : pathlib.Path
        Destination path.

    Returns
    -------
    bool
        Whether the transfer succeeded.
    """
    try:
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(file, dest)
        return True
    except OSError as exc:
        console.print(f"Failed to transfer {file!s} to {dest!s}: {exc}")
        return False


def move_files(
    src_dir: Path | str,
    dest_dir: Path | str,
    target_suffixes: Iterable[str],
) -> TransferResults:
    """Transfer matching files while preserving relative paths.

    Parameters
    ----------
    src_dir : str or pathlib.Path
        Source directory.
    dest_dir : str or pathlib.Path
        Destination directory.
    target_suffixes : Iterable[str]
        File suffixes to transfer.

    Returns
    -------
    TransferResults
        Counts for considered, skipped, moved, and failed files.

    Raises
    ------
    KeyboardInterrupt
        If the user declines confirmation.
    """
    src_path, dest_path = validate_dirs(src_dir, dest_dir)
    files = find_files(src_path, target_suffixes)
    results = TransferResults(total=len(files))
    for file in files:
        rel = file.relative_to(src_path)
        dest = dest_path / rel
        if not valid_file(file):
            console.print(f"Skipping invalid source file: {file}")
            results.skipped += 1
        else:
            if _move(file, dest):
                results.moved += 1
            else:
                results.errors += 1
    return results
