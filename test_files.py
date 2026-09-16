"""File-reader regression checks."""

from pathlib import Path

import pytest

from fio.files import read_csv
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
