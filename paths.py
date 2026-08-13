"""Path conversion, detection, and display utilities."""

from typing import Any

from .constants import _cwd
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
            RE_PATH.match(value) is not None
            or any(pattern.search(value) for pattern in _cwd.patterns)
        )
    )


def format_path(path: PathLike):
    """Remove known current-directory prefixes from a path.

    Parameters
    ----------
    path : str or pathlib.Path
        Path to format.

    Returns
    -------
    str
        Normalized relative display path.
    """
    result = str(path)
    for pattern in _cwd.patterns:
        if (match := pattern.match(result)) is not None:
            result = result.replace(match.group(), "").replace("\\", "/").lstrip("/")
        else:
            result = pattern.sub("", result)
    return result
