"""Read and write UTF-8 text, Markdown, and lines."""

from collections.abc import Iterable
from pathlib import Path
from typing import Any

from ..paths import MD_FILE, TXT_FILE
from ..types import PathLike
from .serialization import json_str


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
