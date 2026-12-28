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


def test_model_file_round_trip(tmp_path: Path) -> None:
    """Load both structured formats and serialize the model through the public API."""

    class Item(fio.BaseModel):
        name: str

    item = Item(name="pen")
    for suffix, writer in ((".json", fio.write_json), (".yaml", fio.write_yaml)):
        path = tmp_path / "nested" / f"item{suffix}"
        writer(item.to_dict(), path)
        assert Item.from_file(path) == item
    assert item.to_json() == fio.json_str(item.to_dict())
