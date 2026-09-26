"""Import and public-export regression checks."""

import subprocess
import sys


def test_root_import_is_lazy() -> None:
    """Keep optional heavy dependencies out of a plain root import."""
    code = (
        "import sys, fio; "
        "assert {'faker', 'openpyxl', 'pandas', 'pydantic', 'pymupdf', 'rich'}"
        ".isdisjoint(sys.modules)"
    )
    subprocess.run([sys.executable, "-c", code], check=True)


def test_public_exports() -> None:
    """Confirm that every declared root export resolves."""
    import fio

    assert all(hasattr(fio, name) for name in fio.__all__)
    assert fio.read_excel.__module__ == "fio.excel"
    assert not any(hasattr(fio, name) for name in ("read_csv", "save_csv", "write_csv"))
    assert not any(
        hasattr(fio.files, name) for name in ("read_csv", "save_csv", "write_csv")
    )
