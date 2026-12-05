"""Module: Any-Keyword & Custom-Duration Script Generator (2.3 words/sec pacing)."""

from __future__ import annotations

import os
import random
import re
from functools import lru_cache

from absurd_engine.llm.base import BaseLLMProvider
from absurd_engine.llm.mock import MockLLMProvider
from absurd_engine.mechanics import pick_mechanic
from absurd_engine.research_grounding import synthesize_research_brief
from absurd_engine.schemas import (
    KeywordScriptBeat,
    KeywordScriptRequest,
    KeywordScriptResult,
)

WORDS_PER_SECOND = 2.3
_TIME_RE = re.compile(r"\b(\d{1,3})\s*(?:s|sec|secs|second|seconds)\b", re.IGNORECASE)

_CHAR_A_POOL = (
    "2D anime founder in navy hoodie, round glasses, iced coffee",
    "2D anime ops lead in crisp white shirt, lanyard, cracked phone",
    "1998 PS1 low-poly shopkeeper in mustard vest, tiny clipboard",
    "2D anime intern in oversized denim jacket, dual-screen tablet",
    "1998 N64 low-poly strategist in charcoal blazer, brass ruler",
)

_CHAR_B_POOL = (
    "3D pufferfish mascot inflating nervously with a tiny red stamp",
    "2D anime Shiba Inu clerk wearing a paper visor and holding a whistle",
    "3D shoebill stork in a tiny tie staring deadpan at a blinking monitor",
    "3D capybara auditor calmly balancing a wobbling tower of sticky notes",
    "3D fennec fox with oversized radar ears clutching a tangled cable",
    "3D mantis shrimp wearing tiny boxing gloves beside a checkout button",
)

_MOTION_STYLES = (
    "Mixed Media / Collage",
    "Kinetic Typography",
    "3D Motion Graphics",
    "2D Vector / Flat",
    "UI/UX Motion",
)


def parse_keyword_and_duration(query: str, explicit_seconds: int | None = None) -> tuple[str, int]:
    """Extract clean keyword and target duration in seconds from any user query."""
    duration = explicit_seconds
    cleaned = query.strip()
    match = _TIME_RE.search(cleaned)
    if match:
        if duration is None:
            duration = max(3, min(180, int(match.group(1))))
        cleaned = _TIME_RE.sub("", cleaned).strip(" -,:;")
    cleaned = re.sub(
        r"^(need\s+a\s+script\s+for|script\s+for|make\s+a\s+script\s+for|write\s+a\s+script\s+for)\s+",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(r"\b(?:split|divide)\b", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\b(?:into|in)?\s*\d*\s*parts?\b", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" -,:;")
    return (cleaned or "everyday chaos"), (duration or 20)


def parse_requested_part_count(query: str) -> tuple[bool, int]:
    """Return (wants_split, exact_part_count clamped to 2..6)."""
    wants_split = bool(re.search(r"\b(split|divide|\d+\s*parts?|in\s*parts?|separate\s*parts?)\b", query, re.I))
    m = re.search(r"\b(\d+)\s*parts?\b", query, re.I)
    count = int(m.group(1)) if m else 4
    return wants_split, max(2, min(6, count))


_DANGLING_WORDS = frozenset(
    {
        "a", "an", "the", "in", "on", "at", "to", "for", "of", "with", "into",
        "from", "by", "as", "while", "now", "and", "or", "but", "is", "are",
        "was", "were", "be", "my", "your", "our", "his", "her", "their", "this",
        "that", "these", "those", "all", "whole", "every", "still",
    }
)


def _yaml_str(text: str) -> str:
    return text.replace('"', "'").replace("\n", " ").strip()


def _pad_or_trim_words(text: str, target_words: int) -> str:
    words = text.split()
    extensions = [
        "Nobody blinks while the warning light pulses.",
        "The backup plan is a torn sticky note.",
        "Everyone nods like this is totally normal.",
        "One five-second check saves the whole week.",
        "Still, the group chat says it is fine.",
        "The room goes completely silent.",
        "Zero backup plan remains.",
        "The timer keeps ticking.",
        "Everyone freezes.",
        "Nobody blinks.",
    ]
    if len(words) <= target_words + 2:
        while len(words) < target_words:
            remaining = target_words - len(words)
            added = False
            for ext in extensions:
                ext_words = ext.split()
                if len(ext_words) <= remaining + 1:
                    words.extend(ext_words)
                    added = True
                    break
            if not added:
                break
    else:
        clauses = [c.strip() for c in re.split(r"(?<=[.!?;])\s+|—", text.strip()) if c.strip()]
        kept: list[str] = []
        for cl in clauses:
            cl_words = cl.split()
            if not kept or len(kept) + len(cl_words) <= target_words + 2:
                kept.extend(cl_words)
            else:
                break
        words = kept
        if len(words) > target_words + 2:
            words = words[: max(3, target_words)]
            while len(words) > 3 and words[-1].split("—")[-1].lower().rstrip(".,;:-?!") in _DANGLING_WORDS:
                words.pop()
    out = " ".join(words).rstrip(".,;:-—")
    if not out.endswith(("?", "!")):
        out += "."
    return out


def _fetch_meme_payoff(keyword: str, is_hinglish: bool) -> str:
    try:
        from absurd_engine.meme_dialog_db import MemeDialogDB

        db = MemeDialogDB()
        hits = db.search(keyword, limit=3)
        if hits:
            return hits[0].dialog_line
        if is_hinglish:
            return "Khatam. Tata. Goodbye. Gaya."
    except Exception:
        pass
    return ""


def _pick_domain_lines(keyword: str, raw_query: str, mechanic_name: str, meme_line: str) -> list[str]:
    q = f"{keyword} {raw_query}"
    is_hinglish = bool(re.search(r"\b(hinglish|hindi|desi|yaar|bhai|papa|mummy|dost|rishtedar)\b", q, re.I))
    is_family = bool(re.search(r"\b(dad|papa|mom|mummy|parent|rishtedar|aunt|uncle|sharma|wifi|router|tv|ac|remote)\b", q, re.I))
    is_dating = bool(re.search(r"\b(breakup|ex|crush|date|tinder|hinge|ghost|text|reply|love|situationship)\b", q, re.I))
    is_fitness = bool(re.search(r"\b(gym|protein|trainer|workout|leg day|diet|creatine|cardio|scam)\b", q, re.I))
    is_delivery = bool(re.search(r"\b(zomato|swiggy|zepto|blinkit|delivery|order|1am|rider|coupon|parcel)\b", q, re.I))
    is_civic = bool(re.search(r"\b(monsoon|pothole|bmc|traffic|metro|auto|rickshaw|train|local|rain)\b", q, re.I))
    is_marketing = bool(re.search(r"\b(social media|content|marketing|reel|plan|ad|roas|growth|brand|funnel|hook)\b", q, re.I))
    is_food = bool(re.search(r"\b(chai|tea|coffee|maggi|food|samosa|pizza|biryani|cafe|stall|hotel)\b", q, re.I))
    is_money = bool(re.search(r"\b(invoice|client|landlord|deposit|salary|rent|tax|gst|upi|budget|startup|pitch|deck|founder)\b", q, re.I))

    payoff_tag = meme_line if meme_line else "System hang!"

    if is_hinglish and is_dating:
        return [
            "Raat 2 baje 'we need to talk' aaya.",
            "Screenshot teen group chats mein forward hua.",
            "Typing dikh raha hai—phir gayab.",
            f"Read receipt on, reply zero. {payoff_tag}",
        ]
    if is_hinglish:
        return [
            f"Bhai, {keyword} ka scene full serious hai.",
            "Plan simple tha—phir sab ulta pad gaya.",
            "Sab ek dusre ko dekh ke chup hain.",
            f"Ek second mein game palat gaya. {payoff_tag}",
        ]
    if is_family:
        return [
            f"Dad touches {keyword} once—whole house loses signal.",
            "He blames my phone instead of the blinking red light.",
            "Mom yells from the kitchen to unplug everything.",
            "It works after one slap—nobody questions physics.",
        ]
    if is_delivery:
        return [
            f"Ordered {keyword} hungry—map shows rider in another timezone.",
            "He calls from outside the gate with zero signal.",
            "Bag arrives hot, wrong item, extra cutlery.",
            "Five-star rating anyway because hunger won.",
        ]
    if is_fitness:
        return [
            f"Signed up for {keyword}—left with three supplements.",
            "Trainer says normal food is basically poison now.",
            "Legs shake walking down two stairs outside.",
            "Still ordered cheese burst on the way home.",
        ]
    if is_civic:
        return [
            f"Stepped out for {keyword}—now swimming to the bus stop.",
            "Auto driver quotes double fare with a straight face.",
            "One giant splash hits only my clean shoes.",
            "Reached office wet, late, still holding iced coffee.",
        ]
    if is_dating:
        return [
            f"Sent one risky {keyword}—now staring at three dots.",
            "Friends already drafted four toxic backup replies.",
            "Three dots vanish—phone goes face down.",
            "Left on read; time to delete the app.",
        ]
    if is_marketing:
        return [
            "Posting daily with zero hook pays rent to the algorithm.",
            "Everyone picked fonts while opening tension stayed zero.",
            "One broken bio link leaked forty warm buyers.",
            "Fix the first line and watch saves double.",
        ]
    if is_food:
        return [
            f"Promised {keyword} in two minutes—watch says twenty.",
            "The kettle screams like an alarm while nobody moves.",
            "Three buyers stare at empty cups in silence.",
            "He slides a napkin over: still steeping.",
        ]
    if is_money:
        return [
            f"Loved {keyword} Monday, vanished by invoice Friday.",
            "Everyone enters a week-long meeting with zero signature.",
            "Revised deck has seventeen fonts and zero numbers.",
            "One polite cutoff got the transfer in ten minutes.",
        ]
    return [
        f"Thought {keyword} would be quick—big mistake.",
        f"Two seconds later, {keyword} triggers {mechanic_name}.",
        "Everyone stares deadpan while the timer hits zero.",
        f"Next time, check {keyword} before pressing go.",
    ]


@lru_cache(maxsize=256)
def _fetch_online_keyword_fact(keyword: str) -> str:
    """Lightweight, cached online lookup (0.5s timeout; skipped in fast/test mode)."""
    if os.getenv("PYTEST_CURRENT_TEST") or os.getenv("ABSURD_FAST_MODE") == "1":
        return ""
    clean = keyword.strip()
    if len(clean) < 2:
        return ""
    try:
        import httpx
        from urllib.parse import quote

        slug = quote(clean.replace(" ", "_"))
        resp = httpx.get(
            f"https://en.wikipedia.org/api/rest_v1/page/summary/{slug}",
            timeout=0.5,
            headers={"Accept": "application/json"},
        )
        if resp.status_code == 200:
            extract = str(resp.json().get("extract") or "").strip()
            first = extract.split(". ")[0].strip()
            return first[:130]
    except Exception:
        return ""
    return ""


def generate_keyword_script(
    provider: BaseLLMProvider,
    req: KeywordScriptRequest,
) -> KeywordScriptResult:
    """Generate a viral, design-language-grounded script from any keyword scaled to the requested duration."""
    keyword, target_sec = parse_keyword_and_duration(req.query, req.duration_seconds)
    target_total_words = max(8, round(target_sec * WORDS_PER_SECOND))
    beat_count = 4
    part_titles = ["Part 1", "Part 2", "Part 3", "Part 4"]
    is_hinglish = bool(re.search(r"\b(hinglish|hindi|desi)\b", req.query, re.I))
    meme_line = _fetch_meme_payoff(keyword, is_hinglish)
    brief = synthesize_research_brief(keyword)

    if isinstance(provider, MockLLMProvider):
        rng = random.Random()
        char_a = rng.choice(_CHAR_A_POOL)
        char_b = rng.choice(_CHAR_B_POOL)
        motion = rng.choice(_MOTION_STYLES)
        mechanic = pick_mechanic()
        domain_lines = _pick_domain_lines(keyword, req.query, mechanic.name, meme_line)

        base_per_beat = target_total_words // beat_count
        remainder = target_total_words % beat_count
        beats: list[KeywordScriptBeat] = []
        cursor = 0.0
        step = target_sec / beat_count
        for i in range(beat_count):
            w_target = base_per_beat + (1 if i < remainder else 0)
            line = _pad_or_trim_words(domain_lines[i], w_target)
            end_t = min(float(target_sec), round(cursor + step, 1))
            beats.append(
                KeywordScriptBeat(
                    beat_number=i + 1,
                    time_window=f"{round(cursor, 1)}s-{end_t}s",
                    spoken_line=line,
                    word_count=len(line.split()),
                )
            )
            cursor = end_t
        total_words = sum(b.word_count for b in beats)
        wants_split, split_count = parse_requested_part_count(req.query)
        if wants_split:
            if split_count <= len(beats):
                selected = beats[: split_count - 1]
                tail_text = " ".join(b.spoken_line for b in beats[split_count - 1 :])
                tail_win = f"{beats[split_count - 1].time_window.split('-')[0]}-{beats[-1].time_window.split('-')[1]}"
                merged = [
                    *[(f"Part {i + 1}", b.time_window, b.spoken_line) for i, b in enumerate(selected)],
                    (f"Part {split_count}", tail_win, tail_text),
                ]
            else:
                merged = [(f"Part {i + 1}", b.time_window, b.spoken_line) for i, b in enumerate(beats)]
                while len(merged) < split_count:
                    idx = len(merged) + 1
                    merged.append((f"Part {idx}", f"{target_sec}s-{target_sec}s", f"Final CTA: lock {keyword} before launch."))
            blocks = [f"#### {title} ({win})\n```text\n{txt}\n```" for title, win, txt in merged]
            full_script = "\n\n".join(blocks)
        else:
            transitions = ["hard-cut", "snap-zoom-in", "whip-pan", "deadpan-freeze"]
            cameras = ["wide-eye-level", "tight-45mm", "dutch-tilt", "static-deadpan"]
            actions = [
                f"character_a_only freezes staring at '{keyword}' about to go wrong",
                f"character_b_only slaps a crooked sticky note while {mechanic.visual_cue.lower()}",
                "character_a_only grips the frame as a red warning badge snaps in",
                "character_b_only stares deadpan into the lens without blinking",
            ]
            lines = [
                f'topic: "{_yaml_str(keyword)}"',
                f'duration: "{target_sec}s"',
                'aspect_ratio: "9:16"',
                f'style: "{_yaml_str(motion)}, 1998 PS1 low-poly / 2D anime-meets-reality, flat shading"',
                "colors:",
                '  canvas: "#F7F4EF"',
                '  ink: "#161618"',
                '  accent: "#E85D2A"',
                '  gold: "#D4A359"',
                f'pov_overlay: "POV: {_yaml_str(keyword)}"',
                "characters:",
                f'  character_a: "{_yaml_str(char_a)}"',
                f'  character_b: "{_yaml_str(char_b)}"',
                "scenes:",
                *[
                    f'  - part: "{part_titles[i]} ({b.time_window})"\n    action: "{_yaml_str(actions[i])}"\n    camera: "{cameras[i]}"\n    transition: "{transitions[i]}"\n    spoken: "{_yaml_str(b.spoken_line)}"'
                    for i, b in enumerate(beats)
                ],
                'sfx: "1 crisp mechanical click, 1 kettle tension riser, deadpan room tone"',
            ]
            full_script = "```yaml\n" + "\n".join(lines) + "\n```"
        return KeywordScriptResult(
            keyword=keyword,
            target_duration_seconds=target_sec,
            estimated_duration_seconds=round(total_words / WORDS_PER_SECOND, 1),
            total_words=total_words,
            beats=beats,
            full_script=full_script,
        )

    meme_hint = f" Optional viral payoff cue: '{meme_line}'." if meme_line else ""
    return provider.generate_structured(
        system_prompt=(
            f"Write a {target_sec}-second ({beat_count}-beat, ~{target_total_words} spoken words at 2.3 w/s) "
            f"viral comedy script for '{keyword}' in tone '{req.tone}'. "
            f"Creative angle: {brief.logical_angle}. Hook idea: {brief.hook_strategy}.{meme_hint} "
            "Do NOT output internal labels like viral_score, research_grounding, logical_angle, or CSS metrics."
        ),
        user_prompt=(
            f"Keyword: {keyword}\nTarget duration: {target_sec} seconds\n"
            f"News context: {brief.google_news_signals}\nTarget total words: {target_total_words}"
        ),
        schema=KeywordScriptResult,
        temperature=0.85,
    )
