# fio

Python utilities for reading and writing files, importing spreadsheets, cleaning
text, handling paths and dates, and finding number combinations. Common helpers
are available directly through `import fio`.

## Local setup

Use Python 3.11 or newer. This checkout is a package directory without packaging
metadata; run Python from its parent directory, or put that parent on
`PYTHONPATH`.

```sh
cd /path/to/Python  # Contains fio/
python3 -m pip install Faker icecream rich 'pydantic>=2' typing_extensions PyYAML polars fastexcel openpyxl xlsxwriter tabulate
```

Polars uses `fastexcel` to read Excel workbooks and `xlsxwriter` to write them.
Install `PyMuPDF` to read PDF form fields:

```sh
python3 -m pip install PyMuPDF
```

Importing `fio` creates a `files/` directory in the current working directory.
The default `TXT_FILE`, `JSON_FILE`, `YAML_FILE`, and `CSV_FILE` paths point to
`files/file.txt`, `files/file.json`, `files/file.yaml`, and `files/file.csv`;
these constants and function defaults are captured at import time. Pass explicit
paths when working with your own files.

## Read and write files

```python
from pathlib import Path
from tempfile import TemporaryDirectory

import fio

with TemporaryDirectory() as directory:
    root = Path(directory)
    fio.write_json([{"age": 25}], root / "people.json")
    people = fio.read_json(root / "people.json", type_hint=list[dict[str, int]])
    assert people[0]["age"] == 25

    fio.write_yaml({"count": 3}, root / "config.yaml")
    config = fio.read_yaml(root / "config.yaml", type_hint=dict[str, int])
    assert config["count"] == 3

    fio.write_lines([" beta ", "alpha", "alpha", ""], root / "items.txt")
    assert fio.read_lines(root / "items.txt", all=True) == ["alpha", "beta"]
```

`read_json` and `read_yaml` accept an optional keyword-only `type_hint` argument
for editors and static type checkers. The readers do not validate or convert
values. A quoted `"25"` stays a string even with `type_hint=int`.

Writers create missing parent directories and replace existing file contents.
`write_text`, `write_json`, and `write_yaml` return the text written.
`write_lines` returns the prepared list of strings. An empty result leaves
the destination untouched.

`read_text` returns raw text. Text I/O uses UTF-8 and ignores encoding errors.
`write_text` serializes non-string inputs as JSON.

`json_str`, `yaml_str`, and `normalize` convert values such as paths, enums,
collections, and dates into serializable forms. Path formatting can shorten
paths relative to the working directory or its parent. Use `jprint`, `yprint`,
`pp`, or `pprint` for console output.

## Read and write CSV and Excel files

Import `read_csv`, `save_csv`, `read_excel`, and `save_excel` from `fio.excel`.
The old `fio.read_csv`, `fio.write_csv`, and `fio.files` CSV helpers are removed.
`fio.read_excel` remains available.

```python
from pathlib import Path
from tempfile import TemporaryDirectory

from fio.excel import read_csv, read_excel, save_csv, save_excel

with TemporaryDirectory() as directory:
    root = Path(directory)
    rows = [{"Item Name": "Notebook", "Quantity": 2}]
    save_csv(rows, root / "items.csv")
    assert read_csv(root / "items.csv") == rows

    save_excel(rows, root / "items.xlsx", sheet_name="Items", table_name="Stock")
    assert (
        read_excel(root / "items.xlsx", sheet_name="Items", table_name="Stock") == rows
    )
```

Both readers return row dictionaries by default. Set `to_dicts=False` for
`dict[str, list[Any]]`. Polars infers value types and retains missing values as
`None`; numbers are no longer forced to floats or missing cells to empty strings.
Column names retain their spelling unless changed by `rename_mapping`.
Use `columns` to select source names before renaming and `has_header=False` for
headerless data. Numeric-looking identifiers may lose leading zeros.

`read_csv(source, *, separator="\\t", ...)` defaults to tabs and date parsing.
Set `separator=","` for ordinary comma-separated files, `try_parse_dates=False`
to retain date strings, or `ignore_errors=True` to tolerate type parsing errors.

`read_excel(source, *, sheet_name, table_name=None, ...)` requires a worksheet
name and accepts Excel workbooks, including `.xls`, `.xlsx`, and `.xlsm`.
An optional named table must belong to that worksheet. Empty rows and columns
are retained by default. Use `drop_empty_rows=True` to remove null rows or
`drop_empty_cols=True` to remove unnamed empty columns (Polars retains named
columns even when all values are null). Read CSV files with `read_csv`.

`save_csv(data, file, *, include_header=True, separator="\\t")` and
`save_excel(data, file, *, sheet_name, table_name=None, include_header=True)`
accept either row dictionaries or equal-length column lists. Missing row keys
become nulls. Both return `None`, create missing parent directories, and replace
the destination. Unequal column lengths raise `polars.exceptions.ShapeError`
before the destination is opened. `save_excel` creates a new `.xlsx` workbook;
it does not append to or preserve sheets in an existing workbook.

`inspect_workbook(file)` returns a `Workbook` model containing the path,
worksheets, named tables, and columns for an `.xlsx` or `.xlsm` file. Each column
includes up to five sample values with native cell types and `None` for blanks.
Samples exclude headers and totals; formula values come from cached results.
Sheets without tables and header-only tables remain in the result. The workbook
is opened once, and read errors propagate to the caller.

## Read PDF forms

`read_pdf(file)` reads PDF **form fields**, returning a dictionary with
snake_case field names. It translates `yes`/`on` and `no`/`off` values into
booleans. It does not extract page text or perform OCR; unreadable or invalid
PDFs return an empty dictionary for the errors handled by the reader.

## Text, dates, and numbers

```python
from datetime import datetime

import fio

assert fio.extract_alnums("Room A-12") == ["Room", "A", "12"]
assert fio.extract_digits("12-34", str) == "1234"
assert fio.to_snake_case("Employee Name") == "employee_name"
assert fio.find_email("Contact: person@example.com") == "person@example.com"
assert fio.to_float("Total: 12.50") == 12.5
assert fio.to_int("12.9") == 12
assert fio.to_datetime("2026-09-05") == datetime(2026, 9, 5)
assert fio.sorted_unique([3, 1, 3]) == (1, 3)

groups = fio.find_combinations([1, 2, 3, 4], target=5, min_size=2, max_size=2)
assert groups.matches == [(4, 1), (3, 2)]
assert groups.limited_matches == [(4, 1), (3, 2)]
```

- `extract_alnums`, `extract_alphas`, `extract_digits`, and `extract_words`
  return lists by default; pass `str` as the second argument to join matches.
- `find_email` raises `ValueError` on no match by default. Pass
  `error_mode="ignore"` for a fallback (`None` unless `default` is supplied).
- `to_datetime` returns `None` by default when conversion fails. Use
  `operation="search"` to find a date inside longer text. `now()` returns the
  current local datetime without timezone information.
- `to_float` searches for a numeric substring and defaults to `0.0`;
  `to_int` converts that result to an integer, truncating toward zero.
- `find_combinations` uses exact sum equality and rejects searches exceeding
  1,000,000 candidate combinations. `matches` contains unique matching groups;
  `limited_matches` greedily selects groups without exceeding the cumulative
  occurrences available in the input. It is not an optimal allocation solver.
- `uuid_str(value, max_chars=None)` creates a deterministic uppercase UUID-based
  identifier without punctuation.

## Other helpers

| Import | Purpose |
| --- | --- |
| `fio.to_path`, `fio.is_path`, `fio.format_path` | Make absolute paths, detect path-like values, and format display paths. |
| `fio.unique_path` | Find an unused filename, adding ` [001]`, ` [002]`, etc.; does not create or reserve it. |
| `fio.files.move_files` | Move files matching suffixes such as `[".txt"]`, preserving relative paths; return total/skipped/moved/errors counts. Runs immediately without confirmation. |
| `fio.BaseModel` | Pydantic model with `from_file` (`.json`/`.yaml`), `as_dict`, `as_json`, `keys`, and `values`. |
| `fio.types` | Shared path aliases and Pydantic string validators, including `UpperStr`, `LowerStr`, `EmailStr`, and `IntStr`. |
| `fio.regex` | Compiled patterns and additional text transformations. |
| `fio.numbers.generate_combinations` | Generate candidate numbers and find target-sum matches. |
| `fio.play_notification` | Play Windows SystemAsterisk or macOS Glass, waiting for playback to finish; other platforms raise `NotImplementedError`. |
| `fio.Console`, `fio.Status`, `fio.print`, `fio.inspect` | Rich console conveniences. |
| `fio.Faker`, `fio.ic` | Faker and IceCream conveniences. |

## Checks

Run the existing tests from the directory containing `fio/`:

```sh
python3 -m pip install pytest
python3 -m pytest fio
```

The current `test_root_import_is_lazy` check expects lazy imports, but the
package initializer imports dependencies eagerly, so that check currently fails.
