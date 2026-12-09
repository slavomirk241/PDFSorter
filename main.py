"""PDFSorter application entry point."""

from pathlib import Path

from pdfsorter.ocr import (
    configure_tesseract,
    read_pdf_text,
)

from pdfsorter.date_parser import (
    normalize_ocr_dates,
    find_first_time,
    find_first_datetime,
)

from pdfsorter.file_manager import (
    find_pdf_files,
    rename_pdf,
)

from pdfsorter.merchant_parser import get_merchant_name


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
# MAIN APPLICATION
# ==========================================

def main() -> None:
    """Process scanned PDF files in the configured directory."""

    configure_tesseract(TESSERACT_PATH)

    if not PDF_FOLDER.exists():
        print(f"Directory does not exist: {PDF_FOLDER}")
        return

    files = find_pdf_files(PDF_FOLDER)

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
                    merchant,
                    rename_files=RENAME_FILES,
                )                
            else:
                print("  Skipped: date not found.")

        except Exception as error:
            print(f"  ERROR: {error}")


if __name__ == "__main__":
    main()