# FinAgentX Deployment Guide

This guide explains how to run FinAgentX with Docker and how to prepare it for deployment.

## Local Docker Setup

Make sure Docker Desktop or Docker Engine is installed and running.

Optional: create a local `.env` file from `.env.example`.

```bash
cp .env.example .env
```

LLM keys are optional. If `.env` is missing or no API key is configured, FinAgentX still runs with rule-based reports.

## Build Backend Image

```bash
docker build -t finagentx-backend .
```

Run the backend image directly:

```bash
docker run --rm -p 8000:8000 finagentx-backend
```

Test the backend:

```bash
curl http://127.0.0.1:8000/health
```

## Build Dashboard Image

```bash
docker build -f Dockerfile.dashboard -t finagentx-dashboard .
```

Run the dashboard image directly:

```bash
docker run --rm -p 8501:8501 -e BACKEND_URL=http://host.docker.internal:8000 finagentx-dashboard
```

Open:

```text
http://127.0.0.1:8501
```

## Run With Docker Compose

The Compose setup builds both backend and dashboard from the shared multi-target `Dockerfile`. This lets Docker reuse the Python dependency layer instead of installing the same dependencies separately for each service.

Build both services:

```bash
docker compose build
```

If your Docker installation has BuildKit disabled, enable it for faster cached dependency installs:

```bash
DOCKER_BUILDKIT=1 docker compose build
```

Start both services:

```bash
docker compose up
```

Open:

```text
Backend:   http://127.0.0.1:8000/health
Dashboard: http://127.0.0.1:8501
```

Stop services:

```bash
docker compose down
```

Inside Docker Compose, the dashboard calls the backend at:

```text
http://backend:8000
```

For local non-Docker runs, the default remains:

```text
http://127.0.0.1:8000
```

## Environment Variables

Use `.env.example` as the template.

```text
LLM_PROVIDER=openai
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4.1-mini
GEMINI_API_KEY=
GEMINI_MODEL=gemini-2.0-flash
GROQ_API_KEY=
OPENROUTER_API_KEY=
OLLAMA_BASE_URL=
OLLAMA_MODEL=llama3.1:8b
ENABLE_LLM_REPORTS=false
BACKEND_URL=http://127.0.0.1:8000
```

Keep real API keys only in `.env`. Do not commit `.env`.

## Optional LLM Provider Notes

Currently implemented:

- OpenAI: set `LLM_PROVIDER=openai`, `OPENAI_API_KEY`, and `OPENAI_MODEL`.
- Gemini: set `LLM_PROVIDER=gemini`, `GEMINI_API_KEY`, and `GEMINI_MODEL`.
- Ollama: set `LLM_PROVIDER=ollama`, `OLLAMA_BASE_URL`, and `OLLAMA_MODEL`. Ollama does not require an API key.

Not currently implemented:

- Groq
- OpenRouter

Those providers can be added later by extending the provider routing in `llm/provider.py`.

## Persistent Storage

Docker Compose mounts these folders:

```text
./data:/app/data
./reports:/app/reports
```

This keeps local documents, ChromaDB runtime files, and evaluation outputs available across container restarts.

Important paths:

- Raw documents: `data/raw/documents/`
- ChromaDB runtime storage: `data/processed/chroma/`
- Evaluation reports: `reports/`
- Sample reports: `reports/samples/`

`data/processed/chroma/` can become large and is ignored by Git.

## Secret Safety

- Never commit `.env`.
- Never paste API keys into README, docs, tests, or source code.
- Prefer environment variables or platform secret managers in deployment.
- Keep `ENABLE_LLM_REPORTS=false` unless a valid provider key is configured.

## Cloud Deployment Notes

The backend and dashboard can be deployed separately.

Recommended pattern:

1. Deploy the FastAPI backend as one service.
2. Deploy the Streamlit dashboard as another service.
3. Set dashboard `BACKEND_URL` to the public backend URL.
4. Mount or configure persistent storage for `data/` and `reports/` if RAG ingestion and evaluation outputs should persist.
5. Store API keys in the cloud provider's secret manager, not in the repository.

If the dashboard cannot reach the backend, check `BACKEND_URL` first.
