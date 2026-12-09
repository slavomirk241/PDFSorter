"""PDF file discovery, filename generation and renaming."""

from pathlib import Path
from datetime import datetime


def find_pdf_files(
    folder: Path,
    prefix: str = "scan",
) -> list[Path]:
    """Find PDF files with the specified filename prefix."""

    return sorted(
        file for file in folder.rglob("*")
        if file.is_file()
        and file.suffix.lower() == ".pdf"
        and file.name.lower().startswith(prefix.lower())
    )


def create_new_filename(
    date: datetime,
    has_time: bool,
    merchant: str | None,
) -> str:
    """Generate a standardized PDF filename."""

    parts = [date.strftime("%Y%m%d")]

    if has_time:
        parts.append(date.strftime("%H%M%S"))

    if merchant:
        parts.append(merchant)

    return ".".join(parts) + ".pdf"


def rename_pdf(
    pdf_path: Path,
    date: datetime,
    has_time: bool,
    merchant: str | None,
    rename_files: bool = False,
) -> Path | None:
    """Rename a PDF without overwriting an existing file."""

    new_name = create_new_filename(
        date,
        has_time,
        merchant,
    )

    new_path = pdf_path.with_name(new_name)

    print(f"  New filename: {new_name}")

    if pdf_path == new_path:
        print("  The file already has the correct name.")
        return None

    if new_path.exists():
        print("  Skipped: target file already exists.")
        return None

    if not rename_files:
        print("  Preview mode: file was not renamed.")
        return None

    pdf_path.rename(new_path)
    print("  File renamed successfully.")

    return new_path