from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}


def _find_tesseract(raw_path: Path | None) -> str | None:
    if raw_path:
        path = raw_path.expanduser().resolve()
        return str(path) if path.is_file() else None

    from_path = shutil.which("tesseract")
    if from_path:
        return from_path

    common_paths = [
        Path("C:/Program Files/Tesseract-OCR/tesseract.exe"),
        Path("C:/Program Files (x86)/Tesseract-OCR/tesseract.exe"),
    ]
    for path in common_paths:
        if path.is_file():
            return str(path)
    return None


def image_to_text(args) -> int:
    image = args.image.expanduser().resolve()
    if not image.is_file():
        raise FileNotFoundError(f"{image} does not exist")
    if image.suffix.lower() not in IMAGE_EXTENSIONS:
        raise ValueError(f"{image} is not a supported image file")

    tesseract = _find_tesseract(args.tesseract)
    if not tesseract:
        print("Tesseract OCR was not found.")
        print("Install it, then rerun this command. On Windows you can try:")
        print("  winget install UB-Mannheim.TesseractOCR")
        print("If it is already installed, pass its path with --tesseract \"C:\\Program Files\\Tesseract-OCR\\tesseract.exe\"")
        return 2

    command = [
        tesseract,
        str(image),
        "stdout",
        "-l",
        args.lang,
        "--psm",
        str(args.psm),
    ]
    completed = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if completed.returncode != 0:
        message = completed.stderr.strip() or "Tesseract failed without an error message."
        raise RuntimeError(message)

    text = completed.stdout.strip()
    if args.output:
        output = args.output.expanduser().resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text + ("\n" if text else ""), encoding="utf-8")
        print(f"Wrote {output}")
    else:
        print(text)
    return 0

