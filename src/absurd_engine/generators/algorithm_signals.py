"""Micro-module: 6-Signal Instagram Algorithm Optimization & Validator."""

from __future__ import annotations

from absurd_engine.generators.hook_archetypes import ResolvedHookType
from absurd_engine.schemas import AlgorithmSignals


def build_algorithm_signals(
    topic: str,
    hook_type: ResolvedHookType,
    beat_lines: list[str],
) -> AlgorithmSignals:
    """Construct the 6-signal Instagram engagement checklist mapped to the script."""
    clean_topic = topic.strip().rstrip("?.!") or "this topic"
    first_line = beat_lines[0] if beat_lines else f"Pattern-interrupt open loop on {clean_topic}"
    mid_line = beat_lines[len(beat_lines) // 2] if beat_lines else f"Relatable trap inside {clean_topic}"
    final_line = beat_lines[-1] if beat_lines else f"Actionable rule for {clean_topic}"

    comment_angle = (
        f"Rage-bait hot take on {clean_topic} inviting viewers to debate or correct the claim"
        if hook_type == "rage_bait"
        else f"Unresolved curiosity gap on {clean_topic} prompting viewers to guess or weigh in"
    )

    return AlgorithmSignals(
        views_hook=f"0-2s pattern-interrupt open loop: \"{first_line[:90]}\"",
        likes_relevance=f"Direct callout to creators/operators struggling with {clean_topic}",
        comments_trigger=comment_angle,
        shares_relatability=f"Send-to-a-friend 'that's literally us' moment: \"{mid_line[:85]}\"",
        saves_value=f"Bookmarkable takeaway & rule: \"{final_line[:90]}\"",
        follows_cta=f"Follow for daily {clean_topic} teardowns and 10s fix-it breakdowns",
    )


def validate_algorithm_signals(
    signals: AlgorithmSignals | None,
    beat_tags: list[str],
) -> list[str]:
    """Return list of missing 3-step open-loop tags or 6-signal fields (empty = valid)."""
    issues: list[str] = []
    if not beat_tags or not beat_tags[0].startswith("[ASK - "):
        issues.append("missing [ASK - CURIOSITY] or [ASK - RAGE BAIT] on opening beat")
    if len(beat_tags) >= 3 and "[STRENGTHEN]" not in beat_tags[1:-1]:
        issues.append("missing [STRENGTHEN] on middle escalation beat")
    if not beat_tags or beat_tags[-1] != "[ANSWER]":
        issues.append("missing [ANSWER] on final payoff beat")

    if signals is None:
        issues.append("missing algorithm_signals checklist")
        return issues

    required_fields = (
        "views_hook",
        "likes_relevance",
        "comments_trigger",
        "shares_relatability",
        "saves_value",
        "follows_cta",
    )
    for field in required_fields:
        val = getattr(signals, field, "")
        if not str(val).strip():
            issues.append(f"empty algorithm_signals.{field}")
    return issues


def format_algorithm_signals_yaml(signals: AlgorithmSignals) -> list[str]:
    """Render compact algorithm_signals YAML block for prompt outputs."""
    def _esc(text: str) -> str:
        return text.replace('"', "'")

    return [
        "ig_signals:",
        f'  views_hook: "{_esc(signals.views_hook)}"',
        f'  likes_relevance: "{_esc(signals.likes_relevance)}"',
        f'  comments_trigger: "{_esc(signals.comments_trigger)}"',
        f'  shares_relatability: "{_esc(signals.shares_relatability)}"',
        f'  saves_value: "{_esc(signals.saves_value)}"',
        f'  follows_cta: "{_esc(signals.follows_cta)}"',
    ]
