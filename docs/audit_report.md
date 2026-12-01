# College Knowledge Assistant — Complete Technical Audit Report

**Audit Date:** 2026-12-01  
**Project:** College Knowledge Assistant — Dr. Manmohan Singh Earth Sciences University (ESUT)  
**Scope:** Backend (`api.py`, `src/*`), Frontend (`frontend/*`), PDF Ingestion & ChromaDB (`data/*`, `scripts/*`), Security & Env (`.env`, `.env.example`, `.gitignore`, `.dockerignore`), Docker & Deployment (`Dockerfile`, `hf_space.py`), Tests & Evals (`tests/*`, `eval/*`).

---

## 1. Repository Inventory Summary

- **Backend API:** `api.py` (FastAPI + Uvicorn serving `/`, `/health`, `/stats`, `/ask`, `/feedback`, `/admin/upload`, `/session/{session_id}`, `/static`, `/assets`).
- **Core Modules:** `src/config.py`, `src/ingest.py`, `src/retriever.py`, `src/rag.py`, `src/llm.py`.
- **Frontend:** `frontend/index.html`, `frontend/styles.css`, `frontend/app.js` (responsive vanilla HTML/CSS/JS ChatGPT-style UI with `assets/college_bg.jpg`).
- **Knowledge Base:** 18 PDFs across 8 categories (`calendar`, `exams`, `facilities`, `faculty`, `general`, `placements`, `regulations`, `syllabus`); 106 chunks currently indexed in `./chroma_db`.
- **Tests & Evals:** 19 tests across `tests/test_api.py`, `tests/test_chunking.py`, `tests/test_rag.py`, `tests/test_retriever.py`; benchmark suite in `eval/run_eval.py` + `eval/questions.json`.

---

## 2. Issues Identified

### A. Critical Issues (Blocking Production Gemini Deployment)
1. **Deprecated Gemini SDK & Retired Model IDs (`src/llm.py`, `requirements.txt`, `.env`, `.env.example`):**
   - `src/llm.py` uses legacy `google.generativeai` instead of the installed `google-genai` (`3.3.0`) SDK.
   - `.env` and `.env.example` reference `gemini-1.5-flash` (retired). Live API verification also showed `gemini-2.5-flash` returns `404 NOT_FOUND` (`no longer available to new users`), while **`gemini-3.5-flash`** and **`gemini-3.5-flash-lite`** succeeded live.
2. **Silent Fallback to `MockLLM` (`src/llm.py`, `src/rag.py`):**
   - `GeminiLLM.generate()` catches exceptions, sets `self._configured = False`, and silently calls `MockLLM().generate(...)`. `.env` also has `LLM_PROVIDER=mock`.
   - `src/rag.py` swallows LLM errors and returns `NOT_FOUND_MESSAGE`, masking quota/auth/service failures.
3. **Invalid Timeout on `google-genai` Client (`src/llm.py`):**
   - Legacy `2.5s` timeout violates `google-genai` minimum server deadline (`10s` minimum; `<10s` fails with `400 INVALID_ARGUMENT`).
4. **Hardcoded `LLM_PROVIDER=mock` in `Dockerfile`:**
   - `Dockerfile` line 29 explicitly sets `ENV LLM_PROVIDER=mock`, preventing real Gemini inference in containers.
5. **Frontend Missing Source Citations (`frontend/app.js`):**
   - `POST /ask` returns `sources` (`source`, `page`, `category`, `score`), but `frontend/app.js` currently ignores `data.sources`, failing Requirement 2.9 & 13 (displaying source PDF filenames and page numbers).

### B. Security & Configuration Issues
1. **Exposed API Key in `.env.example`:**
   - `.env.example` previously contained an actual Gemini API key value instead of a placeholder.
2. **Hardcoded Default `ADMIN_TOKEN` (`src/config.py`, `.env.example`):**
   - `ADMIN_TOKEN` previously defaulted to a hardcoded token string in `src/config.py`. Production deployments without an explicit secret would expose `/admin/upload` using a known default.
3. **Insecure CORS Configuration (`api.py`):**
   - `allow_origins=["*"]` combined with `allow_credentials=True` violates the Fetch/CORS specification and is unsafe in production.
4. **Unbounded File Uploads (`api.py`):**
   - `/admin/upload` streams files without checking max upload size or verifying PDF magic bytes (`%PDF-`).
5. **Raw Error Exposure & Duplicate Entrypoint (`api.py`, `hf_space.py`):**
   - `/ask` exposes raw exception strings (`detail=f"Error generating answer: {str(e)}"`).
   - `hf_space.py` duplicates entrypoint logic with Gradio + forced `LLM_PROVIDER=mock`.

### C. RAG, Ingestion & Persistence Issues
1. **Non-Document Trivia Intercept (`src/rag.py`):**
   - `_handle_conversational_or_general()` intercepts unrelated CS/tech trivia (e.g., `"invented laptop"`) outside ChromaDB, bypassing strict document grounding and out-of-scope rejection.
2. **PyMuPDF Not Used as Extraction Fallback (`src/ingest.py`):**
   - `requirements.txt` includes `pymupdf`, and Requirement 1 lists PyMuPDF + PyPDF, yet `src/ingest.py` only uses `pypdf`. Adding PyMuPDF (`fitz`) fallback when `pypdf` yields empty/weak text improves resilience on complex PDFs.
3. **Lazy Startup & Ephemeral Container Handling (`api.py`):**
   - `get_rag_engine()` initializes lazily on the first HTTP request rather than during FastAPI `lifespan` startup, causing slow first-user latency and risking uninitialized state checks.
4. **Local Docker Daemon Offline:**
   - `docker` CLI (`29.7.2`) is installed, but Docker Desktop Linux Engine daemon is not running on the host (`//./pipe/dockerDesktopLinuxEngine` unavailable), so live local `docker build` cannot execute until Docker Desktop is started.

### D. Hosting & Free Deployment Audit
- **Render Free Web Service (Docker, no credit card required):** Tier limits and behavior must be confirmed against the provider's current documentation. Runtime memory has not been measured and is not claimed. The default ONNX embedding runtime avoids PyTorch dependencies.
- **Hugging Face Spaces (Docker SDK, `app_port: 7860`):** Provides 16 GB RAM / 2 vCPU (`CPU Basic` has $0/hr compute pricing), **but requires a Hugging Face PRO subscription ($9/month) for personal accounts** (or Team/Enterprise for orgs) to create Docker/Gradio compute Spaces; standard free personal accounts cannot create Docker Spaces without PRO.

---

## 3. Planned Modifications

1. **Dependencies & Environment (`requirements.txt`, `.env`, `.env.example`, `src/config.py`):**
   - Switch to `google-genai>=1.0.0` (remove legacy `google-generativeai` & `langchain-google-genai` bloat), keep `pymupdf` & `pypdf`, pin clean compatible requirements.
   - Replace `.env.example` secrets with placeholders; require explicit `ADMIN_TOKEN` (no insecure fallback in production) and configure `CORS_ORIGINS`, `MAX_UPLOAD_MB`, `GEMINI_MODEL=gemini-3.5-flash`, `PORT`.
   - Set `.env` `LLM_PROVIDER=gemini` and `GEMINI_MODEL=gemini-3.5-flash`.
2. **Gemini LLM Upgrade (`src/llm.py`):**
   - Rewrite `GeminiLLM` using `from google import genai` and `google.genai.types` with configurable `GEMINI_MODEL`, `timeout >= 15_000 ms`, proper handling for auth (`401`/`403`), quota (`429`), model-not-found (`404`), and transient `503`/timeout via a dedicated `LLMServiceError` — **never** silently falling back to `MockLLM`.
3. **RAG & Ingestion Hardening (`src/rag.py`, `src/ingest.py`):**
   - Keep lightweight friendly greetings/help/thanks in `src/rag.py` while routing all substantive questions through retrieval + similarity threshold gating + Gemini.
   - Propagate `LLMServiceError` cleanly instead of masking it as `NOT_FOUND_MESSAGE`.
   - Add PyMuPDF (`fitz`) fallback extraction in `src/ingest.py` alongside `pypdf` and OCR fallback.
4. **FastAPI Production Hardening (`api.py`):**
   - Add FastAPI `lifespan` startup initialization (initializing ChromaDB & auto-ingesting bundled PDFs if collection is empty), safe error handlers (no stack/secret leaks), CORS origin configuration, `PORT` env support, upload size/PDF magic-byte validation, and admin token check returning `503` if admin uploads are disabled due to unconfigured `ADMIN_TOKEN`.
5. **Frontend Source Citations & Error UX (`frontend/app.js`, `frontend/styles.css`):**
   - Render clean source citation badges (`filename.pdf • p. X`) below grounded answers when `sources` are present and not gated, and parse structured backend error JSON messages cleanly.
6. **Docker, Entrypoint Cleanup & Docs (`Dockerfile`, remove `hf_space.py`, `README.md`, `DEPLOYMENT.md`):**
   - Optimize `Dockerfile` (Python 3.11-slim, CPU-only PyTorch, pre-cached MiniLM model, build-time PDF build & ChromaDB ingest, no `LLM_PROVIDER=mock`, dynamic `$PORT` defaulting to `7860`, `HEALTHCHECK`).
   - Add Hugging Face Docker Spaces YAML header to `README.md`, remove duplicate `hf_space.py`, and author `DEPLOYMENT.md`.
7. **Tests (`tests/test_api.py`, `tests/test_rag.py`, `tests/test_llm_gemini.py`):**
   - Add tests for Gemini configuration, failure handling (no silent mock fallback), citations, category filtering, admin auth/upload validation, ChromaDB init, and a separate opt-in/key-gated real Gemini integration test.
