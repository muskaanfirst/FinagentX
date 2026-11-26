# LinkedIn Post

I built **FinAgentX**, an agentic AI financial research and risk forecasting copilot.

I wanted this project to be more than another chatbot demo. FinAgentX takes a ticker and research query, fetches live market history, calculates risk metrics, forecasts near-term risk with machine learning, retrieves evidence from local documents, and runs a specialized agent workflow before producing an analyst-style report.

The system brings together:

- LangGraph agents for planning, market analysis, forecasting, retrieval, verification, and reporting
- Local RAG with ChromaDB for evidence-grounded context
- A scikit-learn model for near-term volatility and risk forecasting
- Optional OpenAI, Gemini, or Ollama reports with a rule-based fallback
- Citation validation and transparent hallucination/safety checks
- An evaluation dashboard comparing plain RAG with the full agentic workflow
- FastAPI and Streamlit for the backend and interactive demo
- Docker Compose for repeatable local deployment

The biggest lesson was that useful AI applications need much more than generation. Data quality, structured workflows, provider fallbacks, evidence tracking, evaluation, tests, and honest limitations all matter.

FinAgentX is an educational and research project, not financial advice. Building it helped me connect applied ML, agentic AI, RAG, backend development, UI design, and deployment in one portfolio system.

#AgenticAI #MachineLearning #RAG #LangGraph #FastAPI #Streamlit #Docker #AIEngineering
