"""Import and public-export regression checks."""


def test_public_exports() -> None:
    """Confirm that every declared root export resolves."""
    import fio

    assert all(hasattr(fio, name) for name in fio.__all__)
    assert fio.read_excel.__module__ == "fio.excel"
