# fio

Python utilities for reading and writing files, importing spreadsheets, cleaning
text, handling paths and dates, and converting numbers. Common helpers
are available directly through `import fio`.

## Local setup

Use Python 3.11 or newer. This checkout is a package directory without packaging
metadata; run Python from its parent directory, or put that parent on
`PYTHONPATH`.

```sh
cd /path/to/Python  # Contains fio/
python3 -m pip install Faker icecream rich 'pydantic>=2' typing_extensions PyYAML 'polars==1.44.2' fastexcel openpyxl xlsxwriter tabulate
```

The setup uses Polars 1.44.2. Polars 2.2.0 starts generated column names at
`column_0`, while the headerless CSV and Excel tests expect `column_1`.

Polars uses `fastexcel` to read Excel workbooks and `xlsxwriter` to write them.
Install `PyMuPDF` to read PDF form fields:

```sh
python3 -m pip install PyMuPDF
```

Importing `fio` creates a `files/` directory in the current working directory.
The default paths follow the pattern `files/file.<extension>`. For example,
`fio.MD_FILE` points to `files/file.md` and `fio.XLSX_FILE` to `files/file.xlsx`.
Constants and function defaults capture these paths at import time.
Use `fio.fiopath.file("md")` to get a path under the current working directory
after changing directories.

## Project layout

- `paths.py` defines `fiopath`, default file paths, and `unique_path`.
- `files/` exposes the existing `fio.files` API. Its modules handle text and
  Markdown, JSON and YAML file I/O, serialization, PDF forms, and file transfers.
- `tabular.py` handles delimited files and Polars column transformations.
- `excel.py` reads and writes spreadsheets with Polars. It also re-exports
  the tabular helpers and the inspection API from `workbook.py`.
- `workbook.py` contains the openpyxl inspector and iterable result models.
- `numbers/` and `regex/` group numeric and regular expression utilities.
- `tests/` contains the regression suite.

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

    fio.write_markdown("# Notes", root / "notes.md")
    assert fio.read_markdown(root / "notes.md") == "# Notes"

    fio.write_lines([" beta ", "alpha", "alpha", ""], root / "items.txt")
    assert fio.read_lines(root / "items.txt", all=True) == ["alpha", "beta"]
```

`read_json` and `read_yaml` accept an optional keyword-only `type_hint` argument
for editors and static type checkers. The readers do not validate or convert
values. A quoted `"25"` stays a string even with `type_hint=int`.

The writers in this section create missing parent directories and replace
existing file contents.
`write_text`, `write_json`, and `write_yaml` return the text written.
`write_lines` returns the prepared list of strings. An empty result leaves
the destination untouched.

`read_text` returns raw text. Text I/O uses UTF-8 and ignores encoding errors.
`write_text` serializes non-string inputs as JSON.

`json_str`, `yaml_str`, and `normalize` convert values such as paths, enums,
collections, and dates into serializable forms. Paths use forward slashes.
Use `jprint`, `yprint`, `pp`, or `pprint` for console output.

## Read and write CSV and Excel files

`fio.read_csv` and `fio.read_excel` return Polars DataFrames. Use
`.to_dicts()` for row dictionaries or `.to_dict(as_series=False)` for a
dictionary of column lists.

```python
from pathlib import Path
from tempfile import TemporaryDirectory

import fio

with TemporaryDirectory() as directory:
    root = Path(directory)
    rows = [{"Item Name": "Notebook", "Quantity": 2}]
    fio.save_csv(rows, root / "items.csv")
    items = fio.read_csv(root / "items.csv")
    assert items.to_dicts() == rows

    book = root / "items.xlsx"
    fio.write_excel(items, book, worksheet="Items", table_name="Stock")
    stock = fio.read_excel(book, sheet_name="Items", table_name="Stock")
    assert stock.to_dicts() == rows
```

Both readers accept `columns` to select source columns and `has_header=False`
for headerless data. Type inference can remove leading zeros from identifiers.

### CSV

`read_csv` and `save_csv` use tabs by default. Pass `separator=","` to both
for comma-separated files. The reader tries to parse dates by default.
Set `try_parse_dates=False` to keep date strings or `ignore_errors=True`
to tolerate parsing errors.

`save_csv(data, file)` accepts row dictionaries or a dictionary of equal-length
column lists. It creates missing parent directories and replaces the file.
Use `include_header=False` to omit the header.

### Excel

`read_excel` reads the first worksheet by default. Select a worksheet with
`sheet_name` or a named table with `table_name`. The reader drops empty rows
and columns by default. Set `drop_empty_rows=False` and `drop_empty_cols=False`
to keep them.

- `normalize_columns=True` converts headers such as `Item Name` to `ITEM_NAME`.
  `fio.column_name_map` assigns names in input order and skips suffixes already
  in use, so repeated matches become `ITEM_NAME_001`, `ITEM_NAME_002`, and so on.
- `to_strings=True` casts all columns to strings. For a subset, use
  `fio.df_to_strings(stock, columns=["Quantity"])`.
- `infer_schema_length` defaults to 5,000 rows. Use `None` to scan all rows.

`write_excel` accepts a DataFrame, row dictionaries, or a dictionary of columns.
Use `worksheet` to name the output sheet and `table_name` to name the table.
The writer fits columns automatically and defaults to four decimal places for
floats. It replaces an existing workbook. Create the parent directory first.
Both Excel functions accept a path or a `BytesIO` buffer and default to
`fio.XLSX_FILE`.

`inspect_workbook(file)` returns a `Workbook` model containing the path,
worksheets, named tables, and columns for an `.xlsx` or `.xlsm` file. Each column
includes up to five sample values with native cell types and `None` for blanks.
Samples exclude headers and totals; formula values come from cached results.
Sheets without tables and header-only tables remain in the result. The workbook
is opened once, and read errors propagate to the caller.

### Inspect named tables

```python
import fio

inspector = fio.WorkbookInspector("report.xlsx", sample_rows=10)
workbook = inspector.inspect()
for sheet in workbook:
    for table in sheet:
        for column in table:
            print(sheet.name, table.name, column.name, list(column))
```

Each call to `inspect()` reads the workbook again. For a single inspection,
use `fio.inspect_workbook("report.xlsx", sample_rows=10)`. The default is five
data rows per table. Set `sample_rows=0` for column names without values.
Passing `stream=buffer` reads from a caller-owned `BytesIO` and keeps the
file path as metadata. The buffer stays open.

Iteration yields worksheets, tables, columns, then values in workbook order.
The named attributes remain available. Use `workbook.model_dump()` for a
dictionary of fields now that iteration yields children.

## Preview and move files

```python
import fio

transfer = fio.FileTransfer("downloads", "archive", [".csv", ".xlsx"])
for path in transfer.find_files():
    print(path)

# Uncomment to move the current matches immediately.
# result = transfer.move()
# print(result.total, result.moved, result.skipped, result.errors)
```

Paths are resolved when the transfer is created. Previewing lists candidates
without creating the destination. Each move scans again, preserves relative
paths, and returns fresh counts. Suffixes include the dot and ignore case.
Paths containing `pycache` appear in the preview and count as skipped.
A destination inside the source is excluded. If no files match, the operation raises
`FileNotFoundError`. Existing destination files may be overwritten.

For a single move, `fio.move_files(src_dir, dest_dir, target_suffixes)`
uses the same behavior.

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
assert fio.extract_digits("12-34", joined=True) == "12 34"
assert fio.extract_digits("12-34", joined=True, sep="") == "1234"
assert fio.to_snake_case("Employee Name") == "employee_name"
assert fio.find_email("Contact: person@example.com") == "person@example.com"
assert fio.to_float("Total: 12.50") == 12.5
assert fio.to_int("12.9") == 12
assert fio.to_datetime("2026-09-05") == datetime(2026, 9, 5)
assert fio.regex.RE_DATETIME.fullmatch("9/5/2026, 2:30 PM")
```

- `extract_alnums`, `extract_alphas`, `extract_digits`, and `extract_words`
  return lists by default. Use `joined=True` in place of `out=str` to join
  matches with a space. Set `sep` by keyword to change the separator.
- `find_email` raises `ValueError` on no match by default. Pass
  `error_mode="ignore"` for a fallback (`None` unless `default` is supplied).
- `to_datetime` searches text by default and returns `None` if conversion fails.
  Use `operation="match"` to check the start of the string.
- `fio.regex.RE_DATETIME` recognizes year-first and month-first dates with
  consistent separators, short dates such as `9/5`, and optional times and
  UTC offsets. It can match 12-hour times with AM or PM that `to_datetime`
  cannot convert. A pattern match alone does not establish a valid calendar date.
- `to_float` searches for a numeric substring and defaults to `0.0`;
  `to_int` converts that result to an integer, truncating toward zero.

## Other helpers

| Import | Purpose |
| --- | --- |
| `fio.unique_path` | Find an unused filename, adding ` _ 002`, ` _ 003`, etc.; does not create or reserve it. |
| `fio.move_files` | Move files matching suffixes such as `[".txt"]`, preserving relative paths; return total/skipped/moved/errors counts. Runs immediately without confirmation. |
| `fio.BaseModel` | Pydantic model with `from_file` (`.json`/`.yaml`), `to_dict()`, and `to_json()`. |
| `fio.types` | Shared path aliases and Pydantic string validators, including `UpperStr`, `LowerStr`, `EmailStr`, and `IntStr`. |
| `fio.regex` | Compiled patterns and additional text transformations. |
| `fio.play_notification` | Play Windows SystemAsterisk or macOS Glass, waiting for playback to finish; other platforms raise `NotImplementedError`. |
| `fio.get_console`, `fio.Progress`, `fio.Status`, `fio.print`, `fio.inspect` | Rich console conveniences. |
| `fio.Faker`, `fio.ic` | Faker and IceCream conveniences. |

## Checks

Run the existing tests from the directory containing `fio/`:

```sh
python3 -m pip install pytest
python3 -m compileall -q fio
python3 -m pytest fio/tests
```
