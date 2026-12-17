from pathlib import Path
import csv
import io
import json
import xml.etree.ElementTree as ET

def _pdf(path):
    import fitz
    doc = fitz.open(path)
    return "\n".join(page.get_text("text") for page in doc)

def _spreadsheet(path, suffix):
    import pandas as pd
    if suffix == ".csv":
        try:
            frame = pd.read_csv(path, dtype=str, encoding="utf-8-sig").fillna("")
        except UnicodeDecodeError:
            frame = pd.read_csv(path, dtype=str, encoding="latin-1").fillna("")
        return frame.to_string(index=False)
    sheets = pd.read_excel(path, sheet_name=None, dtype=str)
    chunks = []
    for name, frame in sheets.items():
        chunks.append(f"ABA: {name}\n{frame.fillna('').to_string(index=False)}")
    return "\n\n".join(chunks)

def _docx(path):
    from docx import Document
    doc = Document(path)
    parts = [p.text for p in doc.paragraphs if p.text.strip()]
    for table in doc.tables:
        for row in table.rows:
            parts.append(" | ".join(cell.text for cell in row.cells))
    return "\n".join(parts)

def _image_ocr(path):
    try:
        from PIL import Image
        import pytesseract
        return pytesseract.image_to_string(Image.open(path), lang="por+eng")
    except Exception as exc:
        return f"[OCR indisponível: {exc}. Instale o Tesseract e os idiomas por/eng.]"

def _xml(path):
    tree = ET.parse(path)
    return "\n".join(f"{elem.tag.split('}')[-1]}: {elem.text.strip()}"
                     for elem in tree.iter() if elem.text and elem.text.strip())

def extract(path):
    suffix = Path(path).suffix.lower()
    if suffix == ".pdf":
        text = _pdf(path)
        if not text.strip():
            text = "[PDF sem texto selecionável. OCR pode ser adicionado para este arquivo.]"
    elif suffix in {".xlsx", ".xls", ".csv"}:
        text = _spreadsheet(path, suffix)
    elif suffix == ".docx":
        text = _docx(path)
    elif suffix == ".txt":
        text = Path(path).read_text(encoding="utf-8", errors="replace")
    elif suffix == ".xml":
        text = _xml(path)
    elif suffix in {".jpg", ".jpeg", ".png", ".webp"}:
        text = _image_ocr(path)
    else:
        raise ValueError("Formato não suportado.")
    return text
