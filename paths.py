"""Path conversion, detection, and display utilities."""

from typing import Any

from .constants import fiopath
from .regex.patterns import RE_PATH
from .types import AbsolutePath, Path, PathLike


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


def is_path(value: Any):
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
        isinstance(value, str)
        and (
            bool(RE_PATH.match(value))
            or any(pattern.search(value) for pattern in fiopath.cwd_patterns)
        )
    )


def _normalize_path(value: PathLike):
    """
    Normalize a path-like value to a POSIX-style path.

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
        value = value.replace("\\", "/")
        if "\n" in value:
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


def format_path(value: PathLike):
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
