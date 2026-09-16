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
python3 -m pip install Faker icecream rich 'pydantic>=2' typing_extensions PyYAML pandas openpyxl
```

The dependencies above are imported by `import fio`. Install `xlrd` to read
legacy `.xls` workbooks, and `PyMuPDF` to read PDF form fields:

```sh
python3 -m pip install xlrd PyMuPDF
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
    fio.save_json({"name": "Example", "enabled": True}, root / "config.json")
    assert fio.load_json(root / "config.json")["enabled"] is True

    fio.save_yaml({"count": 3}, root / "config.yaml")
    assert fio.load_yaml(root / "config.yaml") == {"count": 3}

    fio.save_lines([" beta ", "alpha", "alpha", ""], root / "items.txt")
    assert fio.load_lines(root / "items.txt", all=True) == ["alpha", "beta"]
```

Writers create missing parent directories and replace existing file contents.
`write_text`, `save`, `save_json`, and `save_yaml` return the text written;
`save_lines` returns the prepared list of strings. An empty `save_lines` result
leaves the destination untouched.

`save(data, file)` selects JSON for `.json`, YAML for `.yaml` or `.yml`, and
`write_text` otherwise. `load(file)` always returns raw text; use `load_json` or
`load_yaml` to decode structured data. Text I/O uses UTF-8 and ignores encoding
errors. `write_text` serializes non-string inputs as JSON.

`read_csv(file, *, sep="\\t")` returns header-keyed row dictionaries with string
values. `write_csv(data, file=CSV_FILE, *, sep="\\t")` accepts row dictionaries
or header-keyed lists; column lists must be the same length. Set `sep` to
`","` or `";"` for comma- or semicolon-delimited files.

`json_str`, `yaml_str`, and `normalize` convert values such as paths, enums,
collections, and dates into serializable forms. Path formatting can shorten
paths relative to the working directory or its parent. Use `jprint`, `yprint`,
`pp`, or `pprint` for console output.

## Import spreadsheets and PDF forms

`read_excel(file_path, *, sheet_name=None, table_name=None)` returns a list of
row dictionaries. It accepts `.csv`, `.xls`, `.xlsx`, and `.xlsm` files.

```python
from pathlib import Path
from tempfile import TemporaryDirectory

from fio import read_excel

with TemporaryDirectory() as directory:
    source = Path(directory) / "items.csv"
    source.write_text("Item Name,Quantity\nNotebook,2\n", encoding="utf-8")
    assert read_excel(source) == [{"Item Name": "Notebook", "Quantity": 2.0}]
```

For workbooks, the first worksheet is the default. Supply `sheet_name` to select
a worksheet or `table_name` to read a named table in `.xlsx`/`.xlsm`; without a
sheet name, table lookup searches the workbook. CSV files reject both options,
and `.xls` files reject named tables.

Column names retain their spelling and capitalization. Missing cells become
empty strings, numbers become floats, and date-like cell values become Python
datetimes. Pandas infers CSV types, so numeric-looking identifiers may lose
leading zeros.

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
