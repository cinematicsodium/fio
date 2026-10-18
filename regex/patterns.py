"""Compiled regular expressions and match resolution."""

import re
from typing import Any, Literal

RegexOp = Literal["match", "search", "iter"]
ErrorMode = Literal["strict", "ignore"]


def _compile(
    pattern: str,
    *flags: re.RegexFlag,
    default: re.RegexFlag = re.NOFLAG,
    ignorecase: bool = True,
    verbose: bool = False,
) -> re.Pattern[str]:
    """Compile a pattern with selected flags.

    Parameters
    ----------
    pattern : str
        Regular-expression source.
    *flags : re.RegexFlag
        Additional flags.
    default : re.RegexFlag, default=re.NOFLAG
        Base flags.
    ignorecase : bool, default=True
        Add ``re.IGNORECASE`` when needed.
    verbose : bool, default=False
        Add ``re.VERBOSE`` when needed.

    Returns
    -------
    re.Pattern[str]
        Compiled regular expression.
    """
    flag_list = list(flags)
    for flag in flag_list:
        default |= flag
    if ignorecase and re.IGNORECASE not in flag_list:
        default |= re.IGNORECASE
    if verbose and re.VERBOSE not in flag_list:
        default |= re.VERBOSE
    return re.compile(pattern, default)


def _resolve(
    regex_name: str,
    regex: re.Pattern,
    text: Any,
    operation: RegexOp | str,
    error_mode: ErrorMode | str,
) -> str | None:
    """Run a regular-expression operation and resolve its result.

    Parameters
    ----------
    regex_name : str
        Pattern name included in failure messages.
    regex : re.Pattern
        Compiled pattern to apply.
    text : Any
        Value searched by the pattern.
    operation : {"match", "search", "iter"}
        Matching operation. ``iter`` returns the first iterative match.
    error_mode : {"strict", "ignore"}
        Whether a failed match raises an error or returns ``None``.

    Returns
    -------
    str or None
        Matched text, or ``None`` when ignored.

    Raises
    ------
    ValueError
        If no match is found in strict mode.
    """
    result: re.Match | None = None
    if operation == "iter":
        result = next(regex.finditer(text), None)
    elif operation == "match":
        result = regex.match(text)
    else:
        result = regex.search(text)
    if result:
        return result.group()
    if error_mode == "ignore":
        return None
    raise ValueError(f"Match failed: value={text!r}, pattern={regex_name!r}")


RE_ALNUM = _compile(r"\d+(?:st|nd|rd|th)|[a-z]+|\d+")
RE_WORD = _compile(r"\w+")
RE_ALPHA = _compile(r"[a-z]+")
RE_DIGITS = _compile(r"\d+")
RE_ORDINAL = _compile(r"(?P<number>\d+)_*(?P<indicator>st|nd|rd|th)")
RE_FLOAT_INT = _compile(r"(?<!\w)[+-]?(?:\d+(?:\.\d+)?|\.\d+)(?!\w)")
RE_ENCLOSED = _compile(
    r"[^\S\r\n]*?(?:\[[^\[\]\r\n]+\]|\([^()\r\n]+\)|\{[^{}\r\n]+\})[^\S\r\n]*?"
)
RE_WHITESPACE = _compile(r"\s+")
RE_CAMEL_CASE = _compile(r"\b([A-Z]?[a-z]{2,})([A-Z][a-z]+)\b", ignorecase=False)
_RE_NAME_PART = r"[\w'.-]+"
RE_NAME = _compile(r"[\w\-\.,']+")
RE_NAME_COMMA_SEPARATED = _compile(r"[\w\s]+,[\w\s]+")
RE_NAME_ABBREVIATIONS = _compile(r"(?:[a-z0-9]\.)+")
RE_NAME_CREDENTIALS = _compile(r"\b(?![Ss]t\.)[a-z]{2,4}\.(?:[a-z])?\.?")
RE_NAME_UPPER_THIRD_CHAR = _compile(r"(?:[a-z]'[a-z]+|mc[a-z]+)")
RE_NAME_UPPER_FOURTH_CHAR = _compile(r"(?:mac[a-z]+|[a-z]{2}-[a-z]+)")
RE_NAME_LAST_FIRST_MIDDLE = _compile(
    rf"""
    \s*
    (?P<last_name>[^,\s][^,]*?)
    \s*\,\s*
    (?P<first_name>[\w'-]+)
    (?:
        \s+
        (?P<middle_name>
            {_RE_NAME_PART}
            (?:\s+{_RE_NAME_PART})*
        )
    )?
    """,
    verbose=True,
)
RE_EMAIL = _compile(
    r"(?P<email>(?P<local>[\w\.'+-]*\w+)?@(?P<domain>(?:[\w-]+\.)+\w{2,}))"
)
RE_DATETIME = _compile(
    r"""
    (?:
        # Full date:
        # YYYY-MM-DD, YYYY/MM/DD, YYYY.MM.DD
        # MM-DD-YYYY, MM/DD/YYYY, MM.DD.YYYY
        # MM-DD-YY,   MM/DD/YY,   MM.DD.YY
        (?P<full_date>
            \d{4}[-\./]\d{2}[-\./]\d{2}
            |
            \d{2}[-\./]\d{2}[-\./]\d{4}
            |
            \d{2}[-\./]\d{2}[-\./]\d{2}
        )
        # Optional time:
        (?:
            [ T]
            (?P<time>
                \d{2}:\d{2}
                (?::\d{2})?
                (?:\.\d+)?
                (?:Z|[+-]\d{2}:?\d{2})?
            )
        )?
        |
        # Short date:
        (?P<short_date>([01]\d|\b\d)\/(\d{,2}))
    )
    """,
    verbose=True,
)
RE_LIST_ITEM = _compile(
    r"""
    [\s]*
    (?:
        [(]?(?:[0-9]+|[A-Za-z]|[ivxlcdm]+|[IVXLCDM]+)[.):/]]
        |
        [-*•▪▫◦]
        |
        (?:[0-9]+|[A-Za-z])\s*[-–—]
    )
    [\s]*
    """,
    verbose=True,
)
RE_SYM_CODE = _compile(r"[a-z0-9.]+")
RE_ORG_CODE = _compile(r"\bN[a-z0-9]{9}\b")
RE_PATH = _compile(r"[^\r\n]*[\\/][^\r\n]*")
RE_INVALID_PATH = _compile(r"""[\\/:\*\?"<>\|]""")
