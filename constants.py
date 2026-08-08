import re
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path


def _path_strings(path: Path):
    return str(path), path.as_posix()


def _to_pattern(path: Path) -> re.Pattern[str]:
    escaped = re.escape(path.as_posix()).replace("/", r"[\\|\/]+")
    return re.compile(rf"{escaped}[\\/]*")


@dataclass(frozen=True)
class CurrentDirectory:
    cwd: Path = Path.cwd()

    def match(self, text: str):
        return any(pattern.search(str(text)) for pattern in self.patterns)

    @cached_property
    def name(self):
        return self.cwd.name

    @cached_property
    def paths(self):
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
    parent: Path = _cwd.cwd
    dir_name: str = "files"

    @cached_property
    def path(self):
        return self.parent / self.dir_name

    @cached_property
    def txt_file(self):
        return self._resolve(self.path / "file.txt")

    @cached_property
    def json_file(self):
        return self._resolve(self.path / "file.json")

    @cached_property
    def yaml_file(self):
        return self._resolve(self.path / "file.yaml")

    def _resolve(self, file: Path) -> Path:
        file.parent.mkdir(parents=True, exist_ok=True)
        return file


fiopath = FioPath()
