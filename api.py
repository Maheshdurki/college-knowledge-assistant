"""
FastAPI Backend Application for College Knowledge Assistant (UCE Kakatiya University).
Provides REST endpoints for student queries, document stats, health monitoring,
and authenticated administrative PDF document uploads.
"""
from __future__ import annotations

import json
import logging
import os
import secrets
import time
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Enable offline HuggingFace loading when model is already cached locally
_hf_cache = Path(os.getenv("HF_HOME", Path.home() / ".cache" / "huggingface")) / "hub"
if _hf_cache.exists() and any(_hf_cache.glob("models--sentence-transformers--*")):
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

from fastapi import (
    FastAPI,
    File,
    Form,
    Header,
    HTTPException,
    Request,
    Response,
    UploadFile,
    status,
)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src.config import settings
from src.ingest import ingest_all
from src.llm import LLMServiceError
from src.rag import CollegeRAG
from src.retriever import CollegeRetriever

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("api")

# Global singleton RAG engine instance
rag_engine: Optional[CollegeRAG] = None


def get_rag_engine() -> CollegeRAG:
    """Initialize and validate the global CollegeRAG singleton with fail-fast ChromaDB checks."""
    global rag_engine
    if rag_engine is None:
        logger.info("Initializing College Knowledge Assistant RAG engine...")
        try:
            engine = CollegeRAG()
            count = engine.retriever.collection.count()
        except ValueError as e:
            if "embedding function conflict" in str(e).lower():
                logger.warning("ChromaDB embedding backend mismatch detected (%s). Rebuilding collection...", e)
                ingest_all(rebuild=True)
                engine = CollegeRAG()
                count = engine.retriever.collection.count()
            else:
                raise RuntimeError(f"Startup failed while initializing ChromaDB: {e}") from e
        except Exception as e:
            raise RuntimeError(f"Startup failed while initializing ChromaDB/RAG engine: {e}") from e

        if count == 0:
            logger.info("ChromaDB collection is empty. Running automatic initial ingestion...")
            try:
                ingest_all(rebuild=False)
                engine.retriever = CollegeRetriever()
                count = engine.retriever.collection.count()
            except Exception as e:
                raise RuntimeError(
                    f"Startup failed: automatic ChromaDB ingestion failed ({type(e).__name__}: {e})."
                ) from e

        if count == 0:
            raise RuntimeError(
                f"Startup failed: ChromaDB collection '{settings.COLLECTION_NAME}' is still empty (0 chunks) "
                f"after ingestion. Verify PDF documents exist in '{settings.DATA_DIRECTORY}'."
            )

        rag_engine = engine
        logger.info("RAG engine initialized successfully with %d indexed chunks.", count)
    return rag_engine


@asynccontextmanager
async def lifespan(app_instance: FastAPI):
    """Initialize embeddings, verify non-empty ChromaDB vector store, and load RAG engine on startup."""
    get_rag_engine()
    yield


app = FastAPI(
    title="College Knowledge Assistant API (ESUT)",
    description="Production RAG API serving university curriculum, exam notifications, and regulations.",
    version="1.1.0",
    lifespan=lifespan,
)

# CORS middleware: explicit origins if configured, otherwise same-origin safe defaults (no wildcard+credentials)
cors_origins = settings.CORS_ORIGINS if settings.CORS_ORIGINS else ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "X-Admin-Token", "Admin-Token"],
)

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"
ASSETS_DIR = BASE_DIR / "assets"
FEEDBACK_FILE = BASE_DIR / "user_feedback.json"

if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")
if ASSETS_DIR.exists():
    app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Record request latency and add X-Process-Time-Ms header."""
    start_time = time.perf_counter()
    response: Response = await call_next(request)
    process_time = (time.perf_counter() - start_time) * 1000.0
    response.headers["X-Process-Time-Ms"] = f"{process_time:.2f}"
    return response


# ============================================================================
# Pydantic Schemas
# ============================================================================

class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000, description="Student question")
    session_id: Optional[str] = Field("default_session", description="Conversation session ID")
    category: Optional[str] = Field(None, description="Optional category filter: syllabus, regulations, exams, calendar")
    top_k: Optional[int] = Field(None, ge=1, le=10, description="Number of context chunks to retrieve")


class SourceItem(BaseModel):
    chunk_id: str
    source: str
    page: int
    category: str
    score: float
    snippet: str


class AskResponse(BaseModel):
    answer: str
    sources: List[SourceItem]
    session_id: str
    query: str
    standalone_query: str
    latency_ms: float
    gated_by_threshold: bool


class UploadResponse(BaseModel):
    status: str
    filename: str
    category: str
    file_size_bytes: int
    ingestion_summary: Dict[str, Any]


class HealthResponse(BaseModel):
    status: str
    app_version: str
    chroma_db_status: str
    total_indexed_chunks: int
    active_llm_provider: str
    embedding_model: str


class StatsResponse(BaseModel):
    total_chunks: int
    category_distribution: Dict[str, int]
    categories_available: List[str]
    persist_directory: str


# ============================================================================
# Endpoints
# ============================================================================

@app.get("/health", response_model=HealthResponse, tags=["Monitoring"])
def get_health():
    """Health check endpoint verifying ChromaDB readiness and non-empty document index."""
    try:
        rag = get_rag_engine()
        count = rag.retriever.collection.count()
        if count <= 0:
            payload = HealthResponse(
                status="unhealthy",
                app_version="1.1.0",
                chroma_db_status="empty",
                total_indexed_chunks=0,
                active_llm_provider=settings.LLM_PROVIDER,
                embedding_model=settings.EMBEDDING_MODEL_NAME,
            )
            return JSONResponse(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, content=payload.model_dump())

        return HealthResponse(
            status="ok",
            app_version="1.1.0",
            chroma_db_status="healthy",
            total_indexed_chunks=count,
            active_llm_provider=settings.LLM_PROVIDER,
            embedding_model=settings.EMBEDDING_MODEL_NAME,
        )
    except Exception as e:
        payload = HealthResponse(
            status="unhealthy",
            app_version="1.1.0",
            chroma_db_status=f"error: {type(e).__name__}",
            total_indexed_chunks=0,
            active_llm_provider=settings.LLM_PROVIDER,
            embedding_model=settings.EMBEDDING_MODEL_NAME,
        )
        return JSONResponse(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, content=payload.model_dump())


@app.get("/stats", response_model=StatsResponse, tags=["Monitoring"])
def get_stats():
    """Get statistics on indexed college documents and category chunk counts."""
    rag = get_rag_engine()
    raw_stats = rag.retriever.get_stats()
    return StatsResponse(
        total_chunks=raw_stats.get("total_chunks", 0),
        category_distribution=raw_stats.get("category_distribution", {}),
        categories_available=settings.CATEGORIES,
        persist_directory=str(settings.CHROMA_PERSIST_DIRECTORY),
    )


@app.post("/ask", response_model=AskResponse, tags=["RAG"])
def ask_question(payload: AskRequest):
    """
    Query the College Knowledge Assistant.
    Retrieves grounded context from UCE Kakatiya University documents and returns
    concise answers with source file names, pages, and relevance scores.
    """
    rag = get_rag_engine()

    if not payload.question.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Question cannot be empty or whitespace.",
        )

    try:
        rag_resp = rag.answer_question(
            question=payload.question,
            session_id=payload.session_id or "default_session",
            category=payload.category,
            top_k=payload.top_k,
        )

        sources = [
            SourceItem(
                chunk_id=s["chunk_id"],
                source=s["source"],
                page=s["page"],
                category=s["category"],
                score=s["score"],
                snippet=s["snippet"],
            )
            for s in rag_resp.sources
        ]

        return AskResponse(
            answer=rag_resp.answer,
            sources=sources,
            session_id=payload.session_id or "default_session",
            query=rag_resp.query,
            standalone_query=rag_resp.standalone_query,
            latency_ms=rag_resp.latency_ms,
            gated_by_threshold=rag_resp.gated_by_threshold,
        )
    except LLMServiceError as exc:
        logger.warning("Upstream LLM error on /ask [%s]: %s", exc.error_code, exc.message)
        raise HTTPException(
            status_code=exc.status_code,
            detail=exc.message,
        )
    except Exception as e:
        logger.exception("Unexpected error processing /ask request: %s", type(e).__name__)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An internal error occurred while generating the answer. Please try again.",
        )


@app.post("/admin/upload", response_model=UploadResponse, tags=["Admin"])
async def upload_document(
    file: UploadFile = File(...),
    category: str = Form(...),
    x_admin_token: Optional[str] = Header(None, alias="X-Admin-Token"),
    admin_token: Optional[str] = Header(None, alias="Admin-Token"),
):
    """
    Admin endpoint to upload a new official college PDF.
    Saves the file to data/{category} and automatically executes incremental ingestion.
    Protected by ADMIN_TOKEN header.
    """
    # Require explicit admin token configuration in environment
    configured_token = (settings.ADMIN_TOKEN or "").strip()
    if not configured_token or configured_token in {"change_this_to_a_strong_random_secret", "uce_ku_admin_secret_token_change_me"}:
        logger.warning("Admin upload attempted while ADMIN_TOKEN is unconfigured.")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Admin upload is disabled because ADMIN_TOKEN is not configured.",
        )

    # Constant-time token verification (never log token values)
    supplied_token = (x_admin_token or admin_token or "").strip()
    if not supplied_token or not secrets.compare_digest(supplied_token, configured_token):
        logger.warning("Unauthorized document upload attempt rejected.")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing Admin Authentication Token.",
        )

    # Validate category
    norm_cat = category.strip().lower()
    if norm_cat not in settings.CATEGORIES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid category '{category}'. Must be one of {settings.CATEGORIES}.",
        )

    # Validate filename extension
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF documents (.pdf) are accepted for ingestion.",
        )

    # Enforce upload size limit & PDF magic header check
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    file_bytes = await file.read(max_bytes + 1)
    if len(file_bytes) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded PDF file is empty.",
        )
    if len(file_bytes) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"PDF file exceeds maximum allowed size of {settings.MAX_UPLOAD_MB} MB.",
        )
    if not file_bytes.lstrip().startswith(b"%PDF-"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is not a valid PDF document.",
        )

    # Save file into appropriate subfolder
    dest_dir = settings.DATA_DIRECTORY / norm_cat
    dest_dir.mkdir(parents=True, exist_ok=True)
    clean_filename = Path(file.filename).name
    dest_path = dest_dir / clean_filename

    try:
        dest_path.write_bytes(file_bytes)
        file_size = len(file_bytes)
        logger.info("Saved uploaded PDF to '%s' (%d bytes).", clean_filename, file_size)
    except Exception as e:
        logger.error("Failed to save uploaded file: %s", type(e).__name__)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save uploaded PDF file.",
        )

    # Run incremental ingestion
    try:
        summary = ingest_all(rebuild=False)
        # Refresh global rag_engine retriever
        global rag_engine
        if rag_engine is not None:
            rag_engine.retriever = CollegeRetriever()
    except Exception as e:
        logger.error("Incremental ingestion failed after upload: %s", type(e).__name__)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="PDF saved, but document ingestion failed.",
        )

    return UploadResponse(
        status="success",
        filename=clean_filename,
        category=norm_cat,
        file_size_bytes=file_size,
        ingestion_summary=summary,
    )


@app.delete("/session/{session_id}", tags=["RAG"])
def clear_session(session_id: str):
    """Clear conversation history for a given session."""
    global rag_engine
    if rag_engine:
        rag_engine.memory.clear(session_id)
    return {"status": "cleared", "session_id": session_id}


class FeedbackRequest(BaseModel):
    question: str = Field("", max_length=1000)
    answer: str = Field("", max_length=1000)
    rating: str = Field(..., pattern="^(helpful|not_helpful)$")


@app.post("/feedback", tags=["Feedback"])
def submit_feedback(payload: FeedbackRequest):
    """Persist student feedback (thumbs up/down) to local JSON."""
    record = {
        "timestamp": datetime.now().isoformat(),
        "question": payload.question,
        "answer": payload.answer[:300],
        "rating": payload.rating,
    }
    records = []
    if FEEDBACK_FILE.exists():
        try:
            records = json.loads(FEEDBACK_FILE.read_text(encoding="utf-8"))
        except Exception:
            records = []
    records.append(record)
    FEEDBACK_FILE.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"status": "recorded"}


@app.get("/", include_in_schema=False)
def serve_frontend():
    """Serve the responsive HTML/CSS/JS frontend."""
    index_path = FRONTEND_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="Frontend entrypoint not found.")
    return FileResponse(str(index_path))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "api:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=False,
    )
