"""Read, write, and inspect CSV and Excel data."""

from collections.abc import Callable, Sequence
from contextlib import closing
from pathlib import Path
from typing import Any, Literal
from warnings import filterwarnings

import polars as pl
from openpyxl import load_workbook
from openpyxl.worksheet.cell_range import CellRange
from pydantic import Field

from .models import BaseModel

filterwarnings("ignore", category=UserWarning, module="openpyxl")


class Column(BaseModel):
    column_name: str
    sample_data: list[Any] = Field(default_factory=list)


class Table(BaseModel):
    table_name: str
    columns: list[Column] = Field(default_factory=list)


class Worksheet(BaseModel):
    sheet_name: str
    tables: list[Table] = Field(default_factory=list)


class Workbook(BaseModel):
    file_path: Path
    worksheets: list[Worksheet] = Field(default_factory=list)


def read_csv(
    source: str | Path,
    *,
    has_header: bool = True,
    columns: Sequence[str] | None = None,
    rename_mapping: dict[str, str] | None = None,
    separator: str = "\t",
    ignore_errors: bool = False,
    try_parse_dates: bool = True,
    to_dicts: bool = True,
) -> list[dict[str, Any]] | dict[str, list[Any]]:
    """Read a delimited file into row or column dictionaries.

    Parameters
    ----------
    source : str or pathlib.Path
        File to read.
    has_header : bool, default=True
        Use the first row as column names.
    columns : Sequence[str] or None, optional
        Source columns to select before renaming.
    rename_mapping : dict[str, str] or None, optional
        Map selected source column names to output names.
    separator : str, default="\\t"
        Single-byte column separator.
    ignore_errors : bool, default=False
        Continue when values cannot be parsed into the inferred types.
    try_parse_dates : bool, default=True
        Attempt to parse date and datetime columns.
    to_dicts : bool, default=True
        Return row dictionaries; otherwise return column lists.

    Returns
    -------
    list[dict[str, Any]] or dict[str, list[Any]]
        Data with Polars-inferred types and null values represented by None.
    """
    df = pl.read_csv(
        source,
        has_header=has_header,
        columns=columns,
        separator=separator,
        ignore_errors=ignore_errors,
        try_parse_dates=try_parse_dates,
    )
    if rename_mapping:
        df = df.rename(rename_mapping)
    return df.to_dicts() if to_dicts else df.to_dict(as_series=False)


def save_csv(
    data: dict[str, list[Any]] | list[dict[str, Any]],
    file: str | Path,
    *,
    include_header: bool = True,
    separator: str = "\t",
) -> None:
    """Write row or column dictionaries to a delimited file.

    Parameters
    ----------
    data : dict[str, list[Any]] or list[dict[str, Any]]
        Equal-length columns or row dictionaries. Missing row keys become nulls.
    file : str or pathlib.Path
        Destination to replace. Missing parent directories are created.
    include_header : bool, default=True
        Write column names as the first row.
    separator : str, default="\\t"
        Single-byte column separator.

    Raises
    ------
    polars.exceptions.ShapeError
        If column lists have unequal lengths.
    """
    df = pl.DataFrame(data, infer_schema_length=None)
    path = Path(file).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    df.write_csv(path, include_header=include_header, separator=separator)


Return = Literal["df", "dict", "list"]
DF_TYPES: dict[
    str,
    Callable[
        [pl.DataFrame], pl.DataFrame | dict[str, list[Any]] | list[dict[str, Any]]
    ],
] = {
    "df": lambda x: pl.DataFrame(x),
    "dict": lambda x: pl.DataFrame(x).to_dict(as_series=False),
    "list": lambda x: pl.DataFrame(x).to_dicts(),
}


def read_excel(
    source: str | Path,
    *,
    sheet_name: str | None = None,
    table_name: str | None = None,
    has_header: bool = True,
    columns: list[str] | None = None,
    rename_mapping: dict[str, str] | None = None,
    drop_empty_rows: bool = False,
    drop_empty_cols: bool = False,
    return_type: Return = "dict",
) -> pl.DataFrame | dict[str, list[Any]] | list[dict[str, Any]]:
    """Read an Excel worksheet or named table into dictionaries.

    Parameters
    ----------
    source : str or pathlib.Path
        Workbook to read using Polars' calamine engine (requires fastexcel).
    sheet_name : str
        Worksheet containing the data or named table.
    table_name : str or None, optional
        Named table to read from the worksheet.
    has_header : bool, default=True
        Use the first row as column names.
    columns : list[str] or None, optional
        Source columns to select before renaming.
    rename_mapping : dict[str, str] or None, optional
        Map selected source column names to output names.
    drop_empty_rows : bool, default=False
        Remove rows containing only null values.
    drop_empty_cols : bool, default=False
        Remove unnamed empty columns according to Polars' rules.
    return_type: str, default="list"
        ...
    Returns
    -------
    ...

    """
    df = pl.read_excel(
        source,
        sheet_name=sheet_name,
        table_name=table_name,
        has_header=has_header,
        columns=columns,
        drop_empty_rows=drop_empty_rows,
        drop_empty_cols=drop_empty_cols,
    )
    if rename_mapping:
        df = df.rename(rename_mapping)
    resolver = DF_TYPES.get(return_type)
    if resolver is None:
        raise ValueError()

    return resolver(df)


def save_excel(
    data: dict[str, list[Any]] | list[dict[str, Any]],
    file: str | Path,
    *,
    sheet_name: str,
    table_name: str | None = None,
    include_header: bool = True,
) -> None:
    """Write row or column dictionaries to a new XLSX workbook.

    Parameters
    ----------
    data : dict[str, list[Any]] or list[dict[str, Any]]
        Equal-length columns or row dictionaries. Missing row keys become nulls.
    file : str or pathlib.Path
        Destination to replace. Missing parent directories are created.
    sheet_name : str
        Name of the output worksheet.
    table_name : str or None, optional
        Name of the output table; generated by Polars when omitted.
    include_header : bool, default=True
        Write column names as the first row.

    Raises
    ------
    polars.exceptions.ShapeError
        If column lists have unequal lengths.
    """
    df = pl.DataFrame(data, infer_schema_length=None)
    path = Path(file).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    df.write_excel(
        path,
        worksheet=sheet_name,
        table_name=table_name,
        include_header=include_header,
    )


def inspect_workbook(file: str | Path) -> Workbook:
    """Describe worksheets, named tables, and their first five data rows.

    Parameters
    ----------
    file : str or pathlib.Path
        XLSX or XLSM workbook to inspect.

    Returns
    -------
    Workbook
        Input path and worksheets in workbook order, including sheets without
        tables. Each table contains its columns and up to five sample values
        per column. Samples retain native cell types and None for empty cells;
        headers and totals are excluded. Header-only tables retain their columns
        with empty sample lists.

    Notes
    -----
    Formula samples use cached results; formulas are not calculated. File and
    workbook-reading errors propagate to the caller.
    """
    path = Path(file).expanduser()
    result = Workbook(file_path=path)
    with closing(load_workbook(path, read_only=False, data_only=True)) as source:
        for sheet in source.worksheets:
            worksheet = Worksheet(sheet_name=sheet.title)
            for table in sheet.tables.values():
                min_col, min_row, max_col, max_row = CellRange(table.ref).bounds
                min_row += table.headerRowCount or 0
                max_row -= table.totalsRowCount or 0
                rows = (
                    list(
                        sheet.iter_rows(
                            min_row=min_row,
                            max_row=min(max_row, min_row + 4),
                            min_col=min_col,
                            max_col=max_col,
                            values_only=True,
                        )
                    )
                    if min_row <= max_row
                    else []
                )
                worksheet.tables.append(
                    Table(
                        table_name=table.name,
                        columns=[
                            Column(
                                column_name=column.name,
                                sample_data=[row[index] for row in rows],
                            )
                            for index, column in enumerate(table.tableColumns)
                        ],
                    )
                )
            result.worksheets.append(worksheet)
    return result
