"""Module: <10s 9:16 Wide+Drone Commercial / Event Reel Prompt Generator (<80 LOC)."""

from __future__ import annotations

import json
import random

from absurd_engine.llm.base import BaseLLMProvider
from absurd_engine.llm.mock import MockLLMProvider
from absurd_engine.schemas import EventReelResult, EventReelSpec, EventReelStep

EVENT_REEL_SYSTEM_PROMPT = """You are a viral short-form commercial director creating <10-second, 9:16 vertical event/job-drive reels (<80 lines of YAML).

STRICT RULES:
1. SEPARATE BLOCKS: Keep SCRIPT, VISUAL_EXECUTION, and SFX completely isolated. Never leak visual directions into SCRIPT.
2. FRAMING: Wide or medium-wide handheld motion + smooth drone shots + isometric/collage/cel/3D motion. ZERO close-up shots or close-up actions.
3. CHARACTERS & MOTION: One solo character per live shot (silent, focused or closed-mouth smile). ZERO walking scenes, ZERO crowds, ZERO speaking/lip movement. Give exact motion direction (left-to-right, right-to-left, upward, downward).
4. HIGHLIGHTS: Only 1 short iOS-style sans highlight word per step taken directly from the brief (e.g. CAREER, SANQUELIM, WELCOME, DRIVE, OPPORTUNITY).
5. HARD RESTRICTIONS: ZERO displayed numbers, ZERO sparks/embers/fireflies/fire/light streaks/glowing edges/neon/clutter, ZERO religious architecture.
"""


def _q(val: str) -> str:
    return json.dumps(val.strip(), ensure_ascii=False)


def render_event_reel_yaml(spec: EventReelSpec) -> str:
    """Render an EventReelSpec into a clean <80-line YAML prompt."""
    lines = [
        f"# CONCEPT: {spec.concept_title.upper()} | SEED: {spec.seed}",
        "# FORMAT: Vertical video reel only (fixed)",
        "META:",
        '  duration: "under ten seconds"',
        '  styles: "handheld motion, drone shot, normal cinematic, rapid whip transitions, 2D vector flat, 3D motion graphics, kinetic typography, data visualization, mixed media collage, cel frame-by-frame, isometric, explainer, UI/UX product motion, logo brand sting, VFX, iOS-style sans short-word highlights"',
        f"  palette: {_q(spec.palette)}",
        "  restrictions:",
        '    - "ZERO close-up shots or close-up actions anywhere"',
        '    - "ZERO displayed numbers, captions, paragraphs, or unnecessary slides"',
        '    - "ZERO walking scenes, ZERO crowds, ZERO speaking or lip movement"',
        '    - "ZERO sparks, embers, fireflies, fire, light streaks, glowing edges, neon, clutter, or UI"',
        "SCRIPT:",
        f"  narrator: {_q(spec.narrator)}",
        "  lines:",
    ]
    for line in spec.script_lines:
        lines.append(f"    - {_q(line)}")
    lines.append("VISUAL_EXECUTION:")
    lines.append('  rule: "Fast viral transitions, one solo character per shot, wide or medium-wide framing only, crisp iOS-style short-word highlights"')
    for step in spec.steps:
        lines.extend([
            f"  {step.step_name}:",
            f"    perspective: {_q(step.perspective)}",
            f"    character: {_q(step.character)}",
            f"    action_direction: {_q(step.action_direction)} | highlight: {step.highlight_word.upper()}",
        ])
    lines.extend([
        "SFX:",
        f"  music: {_q(spec.music)}",
        f"  sound_effects: {_q(spec.sound_effects)}",
    ])
    return "\n".join(lines)


def _build_mock_event_spec(brief: str, palette: str | None = None, office_only: bool = False) -> EventReelSpec:
    seed = f"EVENT-{random.randint(1000, 9999)}-SNAP"
    role_a = "One young finance trainee seated at a wide sunlit desk (silent, focused)" if office_only else "One young media editor seated at a wide sunlit studio desk (silent, focused)"
    role_b = "One solo HR coordinator seated behind a wide modern conference table (silent, confident closed-mouth smile)"
    return EventReelSpec(
        concept_title="The Snap Hall",
        seed=seed,
        palette=palette or "Deep Midnight Indigo, Marigold Gold, Tangerine Orange, Coastal Teal, Crisp White, subtle Electric Purple",
        script_lines=[
            "Looking for a real career opening near you?",
            "Skill training and hiring teams are organising a dedicated job drive.",
            "Freshers and job seekers are welcome to register and take the next step.",
        ],
        steps=[
            EventReelStep(
                step_name="step_one_fast_handheld_desk",
                perspective="Fast handheld wide shot with brisk organic motion snapping smoothly left-to-right",
                character=role_a,
                action_direction="Talent snaps a crisp white portfolio folder smoothly left-to-right across the wide desk into a fast whip-cut",
                highlight_word="CAREER",
            ),
            EventReelStep(
                step_name="step_two_fast_drone_collage_isometric",
                perspective="Fast drone shot sweeping rapidly over sunlit modern buildings and calm coastal water, whip-cutting into wide isometric 3D motion",
                character="None",
                action_direction="Rapid transition through mixed-media collage, flat vector bars, clean data-viz bars, and frame-by-frame cel strokes",
                highlight_word="OPPORTUNITY",
            ),
            EventReelStep(
                step_name="step_three_fast_cinematic_coordinator",
                perspective="Brisk wide normal cinematic shot snapping smoothly right-to-left",
                character=role_b,
                action_direction="Coordinator sets a sleek marigold-gold folder smoothly downward onto the wide table beside a clean indigo brand sting emblem",
                highlight_word="WELCOME",
            ),
        ],
        sound_effects="Quick folder snap, fast air whoosh, crisp paper fold, soft table set",
    )


def generate_event_reel(
    provider: BaseLLMProvider,
    brief: str,
    palette: str | None = None,
    office_only: bool = False,
    no_map: bool = True,
) -> EventReelResult:
    """Generate a <10s 9:16 wide+drone commercial/event reel YAML prompt (<80 lines)."""
    if isinstance(provider, MockLLMProvider):
        spec = _build_mock_event_spec(brief, palette=palette, office_only=office_only)
    else:
        user_prompt = (
            f"Create a fresh, random <10s 9:16 wide+drone commercial reel spec for:\n"
            f"Brief: {brief}\n"
            f"Palette: {palette or 'Deep Midnight Indigo, Marigold Gold, Tangerine Orange, Coastal Teal, Crisp White, subtle Electric Purple'}\n"
            f"Office jobs only: {office_only}\n"
            f"Forbid map silhouettes: {no_map}\n"
            f"Strictly <80 lines when rendered, zero close-ups, zero walking, zero numbers."
        )
        spec = provider.generate_structured(
            system_prompt=EVENT_REEL_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            schema=EventReelSpec,
            temperature=0.9,
        )
    yaml_prompt = render_event_reel_yaml(spec)
    return EventReelResult(
        spec=spec,
        yaml_prompt=yaml_prompt,
        line_count=len(yaml_prompt.splitlines()),
    )
