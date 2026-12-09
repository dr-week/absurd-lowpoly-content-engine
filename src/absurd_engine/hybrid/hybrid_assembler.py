"""Micro-module: Zero-Cost Hybrid Script Assembler (TF-IDF + Subject Arcs + Design Languages)."""

from __future__ import annotations

import random
import re
from pathlib import Path
from typing import Any

from absurd_engine.generators.algorithm_signals import (
    build_algorithm_signals,
    validate_algorithm_signals,
)
from absurd_engine.generators.keyword_script_builder import generate_keyword_script
from absurd_engine.hybrid.design_languages import pick_design_language
from absurd_engine.hybrid.intent_classifier import classify_intent
from absurd_engine.hybrid.retrieval_ranker import retrieve_ranked_dialogs
from absurd_engine.hybrid.subject_beats import match_subject_beats
from absurd_engine.llm.mock import MockLLMProvider
from absurd_engine.schemas import KeywordScriptRequest


def _apply_design_to_yaml(yaml_text: str, design: dict[str, Any]) -> str:
    colors = design["colors"]
    out = re.sub(r'style:\s*"[^"]*"', f'style: "{design["style"]}"', yaml_text, count=1)
    out = re.sub(r'canvas:\s*"[^"]*"', f'canvas: "{colors["canvas"]}"', out, count=1)
    out = re.sub(r'ink:\s*"[^"]*"', f'ink: "{colors["ink"]}"', out, count=1)
    out = re.sub(r'accent:\s*"[^"]*"', f'accent: "{colors["accent"]}"', out, count=1)
    out = re.sub(r'gold:\s*"[^"]*"', f'gold: "{colors["gold"]}"', out, count=1)
    out = re.sub(r'sfx:\s*"[^"]*"', f'sfx: "{design["sfx"]}"', out, count=1)
    return out.replace('aspect_ratio: "9:16"', f'aspect_ratio: "9:16"\ndesign_language: "{design["name"]}"', 1)


def generate_hybrid_script(
    prompt: str,
    duration_seconds: int | None = None,
    hook_type: str = "auto",
    tone: str = "deadpan",
    db_path: str | Path = "data/absurd_engine.db",
) -> dict[str, Any]:
    """Generate a script with fresh design language, TF-IDF intent, subject arcs, and constraints."""
    rng = random.Random()
    intent, confidence = classify_intent(prompt)
    design = pick_design_language(rng)
    req = KeywordScriptRequest(
        query=prompt,
        duration_seconds=duration_seconds,
        tone=tone,
        hook_type=hook_type,  # type: ignore[arg-type]
    )
    res = generate_keyword_script(MockLLMProvider(), req)

    from absurd_engine.hybrid.scene_action_builder import (
        build_grounded_scene_actions,
        sync_yaml_actions_and_signals,
    )
    from absurd_engine.hybrid.subject_beats_extra import match_extra_subject_beats

    subject_arc = match_subject_beats(prompt) or match_extra_subject_beats(prompt)
    yaml_source = res.full_script
    if subject_arc and len(res.beats) == len(subject_arc):
        from absurd_engine.generators.sentence_polisher import polish_beat_sequence
        from absurd_engine.hybrid.pacing_fitter import fit_beats_to_duration

        subject_arc = fit_beats_to_duration(polish_beat_sequence(subject_arc), res.target_duration_seconds)
        for i, line in enumerate(subject_arc):
            old_line = res.beats[i].spoken_line
            if old_line in yaml_source:
                yaml_source = yaml_source.replace(f'spoken: "{old_line}"', f'spoken: "{line}"', 1)
            res.beats[i].spoken_line = line
            res.beats[i].word_count = len(line.split())
        res.total_words = sum(b.word_count for b in res.beats)
        res.estimated_duration_seconds = round(res.total_words / 2.3, 1)
        res.algorithm_signals = build_algorithm_signals(res.keyword, res.hook_type, subject_arc)

    yaml_script = _apply_design_to_yaml(yaml_source, design)
    grounded_actions = build_grounded_scene_actions(res.keyword, [b.spoken_line for b in res.beats], design["style"])
    sig = res.algorithm_signals
    yaml_script = sync_yaml_actions_and_signals(
        yaml_script,
        grounded_actions,
        sig.views_hook if sig else "",
        sig.shares_relatability if sig else "",
        sig.saves_value if sig else "",
    )
    retrieved_hook = retrieve_ranked_dialogs(res.keyword, "hook", db_path=db_path, limit=1)
    retrieved_payoff = retrieve_ranked_dialogs(res.keyword, "payoff", db_path=db_path, limit=1)
    issues = validate_algorithm_signals(res.algorithm_signals, [b.beat_tag for b in res.beats])
    from absurd_engine.hybrid.match_math import calculate_pacing_metrics, calculate_retention_score
    from absurd_engine.hybrid.pacing_fitter import check_ending_structure
    from absurd_engine.hybrid.platform_algo import score_platform_push

    pacing = calculate_pacing_metrics(res.total_words, res.target_duration_seconds, len(res.beats))
    ret_score = calculate_retention_score([b.beat_tag for b in res.beats], 6 if res.algorithm_signals else 0, pacing["pacing_ratio"])
    plat_push = score_platform_push([b.spoken_line for b in res.beats], [b.beat_tag for b in res.beats], pacing["pacing_ratio"], res.hook_type)
    from absurd_engine.generators.summarizer import format_cowriter_brief, summarize_script_beats

    beat_summary = summarize_script_beats([b.spoken_line for b in res.beats], title=res.keyword)
    cowriter_note = format_cowriter_brief(res.keyword, res.hook_type, beat_summary["tldr"], plat_push.get("improvise_tips", []))
    from absurd_engine.hybrid.duration_categorizer import categorize_duration, categorize_topic
    from absurd_engine.hybrid.online_research_auto import get_or_learn_grounding

    grounding = get_or_learn_grounding(res.keyword, db_path=db_path, auto_fetch=False)

    return {
        "ok": True,
        "engine": "hybrid_zero_llm",
        "intent": intent,
        "intent_confidence": confidence,
        "topic_category": categorize_topic(res.keyword, intent),
        "duration_category": categorize_duration(res.target_duration_seconds),
        "design_language": design,
        "topic": res.keyword,
        "hook_type": res.hook_type,
        "duration_seconds": res.target_duration_seconds,
        "estimated_duration_seconds": res.estimated_duration_seconds,
        "total_words": res.total_words,
        "pacing_metrics": pacing,
        "retention_score": ret_score,
        "platform_push": plat_push,
        "ending_check": check_ending_structure([b.spoken_line for b in res.beats]),
        "research_grounding": grounding,
        "summary": beat_summary,
        "cowriter_note": cowriter_note,
        "beats": [b.model_dump(mode="json") for b in res.beats],
        "retrieved_slang_cues": {
            "hook": retrieved_hook[0] if retrieved_hook else "",
            "payoff": retrieved_payoff[0] if retrieved_payoff else "",
        },
        "algorithm_signals": res.algorithm_signals.model_dump(mode="json") if res.algorithm_signals else None,
        "constraint_issues": issues,
        "yaml_script": yaml_script,
    }
