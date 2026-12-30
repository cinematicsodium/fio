"""File transfer previews and repeated moves."""

from pathlib import Path

import pytest

from fio import FileTransfer


def test_preview_and_repeat(tmp_path: Path) -> None:
    src = tmp_path / "in"
    dest = src / "archive"
    folder = src / "nested"
    folder.mkdir(parents=True)
    item = folder / "one.CSV"
    item.write_text("one")
    (src / "keep.txt").touch()
    transfer = FileTransfer(src, dest, iter([".csv"]))
    assert transfer.find_files() == [item]
    assert not dest.exists()
    assert transfer.move().moved == 1
    assert (dest / "nested/one.CSV").read_text() == "one"
    assert (src / "keep.txt").exists()
    with pytest.raises(FileNotFoundError):
        transfer.find_files()
    (src / "two.csv").touch()
    (src / "__pycache__").mkdir()
    (src / "__pycache__/skip.csv").touch()
    result = transfer.move()
    assert (result.total, result.moved, result.skipped, result.errors) == (2, 1, 1, 0)
    assert not (dest / "archive").exists()


def test_invalid_transfer(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        FileTransfer(tmp_path, tmp_path, [".txt"])
    with pytest.raises(ValueError):
        FileTransfer(tmp_path, tmp_path / "out", [])
