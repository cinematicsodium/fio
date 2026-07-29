import re


def _compile(
    pattern: str,
    *flags: re.RegexFlag,
    default: re.RegexFlag = re.NOFLAG,
    ignorecase: bool = True,
    verbose: bool = False,
) -> re.Pattern[str]:
    flag_list = list(flags)
    for flag in flag_list:
        default |= flag
    if ignorecase and re.IGNORECASE not in flag_list:
        default |= re.IGNORECASE
    if verbose and re.VERBOSE not in flag_list:
        default |= re.VERBOSE
    return re.compile(pattern, default)


RE_ALNUM = _compile(r"[a-z]+|\d+")
RE_WORD = _compile(r"\w+")
RE_ALPHA = _compile(r"[a-z]+")
RE_DIGITS = _compile(r"\d+")
RE_ORDINAL = _compile(r"(?P<number>\d+)_*(?P<indicator>st|nd|rd|th)")
RE_FLOAT = _compile(r"(?:-?\d+(?:\.\d+)?|/(\d+(?:\.\d+)?/))")
RE_WHITESPACE = _compile(r"\s+")
RE_CAMEL_CASE = _compile(r"\b([A-Z]?[a-z]{2,})([A-Z][a-z]+)\b", ignorecase=False)
_RE_NAME_PART = r"[\w'.-]+"
RE_NAME = _compile(r"[\w\-\.,']+")
RE_NAME_ABBREVIATIONS = _compile(r"(?:[a-z0-9]\.)+")
RE_NAME_CREDENTIALS = _compile(r"\b(?![Ss]t\.)[a-z]{2,4}\.(?:[a-z])?\.?")
RE_NAME_UPPER_THIRD_CHAR = _compile(r"(?:[a-z]'[a-z]+|mc[a-z]+)")
RE_NAME_UPPER_FOURTH_CHAR = _compile(r"(?:mac[a-z]+|[a-z]{2}-[a-z]+)")
RE_NAME_LAST_FIRST_MIDDLE = _compile(
    rf"""
    \s*
    (?P<last_name>[^,\s][^,]*?)
    \s*,\s*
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
RE_EMAIL = _compile(r"(?P<local>[\w\.'+-]*\w+)?@(?P<domain>(?:[\w-]+\.)+\w{2,})")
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
        (?P<short_date>\d{2}/\d{2})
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
