"""Default paths and current-directory metadata."""

import re
from dataclasses import dataclass, field
from pathlib import Path


def _path_strings(path: Path):
    return str(path), path.as_posix()


def _to_pattern(path: Path) -> re.Pattern[str]:
    return re.compile(re.escape(path.as_posix()).replace("/", r"[\\/]+") + r"[\\/]*")


@dataclass
class FioPath:
    """Provide default file paths used by :mod:`fio.files`.

    Attributes
    ----------
    parent : pathlib.Path
        Parent directory for the file directory.
    dir_name : str
        Name of the file directory.
    """

    sandbox_name: str = "files"

    @property
    def cwd(self):
        return Path.cwd()

    @property
    def root(self):
        return self.cwd.parent

    @property
    def sandbox_path(self):
        """pathlib.Path: Directory containing the default files."""
        return self.cwd / self.sandbox_name

    @property
    def txt_file(self) -> Path:
        return self._file("file.txt")

    @property
    def json_file(self) -> Path:
        return self._file("file.json")

    @property
    def yaml_file(self) -> Path:
        return self._file("file.yaml")

    @property
    def cwd_variants(self) -> tuple[Path, ...]:
        cwd = self.cwd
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
        return tuple(sorted(paths, key=lambda p: len(p.as_posix()), reverse=True))

    @property
    def cwd_strings(self) -> tuple[str, ...]:
        strings = {
            string for path in self.cwd_variants for string in _path_strings(path)
        }
        return tuple(sorted(strings, key=len, reverse=True))

    @property
    def cwd_patterns(self) -> tuple[re.Pattern, ...]:
        patterns = {_to_pattern(path) for path in self.cwd_variants}
        return tuple(sorted(patterns, key=lambda p: len(p.pattern), reverse=True))

    def _file(self, name: str) -> Path:
        path = self.sandbox_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        return path


fiopath = FioPath()
