"""Date and time extraction from PDF and OCR text."""

import re
from datetime import datetime


# ==========================================
# REGULAR EXPRESSION PATTERNS
# ==========================================

DATE_PATTERN = re.compile(
    r"(?<!\d)"
    r"(?:"
    r"\d{4}[./-]\d{1,2}[./-]\d{1,2}\.?"
    r"|"
    r"\d{1,2}[./-]\d{1,2}[./-]\d{2,4}"
    r")"
    r"(?:[ \t]*\d{1,2}\s*:\s*\d{2}"
    r"(?:\s*:\s*\d{2})?)?"
    r"(?!\d)"
)

DATE_SPACE_PATTERN = re.compile(
    r"(?<!\d)"
    r"(\d{2})\s+(\d{2})\s+(\d{4})\s+"
    r"(\d{2})\s+(\d{2})\s+(\d{2})"
    r"(?!\d)"
)

TIME_PATTERN = re.compile(
    r"\b([01]?\d|2[0-3])\s*:\s*([0-5]\d)"
    r"(?:\s*:\s*([0-5]\d))?\b"
)


# ==========================================
# SUPPORTED DATE AND TIME FORMATS
# ==========================================

DATETIME_FORMATS = (
    "%d.%m.%Y %H:%M:%S",
    "%d.%m.%Y %H:%M",
    "%d.%m.%y %H:%M:%S",
    "%d.%m.%y %H:%M",

    "%d/%m/%Y %H:%M:%S",
    "%d/%m/%Y %H:%M",
    "%d/%m/%y %H:%M:%S",
    "%d/%m/%y %H:%M",

    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%d %H:%M",

    "%d.%m.%Y",
    "%d.%m.%y",
    "%d/%m/%Y",
    "%d/%m/%y",
    "%Y-%m-%d",

    "%d-%m-%Y %H:%M:%S",
    "%d-%m-%Y %H:%M",
    "%d-%m-%y %H:%M:%S",
    "%d-%m-%y %H:%M",
    "%d-%m-%Y",
    "%d-%m-%y",

    "%Y.%m.%d. %H:%M:%S",
    "%Y.%m.%d. %H:%M",
    "%Y.%m.%d.",
    "%Y.%m.%d %H:%M:%S",
    "%Y.%m.%d %H:%M",
    "%Y.%m.%d",

    "%Y/%m/%d %H:%M:%S",
    "%Y/%m/%d %H:%M",
    "%Y/%m/%d",
)


# ==========================================
# TEXT NORMALIZATION
# ==========================================

def normalize_ocr_dates(text: str) -> str:
    """Remove unnecessary spaces around date and time separators."""

    # Example: 08. 09. 2024 -> 08.09.2024
    text = re.sub(
        r"(?<=\d)\s*([./-])\s*(?=\d)",
        r"\1",
        text
    )

    # Example: 18: 20:15 -> 18:20:15
    text = re.sub(
        r"(?<=\d)\s*:\s*(?=\d)",
        ":",
        text
    )

    # Restore the space between a dotted date and time.
    # Example: 2026.07.09.19:47 -> 2026.07.09. 19:47
    text = re.sub(
        r"(?<!\d)(\d{4}\.\d{1,2}\.\d{1,2}\.)"
        r"(\d{1,2}:\d{2})",
        r"\1 \2",
        text
    )

    return text


# ==========================================
# TIME EXTRACTION
# ==========================================

def find_first_time(
    text: str
) -> tuple[int, int, int] | None:
    """Extract the first valid time from the supplied text."""

    match = TIME_PATTERN.search(text)

    if match:
        hours = int(match.group(1))
        minutes = int(match.group(2))
        seconds = int(match.group(3) or 0)

        return hours, minutes, seconds

    return None


# ==========================================
# DATE AND TIME PARSING
# ==========================================

def parse_datetime(value: str) -> datetime | None:
    """Parse a date string using the supported date and time formats."""

    value = re.sub(r"\s*:\s*", ":", value)
    value = re.sub(r"\s+", " ", value).strip()

    for date_format in DATETIME_FORMATS:
        try:
            return datetime.strptime(value, date_format)

        except ValueError:
            continue

    return None


# ==========================================
# DATE AND TIME EXTRACTION
# ==========================================

def find_first_datetime(
    text: str
) -> tuple[datetime | None, bool, str | None]:
    """
    Extract the first valid date and time from the supplied text.

    Returns:
        A tuple containing:
        - Parsed datetime object or None.
        - Whether the extracted value contains a time.
        - Original matched text or None.
    """

    # Search for standard date and time formats.
    for match in DATE_PATTERN.finditer(text):
        original = match.group()
        date = parse_datetime(original)

        if date:
            has_time = ":" in original

            return date, has_time, original

    # Search for dates and times separated only by spaces.
    # Example: 04 09 2026 13 16 10
    match = DATE_SPACE_PATTERN.search(text)

    if match:
        try:
            day, month, year, hour, minute, second = map(
                int,
                match.groups()
            )

            date = datetime(
                year,
                month,
                day,
                hour,
                minute,
                second
            )

            return date, True, match.group()

        except ValueError:
            pass

    return None, False, None