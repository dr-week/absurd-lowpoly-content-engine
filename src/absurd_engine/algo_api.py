"""Micro-module: /v1/algo/* Endpoints for Instagram Reels & YouTube Shorts Intelligence."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from absurd_engine.hybrid.platform_algo import get_platform_insights, score_platform_push


def build_algo_router() -> APIRouter:
    """Create /v1/algo/insights and /v1/algo/score routes."""
    router = APIRouter(prefix="/v1/algo", tags=["Platform Algorithm Intelligence"])

    @router.get("/insights")
    async def v1_algo_insights(platform: str = "all") -> dict[str, Any]:
        p = platform.strip().lower()
        resolved = p if p in ("instagram", "youtube", "all") else "all"
        return get_platform_insights(resolved)  # type: ignore[arg-type]

    @router.post("/score")
    async def v1_algo_score(payload: dict[str, Any]) -> dict[str, Any]:
        beats = [str(b) for b in (payload.get("beats") or [])]
        beat_tags = [str(t) for t in (payload.get("beat_tags") or [])]
        pacing_ratio = float(payload.get("pacing_ratio") or 1.0)
        hook_type = str(payload.get("hook_type") or "curiosity")
        return score_platform_push(beats, beat_tags, pacing_ratio=pacing_ratio, hook_type=hook_type)

    @router.post("/research-auto")
    async def v1_research_auto(payload: dict[str, Any] | None = None) -> dict[str, Any]:
        from absurd_engine.hybrid.online_research_auto import auto_research_topics

        body = payload or {}
        topics = [str(t) for t in (body.get("topics") or [])]
        limit = int(body.get("limit") or 5)
        return auto_research_topics(topics=topics or None, limit=limit)

    return router
