from pathlib import Path

from fio1.constants import _cwd
from fio1.typedefs import AbsolutePath, PathLike
from fio1.utils.regex import RE_PATH


def to_path(path: PathLike) -> AbsolutePath:
    return Path(path).absolute()


def is_path(text: str):
    if not RE_PATH.match(text):
        return False
    return _cwd.matches(text)


def format_path(path: PathLike):
    return str(path).replace(_cwd.str_path, "").replace(_cwd.normalized_path, "")
