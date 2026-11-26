# GitHub Push Checklist

Complete this checklist from the project root before publishing FinAgentX.

## Validate Locally

- [ ] Activate `.venv` and install the current dependencies.
- [ ] Run all tests.
- [ ] Start the FastAPI backend and open `/health`.
- [ ] Start Streamlit and click through every dashboard section.
- [ ] If Docker Desktop is available, build and run Docker Compose.
- [ ] Confirm `.gitignore` ignores `.env`, `.venv`, caches, and ChromaDB runtime files.
- [ ] Confirm `.env` is not tracked and `.env.example` contains placeholders only.
- [ ] Review `git diff` for accidental generated files, secrets, or personal paths.
- [ ] Add the seven real screenshots listed in `docs/screenshots/README.md`.

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest
python -m uvicorn app.main:app --reload
```

In a second terminal:

```bash
source .venv/bin/activate
streamlit run dashboard/streamlit_app.py
```

Optional Docker validation:

```bash
docker compose build
docker compose up -d
docker compose ps
curl http://127.0.0.1:8000/health
docker compose down
```

Secret and Git checks:

```bash
git status
git check-ignore -v .env .venv
git ls-files .env
git diff --check
```

`git ls-files .env` should print nothing.

## Publish

- [ ] Create an empty GitHub repository without generated README, license, or `.gitignore` files.
- [ ] Review the final staged file list before committing.
- [ ] Create the final commit.
- [ ] Set the default branch to `main`.
- [ ] Add the GitHub remote and push.
- [ ] Add a concise repository description.
- [ ] Add relevant GitHub topics.
- [ ] Verify the README diagram and screenshots render on GitHub.
- [ ] Add the repository to your resume or portfolio.
- [ ] Publish the prepared LinkedIn post.

```bash
git status
git add .
git status
git commit -m "Finalize FinAgentX portfolio project"
git branch -M main
git remote add origin <your-github-repo-url>
git push -u origin main
```

Before `git add .`, make sure every modified and untracked file belongs in the public repository. If an `origin` remote already exists, update it with `git remote set-url origin <your-github-repo-url>` instead of adding it again.

Suggested repository description:

> Agentic AI financial research copilot with ML risk forecasting, local RAG, evidence checks, FastAPI, Streamlit, and Docker.

Suggested topics:

`agentic-ai`, `langgraph`, `rag`, `chromadb`, `fastapi`, `streamlit`, `machine-learning`, `financial-analysis`, `ollama`, `docker`
