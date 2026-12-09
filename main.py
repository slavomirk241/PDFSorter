
"""PDFSorter application entry point."""

import argparse
import logging
from pathlib import Path
from logging.handlers import RotatingFileHandler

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

from pdfsorter.config import (
    load_config,
    get_application_folder,
)

# ==========================================
# COMMAND-LINE ARGUMENTS
# ==========================================

def parse_arguments() -> argparse.Namespace:
    """Parse command-line arguments."""

    parser = argparse.ArgumentParser(
        description="Automatically rename scanned PDF documents."
    )

    parser.add_argument(
        "--folder",
        type=Path,
        help="Override the configured PDF folder.",
    )

    mode = parser.add_mutually_exclusive_group()

    mode.add_argument(
        "--preview",
        action="store_true",
        help="Preview filenames without renaming files.",
    )

    mode.add_argument(
        "--rename",
        action="store_true",
        help="Enable actual file renaming.",
    )

    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable detailed debug logging.",
    )

    return parser.parse_args()

# ==========================================
# LOGGING
# ==========================================

def configure_logging(config) -> None:
    """Configure console and optional file logging."""

    handlers = [logging.StreamHandler()]

    if config.getboolean("Logging", "enabled", fallback=True):

        log_filename = config.get(
            "Logging",
            "filename",
            fallback="pdfsorter.log",
        )

        log_path = get_application_folder() / log_filename

        handlers.append(
            RotatingFileHandler(
                log_path,
                maxBytes=5 * 1024 * 1024,
                backupCount=3,
                encoding="utf-8",
            )
        )

    log_level = config.get(
        "Logging",
        "level",
        fallback="INFO",
    ).upper()

    logging.basicConfig(
        level=log_level,
        format="%(asctime)s | %(levelname)-8s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=handlers,
    )


# ==========================================
# MAIN APPLICATION
# ==========================================

def main() -> None:
    """Process scanned PDF files in the configured directory."""

    args = parse_arguments()

    # Load application configuration.
    try:
        config = load_config()

        pdf_folder = Path(config["General"]["pdf_folder"])
        rename_files = config.getboolean("General", "rename_files")

        tesseract_path = config["OCR"]["tesseract_path"]
        ocr_language = config["OCR"]["language"]
        ocr_dpi = config.getint("OCR", "dpi")
        ocr_psm = config.getint("OCR", "psm")

        # Override configuration with command-line arguments.
        if args.folder is not None:
            pdf_folder = args.folder

        if args.preview:
            rename_files = False

        if args.rename:
            rename_files = True

        if args.debug:
            if not config.has_section("Logging"):
                config.add_section("Logging")

            config.set("Logging", "level", "DEBUG")

        configure_logging(config)

    except Exception as error:
        print(f"Configuration error: {error}")
        return

    logging.info("=" * 50)
    logging.info("PDFSorter started")

    # Configure Tesseract OCR.
    configure_tesseract(tesseract_path)
    
    # Check the PDF directory.
    if not pdf_folder.is_dir():
        logging.error(
            "Directory does not exist: %s",
            pdf_folder,
        )
        return

    # Find PDF files to process.
    files = find_pdf_files(pdf_folder)

    logging.info("PDF folder: %s", pdf_folder)
    logging.info("Rename files: %s", rename_files)
    logging.info("PDF files found: %d", len(files))

    renamed_count = 0
    skipped_count = 0
    error_count = 0

    for file in files:

        logging.info("Processing file: %s", file.name)

        try:
            text, ocr_pages = read_pdf_text(
                file,
                language=ocr_language,
                dpi=ocr_dpi,
                psm=ocr_psm,
            )

            text = normalize_ocr_dates(text)

            logging.debug("Extracted text:\n%s", text)
            logging.info("OCR pages: %d", ocr_pages)

            if not text.strip():
                logging.warning("Unable to extract text.")
                skipped_count += 1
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
                logging.info(
                    "Detected date: %s",
                    date.strftime("%Y-%m-%d"),
                )

                logging.info(
                    "Detected time: %s",
                    date.strftime("%H:%M:%S")
                    if has_time else "not found",
                )

            logging.info(
                "Merchant: %s",
                merchant or "not found",
            )

            logging.info(
                "Date/time: %s",
                original or "not found",
            )

            if date:
                new_path = rename_pdf(
                    file,
                    date,
                    has_time,
                    merchant,
                    rename_files=rename_files,
                )

                if new_path:
                    renamed_count += 1
                else:
                    skipped_count += 1

            else:
                logging.warning("Skipped: date not found.")
                skipped_count += 1

        except Exception as error:
            logging.error("Processing error: %s", error)
            error_count += 1

    # Processing summary.
    logging.info("-" * 50)
    logging.info("Processing summary")
    logging.info("Files found: %d", len(files))
    logging.info("Files renamed: %d", renamed_count)
    logging.info("Files skipped: %d", skipped_count)
    logging.info("Errors: %d", error_count)
    logging.info("PDFSorter finished")
    logging.info("=" * 50)


if __name__ == "__main__":
    main()
