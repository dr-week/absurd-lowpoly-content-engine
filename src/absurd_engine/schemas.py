"""Strict Pydantic v2 schemas for ideas, storyboards, video prompts, trends, and episodes."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field, field_validator


_PROFANITY_RE = re.compile(r"\b(?:fuck(?:ing)?|shit|bitch|bastard|asshole|bullshit|damn)\b", re.IGNORECASE)


def _beep_profanity(line: str) -> str:
    return _PROFANITY_RE.sub("[BEEP]", line)

VisualStyle = Literal[
    "ps1-1998",
    "gta6-vice",
    "hybrid-1998-gta6",
    "cctv-dashcam",
    "claymation-stopmo",
    "retro-80s-concept",
    "isometric-diorama",
    "vhs-found-footage",
    "noir-monochrome",
    "lugan-3d-skit",
    "stylized-2d-anime",
    "mixed-2d-realworld",
    "mixed-2d-3d-collage",
    "paper-cutout-stopmo",
    "concept-art-gouache",
    "ink-wash-blueprint",
]


class TrendItem(BaseModel):
    """A fresh Indian news or trending hook fetched from RSS."""

    title: str
    source: str
    published: str = ""
    url: str = ""


class IdeaRequest(BaseModel):
    """Inputs for generating one or more surreal Indian PS1 premises."""

    seed_topic: str | None = Field(
        default=None,
        description="Optional mundane moment, Indian setting, or news/trending hook to anchor the premise.",
    )
    setting_hint: str | None = Field(
        default=None,
        description="Optional location hint (e.g., 'Metro platform', 'Chai tapri', 'SBI lunch break').",
    )
    news_hook: str | None = Field(
        default=None,
        description="Optional recent news or trending internet hook to twist into surreal logic.",
    )
    mechanic: str | None = Field(
        default=None,
        description="Optional PS1 broken-physics mechanic key (e.g., 'draw_distance_fog', 'scale_glitch').",
    )
    avoid_titles: list[str] = Field(
        default_factory=list,
        description="Past episode titles to avoid repeating.",
    )
    count: int = Field(default=1, ge=1, le=5)


class PremiseIdea(BaseModel):
    """A surreal, anti-cliché premise anchored in a mundane Indian moment."""

    title: str = Field(..., min_length=3, max_length=80, description="Punchy Hinglish/English title.")
    mechanic: str = Field(
        default="gravity_debit",
        description="Broken-physics PS1 mechanic key driving the absurd twist.",
    )
    mundane_anchor: str = Field(
        ...,
        description="The ordinary Indian setting, everyday moment, or news/trending hook.",
    )
    broken_logic_pivot: str = Field(
        ...,
        description="The disorienting cause-and-effect break or physical absurdity.",
    )
    deadpan_payoff: str = Field(
        ...,
        description="The unexpected visual punchline delivered deadpan.",
    )
    protagonist: str = Field(
        ...,
        description="Concise character description (clothes, posture, silhouette).",
    )
    key_props: list[str] = Field(
        default_factory=list,
        min_length=1,
        max_length=5,
        description="Iconic props needed across the 6 beats.",
    )
    tone_tags: list[str] = Field(
        default_factory=lambda: ["deadpan", "surreal", "ps1-1998"],
    )


class IdeaBatch(BaseModel):
    ideas: list[PremiseIdea] = Field(..., min_length=1)


class StoryboardFrame(BaseModel):
    """Single panel inside the 6-frame 3x2 storyboard grid."""

    frame_number: int = Field(..., ge=1, le=6)
    position: Literal[
        "Top Left",
        "Top Center",
        "Top Right",
        "Bottom Left",
        "Bottom Center",
        "Bottom Right",
    ]
    camera_framing: str = Field(
        ...,
        description="Framing & camera angle (e.g. 'Wide static shot', 'Close-up').",
    )
    visual_description: str = Field(
        ...,
        min_length=15,
        description="Concrete scene, character pose, props, and visual absurdity (no repeated global style words).",
    )
    hinglish_caption: str = Field(
        ...,
        min_length=2,
        max_length=70,
        description="Short, punchy retro pixel-font Hinglish caption under this panel.",
    )


class StoryboardSpec(BaseModel):
    """Structured 6-frame 3x2 storyboard specification."""

    title: str = Field(..., min_length=3, max_length=80)
    visual_style: VisualStyle = "ps1-1998"
    frames: list[StoryboardFrame] = Field(..., min_length=6, max_length=6)

    @field_validator("frames")
    @classmethod
    def validate_frame_order(cls, frames: list[StoryboardFrame]) -> list[StoryboardFrame]:
        numbers = [f.frame_number for f in frames]
        if numbers != [1, 2, 3, 4, 5, 6]:
            raise ValueError(f"Frames must be numbered 1 through 6 in order, got {numbers}")
        return frames


class StoryboardResult(BaseModel):
    spec: StoryboardSpec
    rendered_prompt: str


class VideoShot(BaseModel):
    """Single timed beat inside the 6-shot vertical video prompt."""

    shot_number: int = Field(..., ge=1, le=6)
    time_window: str = Field(..., description="Exact beat window, e.g. '0:00–0:03'.")
    transition: str = Field(
        default="",
        description="Cut style (e.g. 'Hard cut to', 'Sudden whip-pan to').",
    )
    visual_action: str = Field(
        ...,
        min_length=15,
        description="Camera framing, jerky movement, and visual gag (no repeated global style words).",
    )
    retro_sfx: str = Field(
        ...,
        min_length=3,
        description="Specific retro 1998 PS1/N64 sound effect.",
    )
    hindi_dialogue: str = Field(
        ...,
        min_length=2,
        max_length=80,
        description="Ultra-short spoken Hindi line fitting 3–4s.",
    )
    speaker: str = Field(
        default="PROTAGONIST",
        description="Explicit speaker label (e.g. PROTAGONIST, NPC-1: CHAIWALA, NPC-2: BYSTANDER, ENTITY: PA SPEAKER, NARRATOR (V.O.)).",
    )
    voice_direction: str = Field(
        default="natural conversational tone, on-screen lip-sync",
        description="Voice texture, delivery, and eyeline/lip-sync direction.",
    )


class VideoScriptSpec(BaseModel):
    """Structured 6-shot vertical video specification."""

    title: str = Field(..., min_length=3, max_length=80)
    visual_style: VisualStyle = "ps1-1998"
    narrator_voice: str = Field(
        default="Deadpan, serious Indian male narrator speaking ultra-short Hindi lines",
    )
    shots: list[VideoShot] = Field(..., min_length=6, max_length=6)

    @field_validator("shots")
    @classmethod
    def validate_shot_order(cls, shots: list[VideoShot]) -> list[VideoShot]:
        numbers = [s.shot_number for s in shots]
        if numbers != [1, 2, 3, 4, 5, 6]:
            raise ValueError(f"Shots must be numbered 1 through 6 in order, got {numbers}")
        return shots


class VideoResult(BaseModel):
    spec: VideoScriptSpec
    rendered_prompt: str


class FusedEpisodeDraft(BaseModel):
    """Single-shot structured output combining premise, 6-frame storyboard, and 6-shot video script."""

    idea: PremiseIdea
    storyboard: StoryboardSpec
    video: VideoScriptSpec


class LintIssue(BaseModel):
    severity: Literal["error", "warning"]
    code: str
    message: str
    location: str | None = None


class LintReport(BaseModel):
    passed: bool
    score: int = Field(..., ge=0, le=100)
    issues: list[LintIssue] = Field(default_factory=list)


class EpisodeBundle(BaseModel):
    """Complete generated package ready for copy-paste, export, or future UI consumption."""

    episode_id: str = Field(default_factory=lambda: uuid4().hex[:10])
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    provider: str
    model: str
    mode: Literal["fused", "modular"] = "fused"
    repaired: bool = False
    idea: PremiseIdea
    storyboard: StoryboardResult
    video: VideoResult
    lint: LintReport


class EpisodeSummary(BaseModel):
    """Lightweight row returned from SQLite episode history."""

    episode_id: str
    created_at: str
    title: str
    mechanic: str
    provider: str
    model: str
    mode: str
    lint_score: int
    lint_passed: bool


class EpisodeGenerateRequest(BaseModel):
    seed_topic: str | None = None
    setting_hint: str | None = None
    news_hook: str | None = None
    mechanic: str | None = None
    visual_style: VisualStyle = "ps1-1998"
    mode: Literal["fused", "modular"] = "fused"
    auto_repair: bool = True
    save_to_db: bool = True
    export: bool = False


class BatchGenerateRequest(BaseModel):
    count: int = Field(default=3, ge=1, le=10)
    from_trends: bool = True
    seed_topics: list[str] = Field(default_factory=list)
    visual_style: VisualStyle = "ps1-1998"
    mode: Literal["fused", "modular"] = "fused"
    auto_repair: bool = True
    save_to_db: bool = True
    export: bool = False


class AnimeReelKeywordUI(BaseModel):
    keyword: str = Field(..., min_length=1, max_length=32)
    animation: str = Field(..., min_length=1, max_length=64)


class AnimeReelScene(BaseModel):
    time: str
    script_mode: Literal["narration_hook", "character_self_talk", "narration_commentary", "character_dialogue_punchline"]
    spoken_line: str
    active_character: Literal["character_a_only", "character_b_only"]
    camera: str
    visual: str
    pov_constant_ui: str
    keyword_ui: AnimeReelKeywordUI | None = None

    @field_validator("spoken_line")
    @classmethod
    def mask_spoken_profanity(cls, value: str) -> str:
        return _beep_profanity(value)

    @field_validator("spoken_line", "visual", "pov_constant_ui", "keyword_ui")
    @classmethod
    def forbid_onscreen_numbers(cls, v: object) -> object:
        text = str(v) if v is not None else ""
        if re.search(r"\d", text):
            raise ValueError(f"Numeric digits forbidden in reel prompt field: {text}")
        return v


class AnimeReelSpec(BaseModel):
    delivery_mode: str = "narration_hook -> character_self_talk -> character_dialogue_punchline"
    motion_treatment: str = "Kinetic Typography"
    story_logic: str
    style: str = "2D coloured anime characters in real handheld studio footage; fast whip transitions"
    constant_pov_line: str
    character_a: str
    character_b: str
    voice: str
    music: str
    ambience_sfx: str
    scenes: list[AnimeReelScene] = Field(..., min_length=3, max_length=3)

    @field_validator("scenes")
    @classmethod
    def validate_beat_rules(cls, scenes: list[AnimeReelScene]) -> list[AnimeReelScene]:
        if scenes[0].keyword_ui is not None:
            raise ValueError("Beat 1 must have zero keyword overlays (keyword_ui=None).")
        total_words = sum(len(s.spoken_line.split()) for s in scenes)
        if total_words > 20:
            raise ValueError(f"Spoken script exceeds the paced 10s budget ({total_words} words > 20).")
        for scene in scenes:
            bounds = re.fullmatch(r"(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)s", scene.time)
            if bounds:
                seconds = float(bounds.group(2)) - float(bounds.group(1))
                word_limit = int(seconds * 2.3)
                if len(scene.spoken_line.split()) > word_limit:
                    raise ValueError(f"Scene {scene.time} exceeds its {word_limit}-word spoken limit.")
        return scenes


class AnimeReelRequest(BaseModel):
    topic: str = Field(..., min_length=3)
    pov_line: str | None = None
    locked_character_a: str | None = None
    locked_character_b: str | None = None
    save_to_db: bool = True


class AnimeReelResult(BaseModel):
    reel_id: str | None = None
    created_at: str | None = None
    topic: str = ""
    spec: AnimeReelSpec
    yaml_prompt: str
    line_count: int
    viral_score: int = 0
    surprise_factor: int = 0
    curiosity_score: int = 0
    voiceover_srt: str = ""


class ReelMetricsRequest(BaseModel):
    views: int = Field(default=0, ge=0)
    saves: int = Field(default=0, ge=0)
    ctr_percent: float = Field(default=0.0, ge=0.0)
    cpa: float = Field(default=0.0, ge=0.0)


class ReelMetricsRecord(ReelMetricsRequest):
    reel_id: str
    recorded_at: str


class ProductionBundleResponse(BaseModel):
    reel_id: str
    topic: str
    yaml_prompt: str
    voiceover_srt: str
    character_lock: dict[str, str]
    sfx_checklist: list[str]


class AnimeReelABResponse(BaseModel):
    topic: str
    winner_index: int
    variants: list[AnimeReelResult] = Field(..., min_length=3, max_length=3)


class AnimeReelSummary(BaseModel):
    reel_id: str
    created_at: str
    topic: str
    constant_pov_line: str
    character_a: str
    character_b: str
    story_logic: str
    line_count: int


class EventReelStep(BaseModel):
    step_name: str
    perspective: str
    character: str
    action_direction: str
    highlight_word: str

    @field_validator("action_direction", "highlight_word")
    @classmethod
    def forbid_numbers(cls, v: str) -> str:
        if re.search(r"\d", v):
            raise ValueError(f"Numbers forbidden in visual/highlight field: {v}")
        return v


class EventReelSpec(BaseModel):
    concept_title: str
    seed: str
    palette: str = "Deep Midnight Indigo, Marigold Gold, Tangerine Orange, Coastal Teal, Crisp White, subtle Electric Purple"
    narrator: str = "Off-screen Indian female voice, warm, clear, steady pace"
    script_lines: list[str] = Field(..., min_length=3, max_length=3)
    steps: list[EventReelStep] = Field(..., min_length=3, max_length=3)
    music: str = "Simple, minimal warm modern beat at low volume"
    sound_effects: str

    @field_validator("script_lines")
    @classmethod
    def check_script_budget(cls, lines: list[str]) -> list[str]:
        for line in lines:
            if re.search(r"\d", line):
                raise ValueError(f"Numbers forbidden in spoken script: {line}")
        if sum(len(l.split()) for l in lines) > 32:
            raise ValueError("Spoken script exceeds 10-second pacing budget.")
        return lines


class EventReelRequest(BaseModel):
    brief: str = Field(..., min_length=5)
    palette: str | None = None
    office_only: bool = False
    no_map: bool = True


class EventReelResult(BaseModel):
    spec: EventReelSpec
    yaml_prompt: str
    line_count: int


class PosterRequest(BaseModel):
    title: str = Field(..., min_length=2)
    subtitle: str = ""
    hosts: str = ""
    date_line: str = ""
    time_line: str = ""
    venue_line: str = ""
    phone_number: str | None = None
    icon_only_contact: bool = True
    theme: str = "luxury gold and royal navy baroque"


class PosterResult(BaseModel):
    prompt: str
    aspect_ratio: str = "9:16"


class PosterStoryboardRequest(BaseModel):
    couple_names: str = Field(..., min_length=3)
    monogram_letters: str = "M & A"
    invocation: str = "|| श्री गणेशाय नमः ||"
    parents_lines: list[str] = Field(default_factory=list)
    hosts_lines: list[str] = Field(default_factory=list)
    haldi_line: str = ""
    wedding_line: str = ""
    reception_line: str = ""
    venue_line: str = ""
    contact_line: str = ""
    style_preset: str = "80% watercolor + 20% realistic lighting, Raja-Maharaja pastel-jewel palette"


class PosterStoryboardFrame(BaseModel):
    frame_number: int
    title: str
    prompt: str


class PosterStoryboardResult(BaseModel):
    frames: list[PosterStoryboardFrame] = Field(..., min_length=4, max_length=4)


class AlgorithmSignals(BaseModel):
    views_hook: str
    likes_relevance: str
    comments_trigger: str
    shares_relatability: str
    saves_value: str
    follows_cta: str


class RetentionEscalationBeat(BaseModel):
    beat_tag: str = "[STRENGTHEN]"
    surprise_reveal: str
    question_trigger: str
    bridge: str


class RetentionScriptSpec(BaseModel):
    topic: str
    format: str = "60-second Vertical Short"
    hook_type: Literal["curiosity", "rage_bait"] = "curiosity"
    curiosity_hook_visual: str
    curiosity_hook_line: str
    cognitive_disruption: str
    escalation_beats: list[RetentionEscalationBeat] = Field(..., min_length=3, max_length=4)
    climax_loop_closure: str
    comment_trigger_ending: str
    algorithm_signals: AlgorithmSignals | None = None


class RetentionScriptRequest(BaseModel):
    topic: str = Field(..., min_length=3)
    format: str = "60-second Vertical Short"
    hook_type: Literal["curiosity", "rage_bait", "auto"] = "auto"


class KeywordScriptRequest(BaseModel):
    query: str = Field(..., min_length=1)
    duration_seconds: int | None = Field(default=None, ge=3, le=180)
    tone: str = "deadpan conversational"
    hook_type: Literal["curiosity", "rage_bait", "auto"] = "auto"


class KeywordScriptBeat(BaseModel):
    beat_number: int
    beat_tag: str = ""
    time_window: str
    spoken_line: str
    word_count: int

    @field_validator("spoken_line")
    @classmethod
    def mask_spoken_profanity(cls, value: str) -> str:
        return _beep_profanity(value)


class KeywordScriptResult(BaseModel):
    keyword: str
    hook_type: Literal["curiosity", "rage_bait"] = "curiosity"
    target_duration_seconds: int
    estimated_duration_seconds: float
    total_words: int
    beats: list[KeywordScriptBeat]
    algorithm_signals: AlgorithmSignals | None = None
    full_script: str
