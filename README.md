---
title: College Knowledge Assistant
emoji: 🎓
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---

# 🎓 College Knowledge Assistant

> **Dr. Manmohan Singh Earth Sciences University (ESUT) / UCE, Kakatiya University**  
> *Production-Ready Grounded Retrieval-Augmented Generation (RAG) System*

[![Python Version](https://img.shields.io/badge/Python-3.11%20%7C%203.13-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![LLM](https://img.shields.io/badge/LLM-Google%20Gemini-4285F4.svg)](https://ai.google.dev/)
[![Frontend](https://img.shields.io/badge/Frontend-HTML%20%7C%20CSS%20%7C%20JS-2563EB.svg)](./frontend/index.html)
[![ChromaDB](https://img.shields.io/badge/VectorStore-ChromaDB-orange.svg)](https://www.trychroma.com/)
[![Embeddings](https://img.shields.io/badge/Embeddings-ONNX%20Runtime-green.svg)](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)

---

## 📌 Overview

The **College Knowledge Assistant** is a grounded conversational AI built for students, faculty, and administrative staff at **Dr. Manmohan Singh Earth Sciences University (ESUT)** (formerly University College of Engineering, Kakatiya University).

Students can query official university PDFs across 8 categories:
- **Syllabus & Curriculum** (`syllabus`)
- **Academic Regulations** (`regulations`)
- **Examinations & Fees** (`exams`)
- **Academic Calendar** (`calendar`)
- **University Overview & Fee Structure** (`general`)
- **Faculty & Departments** (`faculty`)
- **Placements & Recruiters** (`placements`)
- **Campus Facilities & Hostels** (`facilities`)

The assistant **strictly answers ONLY from official university documents** using **Google Gemini** (`google-genai` SDK) grounded on **ChromaDB** semantic retrieval (`ONNXMiniLM_L6_V2`), and renders document filenames and 1-indexed page citations in the chat UI. If a query is outside the knowledge base, it returns:
> *"I couldn't find this in the available documents."*

If Google Gemini is misconfigured, rate-limited, timed out, or unavailable, the API returns an explicit HTTP error (`429`/`502`/`503`/`504`) instead of silently returning mock output.

---

## ✨ Features

- **Google Gemini Production LLM**: Uses the official `google-genai` SDK (`gemini-3.5-flash-lite` default, configurable via `GEMINI_MODEL`), strict request timeouts (`GEMINI_TIMEOUT_MS`), and clean exception mapping.
- **Similarity Threshold Gate**: Rejects out-of-scope and adversarial queries (`SIMILARITY_THRESHOLD=0.30`) before calling Gemini.
- **Category Filtering**: Supports restricting vector search to any of the 8 college document categories.
- **Idempotent PDF Ingestion**: Uses SHA-256 file hashes (`file_hashes.json`) to skip unchanged PDFs, updates modified PDFs cleanly, and falls back to PyMuPDF (`fitz`) and optional OCR when needed.
- **Auto-Healing Startup Initialization**: On FastAPI startup (`lifespan`), initializes the RAG engine once and rebuilds ChromaDB automatically from bundled `data/` PDFs if the persistence directory is empty.
- **Conversational Memory**: Maintains a 5-turn sliding memory per `session_id` and rewrites follow-up queries into standalone search queries.
- **FastAPI Backend**: REST endpoints for `/`, `/health`, `/stats`, `/ask`, `/feedback`, `/session/{session_id}`, `/admin/upload`, and interactive OpenAPI docs at `/docs`.
- **Responsive HTML/CSS/JS Frontend**: Mobile-ready single-page web UI with category pills, markdown formatting, PDF filename & page citation badges, copy button, and feedback logging.

---

## 🏗️ Architecture

```mermaid
flowchart TD
    subgraph Ingestion ["1. Document Ingestion"]
        PDFs["Official University PDFs\n(data/syllabus, regulations, exams, calendar, general, faculty, placements, facilities)"]
        Hash["SHA-256 Hash Verification"]
        Loader["PDF Loader (pypdf + PyMuPDF fallback) & Text Cleaner"]
        Splitter["RecursiveCharacterTextSplitter\n(chunk_size=700, overlap=100)"]
        Embedder["Local ONNX Embedder\n(all-MiniLM-L6-v2)"]
        Chroma[("Persistent ChromaDB Store\n(./chroma_db)")]

        PDFs --> Hash --> Loader --> Splitter --> Embedder --> Chroma
    end

    subgraph RAGCore ["2. Conversational RAG Engine"]
        UserQuery["Student Question"] --> InputFilter["Anti-Injection Guardrail"]
        InputFilter --> Memory["5-Turn Session Memory"]
        Memory --> Rewriter["Query Reformulator"]
        Rewriter --> Retriever["Category-Filtered Retriever"]
        Chroma --> Retriever

        Retriever --> Gate{"Similarity >= 0.30?"}
        Gate -- No --> DirectFallback["'I couldn't find this in the available documents.'"]
        Gate -- Yes --> Prompt["Strict Grounded Context Block"]
        Prompt --> LLM["Google Gemini (google-genai)\nMockLLM in tests only"]
        LLM --> CitationFormatter["Source & Page Attribution"]
    end

    subgraph Delivery ["3. Web Interfaces"]
        CitationFormatter --> API["FastAPI Backend (api.py)"]
        API --> WebUI["Responsive HTML/CSS/JS UI (frontend/)"]
    end
```

See [architecture.md](./docs/architecture.md), [audit_report.md](./docs/audit_report.md), and [DEPLOYMENT.md](./DEPLOYMENT.md) for full details.

---

## 📂 Project Directory Structure

```text
College Knowledge Assistant/
├── data/                         # Official PDF documents grouped by 8 categories
├── scripts/                      # Knowledge PDF generation utilities
├── src/
│   ├── config.py                 # Environment & runtime configuration
│   ├── ingest.py                 # PDF extraction, cleaning, chunking, ChromaDB ingest
│   ├── retriever.py              # Semantic retrieval & category filtering
│   ├── rag.py                    # Guardrails, session memory, query rewrite, RAG chain
│   └── llm.py                    # Google Gemini SDK wrapper + test-only MockLLM
├── frontend/                     # Responsive HTML, CSS, JS frontend (same-origin API calls)
├── assets/                       # Static visual assets
├── eval/                         # Automated evaluation questions & runner
├── tests/                        # Pytest suite (API, RAG, ingest, chunking, retriever, Gemini)
├── docs/                         # Architecture & production audit report
├── api.py                        # FastAPI server + static frontend hosting
├── Dockerfile                    # Production container (Python 3.11-slim, ONNX Runtime, pre-indexed ChromaDB)
├── render.yaml                   # Official Render Blueprint (Free Docker Web Service)
├── DEPLOYMENT.md                 # Free no-card cloud deployment guide (Render Free & HF Spaces notes)
├── requirements.txt              # Python dependencies
├── .env.example                  # Safe environment variable template (no real secrets)
└── README.md                     # Project overview & HF Space metadata
```

---

## ⚙️ Configuration & Environment Variables

Copy `.env.example` to `.env` and fill in your own secrets:
```bash
cp .env.example .env
```

| Variable | Description | Default Value |
|---|---|---|
| `LLM_PROVIDER` | Active LLM (`gemini` in production; `mock` for offline tests) | `gemini` |
| `GEMINI_API_KEY` | Google Gemini API key | *Required in production* |
| `GEMINI_MODEL` | Active Gemini Flash model | `gemini-3.5-flash-lite` |
| `GEMINI_TIMEOUT_MS` | Gemini request timeout in ms (minimum `10000`) | `20000` |
| `EMBEDDING_BACKEND` | Embedding runtime (`auto`, `onnx`, `sentence-transformers`) | `auto` (ONNX on CPU) |
| `EMBEDDING_MODEL_NAME` | Hugging Face sentence-transformer model | `sentence-transformers/all-MiniLM-L6-v2` |
| `EMBEDDING_DEVICE` | Inference device (`cpu`) | `cpu` |
| `CHROMA_PERSIST_DIRECTORY` | ChromaDB persistence directory | `./chroma_db` |
| `COLLECTION_NAME` | ChromaDB collection name | `uce_ku_knowledge_base` |
| `DATA_DIRECTORY` | Root PDF directory | `./data` |
| `TOP_K` | Context chunks retrieved per query | `8` |
| `SIMILARITY_THRESHOLD` | Minimum similarity score gate | `0.30` |
| `MAX_HISTORY_TURNS` | Conversational memory turns per session | `5` |
| `ADMIN_TOKEN` | Secret token required by `POST /admin/upload` | *Empty (must be set to enable uploads)* |
| `MAX_UPLOAD_MB` | Maximum admin PDF upload size in MB | `15` |
| `CORS_ORIGINS` | Comma-separated allowed CORS origins (`*` if unset, credentials disabled) | `""` |
| `PORT` | Server listening port (set automatically by cloud platforms) | `8000` (Docker: `7860`) |

---

## 🚀 Setup & Local Execution

### 1. Install Dependencies
```bash
python -m venv venv
# Windows:
.\venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Build / Ingest Official Documents
```bash
# Incremental ingestion (skips unchanged files via SHA-256)
python -m src.ingest

# Full rebuild from scratch
python -m src.ingest --rebuild
```

### 3. Launch Web Application
```bash
python -m uvicorn api:app --host 0.0.0.0 --port 8000
```
- Web UI: `http://localhost:8000`
- Swagger API Docs: `http://localhost:8000/docs`

### 4. Run Automated Tests
```bash
python -m pytest -v
```

---

## ☁️ Docker & Free Cloud Deployment

For complete step-by-step free cloud deployment instructions (**Hugging Face Docker Spaces** and **Render Free Tier**) plus ChromaDB persistence trade-offs and credential rotation steps, see **[DEPLOYMENT.md](./DEPLOYMENT.md)**.

Quick local Docker commands:
```bash
docker build -t college-knowledge-assistant .
docker run --rm -p 7860:7860 --env-file .env college-knowledge-assistant
```
