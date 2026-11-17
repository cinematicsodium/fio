"""Read, write, and inspect CSV and Excel data."""

from collections.abc import Sequence
from contextlib import closing
from io import BytesIO
from pathlib import Path
from typing import Any
from warnings import filterwarnings

import polars as pl
from openpyxl import load_workbook
from polars import DataFrame
from pydantic import Field

from .files import XLSX_FILE
from .models import BaseModel
from .regex import to_snake_case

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


def read_csv(
    source: str | Path,
    *,
    has_header: bool = True,
    columns: Sequence[str] | None = None,
    separator: str = "\t",
    ignore_errors: bool = False,
    try_parse_dates: bool = True,
) -> pl.DataFrame:
    """Read a delimited file into row or column dictionaries.

    Parameters
    ----------
    source : str or pathlib.Path
        File to read.
    has_header : bool, default=True
        Use the first row as column names.
    columns : Sequence[str] or None, optional
        Source columns to select before renaming.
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
    DataFrame
        Raw DataFrame loaded from the CSV file.
    """
    df = pl.read_csv(
        source,
        has_header=has_header,
        columns=columns,
        separator=separator,
        ignore_errors=ignore_errors,
        try_parse_dates=try_parse_dates,
    )
    return df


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
        alnum = copy = to_snake_case(col).upper()
        while alnum in alnums:
            alnum = f"{copy}_{alnums.count(copy):03d}"
        alnums.append(alnum)
        mapping[col] = alnum
    return mapping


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


    Returns
    -------
    xlsxwriter.Workbook
        The generated workbook.
    """
    df = pl.DataFrame(data, orient="row" if isinstance(data, list) else None)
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
                columns = [
                    Column(
                        name=column.name,
                    )
                    for column in table.tableColumns
                ]
                worksheet.tables.append(
                    Table(
                        name=table.name,
                        columns=columns,
                    )
                )
            result.worksheets.append(worksheet)
    return result
