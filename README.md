# Moroccan Administrative RAG Assistant

Bilingual (French/Arabic) question answering over administrative PDF documents. The API extracts and chunks PDFs, indexes them in ChromaDB, retrieves relevant passages, and returns grounded answers with page-level citations. The Angular client is a lightweight chat UI for the API.

## Requirements

- Docker Desktop, or Python 3.11+ and Node.js 20+ for local development
- OpenAI API key (used for embeddings and answer generation)

## Run with Docker Compose

1. Copy `.env.example` to `.env` and add `OPENAI_API_KEY`.
2. Run `docker compose up --build`.
3. Open the Angular app at http://localhost:4200. API docs: http://localhost:8000/docs.

Uploaded documents and the Chroma index persist in the `data` volume.

## Local development

Backend (from `backend/`):

```bash
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend (from `frontend/`): `npm install` then `npm start`.

## API

- `POST /api/documents/upload` — multipart PDF upload
- `GET /api/documents` — indexed document list
- `DELETE /api/documents/{id}` — remove a document and its chunks
- `POST /api/chat` — `{ "question": "...", "language": "auto" }`; returns answer and citations
- `GET /health` — health check

The answer model and embedding model are configurable through `.env`. PDFs are stored under `data/uploads`; do not upload confidential documents unless your deployment and model provider are approved for them.
