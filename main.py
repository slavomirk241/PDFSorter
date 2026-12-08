
from pathlib import Path
from datetime import datetime
import re

import pymupdf
import pytesseract
from PIL import Image


# ==========================================
# NASTAVENIA
# ==========================================

PDF_FOLDER = Path(r"D:\_download")

TESSERACT_PATH = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

OCR_LANGUAGE = "slk+eng"
OCR_DPI = 300

# False = iba návrh názvov
# True = skutočné premenovanie
RENAME_FILES = True


# ==========================================
# DÁTUM A ČAS
# ==========================================

DATE_PATTERN = re.compile(
    r"(?<!\d)"
    r"(?:"
    r"\d{4}[./-]\d{1,2}[./-]\d{1,2}\.?"
    r"|"
    r"\d{1,2}[./-]\d{1,2}[./-]\d{2,4}"
    r")"
    r"(?:[ \t]*\d{1,2}\s*:\s*\d{2}"
    r"(?:\s*:\s*\d{2})?)?"
    r"(?!\d)"
)

DATE_SPACE_PATTERN = re.compile(
    r"(?<!\d)"
    r"(\d{2})\s+(\d{2})\s+(\d{4})\s+"
    r"(\d{2})\s+(\d{2})\s+(\d{2})"
    r"(?!\d)"
)

TIME_PATTERN = re.compile(
    r"\b([01]?\d|2[0-3])\s*:\s*([0-5]\d)"
    r"(?:\s*:\s*([0-5]\d))?\b"
)

def normalize_ocr_dates(text):
    # 08. 09. 2024 -> 08.09.2024
    # 18: 20:15 -> 18:20:15

    text = re.sub(r"(?<=\d)\s*([./-])\s*(?=\d)", r"\1", text)
    text = re.sub(r"(?<=\d)\s*:\s*(?=\d)", ":", text)

    return text

def find_first_time(text):
    match = TIME_PATTERN.search(text)

    if match:
        hours = int(match.group(1))
        minutes = int(match.group(2))
        seconds = int(match.group(3) or 0)

        return hours, minutes, seconds

    return None


def parse_datetime(value):
    value = re.sub(r"\s*:\s*", ":", value)
    value = re.sub(r"\s+", " ", value).strip()

    formats = [
        "%d.%m.%Y %H:%M:%S",
        "%d.%m.%Y %H:%M",
        "%d.%m.%y %H:%M:%S",
        "%d.%m.%y %H:%M",

        "%d/%m/%Y %H:%M:%S",
        "%d/%m/%Y %H:%M",
        "%d/%m/%y %H:%M:%S",
        "%d/%m/%y %H:%M",

        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",

        "%d.%m.%Y",
        "%d.%m.%y",
        "%d/%m/%Y",
        "%d/%m/%y",
        "%Y-%m-%d",

        "%d-%m-%Y %H:%M:%S",
        "%d-%m-%Y %H:%M",
        "%d-%m-%y %H:%M:%S",
        "%d-%m-%y %H:%M",
        "%d-%m-%Y",
        "%d-%m-%y",        

        "%Y.%m.%d. %H:%M:%S",
        "%Y.%m.%d. %H:%M",
        "%Y.%m.%d.",
        "%Y.%m.%d %H:%M:%S",
        "%Y.%m.%d %H:%M",
        "%Y.%m.%d",        

        "%Y/%m/%d %H:%M:%S",
        "%Y/%m/%d %H:%M",
        "%Y/%m/%d",
        "%Y-%m-%d",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",        
    ]

    for fmt in formats:
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue


    return None


def find_first_datetime(text):

    # Bežné dátumy s bodkami, lomkami alebo pomlčkami
    for match in DATE_PATTERN.finditer(text):
        original = match.group()
        date = parse_datetime(original)

        if date:
            has_time = ":" in original
            return date, has_time, original

    # Dátum a čas oddelené iba medzerami
    # Napríklad: 04 09 2026 13 16 10
    match = DATE_SPACE_PATTERN.search(text)

    if match:
        try:
            day, month, year, hour, minute, second = map(
                int, match.groups()
            )

            date = datetime(
                year, month, day, hour, minute, second
            )

            return date, True, match.group()

        except ValueError:
            pass

    return None, False, None


# ==========================================
# OCR
# ==========================================

def ocr_page(page):
    pix = page.get_pixmap(
        dpi=OCR_DPI,
        colorspace=pymupdf.csRGB,
        alpha=False
    )

    image = Image.frombytes(
        "RGB",
        (pix.width, pix.height),
        pix.samples
    )

    return pytesseract.image_to_string(
        image,
        lang=OCR_LANGUAGE,
        config="--psm 4"
    )


def read_pdf_text(pdf_path):
    all_text = []
    ocr_pages = 0

    with pymupdf.open(pdf_path) as pdf:
        for page in pdf:
            text = page.get_text("text")

            # Ak stránka nemá text, použijeme OCR
            if not text.strip():
                text = ocr_page(page)
                ocr_pages += 1

            all_text.append(text)

    return "\n".join(all_text), ocr_pages


# ==========================================
# OBCHODNÍK
# ==========================================

def get_merchant_name(text):
    for line in text.splitlines():
        line = line.strip()

        if not line:
            continue

        name = re.sub(r'[<>:"/\\|?*]', '', line)
        name = re.sub(r"\s+", " ", name).strip(" .")

        if len(name) < 3:
            continue

        if not any(char.isalpha() for char in name):
            continue

        return name[:60]

    return None


# ==========================================
# NOVÝ NÁZOV
# ==========================================

def create_new_filename(date, has_time, merchant):
    parts = [date.strftime("%Y%m%d")]

    if has_time:
        parts.append(date.strftime("%H%M%S"))

    if merchant:
        parts.append(merchant)

    return ".".join(parts) + ".pdf"


# ==========================================
# PREMENOVANIE
# ==========================================

def rename_pdf(pdf_path, date, has_time, merchant):
    new_name = create_new_filename(
        date, has_time, merchant
    )

    new_path = pdf_path.with_name(new_name)

    print(f"  Nový názov: {new_name}")

    if pdf_path == new_path:
        print("  Súbor už má správny názov.")
        return

    if new_path.exists():
        print("  Preskočené: cieľový súbor už existuje.")
        return

    if RENAME_FILES:
        pdf_path.rename(new_path)
        print("  Premenované.")


# ==========================================
# HLAVNÝ PROGRAM
# ==========================================

def main():
    if not PDF_FOLDER.exists():
        print(f"Adresár neexistuje: {PDF_FOLDER}")
        return

    files = sorted(
        file for file in PDF_FOLDER.rglob("*")
        if file.is_file()
        and file.suffix.lower() == ".pdf"
        and file.name.lower().startswith("scan")
    )

    print(f"Nájdených PDF súborov: {len(files)}")

    for file in files:
        print(f"\nSúbor: {file.name}")

        try:
            text, ocr_pages = read_pdf_text(file)
            text = normalize_ocr_dates(text)
            print(repr(text))
            print("\n========== OCR TEXT ==========")
            print(text)
            print("========== KONIEC OCR ==========\n")

            print(f"  OCR stránok: {ocr_pages}")

            if not text.strip():
                print("  Nepodarilo sa získať text.")
                continue

            merchant = get_merchant_name(text)
            date, has_time, original = find_first_datetime(text)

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
                print("  Rozpoznaný dátum:", date.strftime("%Y-%m-%d"))
                print(
                    "  Rozpoznaný čas:",
                    date.strftime("%H:%M:%S") if has_time else "nenájdený"
                )            

            print(f"  Obchodník: {merchant or 'nenájdený'}")
            print(f"  Dátum/čas: {original or 'nenájdený'}")

            if date:
                rename_pdf(file, date, has_time, merchant)
            else:
                print("  Preskočené: dátum nenájdený.")

        except Exception as error:
            print(f"  CHYBA: {error}")


if __name__ == "__main__":
    main()
