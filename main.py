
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
from pdfsorter.config import load_config


# ==========================================
# MAIN APPLICATION
# ==========================================

def main() -> None:
    """Process scanned PDF files in the configured directory."""

    # Load application configuration.
    try:
        config = load_config()

        pdf_folder = Path(config["General"]["pdf_folder"])
        rename_files = config.getboolean("General", "rename_files")

        tesseract_path = config["OCR"]["tesseract_path"]
        ocr_language = config["OCR"]["language"]
        ocr_dpi = config.getint("OCR", "dpi")
        ocr_psm = config.getint("OCR", "psm")

    except Exception as error:
        print(f"Configuration error: {error}")
        return

    # Configure Tesseract OCR.
    configure_tesseract(tesseract_path)

    # Check the PDF directory.
    if not pdf_folder.is_dir():
        print(f"Directory does not exist: {pdf_folder}")
        return

    # Find PDF files to process.
    files = find_pdf_files(pdf_folder)

    print(f"PDF folder: {pdf_folder}")
    print(f"Rename files: {rename_files}")
    print(f"PDF files found: {len(files)}")

    for file in files:
        print(f"\nFile: {file.name}")

        try:
            text, ocr_pages = read_pdf_text(
                file,
                language=ocr_language,
                dpi=ocr_dpi,
                psm=ocr_psm,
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
                        second=time_parts[2],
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
                    rename_files=rename_files,
                )
            else:
                print("  Skipped: date not found.")

        except Exception as error:
            print(f"  ERROR: {error}")


if __name__ == "__main__":
    main()
