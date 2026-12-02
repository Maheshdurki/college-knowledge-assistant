"""
Integration tests for FastAPI endpoints (/health, /stats, /ask, /feedback, /admin/upload).
Uses MockLLM for fast isolated ASGI tests while exercising real ChromaDB retrieval and FastAPI validation.
"""
import io
import json
import pytest
from fastapi.testclient import TestClient

import api
from api import app
from src.config import settings
from src.llm import MockLLM, LLMServiceError
from src.rag import CollegeRAG


@pytest.fixture(scope="module")
def client():
    orig_token = settings.ADMIN_TOKEN
    settings.ADMIN_TOKEN = "pytest_admin_secret_123"
    with TestClient(app) as tc:
        # Force deterministic offline MockLLM during API integration tests
        api.rag_engine = CollegeRAG(llm=MockLLM())
        yield tc
    settings.ADMIN_TOKEN = orig_token


def test_api_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    assert data["total_indexed_chunks"] > 0
    assert data["chroma_db_status"] == "healthy"


def test_api_stats(client):
    res = client.get("/stats")
    assert res.status_code == 200
    data = res.json()
    assert data["total_chunks"] > 0
    assert "syllabus" in data["category_distribution"]


def test_api_ask_endpoint_and_citations(client):
    res = client.post(
        "/ask",
        json={
            "question": "What is the syllabus for Operating Systems Unit 3?",
            "session_id": "pytest_api_session",
            "category": "syllabus",
            "top_k": 3,
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert "answer" in data
    assert data["gated_by_threshold"] is False
    assert len(data["sources"]) > 0
    first_source = data["sources"][0]
    assert first_source["source"].lower().endswith(".pdf")
    assert isinstance(first_source["page"], int) and first_source["page"] >= 1
    assert first_source["category"] == "syllabus"
    assert "X-Process-Time-Ms" in res.headers


def test_api_session_clear(client):
    res = client.delete("/session/pytest_api_session")
    assert res.status_code == 200
    assert res.json()["status"] == "cleared"


def test_api_ask_out_of_scope(client):
    res = client.post(
        "/ask",
        json={
            "question": "What is the capital of Mars?",
            "session_id": "pytest_api_oos",
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert "couldn't find" in data["answer"].lower()
    assert data["gated_by_threshold"] is True


def test_api_ask_propagates_llm_service_error(client, monkeypatch):
    def fake_generate(*args, **kwargs):
        raise LLMServiceError(
            "Gemini API rate limit / quota exceeded. Please try again later.",
            status_code=429,
            error_code="quota_exhausted",
        )

    monkeypatch.setattr(api.rag_engine.llm, "generate", fake_generate)
    res = client.post(
        "/ask",
        json={
            "question": "What is the syllabus for Operating Systems Unit 3?",
            "session_id": "pytest_api_error",
            "category": "syllabus",
        },
    )
    assert res.status_code == 429
    detail = res.json()["detail"]
    assert "quota" in detail.lower()
    assert "traceback" not in detail.lower()


def test_api_feedback(client, tmp_path, monkeypatch):
    feedback_path = tmp_path / "feedback.json"
    monkeypatch.setattr(api, "FEEDBACK_FILE", feedback_path)

    res = client.post(
        "/feedback",
        json={
            "question": "What is the attendance rule?",
            "answer": "75% attendance is required.",
            "rating": "helpful",
        },
    )
    assert res.status_code == 200
    assert res.json()["status"] == "recorded"
    saved = json.loads(feedback_path.read_text(encoding="utf-8"))
    assert len(saved) == 1
    assert saved[0]["rating"] == "helpful"

    bad = client.post("/feedback", json={"question": "q", "answer": "a", "rating": "invalid"})
    assert bad.status_code == 422


def test_api_upload_unauthorized(client):
    fake_pdf = io.BytesIO(b"%PDF-1.4 Mock document")
    res = client.post(
        "/admin/upload",
        files={"file": ("notice.pdf", fake_pdf, "application/pdf")},
        data={"category": "exams"},
    )
    assert res.status_code == 401


def test_api_upload_unconfigured_token(client, monkeypatch):
    monkeypatch.setattr(settings, "ADMIN_TOKEN", "")
    fake_pdf = io.BytesIO(b"%PDF-1.4 Mock document")
    res = client.post(
        "/admin/upload",
        headers={"X-Admin-Token": "anything"},
        files={"file": ("notice.pdf", fake_pdf, "application/pdf")},
        data={"category": "exams"},
    )
    assert res.status_code == 503


def test_api_upload_invalid_category(client):
    fake_pdf = io.BytesIO(b"%PDF-1.4 Mock document")
    res = client.post(
        "/admin/upload",
        headers={"X-Admin-Token": settings.ADMIN_TOKEN},
        files={"file": ("notice.pdf", fake_pdf, "application/pdf")},
        data={"category": "non_existent_category"},
    )
    assert res.status_code == 400


def test_api_upload_rejects_non_pdf_and_oversize(client, monkeypatch):
    # Non-.pdf extension
    res_ext = client.post(
        "/admin/upload",
        headers={"X-Admin-Token": settings.ADMIN_TOKEN},
        files={"file": ("notes.txt", io.BytesIO(b"hello"), "text/plain")},
        data={"category": "exams"},
    )
    assert res_ext.status_code == 400

    # .pdf extension without %PDF- magic bytes
    res_magic = client.post(
        "/admin/upload",
        headers={"X-Admin-Token": settings.ADMIN_TOKEN},
        files={"file": ("fake.pdf", io.BytesIO(b"not a real pdf"), "application/pdf")},
        data={"category": "exams"},
    )
    assert res_magic.status_code == 400

    # Exceeds MAX_UPLOAD_MB
    monkeypatch.setattr(settings, "MAX_UPLOAD_MB", 1)
    oversized = b"%PDF-1.4\n" + (b"0" * (1024 * 1024 + 32))
    res_big = client.post(
        "/admin/upload",
        headers={"X-Admin-Token": settings.ADMIN_TOKEN},
        files={"file": ("big.pdf", io.BytesIO(oversized), "application/pdf")},
        data={"category": "exams"},
    )
    assert res_big.status_code == 413


def test_frontend_routes(client):
    res_index = client.get("/")
    assert res_index.status_code == 200
    assert "ESUT Assistant" in res_index.text

    res_css = client.get("/static/styles.css")
    assert res_css.status_code == 200
    assert ".app-shell" in res_css.text

    res_js = client.get("/static/app.js")
    assert res_js.status_code == 200
    assert "INITIAL_GREETING" in res_js.text

    res_bg = client.get("/assets/college_bg.jpg")
    assert res_bg.status_code == 200

    res_logo = client.get("/assets/university_logo.png")
    assert res_logo.status_code == 200
    assert "CMS Examination Portal" not in res_index.text
    assert "/assets/university_logo.png" in res_index.text
    assert "sources-row" not in res_js.text


def test_health_returns_503_when_collection_empty(client, monkeypatch):
    class EmptyCollection:
        def count(self):
            return 0

    monkeypatch.setattr(api.rag_engine.retriever, "collection", EmptyCollection())
    res = client.get("/health")
    assert res.status_code == 503
    data = res.json()
    assert data["status"] == "unhealthy"
    assert data["chroma_db_status"] == "empty"
    assert data["total_indexed_chunks"] == 0


def test_startup_fails_on_empty_collection_and_no_pdfs(tmp_path, monkeypatch):
    empty_data = tmp_path / "empty_data"
    empty_chroma = tmp_path / "empty_chroma"
    empty_data.mkdir()
    empty_chroma.mkdir()

    monkeypatch.setattr(api, "rag_engine", None)
    monkeypatch.setattr(settings, "DATA_DIRECTORY", empty_data)
    monkeypatch.setattr(settings, "CHROMA_PERSIST_DIRECTORY", empty_chroma)
    monkeypatch.setattr(settings, "COLLECTION_NAME", "pytest_empty_startup")

    with pytest.raises(RuntimeError, match="still empty"):
        with TestClient(app):
            pass


def test_startup_fails_when_ingestion_raises(tmp_path, monkeypatch):
    empty_chroma = tmp_path / "empty_chroma_fail"
    empty_chroma.mkdir()

    def broken_ingest(*args, **kwargs):
        raise OSError("Simulated ingestion failure")

    monkeypatch.setattr(api, "rag_engine", None)
    monkeypatch.setattr(settings, "CHROMA_PERSIST_DIRECTORY", empty_chroma)
    monkeypatch.setattr(settings, "COLLECTION_NAME", "pytest_fail_startup")
    monkeypatch.setattr(api, "ingest_all", broken_ingest)

    with pytest.raises(RuntimeError, match="ingestion failed"):
        with TestClient(app):
            pass


def test_database_initialization_auto_ingests_on_startup(tmp_path, monkeypatch):
    import fitz

    data_dir = tmp_path / "init_data"
    exams_dir = data_dir / "exams"
    exams_dir.mkdir(parents=True)
    chroma_dir = tmp_path / "init_chroma"
    chroma_dir.mkdir()

    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "ESUT Exam Notice: Semester exam fee for regular students is Rs. 1,200.")
    pdf_path = exams_dir / "init_notice.pdf"
    doc.save(str(pdf_path))
    doc.close()

    monkeypatch.setattr(api, "rag_engine", None)
    monkeypatch.setattr(settings, "DATA_DIRECTORY", data_dir)
    monkeypatch.setattr(settings, "CHROMA_PERSIST_DIRECTORY", chroma_dir)
    monkeypatch.setattr(settings, "COLLECTION_NAME", "pytest_auto_init_collection")

    with TestClient(app) as tc:
        res = tc.get("/health")
        assert res.status_code == 200
        body = res.json()
        assert body["status"] == "ok"
        assert body["chroma_db_status"] == "healthy"
        assert body["total_indexed_chunks"] >= 1
