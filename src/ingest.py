"""
Ingestion module for College Knowledge Assistant (UCE Kakatiya University).
Handles PDF loading, OCR fallback, text cleaning, recursive chunking,
metadata enrichment, and idempotent persistence to ChromaDB.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Enable offline HuggingFace loading only when models are already cached locally
_hf_cache = Path(os.getenv("HF_HOME", Path.home() / ".cache" / "huggingface")) / "hub"
if _hf_cache.exists() and any(_hf_cache.glob("models--sentence-transformers--*")):
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

import chromadb
try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
except ImportError:
    from langchain.text_splitter import RecursiveCharacterTextSplitter
import pypdf

from src.config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger("ingest")


def compute_file_hash(file_path: Path) -> str:
    """Compute SHA-256 hash of a file for idempotency checking."""
    hasher = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            hasher.update(chunk)
    return hasher.hexdigest()


def load_file_hashes() -> Dict[str, str]:
    """Load cached file hashes from persistent storage."""
    hash_file = settings.get_hash_file_path()
    if hash_file.exists():
        try:
            with open(hash_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.warning("Could not read file_hashes.json: %s. Starting with empty cache.", e)
            return {}
    return {}


def save_file_hashes(hashes: Dict[str, str]) -> None:
    """Save updated file hashes to persistent storage."""
    hash_file = settings.get_hash_file_path()
    with open(hash_file, "w", encoding="utf-8") as f:
        json.dump(hashes, f, indent=2)


def clean_extracted_text(text: str) -> str:
    """
    Clean raw text extracted from college PDFs:
    - Normalizes unicode spaces and tabs
    - Removes isolated page number markers
    - Trims redundant headers and consecutive blank lines
    """
    if not text:
        return ""

    # Replace carriage returns and weird whitespace
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove standalone page numbers (e.g. "Page 1 of 5", "Page 2", "- 3 -", or lone numbers)
    lines = text.split("\n")
    cleaned_lines = []
    for line in lines:
        stripped = line.strip()
        # Skip lines that are just numbers or page markers
        if re.match(r"^(?:page\s*\d+(?:\s*(?:of|/)\s*\d+)?|\d+|[-–—]\s*\d+\s*[-–—])$", stripped, re.IGNORECASE):
            continue
        cleaned_lines.append(line)

    text = "\n".join(cleaned_lines)

    # Normalize excessive blank lines (3+ into 2)
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Normalize multiple inline spaces
    text = re.sub(r"[ \t]{2,}", " ", text)

    return text.strip()


def _extract_page_with_pymupdf(pdf_path: Path, page_index: int) -> Optional[str]:
    """Fallback PDF page extraction using PyMuPDF (fitz) when pypdf yields empty or weak text."""
    try:
        import fitz  # PyMuPDF

        with fitz.open(str(pdf_path)) as doc:
            if 0 <= page_index < len(doc):
                return doc[page_index].get_text("text") or ""
    except ImportError:
        return None
    except Exception as e:
        logger.debug("PyMuPDF fallback failed on '%s' page %d: %s", pdf_path.name, page_index + 1, e)
    return None


def extract_text_from_pdf(pdf_path: Path) -> List[Tuple[int, str]]:
    """
    Load a PDF page by page using PyPDF with PyMuPDF fallback.
    Detects scanned/empty pages and attempts OCR if pytesseract is available.
    Returns a list of (page_number, cleaned_text) tuples.
    """
    pages_data: List[Tuple[int, str]] = []
    try:
        reader = pypdf.PdfReader(str(pdf_path))
    except Exception as e:
        logger.warning("PyPDF failed to open '%s' (%s); attempting PyMuPDF full read.", pdf_path.name, e)
        try:
            import fitz

            with fitz.open(str(pdf_path)) as doc:
                for idx in range(len(doc)):
                    cleaned = clean_extracted_text(doc[idx].get_text("text") or "")
                    if cleaned and len(cleaned) >= 15:
                        pages_data.append((idx + 1, cleaned))
                logger.info("Loaded '%s' via PyMuPDF fallback: %d of %d pages extracted.", pdf_path.name, len(pages_data), len(doc))
                return pages_data
        except Exception as fitz_err:
            logger.error("Failed to read PDF file '%s' with PyPDF and PyMuPDF: %s", pdf_path.name, fitz_err)
            return pages_data

    total_pages = len(reader.pages)

    for idx, page in enumerate(reader.pages):
        page_num = idx + 1
        raw_text = page.extract_text() or ""
        cleaned = clean_extracted_text(raw_text)

        if not cleaned or len(cleaned) < 15:
            # Fallback 1: PyMuPDF text extraction
            fitz_text = _extract_page_with_pymupdf(pdf_path, idx)
            if fitz_text:
                fitz_cleaned = clean_extracted_text(fitz_text)
                if len(fitz_cleaned) >= 15:
                    cleaned = fitz_cleaned
                    logger.info(
                        "Page %d of '%s' extracted via PyMuPDF fallback (%d chars).",
                        page_num,
                        pdf_path.name,
                        len(cleaned),
                    )

        if not cleaned or len(cleaned) < 15:
            # Fallback 2: OCR for scanned image pages
            ocr_text = try_ocr_page(pdf_path, idx)
            if ocr_text:
                cleaned = clean_extracted_text(ocr_text)
                logger.info(
                    "Page %d of '%s' OCR extracted %d characters.",
                    page_num,
                    pdf_path.name,
                    len(cleaned),
                )
            else:
                logger.warning(
                    "Page %d of '%s' has no extractable text (likely a scanned image). "
                    "Skipping chunk generation for this page.",
                    page_num,
                    pdf_path.name,
                )
                continue

        pages_data.append((page_num, cleaned))

    logger.info("Loaded '%s': %d of %d pages extracted.", pdf_path.name, len(pages_data), total_pages)
    return pages_data


def try_ocr_page(pdf_path: Path, page_index: int) -> Optional[str]:
    """Optional OCR fallback using pytesseract and pdf2image if installed."""
    try:
        import pytesseract  # type: ignore
        from pdf2image import convert_from_path  # type: ignore

        images = convert_from_path(
            str(pdf_path),
            first_page=page_index + 1,
            last_page=page_index + 1,
        )
        if images:
            text = pytesseract.image_to_string(images[0])
            return text
    except ImportError:
        # Pytesseract or pdf2image not installed
        return None
    except Exception as e:
        logger.debug("OCR attempt on '%s' page %d failed: %s", pdf_path.name, page_index + 1, e)
        return None
    return None


def get_embedding_function():
    """
    Return the configured embedding function for ChromaDB.
    Uses ONNX Runtime MiniLM-L6-v2 when EMBEDDING_BACKEND is 'onnx'
    or 'auto' on CPU, falling back to SentenceTransformer for custom models/devices.
    """
    backend = (settings.EMBEDDING_BACKEND or "auto").strip().lower()
    use_onnx = (
        backend == "onnx"
        or (
            backend == "auto"
            and settings.EMBEDDING_MODEL_NAME == "sentence-transformers/all-MiniLM-L6-v2"
            and settings.EMBEDDING_DEVICE.lower() == "cpu"
        )
    )
    if use_onnx:
        from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2

        return ONNXMiniLM_L6_V2()

    from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

    return SentenceTransformerEmbeddingFunction(
        model_name=settings.EMBEDDING_MODEL_NAME,
        device=settings.EMBEDDING_DEVICE,
    )


def get_chroma_collection(
    rebuild: bool = False,
) -> chromadb.api.models.Collection.Collection:
    """
    Get or create the persistent ChromaDB collection.
    If rebuild is True, existing collection is dropped first.
    """
    client = chromadb.PersistentClient(path=str(settings.CHROMA_PERSIST_DIRECTORY))
    ef = get_embedding_function()

    if rebuild:
        try:
            client.delete_collection(name=settings.COLLECTION_NAME)
            logger.info("Deleted existing ChromaDB collection '%s' for rebuild.", settings.COLLECTION_NAME)
        except Exception:
            pass

    collection = client.get_or_create_collection(
        name=settings.COLLECTION_NAME,
        embedding_function=ef,
        metadata={"hnsw:space": "cosine"},
    )
    return collection


def chunk_documents(
    pages_data: List[Tuple[int, str]],
    source_name: str,
    category: str,
    file_hash: str,
) -> List[Dict[str, Any]]:
    """
    Chunk extracted pages with RecursiveCharacterTextSplitter.
    Attaches detailed metadata per chunk.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks: List[Dict[str, Any]] = []
    file_stem = Path(source_name).stem
    # Sanitize file stem for use in ID
    clean_stem = re.sub(r"[^a-zA-Z0-9_\-]", "_", file_stem)

    for page_num, text in pages_data:
        page_chunks = splitter.split_text(text)
        for c_idx, chunk_text in enumerate(page_chunks):
            chunk_id = f"{clean_stem}_p{page_num}_c{c_idx}"
            chunks.append(
                {
                    "id": chunk_id,
                    "text": chunk_text,
                    "metadata": {
                        "source": source_name,
                        "page": int(page_num),
                        "category": category.lower(),
                        "chunk_id": chunk_id,
                        "file_hash": file_hash,
                    },
                }
            )

    return chunks


def ingest_all(
    data_dir: Optional[Path] = None,
    rebuild: bool = False,
) -> Dict[str, Any]:
    """
    Ingest PDFs across all data subfolders.
    Handles idempotency via file hashes.
    """
    if data_dir is None:
        data_dir = settings.DATA_DIRECTORY

    if not data_dir.exists():
        logger.error("Data directory '%s' does not exist.", data_dir)
        return {"error": "Data directory not found"}

    collection = get_chroma_collection(rebuild=rebuild)
    # If DB was reset/empty externally while hash file persisted, force full ingestion
    db_is_empty = collection.count() == 0
    existing_hashes = {} if (rebuild or db_is_empty) else load_file_hashes()
    new_hashes = {} if (rebuild or db_is_empty) else dict(existing_hashes)

    processed_files = 0
    skipped_files = 0
    total_new_chunks = 0
    category_counts: Dict[str, int] = {cat: 0 for cat in settings.CATEGORIES}

    # Find all PDFs in subfolders
    pdf_files: List[Path] = []
    for category in settings.CATEGORIES:
        category_dir = data_dir / category
        if category_dir.exists():
            for p in category_dir.glob("*.pdf"):
                pdf_files.append(p)

    logger.info("Found %d PDF document(s) in '%s'.", len(pdf_files), data_dir)

    for pdf_path in pdf_files:
        category = pdf_path.parent.name.lower()
        file_name = pdf_path.name
        file_hash = compute_file_hash(pdf_path)

        # Idempotency check: skip if file hash matches cached hash
        if not rebuild and existing_hashes.get(file_name) == file_hash:
            logger.info("[SKIPPED - UNCHANGED] %s (hash: %s...)", file_name, file_hash[:8])
            skipped_files += 1
            continue

        logger.info("[INGESTING] %s (category: %s)...", file_name, category)

        # If file was modified, remove old chunks first
        if not rebuild and file_name in existing_hashes:
            try:
                collection.delete(where={"source": file_name})
                logger.info("Deleted stale chunks for modified file '%s'.", file_name)
            except Exception as e:
                logger.warning("Could not delete stale chunks for '%s': %s", file_name, e)

        pages_data = extract_text_from_pdf(pdf_path)
        if not pages_data:
            logger.warning("No text extracted from '%s'. Skipping ingestion.", file_name)
            continue

        chunks = chunk_documents(
            pages_data=pages_data,
            source_name=file_name,
            category=category,
            file_hash=file_hash,
        )

        if not chunks:
            logger.warning("No chunks created for '%s'.", file_name)
            continue

        # Add chunks in batches of 50 to ChromaDB
        batch_size = 50
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i : i + batch_size]
            collection.add(
                ids=[c["id"] for c in batch],
                documents=[c["text"] for c in batch],
                metadatas=[c["metadata"] for c in batch],
            )

        new_hashes[file_name] = file_hash
        processed_files += 1
        total_new_chunks += len(chunks)
        category_counts[category] = category_counts.get(category, 0) + len(chunks)

        logger.info(
            "Successfully embedded '%s': %d chunks added to ChromaDB.",
            file_name,
            len(chunks),
        )

    # Save updated hash state
    save_file_hashes(new_hashes)

    total_in_db = collection.count()
    summary = {
        "processed_files": processed_files,
        "skipped_files": skipped_files,
        "new_chunks_added": total_new_chunks,
        "total_collection_chunks": total_in_db,
        "category_distribution": category_counts,
    }

    logger.info("Ingestion complete: %s", json.dumps(summary, indent=2))
    return summary


def main() -> None:
    """CLI entry point for ingestion."""
    parser = argparse.ArgumentParser(
        description="Ingest college documents into ChromaDB for UCE Kakatiya University Knowledge Assistant."
    )
    parser.add_argument(
        "--rebuild",
        action="store_true",
        help="Wipe existing vector collection and rebuild from scratch.",
    )
    parser.add_argument(
        "--data-dir",
        type=str,
        default=None,
        help="Custom path to data directory containing category subfolders.",
    )
    args = parser.parse_args()

    data_dir_path = Path(args.data_dir) if args.data_dir else None
    ingest_all(data_dir=data_dir_path, rebuild=args.rebuild)


if __name__ == "__main__":
    main()
