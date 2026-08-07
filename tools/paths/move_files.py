import shutil
from pathlib import Path
from typing import Iterable
from rich import print, prompt
from ...utils.basemodel import BaseModel
from ...utils.typedefs import PathLike

DRY_RUN = True
SOURCE_DIR: Path | str = Path()
DEST_DIR: Path | str = "fio"
TARGET_SUFFIXES = {
    ".py",
}


class TransferResults(BaseModel):
    total: int = 0
    skipped: int = 0
    moved: int = 0
    errors: int = 0


def confirm():
    if DRY_RUN:
        return True
    return prompt.Confirm.ask(f"{DRY_RUN=}. Continue?")


def validate_dirs(src_dir: PathLike, dest_dir: PathLike):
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
                f"Could not create destination directory {dest_dir}: {exc}"
            ) from exc
    elif not dest_dir.is_dir():
        raise NotADirectoryError(
            f"Destination path exists but is not a directory: {dest_dir}"
        )
    return src_dir, dest_dir


def validate_suffixes(target_suffixes: Iterable[str]):
    suffixes = [str(sfx).lower() for sfx in target_suffixes if sfx]
    if not suffixes:
        raise ValueError("At least one non-empty target file suffix must be provided.")
    return suffixes


def find_files(src_dir: Path, target_suffixes: Iterable[str]):
    suffixes = validate_suffixes(target_suffixes)
    files = [
        file
        for file in src_dir.rglob("*.*")
        if file.is_file() and file.suffix.lower() in suffixes
    ]
    if not files:
        raise FileNotFoundError(
            f"No files with suffixes {suffixes!r} were found in {src_dir}."
        )
    return files


def valid_file(file: Path):
    text = str(file)
    return "__" not in text and "pycache" not in text


def _move(file: Path, dest: Path):
    try:
        if DRY_RUN:
            return True
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(file, dest)
        return True
    except Exception as exc:
        print(f"Failed to transfer {file!s} to {dest!s}: {exc}")
        return False


def move_files(
    src_dir: Path | str, dest_dir: Path | str, target_suffixes: Iterable[str]
):
    print("Moving files...")
    if not confirm():
        raise KeyboardInterrupt
    src_path, dest_path = validate_dirs(src_dir, dest_dir)
    print(
        f"src_dir={str(src_path)!r}\ndest_dir={str(dest_path)!r}\n{target_suffixes=!r}"
    )
    files = find_files(src_path, target_suffixes)
    results = TransferResults()
    results.total = len(files)
    for file in files:
        rel = file.relative_to(src_path)
        dest = dest_path / rel
        if not valid_file(file):
            print(f"Skipping invalid source file: {file}")
            results.skipped += 1
        elif _move(file, dest):
            results.moved += 1
        else:
            results.errors += 1
    return results


def main():
    try:
        src, dest = SOURCE_DIR, DEST_DIR
        targets = TARGET_SUFFIXES
        results = move_files(src, dest, targets)
        print(results.as_json())
    except Exception as e:
        print(f"An error occurred: {e}")
    except KeyboardInterrupt:
        print("Operation cancelled by user.")


if __name__ == "__main__":
    main()
