"""
Tests for PDF extraction resilience, page-number preservation,
and idempotent / empty-DB-aware ChromaDB ingestion.
"""
import fitz
import pytest

from src.config import settings
from src.ingest import extract_text_from_pdf, ingest_all


def _make_sample_pdf(pdf_path, pages_text):
    doc = fitz.open()
    for text in pages_text:
        page = doc.new_page()
        page.insert_text((72, 72), text, fontsize=11)
    doc.save(str(pdf_path))
    doc.close()


def test_corrupted_and_empty_pdf_handled_gracefully(tmp_path):
    bad_pdf = tmp_path / "corrupted.pdf"
    bad_pdf.write_bytes(b"not a valid pdf header or stream")
    assert extract_text_from_pdf(bad_pdf) == []

    empty_pdf = tmp_path / "empty.pdf"
    empty_pdf.write_bytes(b"")
    assert extract_text_from_pdf(empty_pdf) == []


def test_valid_pdf_preserves_pages(tmp_path):
    pdf_path = tmp_path / "notice.pdf"
    _make_sample_pdf(
        pdf_path,
        [
            "Page one official ESUT academic notification regarding attendance.",
            "Page two official ESUT semester examination schedule and instructions.",
        ],
    )
    pages = extract_text_from_pdf(pdf_path)
    assert len(pages) == 2
    assert pages[0][0] == 1
    assert "attendance" in pages[0][1].lower()
    assert pages[1][0] == 2
    assert "examination" in pages[1][1].lower()


def test_ingest_idempotency_and_empty_db_rebuild(tmp_path, monkeypatch):
    data_dir = tmp_path / "data"
    chroma_dir = tmp_path / "chroma"
    exams_dir = data_dir / "exams"
    exams_dir.mkdir(parents=True)
    chroma_dir.mkdir(parents=True)

    sample_pdf = exams_dir / "exam_notice.pdf"
    _make_sample_pdf(
        sample_pdf,
        [
            "ESUT Semester Examination Fee Notice: Regular candidates fee is Rs. 1,200. "
            "Self-finance and scholarship rules apply per university circular."
        ],
    )

    monkeypatch.setattr(settings, "DATA_DIRECTORY", data_dir)
    monkeypatch.setattr(settings, "CHROMA_PERSIST_DIRECTORY", chroma_dir)
    monkeypatch.setattr(settings, "COLLECTION_NAME", "pytest_ingest_collection")

    first = ingest_all(data_dir=data_dir, rebuild=True)
    assert first["processed_files"] == 1
    assert first["skipped_files"] == 0
    assert first["total_collection_chunks"] >= 1

    # Second run without changes skips unchanged PDF via SHA-256 hash
    second = ingest_all(data_dir=data_dir, rebuild=False)
    assert second["processed_files"] == 0
    assert second["skipped_files"] == 1

    # Simulate stale hash cache with an empty ChromaDB collection:
    # must detect empty collection and re-ingest instead of skipping!
    import chromadb
    client = chromadb.PersistentClient(path=str(chroma_dir))
    client.delete_collection("pytest_ingest_collection")

    recovered = ingest_all(data_dir=data_dir, rebuild=False)
    assert recovered["processed_files"] == 1
    assert recovered["total_collection_chunks"] >= 1
