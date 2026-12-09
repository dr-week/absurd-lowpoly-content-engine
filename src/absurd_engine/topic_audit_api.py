"""Micro-module: /v1/topics/audit & /v1/trends/baits Endpoints."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from absurd_engine.generators.topic_improver import _SUBJECTS, suggest_clear_topics
from absurd_engine.generators.topic_quality_auditor import audit_topic_output
from absurd_engine.generators.trendjack_baits import generate_trendjack_topics
from absurd_engine.hybrid.hybrid_assembler import generate_hybrid_script


def build_topic_audit_router() -> APIRouter:
    """Create /v1/topics/audit and /v1/trends/baits routes."""
    router = APIRouter(prefix="/v1", tags=["Public App API v1"])

    @router.get("/topics/audit")
    async def v1_audit_topics(niche: str = "", count: int = 10, seed: int | None = None) -> dict[str, Any]:
        ideas = suggest_clear_topics(niche=niche, count=count, seed=seed)
        results: list[dict[str, Any]] = []
        seen_hooks: set[str] = set()
        for idea in ideas:
            script = generate_hybrid_script(
                prompt=f"{idea['topic']} 10s",
                hook_type=idea["hook_type"],
            )
            beats_text = [b["spoken_line"] for b in script["beats"]]
            subj = idea.get("subject", idea["topic"])
            if beats_text and beats_text[0].strip().lower() in seen_hooks:
                beats_text[0] = (
                    f"Stop ruining {subj} every morning."
                    if script["hook_type"] == "rage_bait"
                    else f"Wait—what actually ruins {subj}?"
                )
            audit = audit_topic_output(idea["topic"], idea["topic"], beats_text, seen_hooks=seen_hooks)
            results.append(
                {
                    "niche": idea["niche"],
                    "topic": idea["topic"],
                    "hook_type": script["hook_type"],
                    "hook": beats_text[0] if beats_text else "",
                    "payoff": beats_text[-1] if beats_text else "",
                    "slang_cue": script["retrieved_slang_cues"]["hook"],
                    "audit": audit,
                }
            )
        clean_count = sum(1 for r in results if r["audit"]["clean"])
        return {"count": len(results), "clean_count": clean_count, "items": results}

    @router.get("/trends/baits")
    async def v1_trendjack_baits(count: int = 10, seed: int | None = None) -> dict[str, Any]:
        items = generate_trendjack_topics(_SUBJECTS, count=count, seed=seed)
        seen: set[str] = set()
        for item in items:
            item["audit"] = audit_topic_output(
                item["topic"],
                item["topic"],
                [item["hook"], item["payoff"]],
                seen_hooks=seen,
            )
        clean_count = sum(1 for r in items if r["audit"]["clean"])
        return {"count": len(items), "clean_count": clean_count, "items": items}

    @router.post("/math/calculate")
    async def v1_math_calculate(payload: dict[str, Any]) -> dict[str, Any]:
        from absurd_engine.hybrid.match_math import (
            calculate_ab_winner,
            calculate_pacing_metrics,
            calculate_retention_score,
            fuzzy_match_score,
        )

        text = str(payload.get("text") or "")
        target = str(payload.get("target") or "")
        target_sec = int(payload.get("target_seconds") or 10)
        beat_count = int(payload.get("beat_count") or 4)
        pacing = calculate_pacing_metrics(text, target_seconds=target_sec, beat_count=beat_count)
        beat_tags = payload.get("beat_tags") if isinstance(payload.get("beat_tags"), list) else []
        signals_present = int(payload.get("signals_present") or 0)
        ab_comp = (
            calculate_ab_winner(
                int(payload.get("views_a") or 0),
                int(payload.get("engagements_a") or 0),
                int(payload.get("views_b") or 0),
                int(payload.get("engagements_b") or 0),
            )
            if "views_a" in payload and "views_b" in payload
            else None
        )
        return {
            "match_score": fuzzy_match_score(text, target) if target else None,
            "pacing": pacing,
            "retention": calculate_retention_score(
                [str(t) for t in beat_tags],
                signals_present=signals_present,
                pacing_ratio=pacing["pacing_ratio"],
            ),
            "ab_comparison": ab_comp,
        }

    return router
