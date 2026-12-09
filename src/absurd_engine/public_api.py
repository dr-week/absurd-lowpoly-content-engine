"""Micro-module: Public Versioned REST API (/v1) for external app integrations."""

from __future__ import annotations

import os
from typing import Any, Literal

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field

from absurd_engine.generators.algorithm_signals import validate_algorithm_signals
from absurd_engine.generators.keyword_script_builder import generate_keyword_script
from absurd_engine.llm.base import BaseLLMProvider
from absurd_engine.schemas import AlgorithmSignals, KeywordScriptRequest
from absurd_engine.slang_dictionary import (
    DictionaryEntry,
    add_dictionary_entry,
    list_dictionary,
    lookup_word,
)


class PublicScriptRequest(BaseModel):
    prompt: str = Field(..., min_length=1, description="Topic or natural-language script prompt")
    duration_seconds: int | None = Field(default=None, ge=3, le=180)
    hook_type: Literal["curiosity", "rage_bait", "auto"] = "auto"
    tone: str = "deadpan"
    format: Literal["json", "yaml", "both"] = "both"


class PublicValidateRequest(BaseModel):
    beat_tags: list[str]
    algorithm_signals: AlgorithmSignals | None = None


def _verify_public_key(
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
    authorization: str | None = Header(default=None),
) -> None:
    expected = os.getenv("ABSURD_PUBLIC_API_KEY", "").strip()
    if not expected:
        return
    bearer = ""
    if authorization and authorization.lower().startswith("bearer "):
        bearer = authorization[7:].strip()
    if (x_api_key or "").strip() != expected and bearer != expected:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


def build_public_v1_router(provider: BaseLLMProvider) -> APIRouter:
    """Create the /v1 router for external apps, webhooks, and SDKs."""
    router = APIRouter(prefix="/v1", tags=["Public App API v1"])

    @router.get("/health")
    async def v1_health() -> dict[str, Any]:
        return {
            "status": "ok",
            "version": "v1",
            "auth_required": bool(os.getenv("ABSURD_PUBLIC_API_KEY", "").strip()),
            "capabilities": ["3_step_open_loop", "curiosity_and_rage_bait_hooks", "6_signal_ig_optimizer", "slang_dictionary"],
        }

    @router.post("/scripts/generate", dependencies=[Depends(_verify_public_key)])
    async def v1_generate_script(req: PublicScriptRequest) -> dict[str, Any]:
        res = generate_keyword_script(
            provider,
            KeywordScriptRequest(
                query=req.prompt,
                duration_seconds=req.duration_seconds,
                tone=req.tone,
                hook_type=req.hook_type,
            ),
        )
        payload: dict[str, Any] = {
            "ok": True,
            "topic": res.keyword,
            "hook_type": res.hook_type,
            "duration_seconds": res.target_duration_seconds,
            "estimated_duration_seconds": res.estimated_duration_seconds,
            "total_words": res.total_words,
            "beats": [b.model_dump(mode="json") for b in res.beats],
            "algorithm_signals": res.algorithm_signals.model_dump(mode="json") if res.algorithm_signals else None,
        }
        if req.format in ("yaml", "both"):
            payload["yaml_script"] = res.full_script
        return payload

    @router.post("/scripts/validate", dependencies=[Depends(_verify_public_key)])
    async def v1_validate_script(req: PublicValidateRequest) -> dict[str, Any]:
        issues = validate_algorithm_signals(req.algorithm_signals, req.beat_tags)
        return {"valid": len(issues) == 0, "issues": issues}

    @router.post("/scripts/hybrid", dependencies=[Depends(_verify_public_key)])
    async def v1_generate_hybrid(req: PublicScriptRequest) -> dict[str, Any]:
        from absurd_engine.hybrid.hybrid_assembler import generate_hybrid_script

        return generate_hybrid_script(
            prompt=req.prompt,
            duration_seconds=req.duration_seconds,
            hook_type=req.hook_type,
            tone=req.tone,
        )

    @router.get("/dictionary")
    async def v1_list_dictionary(q: str = "", category: str | None = None) -> dict[str, Any]:
        items = list_dictionary(q=q, category=category)
        return {"count": len(items), "items": [i.model_dump(mode="json") for i in items]}

    @router.get("/dictionary/{term}")
    async def v1_lookup_word(term: str) -> dict[str, Any]:
        entry = lookup_word(term)
        if entry is None:
            raise HTTPException(status_code=404, detail=f"Term '{term}' not found")
        return entry.model_dump(mode="json")

    @router.post("/dictionary", dependencies=[Depends(_verify_public_key)])
    async def v1_add_dictionary(entry: DictionaryEntry) -> dict[str, Any]:
        saved = add_dictionary_entry(entry)
        return {"ok": True, "entry": saved.model_dump(mode="json")}

    @router.get("/topics/suggest")
    async def v1_suggest_topics(niche: str = "", count: int = 10, seed: int | None = None) -> dict[str, Any]:
        from absurd_engine.generators.topic_improver import suggest_clear_topics

        items = suggest_clear_topics(niche=niche, count=count, seed=seed)
        return {"count": len(items), "topics": items}

    @router.get("/docs/quickstart")
    async def v1_quickstart() -> dict[str, Any]:
        return {
            "base_path": "/v1",
            "openapi_docs": "/docs",
            "auth_header": "X-API-Key or Authorization: Bearer <ABSURD_PUBLIC_API_KEY>",
            "curl_example": (
                'curl -X POST http://127.0.0.1:8000/v1/scripts/generate '
                '-H "Content-Type: application/json" '
                '-d \'{"prompt":"D2C skincare ad 10s","hook_type":"rage_bait","format":"both"}\''
            ),
        }

    return router
