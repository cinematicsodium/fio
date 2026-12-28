"""Read, write, and inspect Excel workbooks."""

from contextlib import closing
from io import BytesIO
from pathlib import Path
from typing import Any
from warnings import filterwarnings

import polars as pl
from openpyxl import load_workbook
from openpyxl.worksheet.cell_range import CellRange
from pydantic import Field

from .models import BaseModel
from .paths import XLSX_FILE
from .tabular import column_name_map, df_to_strings, read_csv, save_csv

__all__ = [
    "Column",
    "Table",
    "Workbook",
    "Worksheet",
    "column_name_map",
    "df_to_strings",
    "inspect_workbook",
    "read_csv",
    "read_excel",
    "save_csv",
    "write_excel",
]

filterwarnings("ignore", category=UserWarning, module="openpyxl")


class Column(BaseModel):
    name: str
    data: list[Any] = Field(default_factory=list)

    def __enter__(self):
        return self.data


class Table(BaseModel):
    name: str
    columns: list[Column] = Field(default_factory=list)

    def __enter__(self):
        return self.columns


class Worksheet(BaseModel):
    name: str
    tables: list[Table] = Field(default_factory=list)

    def __enter__(self):
        return self.tables


class Workbook(BaseModel):
    path: Path
    worksheets: list[Worksheet] = Field(default_factory=list)

    def __enter__(self):
        return self.worksheets


def read_excel(
    source: str | Path | BytesIO | None = None,
    *,
    sheet_name: str | None = None,
    table_name: str | None = None,
    has_header: bool = True,
    columns: list[str] | None = None,
    drop_empty_rows: bool = True,
    drop_empty_cols: bool = True,
    infer_schema_length: int | None = 5_000,
    include_file_paths: str | None = None,
    normalize_columns: bool = False,
    to_strings: bool = False,
) -> pl.DataFrame:
    """Read an Excel worksheet or named table into a Polars DataFrame.

    Parameters
    ----------
    source : str or pathlib.Path or io.BytesIO
        Workbook to read using Polars' calamine engine (requires fastexcel).
    sheet_name : str
        Worksheet containing the data or named table.
    table_name : str or None, optional
        Named table to read from the worksheet.
    has_header : bool, default=True
        Use the first row as column names.
    columns : list[str] or None, optional
        Column names to read. The default reads all columns.
    drop_empty_rows : bool, default=True
        Remove rows containing only null values.
    drop_empty_cols : bool, default=True
        Remove unnamed empty columns according to Polars' rules.
    infer_schema_length : int | None, default=5_000
        The maximum number of rows to scan for schema inference.
    include_file_paths : str or None, optional
        Include the path of the source file(s) as a column with this name.
    normalize_columns : bool, default=False
        Rename columns to normalized alphanumeric identifiers.
    to_strings : bool, default=False
        Convert all columns to strings.

    Returns
    -------
    DataFrame
        Raw DataFrame loaded from the Excel file.
    """
    source = source or XLSX_FILE
    df = pl.read_excel(
        source,
        sheet_name=sheet_name,
        table_name=table_name,
        has_header=has_header,
        columns=columns,
        infer_schema_length=infer_schema_length,
        include_file_paths=include_file_paths,
        drop_empty_rows=drop_empty_rows,
        drop_empty_cols=drop_empty_cols,
    )
    if normalize_columns:
        df = df.rename(column_name_map(df.columns))
    if to_strings:
        df = df_to_strings(df)
    return df


def write_excel(
    data: dict[str, Any] | list[dict[str, Any]] | pl.DataFrame,
    workbook: str | Path | BytesIO | None = None,
    worksheet: str | None = None,
    table_name: str | None = None,
    float_precision: int = 4,
    float_to_percentage: bool = False,
    autofit: bool = True,
) -> None:
    """Write data to an Excel workbook.

    Parameters
    ----------
    workbook : str, Path, BytesIO, or None, default=None
        Path to the output Excel file.
    data : dict, list, or pl.DataFrame
        Data to write. Dictionaries may contain columns of values;
        lists may contain row dictionaries or sequences.
    worksheet : str or None, default=None
        Name of the target worksheet.
    table_name : str or None, default=None
        Name of the target table.
    """
    df = pl.DataFrame(
        data, orient="row" if isinstance(data, list) else None, infer_schema_length=None
    )
    header_format = {"font_name": "Consolas", "font_size": 10, "bold": True}
    column_formats = {
        pl.selectors.date(): "yyyy-mm-dd",
        pl.selectors.datetime(): "yyyy-mm-dd hh:mm:ss",
        tuple(df.columns): {"font_name": "Consolas", "font_size": 10},
    }

    workbook = workbook or XLSX_FILE

    df.write_excel(
        workbook=workbook,
        worksheet=worksheet,
        table_name=table_name,
        float_precision=float_precision,
        autofit=autofit,
        column_formats=column_formats,  # type: ignore
        header_format=header_format,
    )


def inspect_workbook(
    file: str | Path,
    stream: BytesIO | None = None,
) -> Workbook:
    """Describe worksheets, named tables, and their first five data rows.

    Parameters
    ----------
    file : str or pathlib.Path
        XLSX or XLSM workbook to inspect.
    stream : io.BytesIO or None, optional
        Stream containing the workbook data; used instead of file if provided.

    Returns
    -------
    Workbook
        Input path and worksheets in workbook order, including sheets without
        tables.

    Notes
    -----
    Formula samples use cached results; formulas are not calculated. File and
    workbook-reading errors propagate to the caller.
    """
    path = Path(file).resolve()
    source = stream if stream is not None else path
    result = Workbook(path=path)
    with closing(load_workbook(source, read_only=False, data_only=True)) as src:
        for sheet in src.worksheets:
            worksheet = Worksheet(name=sheet.title)
            for table in sheet.tables.values():
                bounds = CellRange(table.ref)
                start = bounds.min_row + (table.headerRowCount or 0)
                end = min(bounds.max_row - (table.totalsRowCount or 0), start + 4)
                columns = [
                    Column(
                        name=column.name,
                        data=[
                            sheet.cell(row, index).value
                            for row in range(start, end + 1)
                        ],
                    )
                    for index, column in enumerate(table.tableColumns, bounds.min_col)
                ]
                worksheet.tables.append(Table(name=table.name, columns=columns))
            result.worksheets.append(worksheet)
    return result
