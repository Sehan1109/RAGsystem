import shutil
import tempfile
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel
from fastapi.responses import RedirectResponse

from rag_engine import RAGEngine

UPLOADS = Path("uploads")
UPLOADS.mkdir(exist_ok=True)
MAX_SIZE = 10 * 1024 * 1024  # 10 MB

app = FastAPI(title="RAG Engine")
engine = RAGEngine()


class ChatRequest(BaseModel):
    question: str
    history: list[dict] = []  # [{"role": "user", "text": "..."}]
    top_k: int = 3

@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")

@app.get("/documents")
def list_documents():
    documents = []
    for name in engine.db.list_sources():
        path = UPLOADS / name
        info = path.stat() if path.exists() else None
        documents.append({
            "name": name,
            "status": "Indexed",
            "size": info.st_size if info else None,
            "added": datetime.fromtimestamp(info.st_mtime).isoformat() if info else None,
        })
    return documents


@app.post("/documents")
def add_document(file: UploadFile = File(...)):
    name = Path(file.filename).name
    if not name.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported for now")
    data = file.file.read(MAX_SIZE + 1)
    if len(data) > MAX_SIZE:
        raise HTTPException(413, "File is larger than 10 MB")

    with tempfile.TemporaryDirectory() as folder:
        temp = Path(folder) / name
        temp.write_bytes(data)
        try:
            chunks = engine.index_pdf(str(temp), name)
        except Exception as error:
            raise HTTPException(422, str(error))
        shutil.copy(temp, UPLOADS / name)

    return {"name": name, "status": "Indexed", "chunks": chunks}


@app.delete("/documents/{name}")
def delete_document(name: str):
    if name not in engine.db.list_sources():
        raise HTTPException(404, "Document not found")
    engine.db.delete_source(name)
    (UPLOADS / name).unlink(missing_ok=True)
    return {"deleted": name}


@app.post("/chat")
def chat(request: ChatRequest):
    try:
        answer, hits, search = engine.ask(
            request.question, None, request.top_k, request.history
        )
    except Exception as error:
        raise HTTPException(503, f"Could not answer: {error}")
    sources = [
        {"source": h["metadata"]["source"], "page": h["metadata"]["page"], "text": h["text"]}
        for h in hits
    ]
    return {"answer": answer, "searched_for": search, "sources": sources}