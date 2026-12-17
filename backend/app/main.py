from pathlib import Path
from uuid import uuid4
import csv
import io
import json
import os

from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from .database import init_db, save_document, list_documents
from .extractors import extract

BASE_DIR = Path(__file__).resolve().parents[2]
FRONTEND = BASE_DIR / "frontend"
UPLOAD_DIR = BASE_DIR / "data" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
MAX_MB = int(os.getenv("MAX_UPLOAD_MB", "30"))
ALLOWED = {".pdf", ".xlsx", ".xls", ".csv", ".docx", ".txt", ".xml",
           ".jpg", ".jpeg", ".png", ".webp"}

app = FastAPI(title="DOC INTELLIGENCE", version="0.1.0")
app.mount("/static", StaticFiles(directory=FRONTEND), name="static")

@app.on_event("startup")
def startup():
    init_db()

@app.get("/", response_class=HTMLResponse)
def home():
    return (FRONTEND / "index.html").read_text(encoding="utf-8")

@app.get("/api/health")
def health():
    return {"status": "ok", "app": "DOC INTELLIGENCE"}

@app.post("/api/upload")
async def upload(files: list[UploadFile] = File(...)):
    results = []
    for file in files:
        original = Path(file.filename or "arquivo").name
        suffix = Path(original).suffix.lower()
        if suffix not in ALLOWED:
            results.append({"filename": original, "status": "error",
                            "message": "Formato não suportado."})
            continue
        content = await file.read()
        if len(content) > MAX_MB * 1024 * 1024:
            results.append({"filename": original, "status": "error",
                            "message": f"Arquivo excede {MAX_MB} MB."})
            continue
        stored = f"{uuid4().hex}{suffix}"
        target = UPLOAD_DIR / stored
        target.write_bytes(content)
        try:
            extracted_text = extract(target)
            doc_id = save_document({
                "filename": original, "stored_name": stored,
                "file_type": suffix.lstrip("."), "size_bytes": len(content),
                "extracted_text": extracted_text,
                "extracted_data": {"text_length": len(extracted_text)}
            })
            results.append({"id": doc_id, "filename": original,
                            "status": "processed", "characters": len(extracted_text)})
        except Exception as exc:
            target.unlink(missing_ok=True)
            results.append({"filename": original, "status": "error",
                            "message": str(exc)[:240]})
    return {"results": results}

@app.get("/api/documents")
def documents(q: str = Query(default="", max_length=200)):
    docs = list_documents(q)
    return [{
        "id": d["id"], "filename": d["filename"], "file_type": d["file_type"],
        "size_bytes": d["size_bytes"], "status": d["status"],
        "created_at": d["created_at"],
        "preview": (d["extracted_text"] or "")[:260]
    } for d in docs]

@app.get("/api/documents/{doc_id}")
def document_detail(doc_id: int):
    docs = [d for d in list_documents() if d["id"] == doc_id]
    if not docs:
        raise HTTPException(404, "Documento não encontrado.")
    d = docs[0]
    return {**d, "extracted_data": json.loads(d["extracted_data"])}

@app.get("/api/export.csv")
def export_csv(q: str = ""):
    docs = list_documents(q)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Arquivo", "Tipo", "Tamanho (bytes)", "Status",
                     "Data de importação", "Texto extraído"])
    for d in docs:
        writer.writerow([d["id"], d["filename"], d["file_type"], d["size_bytes"],
                         d["status"], d["created_at"], d["extracted_text"]])
    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=doc-intelligence-export.csv"})
