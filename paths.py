"""Default file paths and unique path selection."""

from dataclasses import dataclass
from pathlib import Path

from .types import PathLike


@dataclass
class FioPath:
    """Provide default file paths used by :mod:`fio.files`.

    Attributes
    ----------
    sandbox_name : str
        Name of the directory containing default files.
    """

    sandbox_name: str = "files"

    @property
    def cwd(self) -> Path:
        """Return the current working directory.

        Returns
        -------
        pathlib.Path
            Current working directory.
        """
        return Path.cwd()

    @property
    def sandbox_path(self) -> Path:
        """Return the directory containing default files.

        Returns
        -------
        pathlib.Path
            Default file directory.
        """
        return self.cwd / self.sandbox_name

    @property
    def csv(self) -> Path:
        """Return the default CSV file.

        Returns
        -------
        pathlib.Path
            Default CSV file.
        """
        return self.file(".csv")

    @property
    def html(self) -> Path:
        """Return the default HTML file.

        Returns
        -------
        pathlib.Path
            Default HTML file.
        """
        return self.file(".html")

    @property
    def json(self) -> Path:
        """Return the default JSON file.

        Returns
        -------
        pathlib.Path
            Default JSON file.
        """
        return self.file(".json")

    @property
    def md(self) -> Path:
        """Return the default Markdown file.

        Returns
        -------
        pathlib.Path
            Default Markdown file.
        """
        return self.file(".md")

    @property
    def ts(self) -> Path:
        """Return the default TypeScript file.

        Returns
        -------
        pathlib.Path
            Default TypeScript file.
        """
        return self.file(".ts")

    @property
    def tsv(self) -> Path:
        """Return the default TSV file.

        Returns
        -------
        pathlib.Path
            Default TSV file.
        """
        return self.file(".tsv")

    @property
    def txt(self) -> Path:
        """Return the default text file.

        Returns
        -------
        pathlib.Path
            Default text file.
        """
        return self.file(".txt")

    @property
    def xlsx(self) -> Path:
        """Return the default Excel file.

        Returns
        -------
        pathlib.Path
            Default Excel file.
        """
        return self.file(".xlsx")

    @property
    def yaml(self) -> Path:
        """Return the default YAML file.

        Returns
        -------
        pathlib.Path
            Default YAML file.
        """
        return self.file(".yaml")

    def file(self, suffix: str) -> Path:
        """Return a default sandbox file path.

        Parameters
        ----------
        suffix : str
            File suffix, with or without a leading dot.

        Returns
        -------
        pathlib.Path
            File path named `file.{suffix}` with an existing parent directory.
        """

        suffix = suffix if suffix.startswith(".") else f".{suffix}"
        path = self.sandbox_path / f"file{suffix}"
        path.parent.mkdir(parents=True, exist_ok=True)
        return path


fiopath = FioPath()
CSV_FILE = fiopath.csv
HTML_FILE = fiopath.html
JSON_FILE = fiopath.json
MD_FILE = fiopath.md
TSV_FILE = fiopath.tsv
TXT_FILE = fiopath.txt
XLSX_FILE = fiopath.xlsx
YAML_FILE = fiopath.yaml


def unique_path(value: PathLike) -> Path:
    """Return an unused version of a file or folder path."""
    path = Path(value)
    if not path.exists():
        return path

    paths = list(path.parent.iterdir())
    stem = path.stem
    counter = 2

    while path in paths:
        path = path.with_stem(f"{stem} _ {counter:03d}")
        counter += 1

    return path
