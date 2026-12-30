"""Excel reader, writer, and workbook inspection checks."""

from datetime import datetime
from io import BytesIO
from pathlib import Path

import polars as pl
import pytest
from fastexcel import CalamineError
from openpyxl import Workbook as OpenpyxlWorkbook
from openpyxl.worksheet.table import Table as OpenpyxlTable

from fio import WorkbookInspector
from fio.excel import inspect_workbook, read_excel, write_excel


@pytest.mark.parametrize("column_oriented", [False, True])
def test_excel_round_trip(tmp_path: Path, column_oriented: bool) -> None:
    """Round-trip row and column dictionaries through a named table."""
    rows = [{"name": "notebook", "count": 2}, {"name": "pen", "count": 3}]
    columns = {"name": ["notebook", "pen"], "count": [2, 3]}
    source = tmp_path / "items.xlsx"
    data = columns if column_oriented else rows

    write_excel(data, source, worksheet="Items", table_name="Stock")

    assert read_excel(source, sheet_name="Items").to_dicts() == rows
    assert read_excel(source, sheet_name="Items", table_name="Stock").to_dicts() == rows


def test_excel_reader_options(tmp_path: Path) -> None:
    """Select columns, normalize names, and convert values to strings."""
    source = tmp_path / "items.xlsx"
    write_excel(
        [{"Item Name": "Notebook", "Quantity": 2}],
        source,
        worksheet="Items",
    )

    assert read_excel(
        source,
        sheet_name="Items",
        columns=["Item Name"],
        normalize_columns=True,
    ).to_dicts() == [{"ITEM_NAME": "Notebook"}]
    assert read_excel(
        source,
        sheet_name="Items",
        columns=["Quantity"],
        to_strings=True,
    ).to_dicts() == [{"Quantity": "2"}]


def test_excel_empty_cells_and_headers(tmp_path: Path) -> None:
    """Retain or remove empty rows and columns according to reader options."""
    source = tmp_path / "items.xlsx"
    workbook = OpenpyxlWorkbook()
    sheet = workbook.active
    sheet.title = "Items"
    for row in (
        ["name", None, "count"],
        ["a", None, 1],
        [None] * 3,
        ["b", None, 2],
    ):
        sheet.append(row)
    workbook.save(source)
    workbook.close()

    kept = read_excel(
        source,
        sheet_name="Items",
        drop_empty_rows=False,
        drop_empty_cols=False,
    )
    assert len(kept) == 3
    assert len(kept.columns) == 3
    assert kept.to_dicts()[1][kept.columns[0]] is None

    dropped = read_excel(
        source,
        sheet_name="Items",
        drop_empty_rows=True,
        drop_empty_cols=True,
    )
    assert dropped.to_dicts() == [{"name": "a", "count": 1}, {"name": "b", "count": 2}]

    headerless = tmp_path / "headerless.xlsx"
    workbook = OpenpyxlWorkbook()
    sheet = workbook.active
    sheet.title = "Items"
    sheet.append(["a", 1])
    sheet.append(["b", 2])
    workbook.save(headerless)
    workbook.close()
    assert read_excel(headerless, sheet_name="Items", has_header=False).to_dicts() == [
        {"column_1": "a", "column_2": 1},
        {"column_1": "b", "column_2": 2},
    ]


def test_excel_reader_errors_for_missing_sheet_and_table(tmp_path: Path) -> None:
    """Propagate useful errors when worksheet or named table is absent."""
    source = tmp_path / "items.xlsx"
    write_excel([{"name": "notebook"}], source, worksheet="Items", table_name="Stock")

    with pytest.raises(ValueError):
        read_excel(source, sheet_name="Missing")
    with pytest.raises(CalamineError):
        read_excel(source, sheet_name="Items", table_name="Missing")


def test_write_excel_keeps_late_row_keys(tmp_path: Path) -> None:
    """Keep columns that first appear after schema inference samples."""
    rows = [{"name": "a"}] * 101 + [{"name": "b", "late": "value"}]
    source = tmp_path / "items.xlsx"

    write_excel(rows, source, worksheet="Items")
    result = read_excel(source, sheet_name="Items").to_dicts()

    assert len(result) == 102
    assert result[0] == {"name": "a", "late": None}
    assert result[-1] == {"name": "b", "late": "value"}

    original = source.read_bytes()
    with pytest.raises(pl.exceptions.ShapeError):
        write_excel({"name": ["a", "b"], "count": [1]}, source)
    assert source.read_bytes() == original


def test_inspect_workbook(tmp_path: Path) -> None:
    """Return ordered metadata and bounded typed samples, including empty tables."""
    source = tmp_path / "items.xlsx"
    workbook = OpenpyxlWorkbook()
    sheet = workbook.active
    sheet.title = "Items"
    sheet.append(["name", "count", "enabled", "day"])
    for index in range(7):
        sheet.append([f"item {index}", index, True, datetime(2026, 9, 25)])
    sheet["B3"] = None
    sheet.add_table(OpenpyxlTable(displayName="Stock", ref="A1:D8"))
    sheet["F1"], sheet["F2"], sheet["F3"] = "amount", 2, 99
    sheet.add_table(OpenpyxlTable(displayName="Totals", ref="F1:F3", totalsRowCount=1))
    sheet["H1"] = "empty"
    sheet.add_table(OpenpyxlTable(displayName="HeaderOnly", ref="H1:H1"))
    workbook.create_sheet("Notes")
    workbook.save(source)
    workbook.close()

    result = inspect_workbook(str(source))

    assert result.path == source.resolve()
    assert [sheet.name for sheet in result.worksheets] == ["Items", "Notes"]
    stock, totals, empty = result.worksheets[0].tables
    assert [table.name for table in result.worksheets[0].tables] == [
        "Stock",
        "Totals",
        "HeaderOnly",
    ]
    assert [column.name for column in stock.columns] == [
        "name",
        "count",
        "enabled",
        "day",
    ]
    assert stock.columns[0].data == [f"item {i}" for i in range(5)]
    assert stock.columns[1].data == [0, None, 2, 3, 4]
    assert stock.columns[2].data == [True] * 5
    assert stock.columns[3].data == [datetime(2026, 9, 25)] * 5
    assert totals.columns[0].data == [2]
    assert empty.columns[0].name == "empty"
    assert empty.columns[0].data == []
    assert result.worksheets[1].tables == []

    with pytest.raises(FileNotFoundError):
        inspect_workbook(tmp_path / "missing.xlsx")


def test_inspector_iteration_and_stream(tmp_path: Path) -> None:
    stream = BytesIO()
    book = OpenpyxlWorkbook()
    sheet = book.active
    sheet.append(["amount"])
    for value in range(8):
        sheet.append([value])
    sheet.add_table(OpenpyxlTable(displayName="Amounts", ref="A1:A9"))
    book.save(stream)
    book.close()
    path = tmp_path / "stream.xlsx"
    inspector = WorkbookInspector(path, stream, sample_rows=7)
    result = inspector.inspect()
    worksheet, = result
    table, = worksheet
    column, = table
    assert list(column) == list(range(7))
    assert result.model_dump()["worksheets"][0]["tables"][0]["name"] == "Amounts"
    assert inspector.inspect() == result
    metadata = inspect_workbook(path, stream, sample_rows=0)
    assert metadata.worksheets[0].tables[0].columns[0].data == []
    assert not stream.closed
    with pytest.raises(ValueError):
        WorkbookInspector(path, sample_rows=-1)
    with pytest.raises(TypeError):
        WorkbookInspector(path, sample_rows=1.5)
