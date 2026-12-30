"""Import and public-export regression checks."""

import subprocess
import sys

import fio
from fio import excel, files, paths, tabular


def test_pdf_dependency_is_lazy() -> None:
    """Keep the optional PDF reader out of a plain root import."""
    subprocess.run(
        [sys.executable, "-c", "import sys, fio; assert 'pymupdf' not in sys.modules"],
        check=True,
    )


def test_public_exports() -> None:
    """Resolve root exports and check compatibility with existing module imports."""
    assert all(hasattr(fio, name) for name in fio.__all__)
    assert fio.read_excel is excel.read_excel
    assert fio.read_csv is excel.read_csv is tabular.read_csv
    assert fio.save_csv is excel.save_csv is tabular.save_csv
    assert fio.XLSX_FILE is files.XLSX_FILE is paths.XLSX_FILE
    assert fio.read_json is files.read_json is files.structured.read_json
    assert fio.FileTransfer is files.FileTransfer is files.transfer.FileTransfer
    assert fio.WorkbookInspector is excel.WorkbookInspector
    assert fio.inspect_workbook is excel.inspect_workbook
    assert fio.move_files is files.move_files is files.transfer.move_files
    assert not any(
        hasattr(files, name) for name in ("read_csv", "save_csv", "write_csv")
    )
