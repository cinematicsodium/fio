"""Path conversion, detection, and display utilities."""

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

from .regex.patterns import RE_PATH
from .types import AbsolutePath, PathLike


def _path_strings(path: Path) -> tuple[str, str]:
    """Return native and POSIX strings for a path.

    Parameters
    ----------
    path : pathlib.Path
        Path to format.

    Returns
    -------
    tuple[str, str]
        Native and POSIX path strings.
    """
    return str(path), path.as_posix()


def _to_pattern(path: Path) -> re.Pattern[str]:
    """Compile a separator-tolerant path pattern.

    Parameters
    ----------
    path : pathlib.Path
        Path to match.

    Returns
    -------
    re.Pattern[str]
        Compiled path pattern.
    """
    return re.compile(re.escape(path.as_posix()).replace("/", r"[\\/]+") + r"[\\/]*")


@lru_cache(maxsize=1)
def _cwd_variants(cwd: Path) -> tuple[Path, ...]:
    """Return common absolute and relative forms of a directory.

    Parameters
    ----------
    cwd : pathlib.Path
        Current directory.

    Returns
    -------
    tuple[pathlib.Path, ...]
        Path forms ordered from longest to shortest.
    """
    parent = cwd.parent
    paths = {
        cwd,
        cwd.absolute(),
        cwd.resolve(),
        cwd.relative_to(parent),
        parent,
        parent.absolute(),
        parent.resolve(),
    }
    return tuple(sorted(paths, key=lambda path: len(path.as_posix()), reverse=True))


@lru_cache(maxsize=1)
def _cwd_patterns(cwd: Path) -> tuple[re.Pattern[str], ...]:
    """Compile patterns for common forms of a directory.

    Parameters
    ----------
    cwd : pathlib.Path
        Current directory.

    Returns
    -------
    tuple[re.Pattern[str], ...]
        Patterns ordered from longest to shortest.
    """
    patterns = {_to_pattern(path) for path in _cwd_variants(cwd)}
    return tuple(
        sorted(patterns, key=lambda pattern: len(pattern.pattern), reverse=True)
    )


@dataclass
class FioPath:
    """Provide default file paths used by :mod:`fio.files`.

    Attributes
    ----------
    sandbox_name : str
        Name of the directory containing default files.
    """

    sandbox_name: str = "files"

    @property
    def cwd(self) -> Path:
        """Return the current working directory.

        Returns
        -------
        pathlib.Path
            Current working directory.
        """
        return Path.cwd()

    @property
    def root(self) -> Path:
        """Return the parent of the current working directory.

        Returns
        -------
        pathlib.Path
            Parent directory.
        """
        return self.cwd.parent

    @property
    def sandbox_path(self) -> Path:
        """Return the directory containing default files.

        Returns
        -------
        pathlib.Path
            Default file directory.
        """
        return self.cwd / self.sandbox_name

    @property
    def txt_file(self) -> Path:
        """Return the default text file.

        Returns
        -------
        pathlib.Path
            Default text file.
        """
        return self._file("file.txt")

    @property
    def json_file(self) -> Path:
        """Return the default JSON file.

        Returns
        -------
        pathlib.Path
            Default JSON file.
        """
        return self._file("file.json")

    @property
    def yaml_file(self) -> Path:
        """Return the default YAML file.

        Returns
        -------
        pathlib.Path
            Default YAML file.
        """
        return self._file("file.yaml")

    @property
    def csv_file(self) -> Path:
        """Return the default CSV file.

        Returns
        -------
        pathlib.Path
            Default CSV file.
        """
        return self._file("file.csv")

    @property
    def cwd_variants(self) -> tuple[Path, ...]:
        """Return equivalent forms of the current directory and its parent.

        Returns
        -------
        tuple[pathlib.Path, ...]
            Paths ordered from longest to shortest.
        """
        return _cwd_variants(self.cwd)

    @property
    def cwd_strings(self) -> tuple[str, ...]:
        """Return string forms of current-directory variants.

        Returns
        -------
        tuple[str, ...]
            Native and POSIX path strings ordered by length.
        """
        strings = {
            string for path in self.cwd_variants for string in _path_strings(path)
        }
        return tuple(sorted(strings, key=len, reverse=True))

    @property
    def cwd_patterns(self) -> tuple[re.Pattern, ...]:
        """Return patterns matching current-directory variants.

        Returns
        -------
        tuple[re.Pattern, ...]
            Patterns ordered from longest to shortest.
        """
        return _cwd_patterns(self.cwd)

    def _file(self, name: str) -> Path:
        """Return a default sandbox file path.

        Parameters
        ----------
        name : str
            File name within the sandbox.

        Returns
        -------
        pathlib.Path
            File path with an existing parent directory.
        """
        path = self.sandbox_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        return path


fiopath = FioPath()


def to_path(path: PathLike) -> AbsolutePath:
    """Convert a path-like value to an absolute path.

    Parameters
    ----------
    path : str or pathlib.Path
        Path-like value to convert.

    Returns
    -------
    pathlib.Path
        Absolute path.
    """
    return Path(path).absolute()


def is_path(value: Any) -> bool:
    """Return whether a value is a path or contains path-like text.

    Parameters
    ----------
    value : Any
        Value to inspect.

    Returns
    -------
    bool
        Whether the value is path-like.
    """
    return isinstance(value, Path) or (
        isinstance(value, str) and bool(RE_PATH.match(value))
    )


def _normalize_path(value: PathLike) -> str | None:
    """Normalize a path-like value to a POSIX-style path.

    Parameters
    ----------
    value : PathLike
        Path-like value to normalize.

    Returns
    -------
    str or None
        The normalized POSIX-style path or ``None``
    """
    if isinstance(value, str):
        value = value.strip()
        if "\n" in value:
            return None
        value = value.replace("\\", "/")

    if not value:
        return None

    path = Path(value)
    resolved = path.resolve()
    path = resolved if resolved.exists() else path
    if not path.exists():
        return None

    for variant in fiopath.cwd_variants:
        if path.is_relative_to(variant):
            return path.relative_to(variant).as_posix()

    return path.as_posix()


def format_path(value: PathLike) -> str:
    """Remove known current-directory prefixes from a path.

    Parameters
    ----------
    value : str or pathlib.Path
        Path to format.

    Returns
    -------
    str
        Normalized relative display path.
    """
    if (normalized := _normalize_path(value)) is not None:
        return normalized

    text = value.as_posix() if isinstance(value, Path) else value
    result = text
    for line in text.splitlines():
        for pattern in fiopath.cwd_patterns:
            result = result.replace(line, pattern.sub("", line))
    return result


def unique_path(value: PathLike) -> Path:
    """Return an unused version of a file path.

    Parameters
    ----------
    value : str or pathlib.Path
        Requested file path.

    Returns
    -------
    pathlib.Path
        Original path when unused, otherwise a numbered sibling path.
    """
    path = Path(value)
    if not path.exists():
        return path
    parent = path.parent
    stem = path.stem
    suffix = path.suffix
    counter = 1
    while path.exists():
        path = parent / (f"{stem} [{counter:03d}]" + suffix)
        counter += 1
    return path
