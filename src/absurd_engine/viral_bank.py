"""Curated Viral Hook + Joke + Meme Bank & Client Education Topics."""

from __future__ import annotations

import random
from typing import Literal

from pydantic import BaseModel

ViralCategory = Literal[
    "relatable_habits",
    "parody_archetypes",
    "business_blind_spots",
    "impending_pain",
]


class ViralTopicSeed(BaseModel):
    category: ViralCategory
    topic: str
    pov_line: str
    meme_cue: str


VIRAL_TOPIC_BANK: list[ViralTopicSeed] = [
    # ── Relatable Habits & Cognitive Dissonance ──
    ViralTopicSeed(
        category="relatable_habits",
        topic="POV: You film from an overhead ceiling angle looking like a security camera catching yourself eating snacks over the kitchen sink at midnight",
        pov_line="POV: caught by my own kitchen security angle",
        meme_cue="Raccoon Caught Eating Trash",
    ),
    ViralTopicSeed(
        category="relatable_habits",
        topic="Before-and-After of cleaning your room in ten minutes where everything is shoved aggressively inside one closet",
        pov_line="POV: spotless room with a cursed closet",
        meme_cue="Homer Simpson Back Fat Clips",
    ),
    ViralTopicSeed(
        category="relatable_habits",
        topic="Trying to assemble flat-pack furniture with leftover screws and a shelf leaning like the Tower of Pisa",
        pov_line="POV: ignoring the assembly manual",
        meme_cue="Bob the Builder Can We Fix It No",
    ),
    ViralTopicSeed(
        category="relatable_habits",
        topic="POV: You pretend you understood a jargon-heavy meeting while nodding slowly with zero clue what synergizing bandwidth means",
        pov_line="POV: nodding through corporate buzzwords",
        meme_cue="Confused Black Guy Question Marks",
    ),
    ViralTopicSeed(
        category="relatable_habits",
        topic="Telling yourself I will just check my phone before sleeping and suddenly knowing the entire lore of a random feud",
        pov_line="POV: quick phone check before sleep",
        meme_cue="Surprised Pikachu",
    ),
    ViralTopicSeed(
        category="relatable_habits",
        topic="POV: You try to take a casual candid photo by taking dozens of shots at slightly different angles just to look effortless",
        pov_line="POV: faking an effortless candid shot",
        meme_cue="Spider-Man Pointing",
    ),
    ViralTopicSeed(
        category="relatable_habits",
        topic="POV: You turn down the car music to see better while parking as if lower volume unlocks night vision",
        pov_line="POV: turning down music to see better",
        meme_cue="Galaxy Brain",
    ),
    ViralTopicSeed(
        category="relatable_habits",
        topic="Opening the fridge repeatedly expecting new food to spawn while lowering standards every trip",
        pov_line="POV: checking the fridge for new snacks",
        meme_cue="John Travolta Confused",
    ),
    # ── Parody Meme Archetypes ──
    ViralTopicSeed(
        category="parody_archetypes",
        topic="If Gym Bro treated every minor inconvenience like leg day demanding a spotter just to lift a heavy backpack off the floor",
        pov_line="POV: gym bro lifts a heavy backpack",
        meme_cue="Buff Doge",
    ),
    ViralTopicSeed(
        category="parody_archetypes",
        topic="If Late Night Philosopher ordered street food debating the moral geometry of a samosa while standing at the stall",
        pov_line="POV: late night samosa philosophy",
        meme_cue="Philosoraptor",
    ),
    ViralTopicSeed(
        category="parody_archetypes",
        topic="If Paranoid Battery Percentage wrote a diary panicking at half charge like the phone is about to flatline in a desert",
        pov_line="POV: phone battery panic at half charge",
        meme_cue="Sweating Jordan Peele",
    ),
    ViralTopicSeed(
        category="parody_archetypes",
        topic="If Overzealous Fitness Watch judged your Sunday sighing heavily after you sit on the sofa eating snacks",
        pov_line="POV: fitness watch judges my Sunday",
        meme_cue="Disappointed Cricket Fan",
    ),
    ViralTopicSeed(
        category="parody_archetypes",
        topic="POV: Dramatic Elevator DJ plays hold music inside your head looping smooth jazz while you stand silently in a crowded lift",
        pov_line="POV: elevator jazz in dead silence",
        meme_cue="Mr. Bean Awkward Stare",
    ),
    ViralTopicSeed(
        category="parody_archetypes",
        topic="The Weekend Mechanic Bro tearing apart the entire dashboard for a loose coin while calling it weight reduction",
        pov_line="POV: weekend mechanic fixes a tiny rattle",
        meme_cue="Sweating Jordan Peele",
    ),
    ViralTopicSeed(
        category="parody_archetypes",
        topic="POV: Captain Autoplay hijacks your night slamming a giant next episode button while you beg for sleep",
        pov_line="POV: autoplay hijacks my sleep",
        meme_cue="Chaotic Gremlin",
    ),
    ViralTopicSeed(
        category="parody_archetypes",
        topic="If Sir Ctrl Z followed you through life trying to undo a spilled bowl of noodles and a bad haircut",
        pov_line="POV: trying to undo real life mistakes",
        meme_cue="Wizard Undo Panic",
    ),
    # ── Business Blind Spots (B2B / Danger.Labs Outreach) ──
    ViralTopicSeed(
        category="business_blind_spots",
        topic="POV: Captain Unupdated Menu scares hungry customers away with a dusty skeleton waiter holding a laminated price list for a vanished dish",
        pov_line="POV: ordering a dish that vanished years ago",
        meme_cue="Skeleton Waiting",
    ),
    ViralTopicSeed(
        category="business_blind_spots",
        topic="POV: Sir Untracked Ad Spend guesses which post brought sales by throwing darts blindfolded at a spinning wheel",
        pov_line="POV: guessing which post drove sales",
        meme_cue="Blindfolded Guess",
    ),
    ViralTopicSeed(
        category="business_blind_spots",
        topic="POV: Sir Slow DM Reply lets warm buyers cool down while taking forever to type price after a customer asks for details",
        pov_line="POV: replying way too late to a hot DM",
        meme_cue="Zootopia Sloth",
    ),
    ViralTopicSeed(
        category="business_blind_spots",
        topic="If Lady Confusing WhatsApp Menu lost orders at checkout tying eight cables into a knot when a buyer asks how to pay",
        pov_line="POV: confusing checkout loses the buyer",
        meme_cue="Tangled Octopus",
    ),
    ViralTopicSeed(
        category="business_blind_spots",
        topic="POV: General Ignored Comment Section sleeps on a gold chest while interested buyers keep asking for price underneath a Reel",
        pov_line="POV: ignoring buyers in the comments",
        meme_cue="Sleeping Guard",
    ),
    ViralTopicSeed(
        category="business_blind_spots",
        topic="If Countess Inconsistent Branding changed colors every week until nobody recognizes the brand",
        pov_line="POV: changing brand colors every week",
        meme_cue="Shape-Shifter Chameleon",
    ),
    # ── Impending Pain / High-Tension Moments ──
    ViralTopicSeed(
        category="impending_pain",
        topic="If Baroness Expired Domain lets the website renew tomorrow while balancing beside a ticking DNS bomb",
        pov_line="POV: letting the domain expire tomorrow",
        meme_cue="Calm Before Disaster",
    ),
    ViralTopicSeed(
        category="impending_pain",
        topic="POV: Professor Zero Contract Scope starts work on a handshake next to a cracking glass jar labeled unlimited revisions",
        pov_line="POV: working without a signed scope",
        meme_cue="This Is Fine",
    ),
    ViralTopicSeed(
        category="impending_pain",
        topic="POV: General Manual Spreadsheet tracks leads by hand as a giant pile of missed follow-ups slides off the desk edge",
        pov_line="POV: tracking every lead in a messy sheet",
        meme_cue="Panic Typing",
    ),
    ViralTopicSeed(
        category="impending_pain",
        topic="If Lord Broken Checkout Button never tests the mobile link while angry shoppers tap a frozen screen",
        pov_line="POV: never testing the mobile checkout link",
        meme_cue="Oblivious Smug",
    ),
    ViralTopicSeed(
        category="business_blind_spots",
        topic="POV: Recording a voiceover on a noisy ceiling-fan laptop mic before ElevenLabs turns it into studio narration",
        pov_line="POV: rough mic audio meets studio dubbing",
        meme_cue="Glow Up Transformation",
    ),
    ViralTopicSeed(
        category="business_blind_spots",
        topic="If Agency Founder pitched five different services at once giving the client instant decision fatigue",
        pov_line="POV: pitching five services in one breath",
        meme_cue="Confused Math Lady",
    ),
]


DANGER_LABS_GROWTH_PLAYBOOK: dict[str, list[str]] = {
    "elevenlabs_audio_workflow": [
        "Voice Cleanup: Record rough audio on a phone or laptop mic and run through ElevenLabs Speech-to-Speech (Voice Changer) for studio-grade narration.",
        "Multi-Language Dubbing Add-On: Offer English, Hindi, Konkani, and regional-language reel dubbing as an upsell for local & D2C clients.",
    ],
    "lead_generation_engine": [
        "Outbound Pipeline: Weekly target list (local Goa businesses, D2C brands, creators) with daily WhatsApp, Instagram DM, or email outreach.",
        "Inbound Proof Content: Short-form reels showing before-and-after edits, branding breakdowns, or automation demos instead of static service ads.",
    ],
    "proof_and_offer_packaging": [
        "Central Portfolio Link: Single fast landing page or Notion/GitHub showcase with concrete case studies (problem, deliverable, result).",
        "Narrower Entry Offers: Lead with fixed-price starter packages to avoid decision fatigue, then bridge into recurring monthly retainers.",
    ],
    "sales_and_delivery_ops": [
        "Lead Tracker (CRM): Track every prospect, last contact date, and next follow-up so warm leads never drop off.",
        "Standardized Onboarding: Reusable proposal template, clear revision limits, and fixed deposit terms.",
    ],
}


CLIENT_EDUCATION_PILLARS: dict[str, list[str]] = {
    "social_media": [
        "Algorithm Warm-Up Periods: Platforms need consistent posting to categorize an account and match content to buyers.",
        "Vanity Metrics vs. Buyer Intent: Saves, shares, profile visits, and DMs indicate purchasing interest over raw views.",
        "Content Testing Loops: Early posts are market research for hooks and formats; low initial reach is data, not failure.",
        "Brand Recall Frequency: Prospects need multiple touchpoints before trusting a brand enough to buy.",
    ],
    "marketing": [
        "Awareness-to-Purchase Timeline: Cold audiences move through awareness, consideration, and conversion stages.",
        "Ad Account Learning Phases: Paid platforms need uninterrupted testing windows and conversion volume to optimize.",
        "Offer-Market Fit Over Creative Magic: Ads amplify an existing offer; weak pricing or landing pages stall conversion.",
        "Attribution Lag: Customers often see an ad, research later, and convert weeks after the first touchpoint.",
    ],
    "sales": [
        "Marketing Generates Leads; Sales Closes Them: Slow response times or weak follow-up scripts kill warm pipeline.",
        "Speed-to-Lead Mechanics: Fast inbound follow-up dramatically increases conversion rates.",
        "Follow-Up Persistence: Most B2B and high-ticket deals require multiple follow-ups after initial contact.",
        "Lead Qualification vs. Volume: Fewer high-intent leads outperform hundreds of unqualified inquiries.",
    ],
    "ai_automation": [
        "Augmentation, Not Autopilot: AI accelerates research and drafting, while human strategy protects brand trust.",
        "Garbage In, Garbage Out: AI outputs depend on clean CRM data, brand guidelines, and structured SOPs.",
        "System Calibration Time: Automated sequences and agents require ongoing prompt tuning and edge-case fixes.",
        "Compliance and Guardrails: Unsupervised AI agents need strict boundaries before going live.",
    ],
}


def pick_random_viral_topic(
    category: ViralCategory | None = None,
    avoid_topics: list[str] | None = None,
) -> ViralTopicSeed:
    """Pick a random viral topic from the curated bank, avoiding recently used topics."""
    pool = [t for t in VIRAL_TOPIC_BANK if category is None or t.category == category]
    avoid = {a.strip().lower() for a in (avoid_topics or []) if a.strip()}
    fresh = [t for t in pool if t.topic.lower() not in avoid]
    candidates = fresh or pool
    return random.choice(candidates)


MOTION_GRAPHICS_TAXONOMY: dict[str, object] = {
    "by_visual_technique": [
        {
            "type": "2D Vector / Flat",
            "visual_style": "Clean geometric shapes, flat colors, smooth keyframe interpolation",
            "best_use_cases": "SaaS explainers, corporate training, web icons",
            "common_tools": ["After Effects", "Illustrator", "Rive"],
        },
        {
            "type": "3D Motion Graphics",
            "visual_style": "Realistic or stylized depth, lighting, physics, and camera movement",
            "best_use_cases": "Product renders, luxury ads, tech keynotes",
            "common_tools": ["Blender", "Cinema 4D", "Houdini"],
        },
        {
            "type": "Kinetic Typography",
            "visual_style": "Animated text timed to voiceover, music, or sound effects",
            "best_use_cases": "Lyric videos, social reels, quote ads, titles",
            "common_tools": ["After Effects", "Premiere Pro"],
        },
        {
            "type": "Data Visualization",
            "visual_style": "Animated charts, maps, counters, and dynamic graphs",
            "best_use_cases": "Financial reports, journalism, pitch decks",
            "common_tools": ["After Effects", "Cavalry", "Flourish"],
        },
        {
            "type": "Mixed Media / Collage",
            "visual_style": "Live-action footage combined with 2D cutouts, paper textures, or doodles",
            "best_use_cases": "Music videos, youth-focused ads, editorial pieces",
            "common_tools": ["After Effects", "Photoshop"],
        },
        {
            "type": "Cel / Frame-by-Frame",
            "visual_style": "Hand-drawn animations layered over standard motion design",
            "best_use_cases": "High-end brand films, stylized transitions, FX accents",
            "common_tools": ["Animate", "Procreate Dreams", "RoughAnimator"],
        },
        {
            "type": "Isometric",
            "visual_style": "2D illustrations angled to simulate 3D depth without perspective distortion",
            "best_use_cases": "Technical architecture, logistics, fintech explainers",
            "common_tools": ["Illustrator", "After Effects"],
        },
    ],
    "by_functional_purpose": [
        {"type": "Explainer Videos", "purpose": "Break down complex products, services, or workflows into 60-90 second narratives."},
        {"type": "UI/UX & Product Motion", "purpose": "Showcase app interfaces, micro-interactions, and screen transitions for demos or prototypes."},
        {"type": "Logo & Brand Stings", "purpose": "Short 2-5 second animated brand marks used as intros, outros, and bumpers."},
        {"type": "Broadcast & Title Sequences", "purpose": "Lower thirds, news tickers, sports scorebugs, and film/TV opening credits."},
        {"type": "Social Media & Ad Creatives", "purpose": "High-retention vertical (9:16) or square loops built for rapid hooks and silent autoplay."},
    ],
}


DESIGN_SYSTEM_PRESETS: dict[str, object] = {
    "safe_zone_9_16": {
        "resolution": "1080x1920",
        "vertical_safe_band": "middle 60-65% (Y: 420px to 1450px)",
        "easing_curve": "cubic-bezier(0.16, 1, 0.3, 1)",
        "max_words_per_beat": "2-5 words",
        "min_hold_seconds": 1.4,
    },
    "palettes": {
        "editorial_daylight": {
            "canvas": ["#F7F4EF", "#E8E0D5"],
            "text": "#161618",
            "accent_cta": "#E85D2A",
            "trim": "#D4A359",
        },
        "goan_architecture": {
            "canvas": ["#FAF6F0", "#EADBC8"],
            "text": "#1A1817",
            "primary_pop": ["#F4B41A", "#D94E28"],
            "accent": "#1B9AAA",
        },
        "ravindra_bhavan_runway": {
            "canvas": ["#FAF7F2", "#3FA9F5"],
            "text": "#141416",
            "primary_pop": ["#E62E2D", "#C86442"],
        },
        "goan_diorama_hero": {
            "canvas": ["#FAF7F2", "#FFC800"],
            "text": "#141416",
            "accent_cta": "#E85D2A",
            "pattern_accent": "#1B9AAA",
        },
    },
}
