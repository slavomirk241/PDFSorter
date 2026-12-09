"""Unit tests for PDF file operations."""

from datetime import datetime

from pdfsorter.file_manager import (
    find_pdf_files,
    create_new_filename,
    rename_pdf,
)


def test_filename_with_time():
    """Generate a filename containing date and time."""

    date = datetime(2024, 6, 22, 8, 44, 20)

    result = create_new_filename(date, True, "Lidl")

    assert result == "20240622.084420.Lidl.pdf"


def test_filename_without_time():
    """Generate a filename without a time."""

    date = datetime(2024, 6, 22)

    result = create_new_filename(date, False, "Lidl")

    assert result == "20240622.Lidl.pdf"


def test_filename_without_merchant():
    """Generate a filename without a merchant name."""

    date = datetime(2024, 6, 22, 8, 44, 20)

    result = create_new_filename(date, True, None)

    assert result == "20240622.084420.pdf"


def test_find_pdf_files(tmp_path):
    """Find only PDF files with the scan prefix."""

    (tmp_path / "scan001.pdf").touch()
    (tmp_path / "SCAN002.PDF").touch()
    (tmp_path / "invoice.pdf").touch()
    (tmp_path / "scan003.txt").touch()

    files = find_pdf_files(tmp_path)

    assert len(files) == 2


def test_preview_mode(tmp_path):
    """Verify that preview mode does not rename files."""

    source = tmp_path / "scan001.pdf"
    source.touch()

    date = datetime(2024, 6, 22, 8, 44, 20)

    result = rename_pdf(
        source,
        date,
        True,
        "Lidl",
        rename_files=False,
    )

    assert result is None
    assert source.exists()


def test_rename_pdf(tmp_path):
    """Verify successful file renaming."""

    source = tmp_path / "scan001.pdf"
    source.touch()

    date = datetime(2024, 6, 22, 8, 44, 20)

    result = rename_pdf(
        source,
        date,
        True,
        "Lidl",
        rename_files=True,
    )

    expected = tmp_path / "20240622.084420.Lidl.pdf"

    assert result == expected
    assert expected.exists()
    assert not source.exists()


def test_existing_target(tmp_path):
    """Prevent overwriting an existing file."""

    source = tmp_path / "scan001.pdf"
    source.write_bytes(b"source")

    target = tmp_path / "20240622.084420.Lidl.pdf"
    target.write_bytes(b"original")

    date = datetime(2024, 6, 22, 8, 44, 20)

    result = rename_pdf(
        source,
        date,
        True,
        "Lidl",
        rename_files=True,
    )

    assert result is None
    assert source.read_bytes() == b"source"
    assert target.read_bytes() == b"original"