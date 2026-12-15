"""Static and runtime checks for structured file readers."""

from pathlib import Path
from typing import Any, assert_type

import fio


def test_type_hint_only_affects_typing(tmp_path: Path) -> None:
    path = tmp_path / "data.json"
    path.write_text('[{"age": "25"}]', encoding="utf-8")
    rows = fio.read_json(path, type_hint=list[dict[str, int]])
    assert_type(rows, list[dict[str, int]])
    assert_type(fio.read_json(path), dict[Any, Any] | list[Any])
    assert rows == [{"age": "25"}]

    path = tmp_path / "data.yaml"
    path.write_text('age: "25"', encoding="utf-8")
    config = fio.read_yaml(path, type_hint=dict[str, int])
    assert_type(config, dict[str, int])
    assert_type(fio.read_yaml(path), dict | list | None)
    assert config == {"age": "25"}
