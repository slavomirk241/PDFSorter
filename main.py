"""PDFSorter application entry point."""

from pathlib import Path
from datetime import datetime
import re

from pdfsorter.ocr import (
    configure_tesseract,
    read_pdf_text,
)

from pdfsorter.date_parser import (
    normalize_ocr_dates,
    find_first_time,
    find_first_datetime,
)


# ==========================================
# CONFIGURATION
# ==========================================

PDF_FOLDER = Path(r"D:\_download")

TESSERACT_PATH = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

OCR_LANGUAGE = "slk+eng"
OCR_DPI = 300
OCR_PSM = 4

# False = preview proposed filenames only
# True = rename PDF files
RENAME_FILES = False

# ==========================================
# MERCHANT EXTRACTION
# ==========================================

def get_merchant_name(text: str) -> str | None:
    """Extract a potential merchant name from the document text."""

    for line in text.splitlines():
        line = line.strip()

        if not line:
            continue

        # Remove characters that are invalid in Windows filenames.
        name = re.sub(r'[<>:"/\\|?*]', '', line)
        name = re.sub(r"\s+", " ", name).strip(" .")

        if len(name) < 3:
            continue

        if not any(char.isalpha() for char in name):
            continue

        return name[:60]

    return None


# ==========================================
# FILENAME GENERATION
# ==========================================

def create_new_filename(
    date,
    has_time: bool,
    merchant: str | None
) -> str:
    """Generate a standardized PDF filename."""

    parts = [date.strftime("%Y%m%d")]

    if has_time:
        parts.append(date.strftime("%H%M%S"))

    if merchant:
        parts.append(merchant)

    return ".".join(parts) + ".pdf"


# ==========================================
# FILE RENAMING
# ==========================================

def rename_pdf(
    pdf_path: Path,
    date,
    has_time: bool,
    merchant: str | None
) -> None:
    """Rename a PDF file without overwriting an existing file."""

    new_name = create_new_filename(
        date,
        has_time,
        merchant
    )

    new_path = pdf_path.with_name(new_name)

    print(f"  New filename: {new_name}")

    if pdf_path == new_path:
        print("  The file already has the correct name.")
        return

    if new_path.exists():
        print("  Skipped: target file already exists.")
        return

    if RENAME_FILES:
        pdf_path.rename(new_path)
        print("  File renamed successfully.")
    else:
        print("  Preview mode: file was not renamed.")


# ==========================================
# MAIN APPLICATION
# ==========================================

def main() -> None:
    """Process scanned PDF files in the configured directory."""

    configure_tesseract(TESSERACT_PATH)

    if not PDF_FOLDER.exists():
        print(f"Directory does not exist: {PDF_FOLDER}")
        return

    files = sorted(
        file for file in PDF_FOLDER.rglob("*")
        if file.is_file()
        and file.suffix.lower() == ".pdf"
        and file.name.lower().startswith("scan")
    )

    print(f"PDF files found: {len(files)}")

    for file in files:
        print(f"\nFile: {file.name}")

        try:
            text, ocr_pages = read_pdf_text(
                file,
                language=OCR_LANGUAGE,
                dpi=OCR_DPI,
                psm=OCR_PSM,
            )            
                        
            text = normalize_ocr_dates(text)

            print(repr(text))
            print("\n========== EXTRACTED TEXT ==========")
            print(text)
            print("========== END OF TEXT ==========\n")

            print(f"  OCR pages: {ocr_pages}")

            if not text.strip():
                print("  Unable to extract text.")
                continue

            merchant = get_merchant_name(text)

            date, has_time, original = find_first_datetime(
                text
            )

            # Search for a separate time if the date
            # does not contain one.
            if date and not has_time:
                time_parts = find_first_time(text)

                if time_parts:
                    date = date.replace(
                        hour=time_parts[0],
                        minute=time_parts[1],
                        second=time_parts[2]
                    )

                    has_time = True

            if date:
                print(
                    "  Detected date:",
                    date.strftime("%Y-%m-%d")
                )

                print(
                    "  Detected time:",
                    date.strftime("%H:%M:%S")
                    if has_time else "not found"
                )

            print(f"  Merchant: {merchant or 'not found'}")
            print(f"  Date/time: {original or 'not found'}")

            if date:
                rename_pdf(
                    file,
                    date,
                    has_time,
                    merchant
                )
            else:
                print("  Skipped: date not found.")

        except Exception as error:
            print(f"  ERROR: {error}")


if __name__ == "__main__":
    main()