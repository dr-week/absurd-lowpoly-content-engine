"""Danger.Labs WhatsApp Stealth Sales, Konkani-English Rules & Trendjacking Pipeline Registry."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

ServiceVertical = Literal[
    "video_editing",
    "branding",
    "web_uiux",
    "software_automation",
    "marketing",
]


class StealthReplyRequest(BaseModel):
    incoming_message: str = Field(..., min_length=1)
    service: ServiceVertical | None = None
    prospect_name: str | None = None
    language: Literal["english", "konkani_english", "social_rizz"] = "english"


class StealthReplyResponse(BaseModel):
    mechanism: str
    bubbles: list[str]
    word_counts: list[int]


class SocialDiagnoseRequest(BaseModel):
    situation: str = Field(..., min_length=3)
    platform: str = "Instagram"
    goal: str = "keep frame and re-engage"


class SocialOption(BaseModel):
    angle: Literal["playful_teasing", "direct_grounded", "low_friction_casual"]
    reply: str


class SocialDiagnoseResponse(BaseModel):
    social_read: str
    options: list[SocialOption] = Field(..., min_length=3, max_length=3)
    execution_rule: str


STEALTH_SALES_RULES: dict[str, object] = {
    "brand": "Danger.Labs",
    "founder": "Dishant Naik (Goa, India)",
    "constraints": [
        "1-2 short lines per bubble (under 22 words per bubble)",
        "Zero forward or back slashes anywhere",
        "Ask at most 1 simple question per turn",
        "Zero corporate fluff or banned sales phrases",
    ],
    "mechanisms": [
        "Peer Observation (praise something real first, then note 1 small bottleneck)",
        "Friction Question (ask how they currently handle a slow manual task)",
        "Casual Drop (mention a similar tool or fix recently built without pitching)",
        "Pull-Close (let them ask for scope/price before quoting)",
    ],
    "social_calibration_rules": [
        "Never over-explain a missed joke or double-text when left on seen",
        "Keep lines short, unbothered, and grounded (under 15 words)",
        "Use light frame-flipping or direct low-pressure invites instead of cheesy pickup lines",
    ],
    "konkani_english_rules": {
        "avoid_trailing_m": True,
        "examples": ["Kite krta?", "Kite zala kam?", "Kashe asa tumi?", "Hav boro asa", "Falya", "Thodo time lagtolo", "Khup workers lagtale"],
        "politeness": "Always include English greetings and polite words (Hi, Hello, Please, Thanks, Sure); switch to simple English for complex asks.",
    },
    "trendjacking_4_node_pipeline": [
        "Node 1: Signal Harvester & Velocity Filter",
        "Node 2: Niche Bridge & Angle Validator (halt if bridge_strength_score < 7)",
        "Node 3: High-Retention Script Architect (3s hook, <15w context, re-hook every 12-15s, loop ending)",
        "Node 4: Anti-Slop & Hook A/B Critic (ban AI clichés, <=18w spoken lines, 3 A/B hooks)",
    ],
    "logical_fallacies_8": [
        "Bandwagon Fallacy",
        "Appeal to Authority",
        "Survivorship Bias",
        "False Dichotomy",
        "Strawman Argument",
        "Slippery Slope",
        "Post Hoc / False Causation",
        "Sunk Cost Fallacy",
    ],
}


def _clean_bubble(text: str) -> str:
    return text.replace("/", " or ").replace("\\", " ").strip()


def build_stealth_reply(req: StealthReplyRequest) -> StealthReplyResponse:
    """Generate 1-2 ultra-short WhatsApp bubbles with zero slashes and one-question pacing."""
    msg = req.incoming_message.lower().strip()
    name_prefix = f" {req.prospect_name.strip()}" if req.prospect_name else ""

    if req.language == "social_rizz":
        if "seen" in msg or "ignore" in msg:
            bubbles = ["Do not double-text. Let the silence hold the frame."]
            mech = "frame_pullback"
        elif "direct" in msg or "coffee" in msg:
            bubbles = ["Bad opener, good intentions. Coffee sometime this week?"]
            mech = "direct_low_pressure_invite"
        else:
            bubbles = ["Haha just messing with you. How is your week going?"]
            mech = "casual_unbothered_reset"
    elif req.language == "konkani_english":
        if any(k in msg for k in ("hi", "hello", "hey", "kite")):
            bubbles = [f"Hi{name_prefix}! Kite krta? Sagle bare asa mare?"]
            mech = "konkani_warmup"
        elif any(k in msg for k in ("price", "rate", "cost", "quote")):
            bubbles = [
                "Sure, please details WhatsApp kor.",
                "Exact scope check krn sangta, thodo time lagtolo.",
            ]
            mech = "konkani_scope_check"
        else:
            bubbles = ["Got it, file check kr ani sang. Falya update dita."]
            mech = "konkani_checkin"
    elif any(k in msg for k in ("price", "rate", "cost", "how much", "quote")):
        bubbles = [
            "Pricing depends on exact scope so you never pay for extras you do not need.",
            "Quick question first, what is the main deliverable you want ready?",
        ]
        mech = "pull_close_scope_gate"
    elif any(k in msg for k in ("what do you do", "services", "help with my business")):
        bubbles = [
            "At Danger.Labs we handle video editing, branding, websites, marketing, and custom AI automation.",
            "Which one are you exploring right now?",
        ]
        mech = "outcome_overview_one_question"
    elif req.service == "video_editing":
        bubbles = [
            f"Hey{name_prefix}, saw your recent Reels and the topic is super solid.",
            "Are you editing these yourself right now, or do you have someone helping?",
        ]
        mech = "peer_observation_and_friction"
    elif req.service == "software_automation":
        bubbles = [
            f"Hi{name_prefix}, noticed you handle a lot of inquiries manually in DMs.",
            "What repetitive task is slowing you down the most right now?",
        ]
        mech = "friction_question"
    else:
        bubbles = [
            f"Hey{name_prefix}! Hope your week is going well.",
            "What are you looking to build or improve right now?",
        ]
        mech = "organic_inbound"

    cleaned = [_clean_bubble(b) for b in bubbles]
    return StealthReplyResponse(
        mechanism=mech,
        bubbles=cleaned,
        word_counts=[len(b.split()) for b in cleaned],
    )


def diagnose_social_reply(req: SocialDiagnoseRequest) -> SocialDiagnoseResponse:
    """Return Social Read + 3 calibrated angles + Execution Rule under 20 words each."""
    lower = req.situation.lower()
    if "seen" in lower or "ignore" in lower:
        social_read = "They read the message without investing. Chasing now lowers leverage; silence or an unbothered reset preserves frame."
        options = [
            SocialOption(angle="playful_teasing", reply="Okay, keep your secrets then."),
            SocialOption(angle="direct_grounded", reply="Bad opener, good intentions. Coffee sometime this week?"),
            SocialOption(angle="low_friction_casual", reply="Fair enough, carry on."),
        ]
        execution_rule = "Send at most one line only if you want a final reset; otherwise leave it on seen and do not double-text."
    else:
        social_read = "Conversation is open with neutral momentum. Match their investment (1:1 rule) and avoid over-explaining."
        options = [
            SocialOption(angle="playful_teasing", reply="Funny how you only reply when you are confused."),
            SocialOption(angle="direct_grounded", reply="Thought you seemed cool and wanted to say hi. How is your week going?"),
            SocialOption(angle="low_friction_casual", reply="Haha just messing with you. How is your day going?"),
        ]
        execution_rule = "Wait for their reply before escalating; if they give a short dry answer, mirror their brevity."
    return SocialDiagnoseResponse(
        social_read=social_read,
        options=options,
        execution_rule=execution_rule,
    )
