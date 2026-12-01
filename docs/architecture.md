# College Knowledge Assistant - System Architecture Documentation

**University College of Engineering (UCE), Kakatiya University, Warangal, Telangana**

---

## 1. High-Level End-to-End System Architecture

```mermaid
flowchart TD
    subgraph DataLayer ["1. Ingestion & Storage Pipeline"]
        PDFs["Official University PDFs\n(data/syllabus, data/regulations, data/exams, data/calendar)"]
        Hasher["SHA-256 Idempotency Checker\n(chroma_db/file_hashes.json)"]
        PDFLoader["PDF Loader & Scanned Page Detector\n(PyPDF / PyMuPDF + OCR Hook)"]
        Sanitizer["Text Sanitizer\n(Strip running headers, footers & page numbers)"]
        Splitter["RecursiveCharacterTextSplitter\n(700 chars, 100 overlap)"]
        Embedder["Sentence-Transformers\n(all-MiniLM-L6-v2 / bge-small-en-v1.5)"]
        VectorDB[("ChromaDB Persistent Store\n(./chroma_db / cosine space)")]

        PDFs --> Hasher
        Hasher -- Unchanged --> Skip["Skip Processing (0 I/O)"]
        Hasher -- New/Modified --> PDFLoader
        PDFLoader --> Sanitizer
        Sanitizer --> Splitter
        Splitter --> Embedder
        Embedder --> VectorDB
    end

    subgraph RAGLayer ["2. Conversational RAG Engine (src/rag.py)"]
        StudentQ["Student Question"] --> InputFilter["Anti-Injection Guardrail\n(Strip override patterns)"]
        InputFilter --> MemoryMgr["Conversational Memory (Last 5 turns)\n(SessionMemory)"]
        MemoryMgr --> ReWriter["Query Reformulator\n(Rewrites follow-up pronouns to standalone search)"]
        ReWriter --> Retriever["Category-Filtered Vector Retriever\n(where: category)"]
        VectorDB --> Retriever

        Retriever --> Gate{"Similarity Score\n>= 0.35 Threshold?"}
        Gate -- No --> Fallback["Instant Canonical Fallback\n'I couldn't find this in the available documents.'\n(0 LLM Cost)"]
        Gate -- Yes --> ContextBuilder["Strict Grounding Context Block\n(<COLLEGE_OFFICIAL_CONTEXT>)"]
        ContextBuilder --> LLMWrap["Swappable LLM Wrapper (src/llm.py)\n(Google Gemini / OpenAI / Llama)"]
        LLMWrap --> Formatter["Citation & Provenance Formatter\n(Filename, 1-Indexed Page, Score, Snippet)"]
    end

    subgraph PresentationLayer ["3. Presentation & User Interfaces"]
        FastAPI["FastAPI REST API (api.py)\n/ask, /admin/upload, /health, /stats, /feedback"]
        WebUI["Responsive HTML/CSS/JS UI (frontend/)\nChat, Topic Filter, Mobile Drawer, Feedback"]

        Formatter --> FastAPI
        FastAPI <--> WebUI
    end
```

---

## 2. Sequence Diagram: Student Query Lifecycle

```mermaid
sequenceDiagram
    autonumber
    actor Student as Student
    participant UI as HTML/CSS/JS Web UI
    participant API as FastAPI Backend (/ask)
    participant RAG as CollegeRAG Engine
    participant Mem as SessionMemory
    participant Ret as CollegeRetriever
    participant Chroma as ChromaDB Store
    participant LLM as Google Gemini / LLM

    Student->>UI: Types: "What is the syllabus for Operating Systems Unit 3?"
    UI->>API: POST /ask {question, session_id, category: "syllabus"}
    API->>RAG: answer_question(question, session_id, category="syllabus")
    RAG->>RAG: sanitize_input(question)
    RAG->>Mem: format_history_string(session_id)
    Mem-->>RAG: (Returns previous turns)
    RAG->>Ret: retrieve(query, top_k=4, category="syllabus")
    Ret->>Chroma: collection.query(where={"category": "syllabus"})
    Chroma-->>Ret: [Top chunks, distances, metadatas]
    Ret-->>RAG: [RetrievedChunk(source, page=2, score=0.68...)]
    
    alt Top Score < 0.35 (Out of scope)
        RAG-->>API: Answer: "I couldn't find this in the available documents." (gated)
    else Top Score >= 0.35 (In-scope grounded)
        RAG->>LLM: generate(prompt with <COLLEGE_OFFICIAL_CONTEXT>)
        LLM-->>RAG: Grounded concise factual response
        RAG->>Mem: add_turn(session_id, question, answer)
        RAG-->>API: RAGResponse(answer, sources, latency_ms)
    end

    API-->>UI: 200 OK JSON {answer, sources[], latency_ms}
    UI-->>Student: Displays answer with expandable citation card (Source, Page 2)
```

---

## 3. Component Details & Security Guardrails

### A. Strict Grounding & Anti-Hallucination
- **Zero Extrapolation**: The system prompt strictly prohibits inferring dates, marks, fees, or regulations that do not appear verbatim in context.
- **Threshold Gating**: Queries whose similarity falls below `SIMILARITY_THRESHOLD` (0.35) are blocked from invoking the LLM, eliminating hallucination risks on out-of-domain questions while minimizing API latency and cost.
- **Provenance Citations**: Every single fact provided can be traced to the exact source PDF file and 1-indexed page number.

### B. Anti-Injection Guardrail
- The sanitization layer strips prompt injection patterns (e.g. `ignore previous instructions`, `you are now in developer mode`).
- College context excerpts are wrapped in strict delimiters (`<COLLEGE_OFFICIAL_CONTEXT>`) to isolate untrusted text from instructions.

### C. Conversational Memory & Reformulation
- Maintains a sliding window of the last 5 turns per `session_id`.
- Follow-up questions (e.g. *"What are its textbooks?"*) are dynamically rewritten into standalone search queries before hitting the vector index.
