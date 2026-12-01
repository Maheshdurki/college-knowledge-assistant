# Production Dockerfile for College Knowledge Assistant (FastAPI + Gemini + ChromaDB + ONNX)
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=7860 \
    LLM_PROVIDER=gemini \
    GEMINI_MODEL=gemini-3.5-flash-lite \
    EMBEDDING_BACKEND=auto

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install lean production dependencies (ONNX Runtime instead of multi-GB PyTorch)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Non-root user compatible with UID 1000 container platforms (Render, Hugging Face, etc.)
RUN useradd -m -u 1000 appuser && \
    mkdir -p /home/appuser/.cache/chroma && \
    chown -R appuser:appuser /app /home/appuser/.cache/chroma

# Copy application source, frontend, assets, and official university PDFs preserving originals
COPY --chown=appuser:appuser . .

USER appuser

# Pre-cache lightweight ONNX MiniLM-L6-v2 model under appuser cache
# and build initial ChromaDB index strictly from the existing PDFs in data/
RUN python -c "from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2; ef = ONNXMiniLM_L6_V2(); ef(['warmup'])" && \
    python -m src.ingest --rebuild

ENV HF_HUB_OFFLINE=1 \
    TRANSFORMERS_OFFLINE=1

EXPOSE 7860

HEALTHCHECK --interval=30s --timeout=10s --start-period=45s --retries=3 \
    CMD sh -c 'curl -fsS http://localhost:${PORT:-7860}/health || exit 1'

# Bind dynamically to platform $PORT (default 7860)
CMD ["sh", "-c", "uvicorn api:app --host 0.0.0.0 --port ${PORT:-7860}"]
