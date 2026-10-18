"""Read, write, and inspect CSV and Excel data."""

from collections.abc import Sequence
from contextlib import closing
from io import BytesIO
from pathlib import Path
from typing import Any
from warnings import filterwarnings

import polars as pl
from openpyxl import load_workbook
from openpyxl.worksheet.cell_range import CellRange
from polars import DataFrame
from pydantic import Field

from .models import BaseModel
from .regex import extract_alnums

filterwarnings("ignore", category=UserWarning, module="openpyxl")


class Column(BaseModel):
    name: str
    data: list[Any] = Field(default_factory=list)


class Table(BaseModel):
    name: str
    columns: list[Column] = Field(default_factory=list)


class Worksheet(BaseModel):
    name: str
    tables: list[Table] = Field(default_factory=list)


class Workbook(BaseModel):
    path: Path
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


def column_name_map(columns: Sequence[str]) -> dict[str, str]:
    """Map column names to normalized alphanumeric identifiers.

    Each column name is reduced to its alphanumeric characters (joined by
    underscores) and uppercased. When two names normalize to the same
    identifier, the later one receives a numeric suffix (e.g. ``FOO``,
    ``FOO_001``) to keep every key unique.

    Parameters
    ----------
    columns : Sequence[str]
        Original column names.

    Returns
    -------
    dict[str, str]
        Mapping from each original name to its normalized identifier.
    """
    mapping: dict[str, str] = {}
    alnums: list[str] = []

    for col in columns:
        alnum = copy = extract_alnums(col, str, sep="_").upper()
        while alnum in alnums:
            alnum = f"{copy}_{alnums.count(copy):03d}"
        alnums.append(alnum)
        mapping[col] = alnum
    return mapping


def read_excel(
    source: str | Path | BytesIO,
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
    """Read an Excel worksheet or named table into dictionaries.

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
    columns : columns: Sequence[int] or Sequence[str] or str or None, optional
        Columns to read from the sheet; if not specified, all columns are read. Can be given as a sequence of column names or indices, or a single column name.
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


def df_to_strings(
    df: DataFrame,
    *,
    columns: list[str] | None = None,
    fill_null: str | None = None,
):
    """
    Convert specified columns to strings, optionally filling null values.

    Parameters
    ----------
    df : DataFrame
        Input DataFrame.
    columns : list[str] or None, optional
        Columns to convert to strings.
    fill_null : str or None, optional
        Value to replace nulls with before conversion.

    Returns
    -------
    DataFrame
        DataFrame with specified columns converted to strings.
    """

    if columns is not None:
        df = df.select(columns)
    if fill_null is not None:
        df = df.fill_null(fill_null)
    return df.select(pl.all().cast(pl.String))


def save_excel(
    data: dict[str, list[Any]] | list[dict[str, Any]],
    file: str | Path,
    *,
    sheet_name: str,
    table_name: str | None = None,
    include_header: bool = True,
    infer_schema_length: int | None = None,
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
    infer_schema_length : int | None, optional
        Number of rows to use for schema inference.

    Raises
    ------
    polars.exceptions.ShapeError
        If column lists have unequal lengths.
    """
    df = pl.DataFrame(data, infer_schema_length=infer_schema_length)
    path = Path(file).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    df.write_excel(
        path,
        worksheet=sheet_name,
        table_name=table_name,
        include_header=include_header,
    )


def inspect_workbook(
    file: str | Path,
    stream: BytesIO | None = None,
    drop_empty_tables: bool = False,
    drop_empty_worksheets: bool = False,
) -> Workbook:
    """Describe worksheets, named tables, and their first five data rows.

    Parameters
    ----------
    file : str or pathlib.Path
        XLSX or XLSM workbook to inspect.
    stream : io.BytesIO or None, optional
        Stream containing the workbook data; used instead of file if provided.
    drop_empty_tables : bool, default=False
        Omit tables that have no columns.
    drop_empty_worksheets : bool, default=False
        Omit worksheets that have no tables.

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
    path = Path(file).resolve()
    source = stream if stream is not None else path
    result = Workbook(path=path)
    with closing(load_workbook(source, read_only=False, data_only=True)) as src:
        for sheet in src.worksheets:
            worksheet = Worksheet(name=sheet.title)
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
                columns = [
                    Column(
                        name=column.name,
                        data=[row[index] for row in rows],
                    )
                    for index, column in enumerate(table.tableColumns)
                ]
                if drop_empty_tables and not columns:
                    continue
                worksheet.tables.append(
                    Table(
                        name=table.name,
                        columns=columns,
                    )
                )
            if drop_empty_worksheets and not worksheet.tables:
                continue
            result.worksheets.append(worksheet)
    return result
