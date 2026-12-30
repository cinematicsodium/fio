"""Read, write, and inspect Excel workbooks."""

from io import BytesIO
from pathlib import Path
from typing import Any
from warnings import filterwarnings

import polars as pl

from .paths import XLSX_FILE
from .tabular import column_name_map, df_to_strings, read_csv, save_csv
from .workbook import (
    Column,
    Table,
    Workbook,
    WorkbookInspector,
    Worksheet,
    inspect_workbook,
)

__all__ = [
    "Column",
    "Table",
    "Workbook",
    "WorkbookInspector",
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
