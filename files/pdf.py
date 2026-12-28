"""Extract PDF form fields with optional PyMuPDF support."""

import warnings

from ..regex import to_snake_case
from ..types import PathLike

warnings.filterwarnings("ignore", module=r"pymupdf(\..*)?")
warnings.filterwarnings("ignore", module=r"mupdf(\..*)?")


def read_pdf(file: PathLike, snake_case: bool = True) -> dict[str, str | bool]:
    """Read form fields from a PDF.

    Parameters
    ----------
    file : PathLike
        Path to the PDF file.
    snake_case : bool, default=True
        Convert field names to snake_case if True.

    Returns
    -------
    dict[str, str | bool]
        Field names mapped to text, checkbox, radio button, or signature
        values. Returns an empty dictionary for invalid PDFs.
    """
    import pymupdf

    fields: dict[str, str | bool] = {}

    try:
        with pymupdf.open(file) as doc:
            for page in doc:
                for widget in page.widgets():
                    assert isinstance(widget, pymupdf.Widget)
                    name = str(widget.field_name)
                    kind = widget.field_type_string
                    value = str(widget.field_value).strip()

                    if kind in ("CheckBox", "RadioButton"):
                        value = value.lower() == str(widget.on_state()).lower()
                    elif kind == "Signature":
                        value = bool(widget.is_signed)

                    if name in fields:
                        if isinstance(value, bool) and isinstance(fields[name], bool):
                            fields[name] |= value  # type: ignore
                            continue

                        base = name
                        index = 1
                        while name in fields:
                            name = f"{base} {index:02d}"
                            index += 1

                    fields[name] = value

    except (OSError, RuntimeError, ValueError):
        pass

    return {
        (to_snake_case(name) if snake_case else name): value
        for name, value in fields.items()
    }
