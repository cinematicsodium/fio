import re
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path


@dataclass(frozen=True)
class CurrentDirectory:
    path: Path = Path.cwd()
    name: str = field(init=False)
    str_path: str = field(init=False)
    normalized_path: str = field(init=False)
    patterns: list[re.Pattern] = field(init=False)

    def __post_init__(self):
        object.__setattr__(self, "name", self.path.name)
        object.__setattr__(self, "str_path", str(self.path))
        object.__setattr__(self, "normalized_path", self.str_path.replace("\\", "/"))
        paths = [self.str_path, self.normalized_path]
        patterns = [re.compile(re.escape(path)) for path in paths]
        object.__setattr__(self, "patterns", patterns)

    def matches(self, text: str):
        return any(pattern.search(str(text)) for pattern in self.patterns)


_cwd = CurrentDirectory()


@dataclass
class FioPath:
    parent: Path = _cwd.path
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
