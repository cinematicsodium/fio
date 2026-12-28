"""Read and write delimited files and transform Polars DataFrames."""

from collections.abc import Sequence
from pathlib import Path
from typing import Any

import polars as pl
from polars import DataFrame

from .regex import to_snake_case


def read_csv(
    source: str | Path,
    *,
    has_header: bool = True,
    columns: Sequence[str] | None = None,
    separator: str = "\t",
    ignore_errors: bool = False,
    try_parse_dates: bool = True,
) -> pl.DataFrame:
    """Read a delimited file into a Polars DataFrame.

    Parameters
    ----------
    source : str or pathlib.Path
        File to read.
    has_header : bool, default=True
        Use the first row as column names.
    columns : Sequence[str] or None, optional
        Source columns to select.
    separator : str, default="\\t"
        Single-byte column separator.
    ignore_errors : bool, default=False
        Continue when values cannot be parsed into the inferred types.
    try_parse_dates : bool, default=True
        Attempt to parse date and datetime columns.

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
    identifier, the later one receives the first available numeric suffix
    starting at ``_001``. Names are assigned in input order.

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
    next_suffix: dict[str, int] = {}

    for col in columns:
        base = to_snake_case(col).upper()
        name = base
        while name in next_suffix:
            suffix = next_suffix[base]
            next_suffix[base] += 1
            name = f"{base}_{suffix:03d}"
        next_suffix[name] = 1
        mapping[col] = name
    return mapping


def df_to_strings(
    df: DataFrame,
    *,
    columns: list[str] | None = None,
    fill_null: str | None = None,
):
    """Convert specified columns to strings, optionally filling null values.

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
