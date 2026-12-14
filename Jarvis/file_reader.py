from __future__ import annotations

import csv
import io
import json
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree


def _read_xlsx(data: bytes) -> str:
    try:
        workbook = zipfile.ZipFile(io.BytesIO(data))
    except (zipfile.BadZipFile, OSError) as exc:
        raise ValueError("This XLSX file is corrupted or incomplete.") from exc
    with workbook:
        if "xl/workbook.xml" not in workbook.namelist():
            raise ValueError("This XLSX file is not a valid Excel workbook.")
        shared = []
        if "xl/sharedStrings.xml" in workbook.namelist():
            try:
                root = ElementTree.fromstring(workbook.read("xl/sharedStrings.xml"))
            except ElementTree.ParseError as exc:
                raise ValueError("This XLSX file contains damaged workbook data.") from exc
            shared = ["".join(node.itertext()) for node in root]
        sheets = []
        for name in workbook.namelist():
            if not name.startswith("xl/worksheets/sheet") or not name.endswith(".xml"):
                continue
            try:
                root = ElementTree.fromstring(workbook.read(name))
            except (KeyError, ElementTree.ParseError) as exc:
                raise ValueError("This XLSX file contains damaged worksheet data.") from exc
            rows = []
            for row in root.iter("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}row"):
                values = []
                for cell in row:
                    if cell.tag.endswith("}c"):
                        value = next((node.text or "" for node in cell if node.tag.endswith("}v")), "")
                        if cell.attrib.get("t") == "s" and value.isdigit() and int(value) < len(shared):
                            value = shared[int(value)]
                        values.append(value)
                if values:
                    rows.append(" | ".join(values))
            sheets.extend(rows)
        return "\n".join(sheets)


def extract_text(filename: str, data: bytes) -> str:
    extension = Path(filename).suffix.lower()
    if not data:
        raise ValueError("The uploaded file is empty.")
    if extension in {".txt", ".md", ".csv", ".json", ".html", ".htm", ".log", ".xml"}:
        text = data.decode("utf-8-sig", errors="replace")
        if extension == ".csv":
            rows = csv.reader(io.StringIO(text))
            return "\n".join(" | ".join(row) for row in rows)
        if extension == ".json":
            try:
                return json.dumps(json.loads(text), indent=2, ensure_ascii=False)
            except json.JSONDecodeError as exc:
                raise ValueError("This JSON file is corrupted or has invalid JSON syntax.") from exc
        if extension in {".html", ".htm"}:
            return re.sub(r"<[^>]+>", " ", text)
        return text
    if extension == ".xlsx":
        return _read_xlsx(data)
    if extension == ".docx":
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as document:
                xml = document.read("word/document.xml")
            return " ".join(ElementTree.fromstring(xml).itertext())
        except (zipfile.BadZipFile, KeyError, ElementTree.ParseError) as exc:
            raise ValueError("This DOCX file is corrupted or incomplete.") from exc
    if extension == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise ValueError("PDF support needs pypdf. Install it with: pip install pypdf") from exc
        try:
            reader = PdfReader(io.BytesIO(data))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as exc:
            raise ValueError("This PDF file is corrupted, encrypted, or incomplete.") from exc
    if extension == ".xls":
        try:
            import xlrd
        except ImportError as exc:
            raise ValueError("Legacy Excel support needs xlrd. Install it with: pip install xlrd") from exc
        try:
            book = xlrd.open_workbook(file_contents=data)
            return "\n".join(" | ".join(str(value) for value in row) for sheet in book.sheets() for row in sheet.get_rows())
        except Exception as exc:
            raise ValueError("This XLS file is corrupted or incomplete.") from exc
    raise ValueError(f"Unsupported file type: {extension or 'unknown'}")