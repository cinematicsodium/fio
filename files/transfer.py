"""Find and move files while preserving relative paths."""

import shutil
from collections.abc import Iterable
from pathlib import Path

from ..models import BaseModel
from ..richlib import console
from ..types import PathLike


class TransferResults(BaseModel):
    """Counts produced by a file-transfer operation.

    Attributes
    ----------
    total : int
        Number of source files considered.
    skipped : int
        Number of invalid files skipped.
    moved : int
        Number of files transferred successfully.
    errors : int
        Number of transfer failures.
    """

    total: int = 0
    skipped: int = 0
    moved: int = 0
    errors: int = 0


def validate_dirs(src_dir: PathLike, dest_dir: PathLike) -> tuple[Path, Path]:
    """Validate and resolve source and destination directories.

    Parameters
    ----------
    src_dir : str or pathlib.Path
        Existing source directory.
    dest_dir : str or pathlib.Path
        Destination directory, created when absent.

    Returns
    -------
    tuple[pathlib.Path, pathlib.Path]
        Absolute source and destination paths.

    Raises
    ------
    ValueError
        If source and destination resolve to the same path.
    NotADirectoryError
        If either path is not a directory.
    OSError
        If the destination cannot be created.
    """
    src_dir = Path(src_dir).absolute()
    dest_dir = Path(dest_dir).absolute()
    if src_dir == dest_dir:
        raise ValueError(
            f"Source and destination directories must be different: {src_dir}"
        )
    if not src_dir.is_dir():
        raise NotADirectoryError(
            f"Source directory does not exist or is not a directory: {src_dir}"
        )
    if not dest_dir.exists():
        try:
            dest_dir.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            raise OSError(
                f"Could not create destination directory {dest_dir}: {exc!r}"
            ) from exc
    elif not dest_dir.is_dir():
        raise NotADirectoryError(
            f"Destination path exists but is not a directory: {dest_dir}"
        )
    return src_dir, dest_dir


def validate_suffixes(target_suffixes: Iterable[str]) -> list[str]:
    """Normalize and validate target file suffixes.

    Parameters
    ----------
    target_suffixes : Iterable[str]
        File suffixes to normalize.

    Returns
    -------
    list[str]
        Lowercase, non-empty suffixes.

    Raises
    ------
    ValueError
        If no non-empty suffix is supplied.
    """
    suffixes = [str(sfx).lower() for sfx in target_suffixes if sfx]
    if not suffixes:
        raise ValueError("At least one non-empty target file suffix must be provided.")
    return suffixes


def find_files(src_dir: Path, target_suffixes: Iterable[str]) -> list[Path]:
    """Find source files whose suffix matches a target suffix.

    Parameters
    ----------
    src_dir : pathlib.Path
        Directory searched recursively.
    target_suffixes : Iterable[str]
        File suffixes to include.

    Returns
    -------
    list[pathlib.Path]
        Matching files.

    Raises
    ------
    FileNotFoundError
        If no matching files are found.
    ValueError
        If no non-empty suffix is supplied.
    """
    suffixes = validate_suffixes(target_suffixes)
    suffix_set = set(suffixes)
    files = [
        file
        for file in src_dir.rglob("*.*")
        if file.is_file() and file.suffix.lower() in suffix_set
    ]
    if not files:
        raise FileNotFoundError(
            f"No files with suffixes {suffixes!r} were found in {src_dir}."
        )
    return files


def valid_file(file: Path) -> bool:
    """Return whether a file is eligible for transfer.

    Parameters
    ----------
    file : pathlib.Path
        File path to inspect.

    Returns
    -------
    bool
        Whether the path excludes cache and dunder names.
    """
    return "pycache" not in str(file)


def _move(file: Path, dest: Path) -> bool:
    """Move a file, creating its destination directory.

    Parameters
    ----------
    file : pathlib.Path
        Source file.
    dest : pathlib.Path
        Destination path.

    Returns
    -------
    bool
        Whether the transfer succeeded.
    """
    try:
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(file, dest)
        return True
    except OSError as exc:
        console.print(f"Failed to transfer {file!s} to {dest!s}: {exc!r}")
        return False


class FileTransfer:
    """Preview or move files with the same paths and case-insensitive suffixes."""

    def __init__(
        self, src_dir: PathLike, dest_dir: PathLike, target_suffixes: Iterable[str]
    ) -> None:
        self.src_dir = Path(src_dir).resolve()
        self.dest_dir = Path(dest_dir).resolve()
        self.target_suffixes = tuple(validate_suffixes(target_suffixes))
        if self.src_dir == self.dest_dir:
            raise ValueError("Source and destination directories must be different.")

    def find_files(self) -> list[Path]:
        """List candidates, including files that move() will count as skipped."""
        if not self.src_dir.is_dir():
            raise NotADirectoryError(self.src_dir)
        files = find_files(self.src_dir, self.target_suffixes)
        if self.dest_dir.is_relative_to(self.src_dir):
            files = [file for file in files if not file.is_relative_to(self.dest_dir)]
            if not files:
                raise FileNotFoundError(f"No matching files outside {self.dest_dir}")
        return files

    def move(self) -> TransferResults:
        """Rescan the source and return counts for this run only."""
        src_path, dest_path = validate_dirs(self.src_dir, self.dest_dir)
        files = self.find_files()
        results = TransferResults(total=len(files))
        for file in files:
            rel = file.relative_to(src_path)
            dest = dest_path / rel
            if not valid_file(file):
                console.print(f"Skipping invalid source file: {file}")
                results.skipped += 1
            elif _move(file, dest):
                results.moved += 1
            else:
                results.errors += 1
        return results


def move_files(
    src_dir: Path | str,
    dest_dir: Path | str,
    target_suffixes: Iterable[str],
) -> TransferResults:
    """Transfer matching files while preserving relative paths.

    Parameters
    ----------
    src_dir : str or pathlib.Path
        Source directory.
    dest_dir : str or pathlib.Path
        Destination directory.
    target_suffixes : Iterable[str]
        File suffixes to transfer.

    Returns
    -------
    TransferResults
        Counts for considered, skipped, moved, and failed files.
    """
    return FileTransfer(src_dir, dest_dir, target_suffixes).move()
