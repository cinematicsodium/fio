"""Default paths and current-directory metadata."""

import re
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path


def _path_strings(path: Path):
    return str(path), path.as_posix()


def _to_pattern(path: Path) -> re.Pattern[str]:
    escaped = re.escape(path.as_posix()).replace("/", r"[\\|\/]+")
    return re.compile(rf"{escaped}[\\/]*")


@dataclass(frozen=True)
class CurrentDirectory:
    """Describe useful representations of the current working directory.

    Attributes
    ----------
    cwd : pathlib.Path
        Current working directory captured when the instance is created.
    """

    cwd: Path = field(default_factory=Path.cwd)

    def match(self, text: str):
        """Return whether text contains a known current-directory path.

        Parameters
        ----------
        text : str
            Text to search.

        Returns
        -------
        bool
            Whether any current-directory pattern occurs in the text.
        """
        return any(pattern.search(str(text)) for pattern in self.patterns)

    @cached_property
    def name(self):
        """str: Name of the current directory."""
        return self.cwd.name

    @cached_property
    def paths(self):
        """tuple[pathlib.Path, ...]: Known current-directory path variants."""
        return tuple(
            sorted(
                {
                    self.cwd,
                    self.cwd.absolute(),
                    self.cwd.resolve(),
                    self.cwd.relative_to(self.cwd.parent),
                    self.cwd.parent,
                    self.cwd.parent.absolute(),
                    self.cwd.parent.resolve(),
                },
                key=lambda p: len(p.as_posix()),
                reverse=True,
            )
        )

    @cached_property
    def path_strings(self):
        """tuple[str, ...]: String forms of known directory paths."""
        return tuple(
            sorted(
                {
                    string
                    for strings in map(_path_strings, self.paths)
                    for string in strings
                },
                key=len,
                reverse=True,
            )
        )

    @cached_property
    def patterns(self):
        """tuple[re.Pattern, ...]: Patterns matching known directory paths."""
        return tuple(
            sorted(
                {_to_pattern(path) for path in self.paths},
                key=lambda pat: len(pat.pattern),
                reverse=True,
            )
        )


_cwd = CurrentDirectory()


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

    parent: Path = _cwd.cwd
    dir_name: str = "files"

    @cached_property
    def path(self):
        """pathlib.Path: Directory containing the default files."""
        return self.parent / self.dir_name

    @cached_property
    def txt_file(self):
        """pathlib.Path: Default text file path."""
        return self._resolve(self.path / "file.txt")

    @cached_property
    def json_file(self):
        """pathlib.Path: Default JSON file path."""
        return self._resolve(self.path / "file.json")

    @cached_property
    def yaml_file(self):
        """pathlib.Path: Default YAML file path."""
        return self._resolve(self.path / "file.yaml")

    def _resolve(self, file: Path) -> Path:
        file.parent.mkdir(parents=True, exist_ok=True)
        return file


fiopath = FioPath()
