"""
Unit tests for text cleaning, chunking, and metadata generation.
"""
import pytest
from src.ingest import clean_extracted_text, chunk_documents, compute_file_hash
from src.config import settings

def test_clean_extracted_text_page_numbers():
    raw_text = "Operating Systems\nPage 1 of 5\nProcess Management concepts\n- 2 -\nInter-process communication\n\n\n\nEnd"
    cleaned = clean_extracted_text(raw_text)
    assert "Page 1 of 5" not in cleaned
    assert "- 2 -" not in cleaned
    assert "Process Management concepts" in cleaned
    assert "Inter-process communication" in cleaned
    assert "\n\n\n\n" not in cleaned  # Multi-blank lines collapsed

def test_chunk_documents_metadata_and_ids():
    pages_data = [
        (1, "First page text regarding Kakatiya University B.Tech regulations and course requirements."),
        (2, "Second page text covering attendance criteria of 75% and medical condonation between 65% and 75%.")
    ]
    chunks = chunk_documents(
        pages_data=pages_data,
        source_name="UCE_KU_Regulations.pdf",
        category="regulations",
        file_hash="test_sha256_hash_12345"
    )

    assert len(chunks) >= 2
    for c in chunks:
        meta = c["metadata"]
        assert meta["source"] == "UCE_KU_Regulations.pdf"
        assert meta["category"] == "regulations"
        assert meta["file_hash"] == "test_sha256_hash_12345"
        assert "chunk_id" in meta
        assert meta["page"] in (1, 2)
        assert len(c["text"]) > 0

def test_chunking_size_within_limits():
    long_text = "Kakatiya University Warangal B.Tech Computer Science Engineering Curriculum. " * 30
    pages_data = [(1, long_text)]
    chunks = chunk_documents(
        pages_data=pages_data,
        source_name="Sample.pdf",
        category="syllabus",
        file_hash="dummy_hash"
    )

    for c in chunks:
        # Each chunk should adhere closely to CHUNK_SIZE
        assert len(c["text"]) <= settings.CHUNK_SIZE + 100
