"""Regression checks for bounded and cached operations."""

from datetime import datetime
from pathlib import Path

import pytest

from fio.dates import to_datetime
from fio.files import move_files, write_text
from fio.numbers.combinations import find_combinations
from fio.paths import fiopath, is_path


def test_paths_are_cached_by_working_directory(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Cache path metadata without making it stale after a cwd change.

    Parameters
    ----------
    monkeypatch : pytest.MonkeyPatch
        Fixture used to change the working directory safely.
    tmp_path : pathlib.Path
        Temporary working directory.

    Returns
    -------
    None
        This function only makes assertions.
    """
    initial = fiopath.cwd_patterns
    assert fiopath.cwd_patterns is initial
    assert not is_path("ordinary value")
    assert is_path("directory/file.txt")

    monkeypatch.chdir(tmp_path)
    assert fiopath.cwd_patterns != initial


def test_combinations_fail_before_oversized_search() -> None:
    """Reject expensive searches while allowing large bounded inputs.

    Returns
    -------
    None
        This function only makes assertions.
    """
    with pytest.raises(ValueError, match="possible combinations"):
        find_combinations(range(21), -1)

    result = find_combinations(range(100), 50, min_size=1, max_size=1)
    assert result.matches == [(50,)]


def test_datetime_fast_path_preserves_fallback_formats() -> None:
    """Parse ISO values directly and retain non-ISO parsing.

    Returns
    -------
    None
        This function only makes assertions.
    """
    expected = datetime.fromisoformat("2026-08-28 12:34:56")
    assert to_datetime("2026-08-28 12:34:56") == expected
    assert to_datetime("08/28/2026 12:34:56") == expected


def test_move_files_leaves_unrelated_destination_directories(tmp_path: Path) -> None:
    """Move matches without rescanning or cleaning the destination tree.

    Parameters
    ----------
    tmp_path : pathlib.Path
        Temporary source and destination root.

    Returns
    -------
    None
        This function only makes assertions.
    """
    src = tmp_path / "src"
    dest = tmp_path / "dest"
    keep = dest / "keep"
    src.mkdir()
    keep.mkdir(parents=True)
    write_text("data", src / "item.txt")

    result = move_files(src, dest, [".txt"])

    assert result.moved == 1
    assert (dest / "item.txt").read_text() == "data"
    assert keep.is_dir()
