"""Inspect named tables and sample their columns with openpyxl."""

from collections.abc import Iterator
from contextlib import closing
from io import BytesIO
from pathlib import Path
from typing import Any

from openpyxl import load_workbook
from openpyxl.worksheet.cell_range import CellRange
from openpyxl.worksheet.table import Table as ExcelTable
from openpyxl.worksheet.worksheet import Worksheet as ExcelSheet
from pydantic import Field

from .models import BaseModel


class Column(BaseModel):
    name: str
    data: list[Any] = Field(default_factory=list)

    def __iter__(self) -> Iterator[Any]:
        return iter(self.data)


class Table(BaseModel):
    name: str
    columns: list[Column] = Field(default_factory=list)

    def __iter__(self) -> Iterator[Column]:
        return iter(self.columns)


class Worksheet(BaseModel):
    name: str
    tables: list[Table] = Field(default_factory=list)

    def __iter__(self) -> Iterator[Table]:
        return iter(self.tables)


class Workbook(BaseModel):
    path: Path
    worksheets: list[Worksheet] = Field(default_factory=list)

    def __iter__(self) -> Iterator[Worksheet]:
        return iter(self.worksheets)


class WorkbookInspector:
    """Inspect an Excel path or a caller-owned stream with a per-table row limit."""

    def __init__(
        self,
        file: str | Path,
        stream: BytesIO | None = None,
        *,
        sample_rows: int = 5,
    ) -> None:
        if isinstance(sample_rows, bool) or not isinstance(sample_rows, int):
            raise TypeError("sample_rows must be an integer")
        if sample_rows < 0:
            raise ValueError("sample_rows must be nonnegative")
        self.path = Path(file).resolve()
        self.stream = stream
        self.sample_rows = sample_rows

    def inspect(self) -> Workbook:
        """Read the current workbook, using cached formula values."""
        source = self.stream if self.stream is not None else self.path
        with closing(load_workbook(source, data_only=True)) as book:
            return Workbook(
                path=self.path,
                worksheets=[self._read_sheet(sheet) for sheet in book.worksheets],
            )

    def _read_sheet(self, sheet: ExcelSheet) -> Worksheet:
        return Worksheet(
            name=sheet.title,
            tables=[self._read_table(sheet, table) for table in sheet.tables.values()],
        )

    def _read_table(self, sheet: ExcelSheet, table: ExcelTable) -> Table:
        bounds = CellRange(table.ref)
        start = bounds.min_row + (table.headerRowCount or 0)
        end = bounds.max_row + 1 - (table.totalsRowCount or 0)
        stop = min(end, start + self.sample_rows)
        return Table(
            name=table.name,
            columns=[
                Column(
                    name=column.name,
                    data=[sheet.cell(row, index).value for row in range(start, stop)],
                )
                for index, column in enumerate(table.tableColumns, bounds.min_col)
            ],
        )


def inspect_workbook(
    file: str | Path,
    stream: BytesIO | None = None,
    *,
    sample_rows: int = 5,
) -> Workbook:
    """Inspect worksheets and named tables, sampling up to five rows by default."""
    return WorkbookInspector(file, stream, sample_rows=sample_rows).inspect()
