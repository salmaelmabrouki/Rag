from pathlib import Path
from uuid import uuid4
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .rag import answer_question, delete_document, index_pdf, list_indexed_documents
from .schemas import ChatRequest, ChatResponse

app = FastAPI(title="Moroccan Administrative RAG Assistant", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=[settings.frontend_origin], allow_methods=["*"], allow_headers=["*"])


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/documents")
def documents():
    try:
        return list_indexed_documents()
    except RuntimeError as exc:
        raise HTTPException(503, str(exc)) from exc


@app.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(400, "Upload a PDF file.")
    content = await file.read(settings.max_upload_mb * 1024 * 1024 + 1)
    if len(content) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, f"PDF exceeds {settings.max_upload_mb} MB limit.")
    document_id = str(uuid4())
    safe_name = Path(file.filename).name.replace("/", "_").replace("\\", "_")
    path = Path(settings.upload_dir) / f"{document_id}_{safe_name}"
    path.write_bytes(content)
    try:
        chunks = index_pdf(path, document_id)
    except Exception as exc:
        path.unlink(missing_ok=True)
        raise HTTPException(422, f"Could not index PDF: {exc}") from exc
    return {"id": document_id, "filename": safe_name, "chunks": chunks}


@app.delete("/api/documents/{document_id}")
def remove_document(document_id: str):
    try:
        delete_document(document_id)
        for path in Path(settings.upload_dir).glob(f"{document_id}_*"):
            path.unlink(missing_ok=True)
        return {"deleted": True}
    except RuntimeError as exc:
        raise HTTPException(503, str(exc)) from exc


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        answer, citations = answer_question(request.question, request.language)
        return ChatResponse(answer=answer, citations=citations)
    except RuntimeError as exc:
        raise HTTPException(503, str(exc)) from exc
    except Exception as exc:
        raise HTTPException(500, f"Question answering failed: {exc}") from exc
