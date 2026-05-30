from __future__ import annotations

import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree

from auto_tools.console import empty, section, success, summary, table


WORD_NAMESPACE = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
TEXT_EXTENSIONS = {".txt", ".md"}


def _read_docx_text(path: Path) -> str:
    path = path.expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"{path} does not exist")
    if path.suffix.lower() != ".docx":
        raise ValueError(f"{path} is not a .docx file")

    try:
        with zipfile.ZipFile(path) as archive:
            document_xml = archive.read("word/document.xml")
    except KeyError as exc:
        raise ValueError(f"{path} does not look like a valid DOCX file") from exc
    except zipfile.BadZipFile as exc:
        raise ValueError(f"{path} is not a valid DOCX archive") from exc

    root = ElementTree.fromstring(document_xml)
    paragraphs: list[str] = []
    for paragraph in root.iter(f"{WORD_NAMESPACE}p"):
        pieces: list[str] = []
        for node in paragraph.iter():
            if node.tag == f"{WORD_NAMESPACE}t" and node.text:
                pieces.append(node.text)
            elif node.tag == f"{WORD_NAMESPACE}tab":
                pieces.append("\t")
            elif node.tag == f"{WORD_NAMESPACE}br":
                pieces.append("\n")
        text = "".join(pieces).strip()
        if text:
            paragraphs.append(text)

    return "\n".join(paragraphs)


def _read_text_file(path: Path) -> str:
    for encoding in ("utf-8", "utf-8-sig", "cp1251"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError("text", b"", 0, 1, f"Cannot decode {path}")


def _document_paths(inputs: list[Path], recursive: bool) -> list[Path]:
    paths: list[Path] = []
    for raw_path in inputs:
        path = raw_path.expanduser().resolve()
        if path.is_file() and path.suffix.lower() in {".docx", *TEXT_EXTENSIONS}:
            paths.append(path)
            continue
        if path.is_dir():
            iterator = path.rglob("*") if recursive else path.iterdir()
            paths.extend(
                item
                for item in iterator
                if item.is_file() and item.suffix.lower() in {".docx", *TEXT_EXTENSIONS}
            )
            continue
        raise FileNotFoundError(f"{path} is not a supported file or folder")
    return sorted(dict.fromkeys(paths))


def extract_docx_text(args) -> int:
    text = _read_docx_text(args.file)
    if args.output:
        output = args.output.expanduser().resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text + ("\n" if text else ""), encoding="utf-8")
        success("DOCX text extracted.")
        summary((("Input", args.file), ("Output", output), ("Characters", len(text))))
    else:
        print(text)
    return 0


def search_docx(args) -> int:
    folder = args.folder.expanduser().resolve()
    if not folder.is_dir():
        raise NotADirectoryError(f"{folder} is not a folder")

    query = args.query.casefold()
    iterator = folder.rglob("*.docx") if args.recursive else folder.glob("*.docx")
    rows = []
    for path in sorted(iterator):
        text = _read_docx_text(path)
        lines = text.splitlines()
        for number, line in enumerate(lines, start=1):
            if query in line.casefold():
                snippet = re.sub(r"\s+", " ", line).strip()
                rows.append((path, number, snippet))

    if rows:
        section("DOCX search results")
        table(("File", "Line", "Text"), rows)
    else:
        empty("No DOCX matches found.")
    summary((("Query", args.query), ("Matches", len(rows))))
    return 0


def collect_documents(args) -> int:
    output = args.output.expanduser().resolve()
    paths = _document_paths(args.inputs, args.recursive)
    if not paths:
        empty("No supported documents found.")
        return 0

    sections: list[str] = []
    for path in paths:
        if path.suffix.lower() == ".docx":
            body = _read_docx_text(path)
        else:
            body = _read_text_file(path)
        sections.append(f"# {path.name}\n\n{body.strip()}")

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n\n---\n\n".join(sections) + "\n", encoding="utf-8")
    success("Documents collected.")
    summary((("Output", output), ("Documents", len(paths))))
    return 0
