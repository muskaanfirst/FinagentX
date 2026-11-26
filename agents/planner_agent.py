from __future__ import annotations


DEFAULT_PLAN = [
    "market_analysis",
    "risk_forecast",
    "evidence_retrieval",
    "verification",
    "summary",
]


def planner_agent(state: dict) -> dict:
    """Create a simple deterministic analysis plan."""
    state["ticker"] = str(state.get("ticker", "")).strip().upper()
    state["query"] = str(state.get("query", "")).strip()
    state["plan"] = DEFAULT_PLAN.copy()
    return state


def plan_query(ticker: str) -> list[str]:
    """Compatibility helper for older calls."""
    state = planner_agent({"ticker": ticker, "query": ""})
    return state["plan"]
