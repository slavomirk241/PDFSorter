"""Unit tests for merchant name extraction."""

import pytest

from pdfsorter.merchant_parser import get_merchant_name


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Lidl Slovensko", "Lidl Slovensko"),
        ("TESCO / Slovakia", "TESCO Slovakia"),
        ("\n\nHornbach", "Hornbach"),
        ("123456\nDekort", "Dekort"),
        ("  Lidl   Slovensko  ", "Lidl Slovensko"),
        ("", None),
        ("123456", None),
        ("AB", None),
    ],
)
def test_merchant_name(text, expected):
    """Verify merchant name extraction."""

    assert get_merchant_name(text) == expected


def test_merchant_name_length():
    """Limit the merchant name to 60 characters."""

    text = "A" * 100

    assert get_merchant_name(text) == "A" * 60