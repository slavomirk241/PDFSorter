"""PDF text extraction and OCR processing."""

from pathlib import Path

import pymupdf
import pytesseract
from PIL import Image


def configure_tesseract(tesseract_path: str) -> None:
    """Configure the path to the Tesseract executable."""

    pytesseract.pytesseract.tesseract_cmd = tesseract_path


def ocr_page(
    page: pymupdf.Page,
    language: str = "slk+eng",
    dpi: int = 300,
    psm: int = 4,
) -> str:
    """Extract text from a PDF page using Tesseract OCR."""

    pixmap = page.get_pixmap(
        dpi=dpi,
        colorspace=pymupdf.csRGB,
        alpha=False,
    )

    image = Image.frombytes(
        "RGB",
        (pixmap.width, pixmap.height),
        pixmap.samples,
    )

    return pytesseract.image_to_string(
        image,
        lang=language,
        config=f"--psm {psm}",
    )


def read_pdf_text(
    pdf_path: Path,
    language: str = "slk+eng",
    dpi: int = 300,
    psm: int = 4,
) -> tuple[str, int]:
    """
    Extract text from a PDF document.

    Use OCR for pages without an existing text layer.

    Returns:
        A tuple containing the extracted text and
        the number of pages processed using OCR.
    """

    all_text: list[str] = []
    ocr_pages = 0

    with pymupdf.open(pdf_path) as pdf:
        for page in pdf:
            text = page.get_text("text")

            # Use OCR if the page has no readable text.
            if not text.strip():
                text = ocr_page(
                    page,
                    language=language,
                    dpi=dpi,
                    psm=psm,
                )

                ocr_pages += 1

            all_text.append(text)

    return "\n".join(all_text), ocr_pages