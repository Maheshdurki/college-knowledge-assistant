"""
Unit tests for CollegeRetriever: category filtering and similarity scoring.
"""
import pytest
from src.retriever import CollegeRetriever

@pytest.fixture(scope="module")
def retriever():
    return CollegeRetriever()

def test_retriever_syllabus_category_filter(retriever):
    results = retriever.retrieve(
        query="Operating Systems scheduling algorithms FCFS Round Robin",
        top_k=3,
        category="syllabus"
    )
    assert len(results) > 0
    for chunk in results:
        assert chunk.category == "syllabus"
        assert chunk.source == "UCE_KU_BTech_CSE_Syllabus.pdf"
        assert 0.0 <= chunk.score <= 1.0

def test_retriever_exams_category_filter(retriever):
    results = retriever.retrieve(
        query="examination fee for regular students and backlogs",
        top_k=3,
        category="exams"
    )
    assert len(results) > 0
    for chunk in results:
        assert chunk.category == "exams"
        assert "Notification" in chunk.source

def test_retriever_regulations_category_filter(retriever):
    results = retriever.retrieve(
        query="minimum attendance percentage required for semester end examination",
        top_k=3,
        category="regulations"
    )
    assert len(results) > 0
    for chunk in results:
        assert chunk.category == "regulations"

def test_retriever_stats(retriever):
    stats = retriever.get_stats()
    assert stats["total_chunks"] > 0
    assert "category_distribution" in stats
    assert stats["category_distribution"].get("syllabus", 0) > 0
