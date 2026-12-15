"""Serialize, print, read, write, and transfer files."""

import json
import shutil
import warnings
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any, TypeVar, cast, overload

import yaml

from .models import BaseModel
from .paths import fiopath
from .regex.transforms import to_snake_case
from .richlib import console, print
from .text import normalize
from .types import SCALAR, PathLike

warnings.filterwarnings("ignore", module=r"pymupdf(\..*)?")
warnings.filterwarnings("ignore", module=r"mupdf(\..*)?")

CSV_FILE = fiopath.csv
HTML_FILE = fiopath.html
JSON_FILE = fiopath.json
MD_FILE = fiopath.md
TSV_FILE = fiopath.tsv
TXT_FILE = fiopath.txt
XLSX_FILE = fiopath.xlsx
YAML_FILE = fiopath.yaml


_T = TypeVar("_T")


class FallbackDumper(yaml.SafeDumper):
    def represent_undefined(self, data):
        return self.represent_scalar(
            "tag:yaml.org,2002:str",
            str(data),
        )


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


def json_str(data: Any, sort_keys: bool = False, normalize_data: bool = True) -> str:
    """Serialize an object as formatted JSON.

    Parameters
    ----------
    data : Any
        Data to serialize.
    sort_keys : bool, default=False
        Whether to sort mapping keys.
    normalize_data : bool, default=True
        Whether to normalize the data before serialization.

    Returns
    -------
    str
        Formatted JSON text.
    """
    normalized = normalize(data, sort_keys=sort_keys) if normalize_data else data
    return json.dumps(
        normalized, ensure_ascii=False, indent=4, default=str, sort_keys=sort_keys
    )


def yaml_str(data: Any, sort_keys: bool = False, normalize_data: bool = True) -> str:
    """Serialize an object as formatted YAML.

    Parameters
    ----------
    data : Any
        Data to serialize.
    sort_keys : bool, default=False
        Whether to sort mapping keys.
    normalize_data : bool, default=True
        Whether to normalize the data before serialization.

    Returns
    -------
    str
        Formatted YAML text.
    """
    normalized = normalize(data, sort_keys=sort_keys) if normalize_data else data

    text = yaml.dump(
        normalized,
        indent=4,
        allow_unicode=True,
        sort_keys=sort_keys,
        Dumper=FallbackDumper,
    )
    return text


def _to_str(obj: Any, func: Callable[[Any], str]) -> str:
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


def jprint(*objs: Any) -> None:
    """Print an object as JSON when possible.

    Parameters
    ----------
    *objs : Any
        Objects to print.
    """
    fmt = lambda x: json_str(x, normalize_data=False)
    print(*(_to_str(obj, fmt) for obj in objs))


def yprint(*objs: Any) -> None:
    """Print an object as YAML when possible.

    Parameters
    ----------
    *objs : Any
        Objects to print.
    """
    fmt = lambda x: yaml_str(x, normalize_data=False)
    print(*(_to_str(obj, fmt) for obj in objs))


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


def read_markdown(file: PathLike = MD_FILE) -> str:
    return read_text(file)


def write_markdown(data: Any, file: PathLike = MD_FILE) -> str:
    return write_text(data, file)


def read_lines(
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


def write_lines(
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


@overload
def read_json(
    file: PathLike = JSON_FILE, *, type_hint: None = None
) -> dict[Any, Any] | list[Any]: ...


@overload
def read_json(file: PathLike = JSON_FILE, *, type_hint: type[_T]) -> _T: ...


def read_json(
    file: PathLike = JSON_FILE, *, type_hint: type[_T] | None = None
) -> _T | dict[Any, Any] | list[Any]:
    """Load JSON data from a file.

    Parameters
    ----------
    file : str or pathlib.Path, optional
        JSON file to read.
    type_hint : type, optional
        Return type for static checking only. No validation or conversion occurs.

    Returns
    -------
    object
        Decoded JSON value.
    """
    data = json.loads(read_text(file).strip())
    return cast(_T, data) if type_hint is not None else data


def write_json(
    data: Any,
    file: PathLike = JSON_FILE,
    sort_keys: bool = False,
    normalize_data: bool = True,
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
    normalize_data : bool, default=True
        Whether to normalize the data before serialization.

    Returns
    -------
    str
        JSON text written to the file.
    """
    text = json_str(data, sort_keys=sort_keys, normalize_data=normalize_data)
    return write_text(text, file)


@overload
def read_yaml(
    file: PathLike = YAML_FILE, *, type_hint: None = None
) -> dict | list | None: ...


@overload
def read_yaml(file: PathLike = YAML_FILE, *, type_hint: type[_T]) -> _T: ...


def read_yaml(
    file: PathLike = YAML_FILE, *, type_hint: type[_T] | None = None
) -> _T | dict | list | None:
    """Load YAML data from a file.

    Parameters
    ----------
    file : str or pathlib.Path, optional
        YAML file to read.
    type_hint : type, optional
        Return type for static checking only. No validation or conversion occurs.

    Returns
    -------
    object
        Decoded YAML value.
    """
    data = yaml.safe_load(read_text(file).strip())
    return cast(_T, data) if type_hint is not None else data


def write_yaml(
    data: Any,
    file: PathLike = YAML_FILE,
    sort_keys: bool = False,
    normalize_data: bool = True,
) -> str:
    """Serialize data to a YAML file.

    Parameters
    ----------
    data : Any
        Data to serialize.
    file : str or pathlib.Path, optional
        Destination YAML file.
    sort_keys : bool, default=False
        Whether to sort mapping keys.
    normalize_data : bool, default=True
        Whether to normalize the data before serialization.
    Returns
    -------
    str
        YAML text written to the file.
    """
    text = yaml_str(data, sort_keys=sort_keys, normalize_data=normalize_data)
    return write_text(text, file)


def read_pdf(file: PathLike, snake_case: bool = True) -> dict[str, str | bool]:
    """Read form fields from a PDF.

    Parameters
    ----------
    file : PathLike
        Path to the PDF file.
    snake_case : bool, default=True
        Convert field names to snake_case if True.

    Returns
    -------
    dict[str, str | bool]
        Field names mapped to text, checkbox, radio button, or signature
        values. Returns an empty dictionary for invalid PDFs.
    """
    import pymupdf

    fields: dict[str, str | bool] = {}

    try:
        with pymupdf.open(file) as doc:
            for page in doc:
                for widget in page.widgets():
                    assert isinstance(widget, pymupdf.Widget)
                    name = str(widget.field_name)
                    kind = widget.field_type_string
                    value = str(widget.field_value).strip()

                    if kind in ("CheckBox", "RadioButton"):
                        value = value.lower() == str(widget.on_state()).lower()
                    elif kind == "Signature":
                        value = bool(widget.is_signed)

                    if name in fields:
                        if isinstance(value, bool) and isinstance(fields[name], bool):
                            fields[name] |= value  # type: ignore
                            continue

                        base = name
                        index = 1
                        while name in fields:
                            name = f"{base} {index:02d}"
                            index += 1

                    fields[name] = value

    except (OSError, RuntimeError, ValueError):
        pass

    return {
        (to_snake_case(name) if snake_case else name): value
        for name, value in fields.items()
    }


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
                f"Could not create destination directory {dest_dir}: {exc!r}"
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
        console.print(f"Failed to transfer {file!s} to {dest!s}: {exc!r}")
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
