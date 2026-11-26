# Screenshot Capture Checklist

Add only screenshots captured from a real, locally running FinAgentX instance. Use a consistent desktop window size, keep text readable, and crop out unrelated desktop content.

Before capturing, remove API keys and personal information from the screen. Use sample documents that are safe to publish, and prefer rule-based or Ollama reporting if a cloud provider error would distract from the demo.

## Required Screenshots

1. `dashboard_home.png` - Streamlit sidebar and initial Market Analysis view.
2. `market_analysis.png` - Completed analysis showing ticker, latest close, volatility, max drawdown, risk score, and record count.
3. `risk_forecasting.png` - Completed forecast showing predicted volatility, risk score, risk level, and test metrics.
4. `document_retrieval.png` - RAG ingestion/search results with source metadata and evidence text.
5. `agentic_analysis.png` - Final report plus workflow evidence, verification, citation, or hallucination output.
6. `evaluation_dashboard.png` - Plain RAG versus agentic workflow comparison.
7. `docker_running.png` - Docker Desktop or `docker compose ps` showing the backend and dashboard running successfully.

Store every image in this directory with the exact filename above. The root README already references these paths, so the images will appear automatically after they are added.

## Suggested Capture Flow

1. Start the backend and dashboard.
2. Use a recognizable ticker such as `AAPL` or `TSLA`.
3. Ingest the included sample document before capturing retrieval and agentic views.
4. Run agentic analysis with `use_llm=false` for a deterministic demo, or use a working configured provider.
5. Run one comparison in the Evaluation Dashboard.
6. Confirm no terminal traceback, browser error, secret, or personal path is visible.

Do not edit screenshots to imply functionality that the application did not produce.
