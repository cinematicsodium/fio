"""Read, write, and inspect CSV and Excel data."""

from collections.abc import Sequence
from contextlib import closing
from pathlib import Path
from typing import Any, TypedDict
from warnings import filterwarnings

import polars as pl
from openpyxl import load_workbook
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


class TableDict(TypedDict):
    table_name: str
    column_names: list[str]


class WorksheetDict(TypedDict):
    sheet_name: str
    tables: list[TableDict]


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


def read_excel(
    source: str | Path,
    *,
    sheet_name: str,
    table_name: str | None = None,
    has_header: bool = True,
    columns: list[str] | None = None,
    rename_mapping: dict[str, str] | None = None,
    drop_empty_rows: bool = False,
    drop_empty_cols: bool = False,
    to_dicts: bool = True,
) -> list[dict[str, Any]] | dict[str, list[Any]]:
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
    to_dicts : bool, default=True
        Return row dictionaries; otherwise return column lists.

    Returns
    -------
    list[dict[str, Any]] or dict[str, list[Any]]
        Data with Polars-inferred types and null values represented by None.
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
    return df.to_dicts() if to_dicts else df.to_dict(as_series=False)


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


def inspect_workbook(file: str | Path):
    _load_wb = lambda: load_workbook(file, read_only=False, data_only=False)
    worksheets: list[Worksheet] = []
    with closing(_load_wb()) as src_workbook:
        worksheets.extend(
            Worksheet(
                sheet_name=sheet.title,
                tables=[Table(table_name=table_name) for table_name in sheet.tables],
            )
            for sheet in src_workbook.worksheets
        )

    for sheet in worksheets:
        for table in sheet.tables[:]:
            columns = _extract_columns(file, sheet.sheet_name, table.table_name)
            if not columns:
                sheet.tables.remove(table)
                continue
            table.columns.extend(columns)


def _extract_columns(
    file: str | Path, sheet_name: str | None = None, table_name: str | None = None
):
    from .text import normalize

    columns: list[Column] = []
    try:
        df = pl.read_excel(
            source=file,
            sheet_name=sheet_name,
            table_name=table_name,
        )
        if not df.columns:
            return columns

        col_data = df.to_dict(as_series=False)
        for col_name, col_values in col_data.items():
            column = Column(
                column_name=col_name,
                sample_data=[
                    (val if isinstance(val, str) else normalize(str(val)))
                    for val in col_values[:5]
                ],
            )
            columns.append(column)
    except Exception:
        pass
    return columns
