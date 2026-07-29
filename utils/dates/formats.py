DATE_SEPARATORS = ("-", ".", "/")
DATETIME_SEPARATORS = (" ", "T", " T")
DATE_FORMATS = [
    # YYYY-MM-DD, YYYY.MM.DD, YYYY/MM/DD, including mixed separators
    *[f"%Y{s1}%m{s2}%d" for s1 in DATE_SEPARATORS for s2 in DATE_SEPARATORS],
    # MM-DD-YYYY, MM.DD.YYYY, MM/DD/YYYY, including mixed separators
    *[f"%m{s1}%d{s2}%Y" for s1 in DATE_SEPARATORS for s2 in DATE_SEPARATORS],
    # MM-DD-YY, MM.DD.YY, MM/DD/YY, including mixed separators
    *[f"%m{s1}%d{s2}%y" for s1 in DATE_SEPARATORS for s2 in DATE_SEPARATORS],
    # MM/DD only
    "%m/%d",
]
TIME_FORMATS = [
    "%H:%M:%S",
    "%H:%M:%S.%f",
    "%H:%M:%S%z",
    "%H:%M:%S.%f%z",
]
DATETIME_FORMATS = [
    *DATE_FORMATS,
    *[
        f"{date_format}{datetime_separator}{time_format}"
        for date_format in DATE_FORMATS
        if date_format != "%m/%d"
        for datetime_separator in DATETIME_SEPARATORS
        for time_format in TIME_FORMATS
    ],
]
