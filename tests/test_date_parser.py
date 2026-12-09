"""Unit tests for date and time extraction."""

from datetime import datetime

import pytest

from pdfsorter.date_parser import (
    normalize_ocr_dates,
    find_first_datetime,
    find_first_time,
)


@pytest.mark.parametrize(
    "text, expected",
    [
        (
            "22.06.2024 08:44:20",
            datetime(2024, 6, 22, 8, 44, 20),
        ),
        (
            "02-11-2024 09:22",
            datetime(2024, 11, 2, 9, 22, 0),
        ),
        (
            "2026.07.09. 19:47",
            datetime(2026, 7, 9, 19, 47, 0),
        ),
        (
            "08. 09. 2024 12: 20:15",
            datetime(2024, 9, 8, 12, 20, 15),
        ),
        (
            "04 09 2026 13 16 10",
            datetime(2026, 9, 4, 13, 16, 10),
        ),
    ],
)
def test_datetime_formats(text, expected):
    """Verify supported date and time formats."""

    text = normalize_ocr_dates(text)

    date, has_time, original = find_first_datetime(text)

    assert date == expected
    assert has_time is True


def test_date_without_time():
    """Verify date extraction without a time."""

    date, has_time, original = find_first_datetime(
        "22.06.2024"
    )

    assert date == datetime(2024, 6, 22)
    assert has_time is False


def test_invalid_date():
    """Reject an invalid calendar date."""

    date, has_time, original = find_first_datetime(
        "31.02.2024"
    )

    assert date is None
    assert has_time is False


def test_missing_date():
    """Handle text without a date."""

    date, has_time, original = find_first_datetime(
        "No date available"
    )

    assert date is None


def test_time_without_seconds():
    """Use zero seconds when seconds are missing."""

    assert find_first_time("09:22") == (9, 22, 0)


def test_missing_time():
    """Handle text without a time."""

    assert find_first_time("No time available") is None