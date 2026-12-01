"""
Retriever module for College Knowledge Assistant (UCE Kakatiya University).
Performs vector similarity search against ChromaDB with optional category filtering
and computes normalized relevance scores.
"""
from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

# Enable offline cache mode automatically when local cache exists
_hf_cache = Path(os.getenv("HF_HOME", Path.home() / ".cache" / "huggingface")) / "hub"
if _hf_cache.exists() and any(_hf_cache.glob("models--sentence-transformers--*")):
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

import chromadb

from src.config import settings
from src.ingest import get_embedding_function

logger = logging.getLogger("retriever")


@dataclass
class RetrievedChunk:
    """Represents a single retrieved document chunk with provenance metadata."""
    chunk_id: str
    text: str
    source: str
    page: int
    category: str
    score: float
    snippet: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "chunk_id": self.chunk_id,
            "source": self.source,
            "page": self.page,
            "category": self.category,
            "score": round(self.score, 4),
            "snippet": self.snippet,
            "text": self.text,
        }


class CollegeRetriever:
    """Handles semantic retrieval and category-filtered vector search over ChromaDB."""

    def __init__(self, collection_name: Optional[str] = None):
        self.collection_name = collection_name or settings.COLLECTION_NAME
        self.persist_dir = str(settings.CHROMA_PERSIST_DIRECTORY)
        self.embedding_function = get_embedding_function()
        self.client = chromadb.PersistentClient(path=self.persist_dir)
        try:
            self.collection = self.client.get_collection(
                name=self.collection_name,
                embedding_function=self.embedding_function,
            )
        except ValueError as e:
            if "embedding function conflict" in str(e).lower():
                raise
            logger.warning(
                "Collection '%s' could not be loaded (%s). Creating a new one.",
                self.collection_name,
                e,
            )
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                embedding_function=self.embedding_function,
                metadata={"hnsw:space": "cosine"},
            )
        except Exception as e:
            logger.warning(
                "Collection '%s' does not exist yet. Creating a new one. Details: %s",
                self.collection_name,
                e,
            )
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                embedding_function=self.embedding_function,
                metadata={"hnsw:space": "cosine"},
            )

    def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
        category: Optional[str] = None,
    ) -> List[RetrievedChunk]:
        """
        Retrieve the top-k most relevant chunks for a given query.
        Optionally filters by document category ('syllabus', 'regulations', 'exams', 'calendar').
        """
        k = top_k or settings.TOP_K
        clean_query = query.strip()
        if not clean_query:
            return []

        # Smart acronym expansion for high-precision vector search
        import re
        expanded_query = clean_query
        expanded_query = re.sub(r"\beee\b", "EEE Electrical & Electronics Engineering", expanded_query, flags=re.IGNORECASE)
        expanded_query = re.sub(r"\bece\b", "ECE Electronics & Communication Engineering", expanded_query, flags=re.IGNORECASE)
        expanded_query = re.sub(r"\bcse\b", "CSE Computer Science & Engineering", expanded_query, flags=re.IGNORECASE)
        expanded_query = re.sub(r"\bit\b(?=\s*(?:dept|department|faculty|professor|subject|branch|engineering))", "IT Information Technology", expanded_query, flags=re.IGNORECASE)
        expanded_query = re.sub(r"\btpo\b", "TPO Training and Placement Officer", expanded_query, flags=re.IGNORECASE)
        expanded_query = re.sub(r"\bhod\b", "HoD Head of Department", expanded_query, flags=re.IGNORECASE)

        # Smart semester and academic year expansions
        expanded_query = re.sub(r"\b(?:final|last|end)\s*(?:sem|semester)\b", "Semester 8 Sem 8 eighth semester", expanded_query, flags=re.IGNORECASE)
        expanded_query = re.sub(r"\b(?:final|last|fourth|4th)\s*year\b", "Semester 7 and Semester 8 final year", expanded_query, flags=re.IGNORECASE)
        expanded_query = re.sub(r"\b(?:third|3rd)\s*year\b", "Semester 5 and Semester 6 third year", expanded_query, flags=re.IGNORECASE)
        expanded_query = re.sub(r"\b(?:second|2nd)\s*year\b", "Semester 3 and Semester 4 second year", expanded_query, flags=re.IGNORECASE)
        expanded_query = re.sub(r"\b(?:first|1st)\s*year\b", "First Year Common to all branches 12 subjects", expanded_query, flags=re.IGNORECASE)

        # Contextual boosts for common college inquiries
        if re.search(r"\bplacement(?:s)?\b", expanded_query, flags=re.IGNORECASE):
            expanded_query += " placements recruiters packages Vedanta Renew Power QSpiders"
        if re.search(r"\b(?:vision|mission)\b", expanded_query, flags=re.IGNORECASE):
            expanded_query += " Vision Mission of the Institute teaching and research knowledge"
        if re.search(r"\b(?:subject|subjects|syllabus|curriculum)\b", expanded_query, flags=re.IGNORECASE):
            expanded_query += " subjects scheme credits theory laboratory marks curriculum"
        if re.search(r"\b(?:about|university|college|overview)\b", expanded_query, flags=re.IGNORECASE):
            expanded_query += " Dr. Manmohan Singh Earth Sciences University ESUT UCE Kakatiya"
        if re.search(r"\b(?:cms|ecap|portal|website|sbi|collect|link)\b", expanded_query, flags=re.IGNORECASE):
            expanded_query += " Portals Online Services CMS Examination Portal SBI E-Collect dresut.vercel.app kakatiya.ac.in"
        if re.search(r"\b(?:registrar|chancellor|principal|dean)\b", expanded_query, flags=re.IGNORECASE):
            expanded_query += " University Administration registrardrmsesut@gmail.com"
        if re.search(r"\b(?:branch|branches|department|departments|programs)\b", expanded_query, flags=re.IGNORECASE):
            expanded_query += " Courses and Academic Programs B.Tech CSE ECE EEE IT Mining B.Sc M.Sc"
        if re.search(r"\b(?:scholarship|epass|reimbursement)\b", expanded_query, flags=re.IGNORECASE):
            expanded_query += " scholarship applications FeeStructure TS ePASS self finance 30000 70000"
        if re.search(r"\b(?:fee|fees|tuition|self[\s-]?finance|maintenance)\b", expanded_query, flags=re.IGNORECASE):
            expanded_query += " College Fee Structure Regular free Self-Finance 30000 70000 Maintenance 2400 Semester Exam 1200"

        # Build category filter if provided and valid
        where_filter: Optional[Dict[str, Any]] = None
        if category and category.lower() != "all":
            norm_cat = category.strip().lower()
            if norm_cat in settings.CATEGORIES:
                where_filter = {"category": norm_cat}
            else:
                logger.warning(
                    "Invalid category filter '%s'. Expected one of %s. Proceeding without filter.",
                    category,
                    settings.CATEGORIES,
                )

        try:
            query_kwargs: Dict[str, Any] = {
                "query_texts": [expanded_query],
                "n_results": k,
            }
            if where_filter:
                query_kwargs["where"] = where_filter

            results = self.collection.query(**query_kwargs)
        except Exception as e:
            logger.error("ChromaDB query execution failed: %s", e)
            return []

        ids = results.get("ids", [[]])[0]
        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0] if "distances" in results else [0.0] * len(ids)

        retrieved_chunks: List[RetrievedChunk] = []

        for cid, doc_text, meta, dist in zip(ids, documents, metadatas, distances):
            # Chroma with cosine space: distance in [0, 2].
            # Cosine similarity = 1 - distance
            similarity = max(0.0, min(1.0, 1.0 - float(dist)))

            # Create clean short snippet
            single_line_doc = " ".join(doc_text.split())
            snippet = single_line_doc[:220] + ("..." if len(single_line_doc) > 220 else "")

            retrieved_chunks.append(
                RetrievedChunk(
                    chunk_id=str(cid),
                    text=str(doc_text),
                    source=str(meta.get("source", "Unknown Document")),
                    page=int(meta.get("page", 1)),
                    category=str(meta.get("category", "general")),
                    score=float(similarity),
                    snippet=snippet,
                )
            )

        # Sort descending by similarity score
        retrieved_chunks.sort(key=lambda x: x.score, reverse=True)
        return retrieved_chunks

    def get_stats(self) -> Dict[str, Any]:
        """Return summary statistics of indexed college documents."""
        count = self.collection.count()
        # Sample categories
        distribution: Dict[str, int] = {cat: 0 for cat in settings.CATEGORIES}
        try:
            all_records = self.collection.get(include=["metadatas"])
            for meta in all_records.get("metadatas", []):
                cat = meta.get("category", "").lower()
                if cat in distribution:
                    distribution[cat] += 1
                else:
                    distribution[cat] = distribution.get(cat, 0) + 1
        except Exception as e:
            logger.warning("Could not calculate category stats: %s", e)

        return {
            "total_chunks": count,
            "collection_name": self.collection_name,
            "category_distribution": distribution,
            "persist_directory": self.persist_dir,
        }
