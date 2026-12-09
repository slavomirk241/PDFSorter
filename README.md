
# PDFSorter

A Python application for automated processing and renaming
of scanned PDF documents using text extraction and OCR.

## Overview

PDFSorter was created to simplify the organization of scanned
receipts and invoices.

The application extracts dates, times and merchant names from
PDF documents and generates standardized filenames.

It supports both PDF documents with an existing text layer
and scanned documents that require OCR processing.

## Features

- Recursive PDF file discovery
- PDF text extraction using PyMuPDF
- OCR processing using Tesseract
- Slovak and English OCR language support
- Multiple date and time formats
- Automatic merchant name extraction
- Standardized filename generation
- Protection against overwriting existing files
- Preview mode without modifying files
- External configuration
- Command-line interface
- Console and rotating file logging
- Automated unit tests

## Filename Format

The application generates filenames using the following format:

`YYYYMMDD.HHMMSS.Merchant.pdf`

Example:

| Original filename | Generated filename |
| --- | --- |
| scan.20241129.185833.pdf | 20241129.185833.Dekort.pdf |
| scan001.pdf | 20240622.084420.Lidl.pdf |
| scan002.pdf | 20260904.131610.Tesco.pdf |

If the time or merchant name cannot be detected, the
corresponding part is omitted.

If no valid date is found, the original file is not renamed.

## Technologies

- Python
- PyMuPDF
- Tesseract OCR
- pytesseract
- Pillow
- argparse
- configparser
- logging
- pytest
- Git

## Requirements

- Python 3 (developed and tested with Python 3.14)
- Tesseract OCR
- Required OCR language data (Slovak and English)

Tesseract OCR must be installed separately.

## Installation

Clone the repository:

```bash
git clone https://github.com/slavomirk241/PDFSorter.git
cd PDFSorter
```

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the required Python packages:

```powershell
python -m pip install -r requirements.txt
```

## Configuration

Create a local configuration file from the provided example:

```powershell
Copy-Item config.example.ini config.ini
```

Update the configuration according to your environment:

```ini
[General]
pdf_folder = C:\Documents\Receipts
rename_files = false

[OCR]
tesseract_path = C:\Program Files\Tesseract-OCR\tesseract.exe
language = slk+eng
dpi = 300
psm = 4

[Logging]
enabled = true
filename = pdfsorter.log
level = INFO
```

The local configuration file is excluded from version control.

## Usage

Run the application using the configured settings:

```powershell
python main.py
```

Preview generated filenames without renaming files:

```powershell
python main.py --preview
```

Enable actual file renaming:

```powershell
python main.py --rename
```

Process a different directory:

```powershell
python main.py --folder "D:\Receipts" --preview
```

Enable detailed debug logging:

```powershell
python main.py --preview --debug
```

Display available command-line arguments:

```powershell
python main.py --help
```

## Project Structure

```text
PDFSorter/
├── main.py
├── pdfsorter/
│   ├── __init__.py
│   ├── config.py
│   ├── date_parser.py
│   ├── file_manager.py
│   ├── merchant_parser.py
│   └── ocr.py
├── tests/
│   ├── test_date_parser.py
│   ├── test_file_manager.py
│   └── test_merchant_parser.py
├── config.example.ini
├── requirements.txt
├── requirements-dev.txt
├── .gitignore
└── README.md
```

## Architecture

The application is divided into independent modules with
clearly defined responsibilities.

| Module | Responsibility |
| --- | --- |
| main.py | Application workflow and CLI |
| config.py | Configuration management |
| date_parser.py | Date and time extraction |
| merchant_parser.py | Merchant name extraction |
| file_manager.py | File discovery and renaming |
| ocr.py | PDF text extraction and OCR |

This modular architecture improves maintainability,
readability and testability.

## Processing Workflow

1. Load application configuration.
2. Apply command-line arguments.
3. Discover scanned PDF documents.
4. Extract text from PDF pages.
5. Apply OCR when no text layer is available.
6. Normalize the extracted text.
7. Detect date, time and merchant name.
8. Generate a standardized filename.
9. Rename the file or display a preview.
10. Write a processing summary to the log.

## Testing

Install development dependencies:

```powershell
python -m pip install -r requirements-dev.txt
```

Run all unit tests:

```powershell
python -m pytest -v
```

Run tests with compact output:

```powershell
python -m pytest -q
```

The current test suite contains 26 test cases covering:

- Date and time extraction
- Multiple date formats
- Invalid and missing dates
- Merchant name extraction
- Filename generation
- PDF file discovery
- Preview mode
- File renaming
- Existing file protection

File operation tests use temporary directories and do not
modify actual user documents.

## Logging

The application supports console and rotating file logging.

Log files are limited to approximately 5 MB each,
with up to three backup files.

Available logging levels include DEBUG, INFO, WARNING
and ERROR.

## Limitations

OCR accuracy depends on document quality, image resolution
and the original document layout.

Merchant name detection uses a heuristic approach.

Generated filenames may require manual correction when
OCR results are inaccurate.


## Building a Windows Executable

Install development dependencies:

```powershell
python -m pip install -r requirements-dev.txt
```

Build the executable using PyInstaller:

```powershell
python -m PyInstaller --onefile --name PDFSorter main.py
```

The executable will be available in:

`dist/PDFSorter.exe`

Copy the configuration file to the executable directory:

```powershell
Copy-Item config.example.ini dist/config.ini
```

Update the configuration according to your environment.

Run the application in preview mode:

```powershell
.\dist\PDFSorter.exe --preview
```

The executable does not require a separate Python installation.

Tesseract OCR and the required language data must still
be installed separately.


## Roadmap

- [x] PDF text extraction
- [x] OCR support
- [x] Automatic file renaming
- [x] Modular architecture
- [x] External configuration
- [x] Logging
- [x] Command-line interface
- [x] Automated unit tests
- [ ] REST API integration with SKDATA
- [x] Standalone Windows executable build

## Author

Slavomir Karolyi

Software developer

Portfolio: https://slavomir.karolyi.sk/
