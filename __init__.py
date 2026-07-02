from logger import logger_setup

from .file import (
    load,
    load_html,
    load_json,
    load_lines,
    load_md,
    load_py,
    load_txt,
    load_yaml,
    save,
    save_html,
    save_json,
    save_lines,
    save_md,
    save_py,
    save_txt,
    save_yaml,
)
from .path import fiopath
from .utils import ensure_unique_path, jsonify, normalize_data, serialize_data

logger_setup(__name__)

txt = fiopath.txt
json = fiopath.json
html = fiopath.html
yaml = fiopath.yaml
js = fiopath.js
md = fiopath.md
py = fiopath.py
