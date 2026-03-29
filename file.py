import json
from pathlib import Path
from typing import Literal, TypeAlias

import yaml

from .path import FioPath, fiopath
from .utils import DataSerializer, serializer

ResponseType: TypeAlias = Literal["dict", "list", ""]
StructuredData: TypeAlias = dict | list
ScalarData: TypeAlias = str | int | float | bool | None
ResolvedContent: TypeAlias = StructuredData | ScalarData
LoadedContent: TypeAlias = StructuredData | ScalarData

TYPE_MAP = {
    "dict": {},
    "list": [],
    "": None,
}


class FileManager:
    def __init__(
        self,
        path_manager: FioPath = fiopath,
        data_serializer: DataSerializer = serializer,
    ) -> None:
        self._path_manager = path_manager
        self._serializer = data_serializer

    def resolve_data(self, content: str, default: ResponseType = "") -> ResolvedContent:
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            return TYPE_MAP.get(default, None)

    def load(
        self, file_path: Path | str | None = None, response_type: ResponseType = ""
    ) -> LoadedContent:
        path = self._resolve_path(file_path, default="txt")
        content = path.read_text(encoding="utf-8").strip()
        if path.suffix.lower() in self._path_manager.string_file_extensions:
            return content
        return self.resolve_data(content, default=response_type)

    def save(
        self,
        content: StructuredData | str,
        file_path: Path | str | None = None,
        sort_keys: bool = True,
    ) -> None:
        path = self._resolve_path(file_path, default="txt")
        if path.suffix.lower() in self._path_manager.string_file_extensions:
            path.write_text(str(content), encoding="utf-8")
            return
        serialized = self._serializer.serialize(content, sort_keys=sort_keys)
        path.write_text(serialized, encoding="utf-8")

    def load_text(
        self, file_path: Path | str | None = None, default: str = "txt"
    ) -> str:
        return self._read_text(file_path, default=default)

    def save_text(
        self, content: str, file_path: Path | str | None = None, default: str = "txt"
    ) -> None:
        self._write_text(content, file_path, default=default)

    def load_lines(
        self, file_path: Path | str | None = None, stripped: bool = False
    ) -> list[str]:
        text = self._read_text(file_path, default="txt")
        if not text:
            return []
        lines = text.splitlines()
        if stripped:
            return [line.strip() for line in lines if line.strip()]
        return lines

    def save_lines(
        self, lines: list[str] | str, file_path: Path | str | None = None
    ) -> None:
        resolved_lines = lines if isinstance(lines, list) else [lines]
        content = "\n".join(str(line) for line in resolved_lines)
        self._write_text(content, file_path, default="txt")

    def load_json(
        self, file_path: Path | str | None = None, default: ResponseType = ""
    ) -> ResolvedContent:
        content = self._read_text(file_path, default="json")
        return self.resolve_data(content, default=default)

    def save_json(
        self,
        data: StructuredData,
        file_path: Path | str | None = None,
        sort_keys: bool = True,
    ) -> None:
        path = self._resolve_path(file_path, default="json")
        serialized = self._serializer.serialize(data, sort_keys=sort_keys)
        path.write_text(serialized, encoding="utf-8")

    def load_yaml(
        self, file_path: Path | str | None = None, default: ResponseType = ""
    ) -> ResolvedContent:
        content = self._read_text(file_path, default="yaml")
        try:
            data = yaml.safe_load(content)
            return data if data is not None else TYPE_MAP.get(default, None)
        except yaml.YAMLError:
            return TYPE_MAP.get(default, None)

    def save_yaml(
        self, data: StructuredData, file_path: Path | str | None = None
    ) -> None:
        path = self._resolve_path(file_path, default="yaml")
        serialized = yaml.dump(data, default_flow_style=False, allow_unicode=True)
        path.write_text(serialized, encoding="utf-8")

    def _resolve_path(self, file_path: Path | str | None, default: str) -> Path:
        return self._path_manager.resolve_path(file_path, default=default)

    def _read_text(self, file_path: Path | str | None, default: str) -> str:
        path = self._resolve_path(file_path, default=default)
        return path.read_text(encoding="utf-8").strip()

    def _write_text(
        self, content: object, file_path: Path | str | None, default: str
    ) -> None:
        path = self._resolve_path(file_path, default=default)
        path.write_text(str(content), encoding="utf-8")


file_manager = FileManager()


def load(
    file_path: Path | str | None = None, response_type: ResponseType = ""
) -> LoadedContent:
    return file_manager.load(file_path=file_path, response_type=response_type)


def save(
    content: StructuredData | str,
    file_path: Path | str | None = None,
    sort_keys: bool = True,
) -> None:
    file_manager.save(content=content, file_path=file_path, sort_keys=sort_keys)


def resolve_data(content: str, default: ResponseType = "") -> ResolvedContent:
    return file_manager.resolve_data(content, default=default)


def load_txt(file_path: Path | str | None = None) -> str:
    return file_manager.load_text(file_path=file_path, default="txt")


def save_txt(content: str, file_path: Path | str | None = None) -> None:
    file_manager.save_text(content=content, file_path=file_path, default="txt")


def load_lines(
    file_path: Path | str | None = None, stripped: bool = False
) -> list[str]:
    return file_manager.load_lines(file_path=file_path, stripped=stripped)


def save_lines(lines: list[str] | str, file_path: Path | str | None = None) -> None:
    file_manager.save_lines(lines=lines, file_path=file_path)


def load_json(
    file_path: Path | str | None = None, default: ResponseType = ""
) -> ResolvedContent:
    return file_manager.load_json(file_path=file_path, default=default)


def save_json(
    data: StructuredData, file_path: Path | str | None = None, sort_keys: bool = True
) -> None:
    file_manager.save_json(data=data, file_path=file_path, sort_keys=sort_keys)


def load_md(file_path: Path | str | None = None) -> str:
    return file_manager.load_text(file_path=file_path, default="md")


def save_md(content: str, file_path: Path | str | None = None) -> None:
    file_manager.save_text(content=content, file_path=file_path, default="md")


def load_html(file_path: Path | str | None = None) -> str:
    return file_manager.load_text(file_path=file_path, default="html")


def save_html(content: str, file_path: Path | str | None = None) -> None:
    file_manager.save_text(content=content, file_path=file_path, default="html")


def load_py(file_path: Path | str | None = None) -> str:
    return file_manager.load_text(file_path=file_path, default="py")


def save_py(content: str, file_path: Path | str | None = None) -> None:
    file_manager.save_text(content=content, file_path=file_path, default="py")


def load_yaml(
    file_path: Path | str | None = None, default: ResponseType = ""
) -> ResolvedContent:
    return file_manager.load_yaml(file_path=file_path, default=default)


def save_yaml(data: StructuredData, file_path: Path | str | None = None) -> None:
    file_manager.save_yaml(data=data, file_path=file_path)
