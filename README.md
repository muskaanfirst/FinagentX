# FinAgentX: Agentic AI Financial Research and Risk Forecasting Copilot

FinAgentX is an end-to-end financial research copilot that combines live market data, machine learning risk forecasting, local retrieval-augmented generation (RAG), specialized LangGraph agents, and evidence-grounded analyst reports. Reports can use OpenAI, Gemini, or local Ollama models, with a deterministic rule-based fallback when LLM access is disabled or unavailable.

The project includes citation validation, basic hallucination and safety checks, workflow evaluation, a FastAPI backend, a Streamlit dashboard, and Docker packaging. It is designed as a portfolio project that demonstrates how data, ML, retrieval, agents, verification, and application engineering work together.

## Why It Is Not Just a Chatbot

FinAgentX does more than send a prompt to an LLM:

- Fetches live ticker history and calculates volatility, drawdown, and risk metrics.
- Trains a scikit-learn model to forecast near-term risk rather than generate a price guess.
- Ingests local documents into ChromaDB and retrieves relevant evidence.
- Coordinates specialized planning, market analysis, forecasting, retrieval, verification, and reporting steps with LangGraph.
- Validates citation IDs, checks report language and numeric grounding, and compares plain RAG with the full agentic workflow.

## Architecture

```mermaid
flowchart LR
    User["User"] --> UI["Streamlit Dashboard"]
    UI --> API["FastAPI API"]
    API --> Market["yfinance Market Analysis"]
    API --> Model["scikit-learn Risk Forecast"]
    API --> RAG["Local RAG"]
    API --> Graph["LangGraph Workflow"]

    Docs["TXT / Markdown / PDF"] --> Ingest["Document Ingestion"]
    Ingest --> Chroma["ChromaDB"]
    Chroma --> RAG

    Graph --> Planner["Planner Agent"]
    Planner --> Research["Market Analysis Agent"]
    Research --> Forecast["Forecasting Agent"]
    Forecast --> Retrieval["Retrieval Agent"]
    Retrieval --> Verifier["Verifier Agent"]
    Verifier --> Report["Report Agent"]

    Market --> Research
    Model --> Forecast
    RAG --> Retrieval
    Report --> Provider["Rule-based / OpenAI / Gemini / Ollama"]
    Provider --> Checks["Citation + Hallucination Checks"]
    API --> Eval["RAG vs Agentic Evaluation"]
```

## Features

- Live historical market data through `yfinance`
- Daily returns, annualized volatility, max drawdown, and interpretable risk score
- Random forest risk forecasting from returns, rolling statistics, momentum, and volume features
- Local `.txt`, `.md`, and `.pdf` document ingestion
- ChromaDB vector search with deterministic local embeddings
- LangGraph workflow with specialized agents and shared structured state
- Optional OpenAI, Gemini, and Ollama report generation
- Rule-based analyst report fallback when an LLM is disabled or fails
- Citation-ID validation against retrieved evidence
- Basic hallucination, uncertainty, unsafe-certainty, disclaimer, and numeric-reference checks
- Evaluation of plain RAG versus the complete agentic workflow
- FastAPI backend, Streamlit dashboard, pytest suite, and Docker Compose setup

## Tech Stack

| Area | Technologies |
| --- | --- |
| Language and data | Python, pandas, NumPy |
| Backend | FastAPI, Pydantic, Uvicorn |
| Dashboard | Streamlit |
| Market data and ML | yfinance, scikit-learn |
| Agent workflow | LangGraph, LangChain |
| Retrieval | ChromaDB, pypdf |
| LLM providers | OpenAI, Gemini (`google-genai`), Ollama |
| Quality and testing | pytest, citation checks, hallucination checks, evaluation suite |
| Packaging | Docker, Docker Compose |

## Project Structure

```text
finagentx/
|-- agents/                 # Planning, analysis, retrieval, verification, reporting
|-- app/                    # FastAPI routes, schemas, and settings
|-- dashboard/              # Streamlit application
|-- data/
|   |-- eval/               # Evaluation cases
|   |-- processed/chroma/   # Ignored local ChromaDB runtime data
|   `-- raw/documents/      # Documents available for RAG ingestion
|-- data_sources/           # yfinance market data access
|-- docs/                   # Architecture and portfolio presentation material
|-- evaluation/             # RAG, citation, hallucination, and workflow evaluation
|-- forecasting/            # Features, risk metrics, and ML model
|-- llm/                    # OpenAI, Gemini, Ollama, and provider selection
|-- rag/                    # Document ingestion and vector retrieval
|-- reports/                # Evaluation outputs
|-- tests/                  # pytest suite
`-- workflows/              # LangGraph workflow definition
```

## Local Setup

Python 3.10 or newer is required. Python 3.11 is recommended and is also used by the Docker images.

macOS or Linux:

```bash
git clone <your-github-repo-url>
cd finagentx
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt
cp .env.example .env
```

Windows PowerShell:

```powershell
git clone <your-github-repo-url>
cd finagentx
py -3 --version
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Keep API keys only in `.env`. The file is ignored by Git.

## Run Locally

Start the backend:

```bash
source .venv/bin/activate
python -m uvicorn app.main:app --reload
```

Open the API at `http://127.0.0.1:8000` and its interactive documentation at `http://127.0.0.1:8000/docs`.

In a second terminal, start the dashboard:

```bash
source .venv/bin/activate
streamlit run dashboard/streamlit_app.py
```

Open `http://127.0.0.1:8501`.

Run tests:

```bash
source .venv/bin/activate
python -m pytest
```

## LLM Configuration

LLM reports are optional. The application remains usable with deterministic rule-based reports when `ENABLE_LLM_REPORTS=false`, a provider is unavailable, or a provider request fails.

Default local configuration:

```text
LLM_PROVIDER=openai
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4.1-mini
GEMINI_API_KEY=
GEMINI_MODEL=gemini-2.0-flash
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b
ENABLE_LLM_REPORTS=false
BACKEND_URL=http://127.0.0.1:8000
```

### Ollama (Optional, Local)

Install Ollama, then pull and serve a model:

```bash
ollama pull llama3.1:8b
ollama serve
```

Configure `.env`:

```text
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b
ENABLE_LLM_REPORTS=true
```

Ollama does not require a cloud API key. Generation speed depends on the selected model and laptop hardware.

### Gemini (Optional)

```text
LLM_PROVIDER=gemini
GEMINI_API_KEY=<your-gemini-api-key>
GEMINI_MODEL=gemini-2.0-flash
ENABLE_LLM_REPORTS=true
```

### OpenAI (Optional)

```text
LLM_PROVIDER=openai
OPENAI_API_KEY=<your-openai-api-key>
OPENAI_MODEL=gpt-4.1-mini
ENABLE_LLM_REPORTS=true
```

Do not place real credentials in source code, documentation, screenshots, or commits.

## Docker

Start Docker Desktop first, then build and run both services:

```bash
docker compose build
docker compose up
```

The backend and dashboard share the same dependency layer through multi-stage targets in the main Dockerfile.

- Backend: `http://127.0.0.1:8000`
- Health check: `http://127.0.0.1:8000/health`
- Dashboard: `http://127.0.0.1:8501`

Stop the containers with:

```bash
docker compose down
```

More details are available in [docs/deployment.md](docs/deployment.md).

## API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Check backend health |
| `GET` | `/analyze/{ticker}` | Fetch market data and calculate current risk metrics |
| `GET` | `/forecast/{ticker}` | Train the model and return a near-term risk forecast |
| `POST` | `/rag/ingest` | Ingest local documents into ChromaDB |
| `GET` | `/rag/search` | Retrieve evidence chunks for a query |
| `GET` | `/agent/analyze/{ticker}` | Run the complete LangGraph analysis workflow |
| `GET` | `/eval/compare` | Compare plain RAG and agentic results for one case |
| `POST` | `/eval/run` | Run the local evaluation suite and save reports |
| `GET` | `/debug/llm-config` | Show safe provider configuration status without revealing keys |

Example requests:

```bash
curl "http://127.0.0.1:8000/health"
curl "http://127.0.0.1:8000/analyze/AAPL"
curl "http://127.0.0.1:8000/forecast/AAPL"
curl -X POST "http://127.0.0.1:8000/rag/ingest"
curl "http://127.0.0.1:8000/rag/search?query=market%20risk&top_k=5"
curl "http://127.0.0.1:8000/agent/analyze/AAPL?query=market%20risk&use_llm=false"
curl "http://127.0.0.1:8000/eval/compare?ticker=AAPL&query=market%20risk&use_llm=false"
curl -X POST "http://127.0.0.1:8000/eval/run?use_llm=false"
curl "http://127.0.0.1:8000/debug/llm-config"
```

## Dashboard Sections

- **Market Analysis:** latest close, volatility, drawdown, risk score, and record count
- **Risk Forecasting:** predicted volatility, risk score, risk level, and model test metrics
- **Document Evidence Retrieval:** local ingestion and query-based evidence search
- **Agentic Financial Analysis:** complete workflow output, report, evidence, and quality checks
- **Evaluation Dashboard:** plain RAG versus agentic workflow comparison and suite results
- **About Project:** project architecture, scope, and disclaimer

## Screenshots

The following image references are intentional placeholders. Add genuine screenshots from a locally running FinAgentX instance before publishing the repository. See [docs/screenshots/README.md](docs/screenshots/README.md) for the capture checklist.

### Dashboard Home

![FinAgentX dashboard home - add screenshot](docs/screenshots/dashboard_home.png)

### Market Analysis

![FinAgentX market analysis - add screenshot](docs/screenshots/market_analysis.png)

### Risk Forecasting

![FinAgentX risk forecasting - add screenshot](docs/screenshots/risk_forecasting.png)

### Document Retrieval

![FinAgentX document retrieval - add screenshot](docs/screenshots/document_retrieval.png)

### Agentic Analysis

![FinAgentX agentic analysis - add screenshot](docs/screenshots/agentic_analysis.png)

### Evaluation Dashboard

![FinAgentX evaluation dashboard - add screenshot](docs/screenshots/evaluation_dashboard.png)

### Docker Services

![FinAgentX Docker services - add screenshot](docs/screenshots/docker_running.png)

## Evaluation

FinAgentX compares plain vector retrieval with the full workflow. The evaluation records evidence count, expected-keyword coverage, latency, workflow errors, citation validity, hallucination score, confidence level, forecast availability, and final report availability.

Evaluation cases are stored in `data/eval/eval_queries.json`. Running `/eval/run` writes summaries to:

- `reports/evaluation_results.json`
- `reports/evaluation_results.csv`

These checks are lightweight project evaluation tools, not a substitute for expert financial review or a production-grade model evaluation program.

## Limitations

- FinAgentX is not financial advice and does not make buy, sell, or hold recommendations.
- Risk forecasts use historical data and a compact educational model; they are not guarantees of future behavior.
- `yfinance` availability, rate limits, and data freshness can vary.
- RAG quality depends on the relevance and quality of documents placed in the local evidence directory.
- Cloud LLM providers can be unavailable or reach quota limits; the project falls back to rule-based reporting.
- Citation and hallucination checks are deterministic heuristics, not proof that every statement is correct.
- Ollama generation speed depends on the local model and laptop hardware.

## Future Improvements

- First-party regulatory filing and financial statement ingestion
- Time-aware news and event retrieval
- Stronger embedding and reranking options
- Persistent model artifacts and more rigorous backtesting
- Authentication, observability, tracing, and production deployment controls

## Portfolio Materials

- [Demo script](docs/demo_script.md)
- [Interview guide](docs/interview_guide.md)
- [Resume bullets](docs/resume_bullets.md)
- [LinkedIn post](docs/linkedin_post.md)
- [GitHub push checklist](docs/github_push_checklist.md)
- [Project readiness audit](docs/project_readiness_audit.md)

## Disclaimer

This project is for educational and research purposes only and does not provide financial advice.
