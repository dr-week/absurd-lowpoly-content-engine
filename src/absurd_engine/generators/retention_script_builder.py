"""Module: 5-Part Behavioral Video Retention Architect & Scriptwriter."""

from __future__ import annotations

from absurd_engine.llm.base import BaseLLMProvider
from absurd_engine.llm.mock import MockLLMProvider
from absurd_engine.schemas import (
    RetentionEscalationBeat,
    RetentionScriptRequest,
    RetentionScriptSpec,
)

RETENTION_SYSTEM_PROMPT = """You are an expert Video Retention Architect and Behavioral Scriptwriter.
Transform any topic into a 5-part retention-engineered script rooted in Information Gap Theory,
Pattern Interrupts, Open Loops, Conversational Mirroring, and the Why/What Cascade:
1. The Curiosity Hook (0:00-0:05): Immediate arresting visual + counter-intuitive line opening an unresolved loop (zero greetings).
2. The Cognitive Disruption (0:05-0:20): Challenge a common belief and state the stakes.
3. The Why & What Escalation: 3-4 progressive beats each with surprise_reveal, question_trigger, and bridge.
4. The Climax & Loop Closure: Pay off the 0:00 loop with one memorable psychological reframe.
5. The Comment-Trigger Ending: Cut abruptly at peak value (zero outro fluff) with a polarizing open-ended question."""


def generate_retention_script(
    provider: BaseLLMProvider,
    req: RetentionScriptRequest,
) -> RetentionScriptSpec:
    """Generate a 5-part behavioral retention script."""
    if isinstance(provider, MockLLMProvider):
        clean_topic = req.topic.strip().rstrip("?.!")
        return RetentionScriptSpec(
            topic=req.topic,
            format=req.format,
            curiosity_hook_visual="Tight frame on a blinking cursor over an almost-finished project.",
            curiosity_hook_line=f"Nobody tells you the real reason behind {clean_topic}—and it happens right before the payoff.",
            cognitive_disruption="You think it is laziness or bad timing, but avoiding the final step costs you momentum every single week.",
            escalation_beats=[
                RetentionEscalationBeat(
                    surprise_reveal="Your nervous system treats unfamiliar success like an unverified threat.",
                    question_trigger="Wait—if success feels unsafe, what triggers the stall?",
                    bridge="Here is the exact second the brake pedal gets hit.",
                ),
                RetentionEscalationBeat(
                    surprise_reveal="You invent a sudden urgent side-quest—tweaking fonts, reorganizing folders, or checking metrics.",
                    question_trigger="Why does busywork feel more satisfying than shipping?",
                    bridge="Because busywork gives dopamine without the risk of judgment.",
                ),
                RetentionEscalationBeat(
                    surprise_reveal="The cure is shrinking the final step until your brain stops treating it as a verdict.",
                    question_trigger="How small does that final step need to be?",
                    bridge="Small enough that you can finish it before doubt catches up.",
                ),
            ],
            climax_loop_closure=f"You never lacked discipline on {req.topic}—your brain was just protecting your ego from a public scoreboard.",
            comment_trigger_ending="Be honest: what is the one project sitting at ninety percent in your drafts right now?",
        )

    return provider.generate_structured(
        system_prompt=RETENTION_SYSTEM_PROMPT,
        user_prompt=f"Topic: {req.topic}\nFormat: {req.format}",
        schema=RetentionScriptSpec,
        temperature=0.8,
    )
