# Cloud Deployment Guide — College Knowledge Assistant

This guide provides the verified, **no-credit-card** deployment procedure for running **College Knowledge Assistant** publicly over HTTPS with **FastAPI**, **ChromaDB**, **ONNX `all-MiniLM-L6-v2` embeddings**, and **Google Gemini** (`google-genai`).

---

## 1. Security First: Rotate Previously Exposed Credentials

Before pushing this repository to GitHub or any cloud platform:

1. **Rotate any previously exposed Gemini API key**:
   - Earlier versions of `.env.example` contained a real API key value instead of a placeholder.
   - Open [Google AI Studio — API Keys](https://aistudio.google.com/app/apikey), **revoke/delete** the previously used key, and create a fresh key.
   - Store the new key **only** inside your local `.env` (excluded by `.gitignore` and `.dockerignore`) and inside your cloud provider's **Environment Variables / Secrets** panel.
   - Never print, commit, or echo `.env` contents.
2. **Generate a strong `ADMIN_TOKEN`** (the app refuses admin uploads and returns `503` if left unset):
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```
3. **Verify `.env` and local artifacts are ignored by Git** before pushing:
   ```bash
   git status
   ```
   Confirm `.env`, `chroma_db/`, `user_feedback.json`, and `__pycache__/` do not appear as files to commit.

---

## 2. Verified Free No-Credit-Card Option: Render Web Service (Docker)

**Render Free Tier** supports native `Dockerfile` deployments with **no credit card required** (`$0 / month`, **750 free instance hours/month** shared per workspace) and provides an automatic public HTTPS URL (`https://<service-name>.onrender.com`).

### Official Render Free-Tier Limitations
- **RAM**: **512 MB RAM**
- **CPU**: **0.1 shared CPU**
- **Inactivity Spin-Down**: Free web services spin down after **15 minutes of inactivity**; the next request incurs a **~1 minute cold start**.
- **Ephemeral Filesystem & Restarts**: Free instances may restart at any time, and local disk edits at runtime are ephemeral (official Render docs classify Free instances as non-production).

### Why ONNX Embeddings Are Used
- The default CPU embedding runtime is ChromaDB's **`ONNXMiniLM_L6_V2`** (`EMBEDDING_BACKEND=auto`, backed by `onnxruntime`), avoiding a PyTorch/SentenceTransformer runtime dependency.
- Memory fit for a hosting tier must be measured on the actual provider instance; no local or provider memory measurement is claimed here.

### Step-by-Step Render Deployment (No Credit Card Required)
1. **Push your repository to GitHub**:
   ```bash
   git init
   git add .
   git status   # Confirm .env and chroma_db/ are NOT listed
   git commit -m "Prepare College Knowledge Assistant for production Docker deployment"
   git branch -M main
   git remote add origin https://github.com/<YOUR_GITHUB_USERNAME>/college-knowledge-assistant.git
   git push -u origin main
   ```
2. **Create the Web Service on Render**:
   - Sign in at [dashboard.render.com](https://dashboard.render.com) with GitHub.
   - Click **New +** -> **Web Service**.
   - Select your `college-knowledge-assistant` repository.
   - Set **Language / Runtime** to **Docker**.
   - Select the **Free** instance type (`512 MB RAM`, `0.1 CPU`).
3. **Configure Environment Variables** in Render before deploying:
   - `LLM_PROVIDER` = `gemini`
   - `GEMINI_API_KEY` = *(your newly rotated Google AI Studio API key)*
   - `GEMINI_MODEL` = `gemini-3.5-flash-lite`
   - `GEMINI_TIMEOUT_MS` = `20000`
   - `EMBEDDING_BACKEND` = `auto`
   - `ADMIN_TOKEN` = *(strong random secret)*
4. **Deploy & Verify**:
   - Render builds `Dockerfile` (pre-caching `ONNXMiniLM_L6_V2` and indexing all official PDFs in `data/` into `/app/chroma_db`) and injects `PORT` dynamically.
   - Open your Render HTTPS URL (`https://<your-service>.onrender.com`).
   - Verify `GET /health` returns HTTP `200` with `"status": "ok"`, `"chroma_db_status": "healthy"`, `"total_indexed_chunks" > 0`, and `"active_llm_provider": "gemini"`.

---

## 3. Hugging Face Spaces (Requires PRO Account for Docker Spaces)

Per official Hugging Face Hub policies:
- **Standard free personal accounts cannot create Docker or Gradio compute Spaces without a PRO subscription ($9/month)** (or Team/Enterprise for organizations). Only **Static HTML/JS Spaces** are available on standard free personal accounts without PRO.
- If you **already have a Hugging Face PRO subscription**, you can deploy using the included `Dockerfile` and the YAML frontmatter in `README.md` (`sdk: docker`, `app_port: 7860`) on **CPU Basic (2 vCPU, 16 GB RAM, $0/hr compute fee; sleeps after 48 hours of inactivity)**:
  1. Create a **Docker** -> **Blank** Space at [huggingface.co/spaces](https://huggingface.co/spaces).
  2. Add `GEMINI_API_KEY` and `ADMIN_TOKEN` under **Settings -> Variables and secrets -> Secrets** (and set `LLM_PROVIDER=gemini`, `GEMINI_MODEL=gemini-3.5-flash-lite`, `EMBEDDING_BACKEND=auto`).
  3. Push to the Space remote:
     ```bash
     git remote add hf https://huggingface.co/spaces/<YOUR_HF_USERNAME>/<YOUR_SPACE_NAME>
     git push hf main
     ```

---

## 4. ChromaDB Initialization, Startup Guarantees & Persistence Trade-offs

1. **Docker Build-Time Pre-Indexing**:
   - `Dockerfile` copies existing official PDFs from `data/` without running `scripts/build_knowledge_docs.py` (preserving original source PDFs), pre-caches `ONNXMiniLM_L6_V2`, and runs `python -m src.ingest --rebuild`.
2. **Fail-Fast Startup Validation (`api.py`)**:
   - FastAPI `lifespan` initializes ChromaDB before accepting traffic.
   - If the collection is empty (`0` chunks), it attempts automatic ingestion once from `data/`.
   - If ingestion fails or the collection remains empty (`0` chunks), **startup fails loudly with `RuntimeError`** rather than serving a broken app.
   - `GET /health` verifies a healthy, non-empty ChromaDB index and returns **HTTP `503 Service Unavailable`** if ChromaDB is empty or unhealthy.
3. **Ephemeral Runtime Storage Trade-off**:
   - Bundled official PDFs in `data/` and the prebuilt `/app/chroma_db` inside the Docker image are always available across restarts/cold starts.
   - Runtime PDFs uploaded via `POST /admin/upload` and feedback saved to `user_feedback.json` are written to the container's ephemeral disk and **will be lost on restart or redeployment**. To make new PDFs permanent on Render Free, commit them to `data/<category>/` in Git and redeploy.

---

## 5. Local Docker Testing (When Docker Daemon Is Running)

```bash
# Build image
docker build -t college-knowledge-assistant .

# Run container with local .env secrets (never bake .env into the image)
docker run --rm -p 7860:7860 --env-file .env college-knowledge-assistant
```

Verify locally:
- `GET http://localhost:7860/health` -> HTTP `200`, `"chroma_db_status": "healthy"`
- `GET http://localhost:7860/` -> Responsive ESUT chat UI
- `GET http://localhost:7860/docs` -> Interactive OpenAPI / Swagger UI
