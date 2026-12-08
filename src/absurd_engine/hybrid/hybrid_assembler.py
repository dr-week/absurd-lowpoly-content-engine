"""Micro-module: Zero-Cost Hybrid Script Assembler (TF-IDF + FTS5/Slang Retrieval + Constraints)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from absurd_engine.generators.algorithm_signals import validate_algorithm_signals
from absurd_engine.generators.keyword_script_builder import generate_keyword_script
from absurd_engine.hybrid.intent_classifier import classify_intent
from absurd_engine.hybrid.retrieval_ranker import retrieve_ranked_dialogs
from absurd_engine.llm.mock import MockLLMProvider
from absurd_engine.schemas import KeywordScriptRequest


def generate_hybrid_script(
    prompt: str,
    duration_seconds: int | None = None,
    hook_type: str = "auto",
    tone: str = "deadpan",
    db_path: str | Path = "data/absurd_engine.db",
) -> dict[str, Any]:
    """Generate a script using the Hybrid (TF-IDF + FTS5 Retrieval + Constraint) pipeline."""
    intent, confidence = classify_intent(prompt)
    req = KeywordScriptRequest(
        query=prompt,
        duration_seconds=duration_seconds,
        tone=tone,
        hook_type=hook_type,  # type: ignore[arg-type]
    )
    res = generate_keyword_script(MockLLMProvider(), req)

    retrieved_hook = retrieve_ranked_dialogs(res.keyword, "hook", db_path=db_path, limit=1)
    retrieved_payoff = retrieve_ranked_dialogs(res.keyword, "payoff", db_path=db_path, limit=1)
    issues = validate_algorithm_signals(res.algorithm_signals, [b.beat_tag for b in res.beats])

    return {
        "ok": True,
        "engine": "hybrid_zero_llm",
        "intent": intent,
        "intent_confidence": confidence,
        "topic": res.keyword,
        "hook_type": res.hook_type,
        "duration_seconds": res.target_duration_seconds,
        "estimated_duration_seconds": res.estimated_duration_seconds,
        "total_words": res.total_words,
        "beats": [b.model_dump(mode="json") for b in res.beats],
        "retrieved_slang_cues": {
            "hook": retrieved_hook[0] if retrieved_hook else "",
            "payoff": retrieved_payoff[0] if retrieved_payoff else "",
        },
        "algorithm_signals": res.algorithm_signals.model_dump(mode="json") if res.algorithm_signals else None,
        "constraint_issues": issues,
        "yaml_script": res.full_script,
    }
