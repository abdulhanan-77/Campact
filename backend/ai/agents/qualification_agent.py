"""
Qualification agent built with LangGraph.

Takes org + website_intelligence, runs a graph: build_prompt → call_llm → parse_and_validate,
returns structured QualificationResult. Uses OpenRouter via config only; no literal API keys.
"""

from __future__ import annotations

import json
import logging
from typing import Any, TypedDict

from langgraph.graph import StateGraph

from backend.ai.openrouter_config import get_llm_client
from backend.ai.prompts.qualification_prompt import SYSTEM_PROMPT, build_qualification_user_prompt
from backend.ai.schemas.qualification_schema import QualificationResult

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# State: input + intermediate + output
# ---------------------------------------------------------------------------

class QualificationState(TypedDict, total=False):
    """State for the qualification LangGraph. Nodes read and return partial updates."""

    org_name: str
    domain: str
    website_intelligence: dict[str, Any]
    user_content: str
    llm_response: str
    result: QualificationResult


# ---------------------------------------------------------------------------
# Nodes
# ---------------------------------------------------------------------------

def build_prompt_node(state: QualificationState) -> dict[str, Any]:
    """Build the user prompt from org + website_intelligence and put it in state."""
    user_content = build_qualification_user_prompt(
        state["org_name"],
        state["domain"],
        state.get("website_intelligence") or {},
    )
    return {"user_content": user_content}


def call_llm_node(state: QualificationState) -> dict[str, Any]:
    """Call the LLM with system + user message; put raw response text in state."""
    llm = get_llm_client()
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": state["user_content"]},
    ]
    response = llm.invoke(messages)
    text = response.content if hasattr(response, "content") else str(response)
    return {"llm_response": text.strip()}


def parse_and_validate_node(state: QualificationState) -> dict[str, Any]:
    """Parse JSON from LLM response, validate with Pydantic, return QualificationResult in state."""
    text = state.get("llm_response") or ""
    if text.startswith("```"):
        parts = text.split("```")
        if len(parts) >= 2:
            text = parts[1]
            if text.startswith("json"):
                text = text[4:]
    text = text.strip()
    data = json.loads(text)
    result = QualificationResult(
        alignment_decision=data.get("alignment_decision", "UNCLEAR"),
        alignment_evidence=(data.get("alignment_evidence") or "No evidence")[:2000],
        alignment_score=float(data.get("alignment_score", 0)),
        org_type=data.get("org_type", "CHURCH"),
        size_estimation=data.get("size_estimation", "MEDIUM"),
        priority_score=float(data.get("priority_score", 0)),
        personalization_angle=(data.get("personalization_angle") or "No angle")[:1000],
        evidence_snippet=(data.get("evidence_snippet") or "")[:500],
    )
    return {"result": result}


# ---------------------------------------------------------------------------
# Graph: build once, invoke per org
# ---------------------------------------------------------------------------

def _build_qualification_graph() -> Any:
    """Build and compile the LangGraph qualification graph (LangGraph 1.x API)."""
    graph = StateGraph(state_schema=QualificationState)

    graph.add_node("build_prompt", build_prompt_node)
    graph.add_node("call_llm", call_llm_node)
    graph.add_node("parse_and_validate", parse_and_validate_node)

    graph.set_entry_point("build_prompt")
    graph.add_edge("build_prompt", "call_llm")
    graph.add_edge("call_llm", "parse_and_validate")
    graph.set_finish_point("parse_and_validate")

    return graph.compile()


# Lazy-compiled graph (single instance)
_qualification_graph: Any = None


def _get_graph() -> Any:
    global _qualification_graph
    if _qualification_graph is None:
        _qualification_graph = _build_qualification_graph()
    return _qualification_graph


# ---------------------------------------------------------------------------
# Public API (unchanged for qualification_job)
# ---------------------------------------------------------------------------

def qualify_organization(
    org_name: str,
    domain: str,
    website_intelligence: dict[str, Any],
) -> QualificationResult:
    """
    Run qualification via LangGraph: build_prompt → call_llm → parse_and_validate.
    Returns QualificationResult; raises on parse/validation failure.
    """
    initial_state: QualificationState = {
        "org_name": org_name,
        "domain": domain,
        "website_intelligence": website_intelligence,
    }
    graph = _get_graph()
    final_state = graph.invoke(initial_state)
    result = final_state.get("result")
    if result is None:
        raise ValueError("Qualification graph did not produce a result")
    return result
