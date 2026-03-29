from pathlib import Path


class FioPath:
    def __init__(self, default_paths: dict[str, Path] | None = None) -> None:
        paths = default_paths or {
            "txt": Path("zfile.txt").expanduser().resolve(),
            "json": Path("zfile.json").expanduser().resolve(),
            "html": Path("zfile.html").expanduser().resolve(),
            "yaml": Path("zfile.yaml").expanduser().resolve(),
            "yml": Path("zfile.yaml").expanduser().resolve(),
            "js": Path("zfile.js").expanduser().resolve(),
            "md": Path("zfile.md").expanduser().resolve(),
            "py": Path("zfile.py").expanduser().resolve(),
        }
        self._suffix_path_map = dict(paths)
        self.txt = self._suffix_path_map["txt"]
        self.json = self._suffix_path_map["json"]
        self.html = self._suffix_path_map["html"]
        self.yaml = self._suffix_path_map["yaml"]
        self.js = self._suffix_path_map["js"]
        self.md = self._suffix_path_map["md"]
        self.py = self._suffix_path_map["py"]
        self.string_file_extensions = (".txt", ".md", ".html", ".py")
        self.data_file_extensions = (".json", ".yaml", ".yml", ".js")
        self._ensure_default_files()

    @property
    def suffix_path_map(self) -> dict[str, Path]:
        return self._suffix_path_map

    def resolve_path(self, file_path: Path | str | None, default: str = "txt") -> Path:
        if file_path:
            path = Path(file_path)
            return self.ensure_parent_directory(path)
        if default in self._suffix_path_map:
            return self.ensure_parent_directory(self._suffix_path_map[default])
        raise ValueError(f"Unsupported target '{default}' and no file path provided.")

    def ensure_parent_directory(self, file_path: Path):
        file_path = file_path.expanduser().resolve()
        file_path.parent.mkdir(parents=True, exist_ok=True)
        return file_path

    def _ensure_default_files(self) -> None:
        for path in dict.fromkeys(self._suffix_path_map.values()):
            if not path.exists():
                path.touch()


fiopath = FioPath()
