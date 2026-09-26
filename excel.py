"""Load CSV and Excel data into normalized records."""

from contextlib import closing
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, TypeAlias, TypedDict
from warnings import filterwarnings

import pandas as pd
import polars as pl
from openpyxl import load_workbook
from openpyxl.utils.cell import range_boundaries
from pydantic import Field

from fio import BaseModel

filterwarnings("ignore", category=UserWarning, module="openpyxl")

ExcelRow: TypeAlias = dict[str, Any]
_SUPPORTED = (".csv", ".xls", ".xlsm", ".xlsx")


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


@dataclass
class _RecordLoader:
    path: Path
    sheet_name: str | None = None
    table_name: str | None = None

    def load(self) -> list[ExcelRow]:
        """Load the configured file into normalized records.

        Parameters
        ----------
        None
            This method uses its configured attributes.

        Returns
        -------
        list[dict[str, Any]]
            Normalized row records.
        """
        self._validate()
        extension = self.path.suffix.lower()
        if extension == ".csv":
            frame = pd.read_csv(self.path)
        elif extension == ".xls":
            frame = self._read_excel("xlrd")
        elif self.table_name is not None:
            frame = self._read_table()
        else:
            frame = self._read_excel("openpyxl")
        return _frame_to_records(frame)

    def _validate(self) -> None:
        """Validate the configured path and Excel options.

        Parameters
        ----------
        None
            This method uses its configured attributes.

        Returns
        -------
        None
            This method returns after successful validation.

        Raises
        ------
        FileNotFoundError
            If the configured file does not exist.
        ValueError
            If the file type or options are invalid.
        """
        extension = self.path.suffix.lower()
        if not self.path.is_file():
            raise FileNotFoundError(f"File does not exist: {self.path}")
        if extension not in _SUPPORTED:
            supported = ", ".join(_SUPPORTED)
            raise ValueError(
                f"Unsupported file type: {extension or '<none>'}. "
                f"Supported file types: {supported}."
            )
        if extension == ".csv" and (
            self.sheet_name is not None or self.table_name is not None
        ):
            option = "sheet_name" if self.sheet_name is not None else "table_name"
            raise ValueError(f"{option} is not valid for CSV files.")
        if extension == ".xls" and self.table_name is not None:
            raise ValueError("Named tables are not supported for .xls files.")

    def _read_excel(self, engine: str) -> pd.DataFrame:
        """Read the configured workbook with a pandas engine.

        Parameters
        ----------
        engine : str
            Pandas Excel reader engine.

        Returns
        -------
        pandas.DataFrame
            Workbook rows.
        """
        return pd.read_excel(
            self.path,
            sheet_name=self.sheet_name or 0,
            engine=engine,  # type: ignore
        )  # type: ignore

    def _read_table(self) -> pd.DataFrame:
        """Read the configured named Excel table.

        Parameters
        ----------
        None
            This method uses its configured attributes.

        Returns
        -------
        pandas.DataFrame
            Named-table rows.

        Raises
        ------
        ValueError
            If the named table is absent.
        """
        workbook = load_workbook(
            self.path,
            read_only=False,
            data_only=True,
            keep_vba=self.path.suffix.casefold() == ".xlsm",
        )
        try:
            worksheets = (
                [workbook[self.sheet_name]]
                if self.sheet_name is not None
                else workbook.worksheets
            )
            for worksheet in worksheets:
                table = worksheet.tables.get(self.table_name)
                if table is None:
                    continue
                min_col, min_row, max_col, max_row = range_boundaries(table.ref)
                rows = worksheet.iter_rows(
                    min_row=min_row,
                    max_row=max_row,
                    min_col=min_col,
                    max_col=max_col,
                    values_only=True,
                )
                columns = next(rows, ())
                return pd.DataFrame(rows, columns=columns)
        finally:
            workbook.close()
        location = (
            f" in sheet {self.sheet_name!r}" if self.sheet_name is not None else ""
        )
        raise ValueError(f"Table {self.table_name!r} was not found{location}.")


def _parse(value: Any) -> Any:
    """Normalize a spreadsheet cell value.

    Parameters
    ----------
    value : Any
        Cell value to normalize.

    Returns
    -------
    Any
        An empty string for missing data, a float for numbers, a parsed
        datetime for ISO-formattable values, or the original value otherwise.
    """
    if pd.isna(value):
        return ""
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return float(value)
    elif hasattr(value, "isoformat") and callable(value.isoformat):
        return datetime.fromisoformat(value.isoformat())  # type: ignore
    return value


def _frame_to_records(frame: pd.DataFrame) -> list[ExcelRow]:
    """Convert a dataframe to records with unique column keys.

    Parameters
    ----------
    frame : pandas.DataFrame
        Dataframe to convert.

    Returns
    -------
    list[dict[str, Any]]
        Normalized row records.
    """
    frame.columns = _unique_keys(list(frame.columns))
    records = [
        {key: _parse(value) for key, value in row.items()}
        for row in frame.to_dict(orient="records")
    ]
    return records  # type: ignore


def _unique_keys(columns: list[Any]) -> list[str]:
    """Make duplicate or empty column names unique.

    Parameters
    ----------
    columns : list[Any]
        Source column names.

    Returns
    -------
    list[str]
        Unique string keys.
    """
    keys: list[str] = []
    counts: dict[str, int] = {}
    for column in columns:
        base = str(column) or "column"
        counts[base] = counts.get(base, 0) + 1
        keys.append(base if counts[base] == 1 else f"{base}_{counts[base]}")
    return keys


def read_excel(
    file_path: str | Path,
    *,
    sheet_name: str | None = None,
    table_name: str | None = None,
) -> list[ExcelRow]:
    """Load CSV or Excel rows as dictionaries with unique snake_case keys.

    Parameters
    ----------
    file_path : str or pathlib.Path
        CSV or Excel file to load.
    sheet_name : str or None, optional
        Worksheet to load. The first worksheet is used by default.
    table_name : str or None, optional
        Named Excel table to load.

    Returns
    -------
    list[dict[str, Any]]
        Row records with unique, normalized column names.

    Raises
    ------
    FileNotFoundError
        If the input file does not exist.
    ValueError
        If the file type or requested sheet/table options are invalid.
    """
    records = _RecordLoader(Path(file_path), sheet_name, table_name).load()
    return records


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
