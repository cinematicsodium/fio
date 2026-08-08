from typing import Any

from .constants import _cwd
from .regex.patterns import RE_PATH
from .types import AbsolutePath, Path, PathLike


def to_path(path: PathLike) -> AbsolutePath:
    return Path(path).absolute()


def is_path(value: Any):
    return isinstance(value, Path) or (
        isinstance(value, str)
        and (
            RE_PATH.match(value) is not None
            or any(pattern.search(value) for pattern in _cwd.patterns)
        )
    )


def format_path(path: PathLike):
    result = str(path)
    for pattern in _cwd.patterns:
        if (match := pattern.match(result)) is not None:
            result = result.replace(match.group(), "").replace("\\", "/").lstrip("/")
        else:
            result = pattern.sub("", result)
    return result
