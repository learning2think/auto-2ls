from __future__ import annotations

import tempfile
import unittest
import zipfile
from argparse import Namespace
from pathlib import Path

from auto_tools.commands import documents


def make_docx(path: Path, paragraphs: list[str]) -> None:
    body = "".join(
        f"<w:p><w:r><w:t>{paragraph}</w:t></w:r></w:p>"
        for paragraph in paragraphs
    )
    xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body>{body}</w:body>"
        "</w:document>"
    )
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("word/document.xml", xml)


class DocumentTests(unittest.TestCase):
    def test_extract_docx_text_to_stdout_path(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "sample.docx"
            output = Path(temp_dir) / "sample.txt"
            make_docx(source, ["Привет", "Invoice 42"])

            code = documents.extract_docx_text(Namespace(file=source, output=output))

            self.assertEqual(code, 0)
            self.assertEqual(output.read_text(encoding="utf-8"), "Привет\nInvoice 42\n")

    def test_collect_documents_combines_docx_and_text(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            docx = root / "a.docx"
            txt = root / "b.txt"
            output = root / "combined.txt"
            make_docx(docx, ["Docx text"])
            txt.write_text("Plain text", encoding="utf-8")

            code = documents.collect_documents(
                Namespace(output=output, inputs=[docx, txt], recursive=False)
            )

            body = output.read_text(encoding="utf-8")
            self.assertEqual(code, 0)
            self.assertIn("# a.docx", body)
            self.assertIn("Docx text", body)
            self.assertIn("# b.txt", body)
            self.assertIn("Plain text", body)
