"""Micro-module: Public Summarization & Communication REST Router (/v1/summarize)."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from absurd_engine.generators.summarizer import (
    format_cowriter_brief,
    summarize_script_beats,
    summarize_text,
)


class SummarizeRequest(BaseModel):
    text: str = ""
    beats: list[dict[str, Any]] | list[str] = Field(default_factory=list)
    title: str = ""
    topic: str = ""
    hook_type: str = "curiosity"
    max_sentences: int = Field(default=2, ge=1, le=6)
    max_words: int = Field(default=42, ge=10, le=120)


def build_summarize_router() -> APIRouter:
    router = APIRouter(prefix="/v1", tags=["Summarization v1"])

    @router.post("/summarize")
    async def summarize_endpoint(req: SummarizeRequest) -> dict[str, Any]:
        if not req.text.strip() and not req.beats:
            raise HTTPException(status_code=422, detail="Provide either 'text' or 'beats' to summarize")

        beat_summary = summarize_script_beats(req.beats, title=req.title) if req.beats else None
        text_summary = summarize_text(req.text, max_sentences=req.max_sentences, max_words=req.max_words) if req.text.strip() else ""
        tldr = (beat_summary["tldr"] if beat_summary else "") or text_summary
        topic_label = req.topic.strip() or req.title.strip() or "your script"

        return {
            "ok": True,
            "tldr": tldr,
            "summary": text_summary or tldr,
            "key_points": beat_summary["key_points"] if beat_summary else [],
            "word_count": beat_summary["word_count"] if beat_summary else len(text_summary.split()),
            "read_time_sec": beat_summary["read_time_sec"] if beat_summary else round(len(text_summary.split()) / 2.3, 1),
            "cowriter_note": format_cowriter_brief(topic_label, req.hook_type, tldr),
        }

    return router
