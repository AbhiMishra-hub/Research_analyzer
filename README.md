# ResearchLens

ResearchLens is a full-stack AI research paper analyzer built with FastAPI and React. It extracts PDF content, builds a paper-specific FAISS index, answers questions with evidence-grounded RAG, produces structured paper analysis, and retrieves real related papers through Semantic Scholar.

## Features

- Secure PDF upload and background processing
- Paper-specific FAISS vector indexes
- Cloud or local Ollama models with automatic fallback
- Evidence-grounded chat with page and section sources
- Structured abstract, objectives, methodology, dataset, results, limitations, and conclusion analysis
- Semantic Scholar recommendations with optional Ollama reranking
- SQLite paper metadata and processing status
- Responsive React dashboard and research workspace

## Project structure

```text
backend/
  app/
    core/
    api/routes/
    schemas/
    services/
    repositories/
    utils/
  storage/
  tests/
frontend/
  src/
```

The notebook in `backend/ragmodel/` is retained as a reference. Its Docling chunk metadata, evidence prompt, parallel retrieval and question chain, abstract extraction, and section-aware field retrieval are implemented in the FastAPI services. Similar-paper retrieval is implemented in `app/services/similar_papers_service.py`; the standalone `similar_papers.py` remains as a reference.

## Prerequisites

- Python 3.11 or newer
- Node.js 20 or newer
- Ollama for local embeddings and local LLM fallback
- Optional Ollama Cloud API key
- Optional Semantic Scholar API key

## Ollama setup

```powershell
ollama pull qwen3-embedding:0.6b
ollama pull llama3.1:8b
```

Keep the local Ollama server running. Paper indexing and chat retrieval both use
`OLLAMA_EMBED_MODEL` locally so the saved FAISS vectors and question embeddings
match. `OLLAMA_API_KEY` is used only for cloud chat generation.

Cloud models can be configured through `.env`:

```text
OLLAMA_API_KEY=
OLLAMA_BASE_URL=https://ollama.com
OLLAMA_MODEL=gpt-oss:120b
OLLAMA_LOCAL_MODEL=llama3.1:8b
OLLAMA_EMBED_MODEL=qwen3-embedding:0.6b
```

## Backend setup

### Windows PowerShell

```powershell
cd backend
Copy-Item .env.example .env
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

### Linux/macOS

```bash
cd backend
cp .env.example .env
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

API: `http://127.0.0.1:8001`

Swagger: `http://127.0.0.1:8001/docs`

## Frontend setup

### Windows PowerShell

```powershell
cd frontend
Copy-Item .env.example .env
npm install
npm run dev
```

### Linux/macOS

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

Frontend: `http://localhost:5173`

## Environment variables

Backend variables are configured in `backend/.env`:

- `OLLAMA_API_KEY` - optional Ollama Cloud credential
- `OLLAMA_BASE_URL` - cloud Ollama base URL
- `OLLAMA_LOCAL_BASE_URL` - local Ollama server URL
- `OLLAMA_MODEL` - cloud chat model
- `OLLAMA_LOCAL_MODEL` - local fallback model
- `OLLAMA_EMBED_MODEL` - embedding model
- `SEMANTIC_SCHOLAR_API_KEY` - optional API key
- `DATABASE_URL` - SQLite database URL
- `STORAGE_DIR` - upload, vector, and cache storage
- `MAX_UPLOAD_MB` - maximum PDF size
- `FRONTEND_ORIGIN` - allowed frontend origin

Never commit `.env` files or API keys.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/health` | API and Ollama availability |
| POST | `/api/v1/papers/upload` | Upload a PDF |
| GET | `/api/v1/papers` | List uploaded papers |
| GET | `/api/v1/papers/{paper_id}` | Paper metadata |
| GET | `/api/v1/papers/{paper_id}/status` | Processing status |
| DELETE | `/api/v1/papers/{paper_id}` | Delete paper data |
| POST | `/api/v1/papers/{paper_id}/chat` | Ask a paper-grounded question |
| POST | `/api/v1/papers/{paper_id}/analyze` | Generate structured analysis |
| GET | `/api/v1/papers/{paper_id}/similar` | Semantic Scholar recommendations |

## Tests

```powershell
cd backend
pytest -q
```

## Troubleshooting

- **Ollama unavailable:** Start Ollama and verify `http://localhost:11434/api/tags`.
- **Docling extraction fails:** Reinstall Docling dependencies and ensure the PDF contains readable text.
- **Rate limited by Semantic Scholar:** Add `SEMANTIC_SCHOLAR_API_KEY` or retry later.
- **CORS errors:** Set `FRONTEND_ORIGIN` to the exact frontend URL.
- **Corrupted or scanned PDFs:** Use a valid text-based PDF; OCR support is not included.
