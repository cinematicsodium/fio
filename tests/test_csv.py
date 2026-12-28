"""CSV reader and writer regression checks."""

from datetime import date
from pathlib import Path

import polars as pl
import pytest

from fio.excel import read_csv, save_csv


@pytest.mark.parametrize("separator", [",", "\t", ";"])
def test_read_csv_uses_headers_and_separator(tmp_path: Path, separator: str) -> None:
    """Read header-keyed rows for each supported separator."""
    source = tmp_path / "items.csv"
    source.write_text(f"name{separator}count\nnotebook{separator}2\n")

    result = read_csv(source, separator=separator)

    assert result.to_dicts() == [{"name": "notebook", "count": 2}]


@pytest.mark.parametrize(
    ("data", "separator"),
    [
        ([{"name": "notebook", "count": 2}], ";"),
        ({"name": ["notebook", "pen"], "count": [2, 3]}, "\t"),
    ],
)
def test_save_csv_accepts_rows_and_columns(
    tmp_path: Path,
    data: list[dict[str, object]] | dict[str, list[object]],
    separator: str,
) -> None:
    """Write row and column dictionaries and read them back."""
    source = tmp_path / "items.csv"

    save_csv(data, source, separator=separator)

    assert read_csv(source, separator=separator).to_dicts() == (
        [{"name": "notebook", "count": 2}]
        if isinstance(data, list)
        else [
            {"name": "notebook", "count": 2},
            {"name": "pen", "count": 3},
        ]
    )


def test_save_csv_rejects_mismatched_columns(tmp_path: Path) -> None:
    """Reject unequal columns before creating the output file."""
    source = tmp_path / "items.csv"

    with pytest.raises(pl.exceptions.ShapeError):
        save_csv({"name": ["notebook", "pen"], "count": [2]}, source)

    assert not source.exists()


def test_csv_defaults_to_tabs(tmp_path: Path) -> None:
    """Use tabs when no CSV separator is supplied."""
    source = tmp_path / "items.csv"

    save_csv([{"name": "notebook", "count": 2}], source)

    assert source.read_text() == "name\tcount\nnotebook\t2\n"
    assert read_csv(source).to_dicts() == [{"name": "notebook", "count": 2}]


def test_csv_read_options(tmp_path: Path) -> None:
    """Check column selection, dates, headerless input, and parse errors."""
    source = tmp_path / "items.csv"
    source.write_text("name\tday\nnotebook\t2026-09-25\n")

    selected = read_csv(source, columns=("day",))
    assert selected.to_dicts() == [{"day": date(2026, 9, 25)}]
    assert read_csv(source, try_parse_dates=False).to_dicts()[0]["day"] == (
        "2026-09-25"
    )

    save_csv([{"name": "notebook", "count": 2}], source, include_header=False)
    assert read_csv(source, has_header=False).to_dicts() == [
        {"column_1": "notebook", "column_2": 2}
    ]

    source.write_text("count\n" + "2\n" * 101 + "bad\n")
    with pytest.raises(pl.exceptions.ComputeError):
        read_csv(source)
    assert read_csv(source, ignore_errors=True).to_dicts()[-1] == {"count": None}


def test_save_csv_keeps_late_row_keys(tmp_path: Path) -> None:
    """Keep columns that first appear after schema inference samples."""
    rows = [{"name": "a"}] * 101 + [{"name": "b", "late": "value"}]
    source = tmp_path / "items.csv"

    save_csv(rows, source)
    result = read_csv(source).to_dicts()

    assert len(result) == 102
    assert result[0] == {"name": "a", "late": None}
    assert result[-1] == {"name": "b", "late": "value"}

    original = source.read_bytes()
    with pytest.raises(pl.exceptions.ShapeError):
        save_csv({"name": ["a", "b"], "count": [1]}, source)
    assert source.read_bytes() == original
