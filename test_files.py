"""File-reader regression checks."""

from pathlib import Path

import pytest

from fio.files import read_csv, write_csv
from fio.paths import fiopath


@pytest.mark.parametrize("separator", [",", "\t", ";"])
def test_read_csv_uses_headers_and_separator(tmp_path: Path, separator: str) -> None:
    """Read header-keyed rows for each supported separator.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Temporary directory containing the CSV file.
    separator : str
        Delimiter used for the test data.
    """
    source = tmp_path / "items.csv"
    source.write_text(f"name{separator}count\nnotebook{separator}2\n")

    assert read_csv(source, sep=separator) == [{"name": "notebook", "count": "2"}]
    assert fiopath.csv_file.name == "file.csv"


@pytest.mark.parametrize(
    ("data", "separator", "expected"),
    [
        ([{"name": "notebook", "count": 2}], ";", [{"name": "notebook", "count": "2"}]),
        (
            {"name": ["notebook", "pen"], "count": [2, 3]},
            "\t",
            [
                {"name": "notebook", "count": "2"},
                {"name": "pen", "count": "3"},
            ],
        ),
    ],
)
def test_write_csv_accepts_rows_and_columns(
    tmp_path: Path,
    data: list[dict] | dict[str, list],
    separator: str,
    expected: list[dict],
) -> None:
    """Write supported CSV data shapes.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Temporary directory containing the CSV file.
    data : list[dict] or dict[str, list]
        Input data written to CSV.
    separator : str
        Delimiter used to write and read the file.
    expected : list[dict]
        Expected string-valued rows.
    """
    source = tmp_path / "items.csv"

    write_csv(data, source, sep=separator)

    assert read_csv(source, sep=separator) == expected


def test_write_csv_rejects_mismatched_columns(tmp_path: Path) -> None:
    """Reject unequal columns before creating the output file.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Temporary directory for the prospective CSV file.
    """
    source = tmp_path / "items.csv"

    with pytest.raises(ValueError):
        write_csv({"name": ["notebook", "pen"], "count": [2]}, source)

    assert not source.exists()


def test_csv_defaults_to_tabs(tmp_path: Path) -> None:
    """Use tabs when no CSV separator is supplied.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Temporary directory containing the CSV file.
    """
    source = tmp_path / "items.csv"

    write_csv([{"name": "notebook", "count": 2}], source)

    assert source.read_text() == "name\tcount\nnotebook\t2\n"
    assert read_csv(source) == [{"name": "notebook", "count": "2"}]
