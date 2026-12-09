"""Merchant name extraction from PDF and OCR text."""

import re


def get_merchant_name(text: str) -> str | None:
    """Extract a potential merchant name from document text."""

    for line in text.splitlines():
        line = line.strip()

        if not line:
            continue

        # Remove invalid Windows filename characters.
        name = re.sub(r'[<>:"/\\|?*]', '', line)
        name = re.sub(r"\s+", " ", name).strip(" .")

        if len(name) < 3:
            continue

        if not any(char.isalpha() for char in name):
            continue

        return name[:60]

    return None