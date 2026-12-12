"""Tests for app.converter."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from zipfile import ZIP_DEFLATED, ZipFile

import pytest

from app.converter import ConversionError, Converter


@pytest.fixture
def converter() -> Converter:
    return Converter()


class TestConversion:
    def test_converts_txt_file(self, converter: Converter, tmp_path: Path) -> None:
        src = tmp_path / "hello.txt"
        src.write_text("# Hello\n\nworld\n", encoding="utf-8")
        result = converter.convert_file(src)
        assert "Hello" in result.markdown
        assert result.markdown.endswith("\n")

    def test_converts_json_file(self, converter: Converter, tmp_path: Path) -> None:
        src = tmp_path / "data.json"
        src.write_text('{"name": "File2MD", "n": 1}', encoding="utf-8")
        result = converter.convert_file(src)
        assert "File2MD" in result.markdown

    def test_converts_csv_file(self, converter: Converter, tmp_path: Path) -> None:
        src = tmp_path / "table.csv"
        src.write_text("name,age\nAlice,30\nBob,25\n", encoding="utf-8")
        result = converter.convert_file(src)
        assert "Alice" in result.markdown
        assert "Bob" in result.markdown

    def test_preserves_unicode(self, converter: Converter, tmp_path: Path) -> None:
        src = tmp_path / "unicode.txt"
        src.write_text("مرحبا 世界 привет café\n", encoding="utf-8")
        result = converter.convert_file(src)
        assert "مرحبا" in result.markdown
        assert "世界" in result.markdown
        assert "привет" in result.markdown
        assert "café" in result.markdown

    def test_converts_arabic_epub_chapters_in_spine_order(self, converter: Converter, tmp_path: Path) -> None:
        src = tmp_path / "كتاب-عربي.epub"
        with ZipFile(src, "w", ZIP_DEFLATED) as book:
            book.writestr("mimetype", "application/epub+zip", compress_type=0)
            book.writestr("META-INF/container.xml", '<?xml version="1.0"?><container xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf"/></rootfiles></container>')
            book.writestr("OEBPS/content.opf", '<?xml version="1.0"?><package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="id"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="id">fixture</dc:identifier><dc:title>Arabic fixture</dc:title><dc:language>ar</dc:language></metadata><manifest><item id="c1" href="one.xhtml" media-type="application/xhtml+xml"/><item id="c2" href="two.xhtml" media-type="application/xhtml+xml"/></manifest><spine><itemref idref="c1"/><itemref idref="c2"/></spine></package>')
            book.writestr("OEBPS/one.xhtml", '<html xmlns="http://www.w3.org/1999/xhtml" lang="ar" dir="rtl"><body><h1>الفصل الأول</h1><p>هذا كتابٌ بالعربية؛ الصفحة ١.</p></body></html>')
            book.writestr("OEBPS/two.xhtml", '<html xmlns="http://www.w3.org/1999/xhtml" lang="ar" dir="rtl"><body><h1>الفصل الثاني</h1><p>نهاية الكتاب.</p></body></html>')
        result = converter.convert_file(src)
        assert "الفصل الأول" in result.markdown
        assert "هذا كتابٌ بالعربية؛ الصفحة ١." in result.markdown
        assert result.markdown.index("الفصل الأول") < result.markdown.index("الفصل الثاني")

    def test_converts_arabic_docx_text_in_logical_order(self, converter: Converter, tmp_path: Path) -> None:
        src = tmp_path / "كتاب.docx"
        sentence = "هذا كتابٌ بالعربية؛ الصفحة ١ من 2026. English words."
        with ZipFile(src, "w", ZIP_DEFLATED) as doc:
            doc.writestr("[Content_Types].xml", '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
            doc.writestr("_rels/.rels", '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
            doc.writestr("word/document.xml", '<?xml version="1.0"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:pPr><w:bidi/></w:pPr><w:r><w:t>الفصل الأول</w:t></w:r></w:p><w:p><w:pPr><w:bidi/></w:pPr><w:r><w:t>' + sentence + '</w:t></w:r></w:p><w:sectPr/></w:body></w:document>')
        result = converter.convert_file(src)
        assert "الفصل الأول" in result.markdown
        assert sentence in result.markdown
        assert result.markdown.index("الفصل الأول") < result.markdown.index(sentence)


class TestErrorHandling:
    def test_missing_file_raises_friendly_error(self, converter: Converter, tmp_path: Path) -> None:
        with pytest.raises(ConversionError) as exc_info:
            converter.convert_file(tmp_path / "nonexistent.pdf")
        assert "does not exist" in str(exc_info.value)

    def test_empty_file_raises_friendly_error(self, converter: Converter, tmp_path: Path) -> None:
        src = tmp_path / "empty.txt"
        src.write_text("", encoding="utf-8")
        with pytest.raises(ConversionError) as exc_info:
            converter.convert_file(src)
        assert "empty" in str(exc_info.value).lower()

    def test_directory_raises_friendly_error(self, converter: Converter, tmp_path: Path) -> None:
        with pytest.raises(ConversionError) as exc_info:
            converter.convert_file(tmp_path)
        assert "not a file" in str(exc_info.value).lower()

    def test_unsupported_format_raises(self, converter: Converter, tmp_path: Path) -> None:
        # A binary file with a .xyz extension MarkItDown does not recognize.
        # MarkItDown may fall back to PlainTextConverter via content detection,
        # so we use a tiny binary file that should not be parsed as text.
        src = tmp_path / "data.xyz"
        src.write_bytes(b"\x00\x01\x02\x03binary\xff\xfe")
        # Either it fails (unsupported) or it succeeds with empty/garbage.
        # If it succeeds, the output is not our concern here; the contract
        # is that the converter never crashes the process.
        try:
            result = converter.convert_file(src)
            assert isinstance(result.markdown, str)
        except ConversionError:
            pass  # acceptable outcome

    def test_corrupted_pdf_does_not_crash(self, converter: Converter, tmp_path: Path) -> None:
        # A file that looks like a PDF but is not parseable. MarkItDown's
        # PlainTextConverter may still extract the text "not a real pdf" —
        # that is acceptable. The contract we test here is: the converter
        # never raises an unhandled exception (it either succeeds with a
        # string or raises a friendly ConversionError).
        src = tmp_path / "broken.pdf"
        src.write_bytes(b"%PDF-1.4\nnot a real pdf\n%%EOF")
        try:
            result = converter.convert_file(src)
            assert isinstance(result.markdown, str)
        except ConversionError:
            pass  # acceptable outcome

    def test_error_message_does_not_leak_traceback(self, converter: Converter, tmp_path: Path) -> None:
        with pytest.raises(ConversionError) as exc_info:
            converter.convert_file(tmp_path / "nope.pdf")
        msg = str(exc_info.value)
        assert "Traceback" not in msg

    def test_empty_pdf_explains_scanned_book_ocr_requirement(self, converter: Converter, tmp_path: Path) -> None:
        src = tmp_path / "scanned.pdf"
        src.write_bytes(b"%PDF-1.4\nnot a real PDF")
        converter._md = SimpleNamespace(convert=lambda _path: SimpleNamespace(text_content=" "))
        with pytest.raises(ConversionError) as exc_info:
            converter.convert_file(src)
        assert "selectable text" in str(exc_info.value)
        assert "OCR" in str(exc_info.value)
