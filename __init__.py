"""Convenience exports for file, text, date, and number utilities."""

from importlib import import_module
from typing import Any

_LAZY_EXPORTS = {
    "JSON_FILE": (".files", "JSON_FILE"),
    "TXT_FILE": (".files", "TXT_FILE"),
    "YAML_FILE": (".files", "YAML_FILE"),
    "BaseModel": (".models", "BaseModel"),
    "extract_alnums": (".regex", "extract_alnums"),
    "extract_alphas": (".regex", "extract_alphas"),
    "extract_digits": (".regex", "extract_digits"),
    "extract_words": (".regex", "extract_words"),
    "find_combinations": (".numbers", "find_combinations"),
    "find_datetime": (".dates", "find_datetime"),
    "find_email": (".regex", "find_email"),
    "fiopath": (".paths", "fiopath"),
    "format_camel": (".regex", "format_camel"),
    "format_path": (".paths", "format_path"),
    "ic": ("icecream", "ic"),
    "inspect": ("rich", "inspect"),
    "is_path": (".paths", "is_path"),
    "jprint": (".files", "jprint"),
    "json_str": (".files", "json_str"),
    "load": (".files", "load"),
    "load_json": (".files", "load_json"),
    "load_lines": (".files", "load_lines"),
    "load_yaml": (".files", "load_yaml"),
    "normalize": (".text", "normalize"),
    "now": (".dates", "now"),
    "pp": (".files", "pp"),
    "pprint": (".files", "pprint"),
    "read_excel": (".excel", "read_excel"),
    "read_text": (".files", "read_text"),
    "regex": (".regex", None),
    "rprint": ("rich", "print"),
    "save": (".files", "save"),
    "save_json": (".files", "save_json"),
    "save_lines": (".files", "save_lines"),
    "save_yaml": (".files", "save_yaml"),
    "sorted_unique": (".text", "sorted_unique"),
    "to_datetime": (".dates", "to_datetime"),
    "to_float": (".numbers", "to_float"),
    "to_int": (".numbers", "to_int"),
    "to_path": (".paths", "to_path"),
    "to_snake_case": (".regex", "to_snake_case"),
    "types": (".types", None),
    "uuid_str": (".text", "uuid_str"),
    "write_text": (".files", "write_text"),
    "yaml_str": (".files", "yaml_str"),
    "yprint": (".files", "yprint"),
}


def __getattr__(name: str) -> Any:
    """Load and cache an optional root export on first access."""
    if name in {"fake", "random"}:
        value = import_module("faker").Faker()
        globals()["fake"] = globals()["random"] = value
        return value
    try:
        module_name, attr = _LAZY_EXPORTS[name]
    except KeyError as error:
        raise AttributeError(
            f"module {__name__!r} has no attribute {name!r}"
        ) from error
    module = import_module(module_name, __name__)
    value = module if attr is None else getattr(module, attr)
    globals()[name] = value
    return value


__all__ = [
    "JSON_FILE",
    "TXT_FILE",
    "YAML_FILE",
    "BaseModel",
    "extract_alnums",
    "extract_alphas",
    "extract_digits",
    "extract_words",
    "fake",
    "find_combinations",
    "find_datetime",
    "find_email",
    "fiopath",
    "format_camel",
    "format_path",
    "ic",
    "inspect",
    "is_path",
    "jprint",
    "json_str",
    "load",
    "load_json",
    "load_lines",
    "load_yaml",
    "normalize",
    "now",
    "pp",
    "pprint",
    "random",
    "read_excel",
    "read_text",
    "regex",
    "rprint",
    "save",
    "save_json",
    "save_lines",
    "save_yaml",
    "sorted_unique",
    "to_datetime",
    "to_float",
    "to_int",
    "to_path",
    "to_snake_case",
    "types",
    "uuid_str",
    "write_text",
    "yaml_str",
    "yprint",
]
