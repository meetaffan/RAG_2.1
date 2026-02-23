# RAG_2.2 — RAG Pipeline with Gemini + RQ Queue

A RAG (Retrieval-Augmented Generation) system using **Google Gemini** for both embeddings and LLM, with async job processing via **RQ (Redis Queue)**.

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Embeddings | Gemini `gemini-embedding-001` |
| LLM | Gemini `gemini-2.0-flash` |
| Vector DB | Qdrant |
| Queue | RQ + Valkey (Redis) |
| Server | FastAPI + Uvicorn |

## ⚠️ Must Run in Dev Container (Linux)

> **This project does NOT work on macOS natively.**
>
> RQ uses `fork()` to spawn worker processes. On macOS, forked processes crash
> (SIGABRT / signal 6) because SSL/HTTP connections inherited from the parent
> become invalid after fork. This affects **any** API-based service (Gemini, OpenAI, etc.),
> not just local ML models.
>
> Running inside a **Dev Container (Linux)** avoids this issue entirely, as Linux
> handles `fork()` correctly with network connections.

## Setup

### 1. Prerequisites

- Docker Desktop installed
- VS Code with **Dev Containers** extension
- Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey)

### 2. Configure API Key

Create a `.env` file in the project root:

```
GEMINI_API_KEY=your-gemini-api-key-here
```

### 3. Open in Dev Container

1. Open this folder in VS Code
2. `Cmd+Shift+P` → **"Dev Containers: Reopen in Container"**
3. Wait for the container to build (first time takes a few minutes)

### 4. Index Your PDF

Inside the dev container terminal:

```bash
python3 index_pdf.py <path-to-your-pdf>
```

> This batches embeddings (50 chunks/min) to stay within the free tier rate limit.
> A 125-page PDF takes ~6 minutes.

### 5. Start the Worker

Open a second terminal in the dev container:

```bash
rq worker --url redis://valkey:6379
```

### 6. Test

The FastAPI server starts automatically on port 8000.

```bash
# Send a query
curl -X POST "http://localhost:8000/chat?query=What is Node.js"

# Check result (use the job_id from above)
curl "http://localhost:8000/result/<job_id>"
```

## Project Structure

```
RAG_2.2/
├── .devcontainer/
│   └── devcontainer.json    # VS Code dev container config
├── rag_queue/
│   ├── connection.py        # RQ Queue ↔ Valkey (Redis)
│   └── worker.py            # RAG logic: embed → search → LLM
├── main.py                  # Entry point (Uvicorn server)
├── server.py                # FastAPI routes (/chat, /result)
├── index_pdf.py             # One-time PDF indexing script
├── docker-compose.yml       # All services (app, worker, valkey, qdrant)
├── Dockerfile
├── requirements.txt
└── .env                     # GEMINI_API_KEY
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Health check |
| `POST` | `/chat?query=...` | Submit a question → returns `job_id` |
| `GET` | `/result/{job_id}` | Get the answer for a queued job |

## Rate Limits (Free Tier)

- **Embeddings**: 100 requests/min (`gemini-embedding-001`)
- **LLM**: 15 requests/min (`gemini-2.0-flash`)
- Enable billing on your Google Cloud project for higher limits
