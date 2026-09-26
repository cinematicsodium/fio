"""CSV and Excel I/O regression checks."""

from datetime import date
from pathlib import Path

import polars as pl
import pytest
from fastexcel import CalamineError
from openpyxl import Workbook

from fio.excel import read_csv, read_excel, save_csv, save_excel
from fio.paths import fiopath


@pytest.mark.parametrize("separator", [",", "\t", ";"])
def test_read_csv_uses_headers_and_separator(tmp_path: Path, separator: str) -> None:
    """Read header-keyed rows for each supported separator.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Temporary directory containing the CSV file.
    separator : str
        Delimiter used for the test data.
    """
    source = tmp_path / "items.csv"
    source.write_text(f"name{separator}count\nnotebook{separator}2\n")

    assert read_csv(source, separator=separator) == [{"name": "notebook", "count": 2}]
    assert fiopath.csv_file.name == "file.csv"


@pytest.mark.parametrize(
    ("data", "separator", "expected"),
    [
        ([{"name": "notebook", "count": 2}], ";", [{"name": "notebook", "count": 2}]),
        (
            {"name": ["notebook", "pen"], "count": [2, 3]},
            "\t",
            [
                {"name": "notebook", "count": 2},
                {"name": "pen", "count": 3},
            ],
        ),
    ],
)
def test_save_csv_accepts_rows_and_columns(
    tmp_path: Path,
    data: list[dict] | dict[str, list],
    separator: str,
    expected: list[dict],
) -> None:
    """Write supported CSV data shapes.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Temporary directory containing the CSV file.
    data : list[dict] or dict[str, list]
        Input data written to CSV.
    separator : str
        Delimiter used to write and read the file.
    expected : list[dict]
        Expected typed rows.
    """
    source = tmp_path / "items.csv"

    save_csv(data, source, separator=separator)

    assert read_csv(source, separator=separator) == expected


def test_save_csv_rejects_mismatched_columns(tmp_path: Path) -> None:
    """Reject unequal columns before creating the output file.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Temporary directory for the prospective CSV file.
    """
    source = tmp_path / "items.csv"

    with pytest.raises(pl.exceptions.ShapeError):
        save_csv({"name": ["notebook", "pen"], "count": [2]}, source)

    assert not source.exists()


def test_csv_defaults_to_tabs(tmp_path: Path) -> None:
    """Use tabs when no CSV separator is supplied.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Temporary directory containing the CSV file.
    """
    source = tmp_path / "items.csv"

    save_csv([{"name": "notebook", "count": 2}], source)

    assert source.read_text() == "name\tcount\nnotebook\t2\n"
    assert read_csv(source) == [{"name": "notebook", "count": 2}]


def test_csv_read_options(tmp_path: Path) -> None:
    """Check selection, renaming, dates, headerless input, and parse errors."""
    source = tmp_path / "items.csv"
    source.write_text("name\tday\nnotebook\t2026-09-25\n")
    assert read_csv(
        source, columns=("day",), rename_mapping={"day": "date"}, to_dicts=False
    ) == {"date": [date(2026, 9, 25)]}
    assert read_csv(source, try_parse_dates=False)[0]["day"] == "2026-09-25"

    save_csv([{"name": "notebook", "count": 2}], source, include_header=False)
    assert read_csv(source, has_header=False) == [
        {"column_1": "notebook", "column_2": 2}
    ]
    source.write_text("count\n" + "2\n" * 101 + "bad\n")
    with pytest.raises(pl.exceptions.ComputeError):
        read_csv(source)
    assert read_csv(source, ignore_errors=True)[-1] == {"count": None}


@pytest.mark.parametrize("column_oriented", [False, True])
def test_excel_round_trip(tmp_path: Path, column_oriented: bool) -> None:
    """Round-trip both dictionary shapes through a named table."""
    rows = [{"name": "notebook", "count": 2}, {"name": "pen", "count": 3}]
    columns = {"name": ["notebook", "pen"], "count": [2, 3]}
    source = tmp_path / "nested" / "items.xlsx"
    save_excel(
        columns if column_oriented else rows,
        source,
        sheet_name="Items",
        table_name="Stock",
    )
    assert read_excel(source, sheet_name="Items") == rows
    assert read_excel(
        source,
        sheet_name="Items",
        table_name="Stock",
        columns=["count"],
        rename_mapping={"count": "quantity"},
        to_dicts=False,
    ) == {"quantity": [2, 3]}
    with pytest.raises(ValueError):
        read_excel(source, sheet_name="Missing")
    with pytest.raises(CalamineError):
        read_excel(source, sheet_name="Items", table_name="Missing")


def test_excel_empty_cells_and_headers(tmp_path: Path) -> None:
    """Retain null rows and columns unless requested otherwise."""
    source = tmp_path / "items.xlsx"
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Items"
    for row in (["name", None, "count"], ["a", None, 1], [None] * 3, ["b", None, 2]):
        sheet.append(row)
    workbook.save(source)
    workbook.close()
    rows = read_excel(source, sheet_name="Items")
    assert len(rows) == 3 and len(rows[0]) == 3
    assert all(value is None for value in rows[1].values())
    assert read_excel(
        source, sheet_name="Items", drop_empty_rows=True, drop_empty_cols=True
    ) == [{"name": "a", "count": 1}, {"name": "b", "count": 2}]

    save_excel(
        [{"name": "a", "count": 1}], source, sheet_name="Items", include_header=False
    )
    assert read_excel(source, sheet_name="Items", has_header=False) == [
        {"column_1": "a", "column_2": 1}
    ]


def test_writers_keep_late_keys_and_reject_unequal_columns(tmp_path: Path) -> None:
    """Keep sparse row keys beyond inference samples and validate before writing."""
    rows = [{"name": "a"}] * 101 + [{"name": "b", "late": "value"}]
    for suffix, save, read, options in (
        ("csv", save_csv, read_csv, {}),
        ("xlsx", save_excel, read_excel, {"sheet_name": "Items"}),
    ):
        source = tmp_path / "nested" / f"items.{suffix}"
        save(rows, source, **options)
        result = read(source, **options)
        assert len(result) == 102
        assert result[0] == {"name": "a", "late": None}
        assert result[-1] == {"name": "b", "late": "value"}
        original = source.read_bytes()
        with pytest.raises(pl.exceptions.ShapeError):
            save({"name": ["a", "b"], "count": [1]}, source, **options)
        assert source.read_bytes() == original
