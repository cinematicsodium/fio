"""Shared DataFrame transformation checks."""

from fio import column_name_map


def test_column_name_map_skips_used_suffixes() -> None:
    """Keep normalized names unique across repeated and pre-suffixed headers."""
    columns = ["Item Name", "Item Name 001", "item-name", "item_name", "Item Name 002"]
    assert column_name_map(columns) == {
        "Item Name": "ITEM_NAME",
        "Item Name 001": "ITEM_NAME_001",
        "item-name": "ITEM_NAME_002",
        "item_name": "ITEM_NAME_003",
        "Item Name 002": "ITEM_NAME_002_001",
    }
