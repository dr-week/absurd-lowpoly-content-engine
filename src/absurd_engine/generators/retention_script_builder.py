"""Module: 5-Part Behavioral Video Retention Architect & Scriptwriter."""

from __future__ import annotations

from absurd_engine.generators.algorithm_signals import build_algorithm_signals
from absurd_engine.generators.hook_archetypes import apply_hook_archetype, resolve_hook_type
from absurd_engine.generators.retention_pacing import build_3step_system_prompt
from absurd_engine.llm.base import BaseLLMProvider
from absurd_engine.llm.mock import MockLLMProvider
from absurd_engine.schemas import (
    RetentionEscalationBeat,
    RetentionScriptRequest,
    RetentionScriptSpec,
)

RETENTION_SYSTEM_PROMPT = build_3step_system_prompt("auto")


def generate_retention_script(
    provider: BaseLLMProvider,
    req: RetentionScriptRequest,
) -> RetentionScriptSpec:
    """Generate a 3-step open-loop + 6-signal optimized retention script."""
    resolved_hook = resolve_hook_type(req.hook_type, req.topic)
    if isinstance(provider, MockLLMProvider):
        clean_topic = req.topic.strip().rstrip("?.!")
        ask_tag, hook_line = apply_hook_archetype(
            clean_topic,
            f"Nobody tells you the real reason behind {clean_topic}—and it happens right before the payoff.",
            resolved_hook,
        )
        escalation = [
            RetentionEscalationBeat(
                beat_tag="[STRENGTHEN]",
                surprise_reveal="Your nervous system treats unfamiliar success like an unverified threat.",
                question_trigger="Wait—if success feels unsafe, what triggers the stall?",
                bridge="Here is the exact second the brake pedal gets hit.",
            ),
            RetentionEscalationBeat(
                beat_tag="[STRENGTHEN]",
                surprise_reveal="You invent a sudden urgent side-quest—tweaking fonts, reorganizing folders, or checking metrics.",
                question_trigger="Why does busywork feel more satisfying than shipping?",
                bridge="Because busywork gives dopamine without the risk of judgment.",
            ),
            RetentionEscalationBeat(
                beat_tag="[STRENGTHEN]",
                surprise_reveal="The cure is shrinking the final step until your brain stops treating it as a verdict.",
                question_trigger="How small does that final step need to be?",
                bridge="Small enough that you can finish it before doubt catches up.",
            ),
        ]
        climax = f"You never lacked discipline on {req.topic}—your brain was just protecting your ego from a public scoreboard."
        ending = "Be honest: what is the one project sitting at ninety percent in your drafts right now?"
        signals = build_algorithm_signals(clean_topic, resolved_hook, [f"{ask_tag} {hook_line}", escalation[0].surprise_reveal, climax, ending])
        return RetentionScriptSpec(
            topic=req.topic,
            format=req.format,
            hook_type=resolved_hook,
            curiosity_hook_visual="Tight frame on a blinking cursor over an almost-finished project.",
            curiosity_hook_line=f"{ask_tag} {hook_line}",
            cognitive_disruption="[STRENGTHEN] You think it is laziness or bad timing, but avoiding the final step costs you momentum every single week.",
            escalation_beats=escalation,
            climax_loop_closure=f"[ANSWER] {climax}",
            comment_trigger_ending=ending,
            algorithm_signals=signals,
        )

    return provider.generate_structured(
        system_prompt=build_3step_system_prompt(resolved_hook),
        user_prompt=f"Topic: {req.topic}\nFormat: {req.format}\nHook Type: {resolved_hook}",
        schema=RetentionScriptSpec,
        temperature=0.8,
    )
