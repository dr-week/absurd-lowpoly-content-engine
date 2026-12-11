"""Module: Any-Keyword & Custom-Duration Script Generator (2.3 words/sec pacing)."""

from __future__ import annotations

import os
import random
import re
from functools import lru_cache

from absurd_engine.generators.algorithm_signals import (
    build_algorithm_signals,
    format_algorithm_signals_yaml,
)
from absurd_engine.generators.hook_archetypes import apply_hook_archetype, resolve_hook_type
from absurd_engine.generators.human_comedy_scenarios import (
    is_relatable_human_query,
    pick_human_comedy_scenario,
)
from absurd_engine.generators.retention_pacing import (
    assign_open_loop_tag,
    build_3step_system_prompt,
)
from absurd_engine.generators.topic_improver import build_clear_title_and_pov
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
_TIME_RE = re.compile(r"\b(\d{1,3})[\s-]*(?:s|sec|secs|second|seconds)\b", re.IGNORECASE)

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

_ANIME_REAL_CHAR_A_POOL = (
    "2D cel-shaded anime founder in navy hoodie, round glasses, iced coffee",
    "2D cel-shaded anime marketing lead in crisp white shirt, lanyard, cracked phone",
    "2D cel-shaded anime shop owner in mustard apron, holding a glowing tablet",
    "2D cel-shaded anime strategist in oversized denim jacket, dual-screen laptop",
)

_ANIME_REAL_CHAR_B_POOL = (
    "Real-world storefront desk with blinking POS terminal and ringing phone",
    "2D anime Shiba Inu ops clerk in a paper visor beside a real-world laptop",
    "Real-world sunlit studio table stacked with unshipped parcel boxes",
    "2D anime capybara auditor calmly stamping real-world printed ad invoices",
)

_ANIME_REAL_CUES = (
    "an anime red warning aura flickers across the real-world monitor",
    "hand-drawn speedlines slice behind a real-world checkout receipt",
    "a 2D sweat-drop pops over the character's brow in crisp 35mm sunlight",
    "real-world fluorescent lights buzz as an anime shock-frame freezes the desk",
)

_RANDOM_BUSINESS_MARKETING_SCENARIOS = (
    {
        "topic": "Cloud Kitchen Discount Trap",
        "title": "Why 50% Off Killed This Cloud Kitchen",
        "pov": "Running 50% off ads with zero repeat plan",
        "lines": (
            "Fifty percent off ads packed orders on day one.",
            "Zero follow-up message meant nobody ever reordered full price.",
            "Delivery commissions ate every rupee of margin overnight.",
            "Three-word menu names beat twenty-word gourmet paragraphs.",
            "One WhatsApp reorder card saved twenty percent of buyers.",
            "Fix retention before buying another click.",
        ),
    },
    {
        "topic": "D2C Skincare Hook Failure",
        "title": "Three Seconds That Burned ₹80k in Ads",
        "pov": "Opening a skincare ad with a slow logo",
        "lines": (
            "Two-second logo intro lost eighty percent of scrollers immediately.",
            "Nobody cares about brand story before seeing the skin problem.",
            "Muted captions were missing while viewers watched on transit.",
            "Switching to a raw texture close-up tripled thumb-stops.",
            "One real customer reaction beat four studio glam shots.",
            "Hook the pain in second one.",
        ),
    },
    {
        "topic": "Boutique Gym Lead Leak",
        "title": "100 Gym Leads, Zero Calls Back",
        "pov": "Paying for leads nobody replies to",
        "lines": (
            "Hundred Instagram leads landed in a dead spreadsheet.",
            "Calling forty-eight hours later meant everyone joined next door.",
            "Generic 'DM for price' scared away shy beginners.",
            "Posting a clear trial pass doubled same-day bookings.",
            "Five-minute WhatsApp voice notes closed half the waitlist.",
            "Speed beats ad budget every time.",
        ),
    },
    {
        "topic": "Specialty Coffee Invisible Pin",
        "title": "Best Cold Brew, Empty Street Corner",
        "pov": "Great coffee with a broken Google Maps pin",
        "lines": (
            "Five-star beans sat behind an unmarked alley door.",
            "Google Maps pin dropped customers two blocks behind.",
            "Aesthetic neon sign had zero menu or price outside.",
            "Putting an iced-latte board on the curb doubled footfall.",
            "One local creator reel outsold three boosted posts.",
            "Make finding you effortless first.",
        ),
    },
    {
        "topic": "SaaS Feature-Dump Landing Page",
        "title": "Why Nobody Clicked 'Book a Demo'",
        "pov": "Listing 19 features instead of one outcome",
        "lines": (
            "Hero headline listed nineteen buzzwords and zero user outcome.",
            "Visitors bounced in four seconds looking for simple pricing.",
            "Hiding the product behind a mandatory sales call killed signups.",
            "A sixty-second interactive GIF lifted trials by forty percent.",
            "One clear 'saves 3 hours weekly' line beat every chart.",
            "Sell the relief, not the dashboard.",
        ),
    },
    {
        "topic": "Streetwear Drop Trust Gap",
        "title": "Sold Out Vibe, Zero Checkout Trust",
        "pov": "Hype reels linking to a sketchy checkout",
        "lines": (
            "Viral reel drove ten thousand clicks to a broken bio link.",
            "Zero sizing chart made buyers abandon carts at checkout.",
            "Hidden shipping fees appeared only on the final screen.",
            "Adding real fit videos and upfront shipping saved the drop.",
            "Clear return badges turned lurkers into first-time buyers.",
            "Never break trust at checkout.",
        ),
    },
    {
        "topic": "Local Bakery Zero Story",
        "title": "Fresh Croissants, Boring Static Posts",
        "pov": "Posting stiff menu flyers instead of oven steam",
        "lines": (
            "Canva discount flyers got three likes from family.",
            "Nobody stops scrolling for a static twenty-percent coupon.",
            "Filming butter layers cracking fresh from the oven went local-viral.",
            "Showing the 6 AM baker routine built instant neighborhood loyalty.",
            "Weekend pre-order links sold out trays before noon.",
            "Show the craft, not just flyers.",
        ),
    },
    {
        "topic": "EdTech Cohort Funnel Drop",
        "title": "Why Free Webinars Stopped Converting",
        "pov": "Running a 90-minute pitch disguised as class",
        "lines": (
            "Forty minutes of fluff made attendees drop before the lesson.",
            "Clickbait income claims killed trust with serious learners.",
            "Teaching one real workflow in ten minutes built instant authority.",
            "Student project breakdowns outperformed founder talking heads.",
            "Honest curriculum previews cut refund requests in half.",
            "Teach first, pitch second.",
        ),
    },
    {
        "topic": "Danger.Labs Social and Website Services",
        "title": "The Bio Link Side Quest",
        "pov": "A business has good services but a confusing online front door",
        "lines": (
            "Bio link starts a side quest.",
            "Danger.Labs makes short social videos.",
            "One neat handoff keeps the message consistent.",
            "Websites and branding clarify the offer.",
            "No customer needs a treasure map.",
            "Automation handles busywork quietly.",
        ),
    },
)


def _is_random_business_marketing_query(query: str) -> bool:
    has_random_or_fail = bool(re.search(r"\b(random|why\s+fail|fail(?:ing|ure)?|problems?)\b", query, re.I))
    has_biz_or_mkt = bool(re.search(r"\b(business|marketing|brand|startup|shop|company)\b", query, re.I))
    return has_random_or_fail and has_biz_or_mkt


def parse_keyword_and_duration(query: str, explicit_seconds: int | None = None) -> tuple[str, int]:
    """Extract clean keyword and target duration in seconds from any user query."""
    duration = explicit_seconds
    cleaned = query.strip()
    match = _TIME_RE.search(cleaned)
    if match:
        if duration is None:
            duration = max(3, min(180, int(match.group(1))))
        cleaned = re.sub(r"\b(?:for|in|at)\s+(?=\d{1,3}\s*(?:s|sec|secs|second|seconds)\b)", "", cleaned, flags=re.IGNORECASE)
        cleaned = _TIME_RE.sub("", cleaned).strip(" -,:;")
    cleaned = re.sub(
        r"\b(?:give\s+me\s+(?:a\s+)?(?:prompt|script)\s+(?:of|for)|(?:i\s+)?(?:want|need)\s+(?:a\s+)?(?:viral\s+)?script(?:\s+(?:under|for))?|(?:create|generate|build|make|write)\s+(?:a\s+)?(?:youtube\s+short\s+|horror\s+comedy\s+|deadpan\s+reel\s+|viral\s+)?(?:prompt|script|ad)\s+(?:for|about|on|of))\b",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(r"^.*?\b(?:script|ad|reel)\s+(?:for|about|on)\s+(?:a\s+|an\s+)?", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\b(?:there\s+is\s+(?:a|an)\s+|so\s+we\s+want\s+to\s+make\s+(?:a|an)\s+|to\s+promote\s+it)\b", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"^(?:i\s+)?(?:need|want)\s+(?:a\s+|an\s+)?", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bwith\s+(?:a\s+)?mix\s+of\s+anime\s+(?:and|plus|\+)\s+real[\s-]*world\b", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\banime\s*(?:\+|plus|and)\s*real(?:[\s-]*world)?(?:\s+animation)?\b", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\b(?:split|divide|divided)\b", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\b(?:with|into|in)?[\s-]*(?:\d+|two|three|four|five|six)?[\s-]*parts?\b", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bwith\s+(?:anime|cinematic|realistic|deadpan|hinglish)\s*(?:style)?\b", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"^(?:i\s+|we\s+)?(?:for|with|in|from|on|at|to|of|about)\b\s*[:.,-]?\s*(?:a\s+|an\s+)?", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"^(?:i|we)\s+", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"(?:[\s.,;:+?-]|\b(?:from|with|for|in|at|of|under|style)\b)+$", "", cleaned, flags=re.IGNORECASE)
    style_stripped = re.sub(
        r"\b(?:cinematic|realistic|2d\s+anime|anime|real[\s-]*world|real|animation|script|deadpan|in\s+hinglish|hinglish|random|funny|relatable|comedy|humou?r|pov|absurd|hilarious)\b",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    if re.search(r"\b(job fair|hiring|event|expo|workshop|festival|goa)\b", style_stripped, re.I):
        style_stripped = re.sub(r"\b(?:marketing\s+app|app)\b", "", style_stripped, flags=re.IGNORECASE)
    style_stripped = re.sub(r"[\s.,;:+?-]+", " ", style_stripped).strip()
    if style_stripped:
        cleaned = style_stripped
    cleaned = re.sub(r"(?:[\s.,;:+?-]|\b(?:from|with|for|in|at|of|under|style)\b)+$", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"[\s.,;:+?-]+", " ", cleaned).strip()
    return (cleaned or "everyday chaos"), (duration or 10)


_WORD_TO_NUM = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6}


def parse_requested_part_count(query: str) -> tuple[bool, int]:
    """Return (wants_split, exact_part_count clamped to 2..6)."""
    wants_split = bool(
        re.search(
            r"\b(split|divide|divided|\d+[\s-]*parts?|(?:two|three|four|five|six)[\s-]*parts?|in\s*parts?|separate\s*parts?)\b",
            query,
            re.I,
        )
    )
    m = re.search(r"\b(\d+|two|three|four|five|six)[\s-]*parts?\b", query, re.I)
    if m:
        tok = m.group(1).lower()
        count = _WORD_TO_NUM[tok] if tok in _WORD_TO_NUM else int(tok)
    else:
        count = 4
    return wants_split, max(2, min(6, count))


_DANGLING_WORDS = frozenset(
    {
        "a", "an", "the", "in", "on", "at", "to", "for", "of", "with", "into",
        "from", "by", "as", "while", "now", "and", "or", "but", "is", "are",
        "was", "were", "be", "my", "your", "our", "his", "her", "their", "this",
        "that", "these", "those", "all", "whole", "every", "still", "like",
        "than", "near", "over", "under", "before", "after", "until", "unless",
        "since", "because", "when", "where", "if", "though", "although",
        "got", "made", "took", "gave", "left", "said", "puts", "keeps", "asks",
        "has", "have", "had", "does", "did", "will", "would", "can", "could", "should",
        "next", "stuck", "someone", "something",
    }
)


def _yaml_str(text: str) -> str:
    return text.replace('"', "'").replace("\n", " ").strip()


def _pad_or_trim_words(
    text: str,
    target_words: int,
    used_extensions: set[str] | None = None,
    beat_tag: str = "",
) -> str:
    from absurd_engine.generators.sentence_polisher import pick_role_followup, polish_sentence

    words = polish_sentence(text).split()
    used = used_extensions if used_extensions is not None else set()
    role_followups = pick_role_followup(beat_tag, used)
    extensions = role_followups + [
        "Nobody blinks while the warning light pulses.",
        "The backup plan is a torn sticky note.",
        "Everyone nods like this is totally normal.",
        "One five-second check saves the whole week.",
        "Still, the group chat says it is fine.",
        "Even the ceiling fan sounds judgmental right now.",
        "Somebody quietly mutters that this happens every Tuesday.",
        "The screenshot already has twelve reactions in seconds.",
        "Nobody dares to touch the button again.",
        "Meanwhile, the timer keeps ticking down.",
        "Even the stray cat outside looks disappointed.",
        "Someone opens a fresh spreadsheet just to feel productive.",
        "The Wi-Fi icon drops to one bar at the worst moment.",
        "A tiny red badge starts blinking in the corner.",
        "Everyone pretends they totally meant for that to happen.",
        "The coffee turns cold before anyone finishes explaining.",
        "Three people type at once and nobody sends anything.",
        "The printer chooses this exact second to jam.",
        "A polite thumbs-up emoji makes everything ten times worse.",
        "Nobody wants to be the first person to speak.",
        "The silence stretches long enough to hear the fridge hum.",
        "One quick glance says the budget is already gone.",
        "The room goes completely silent.",
        "Zero backup plan remains.",
        "The timer keeps ticking.",
        "Everyone freezes.",
        "Nobody blinks.",
        "Total silence.",
        "Zero hesitation.",
        "Pure chaos.",
        "Watch this.",
        "Look closer.",
        "Time ticks.",
    ]
    if len(words) <= target_words:
        while len(words) < target_words:
            remaining = target_words - len(words)
            added = False
            for ext in extensions:
                if ext in used:
                    continue
                ext_words = ext.split()
                if len(ext_words) <= remaining:
                    words.extend(ext_words)
                    used.add(ext)
                    added = True
                    break
            if not added:
                break
    else:
        clauses = [c.strip() for c in re.split(r"(?<=[.!?;])\s+|—", text.strip()) if c.strip()]
        kept: list[str] = []
        for cl in clauses:
            cl_words = cl.split()
            if len(cl_words) <= target_words and (not kept or len(kept) + len(cl_words) <= target_words):
                kept.extend(cl_words)
            else:
                break
        words = kept
        if len(words) > target_words:
            words = words[: max(3, target_words)]
            while len(words) > 3 and words[-1].split("—")[-1].lower().rstrip(".,;:-?!") in _DANGLING_WORDS:
                words.pop()
        if words and not words[-1].endswith((".", "!", "?")):
            words[-1] = words[-1].rstrip(".,;:-—") + "."
        while len(words) < target_words - 1:
            remaining = target_words - len(words)
            added = False
            for ext in extensions:
                if ext in used:
                    continue
                ext_words = ext.split()
                if len(ext_words) <= remaining:
                    words.extend(ext_words)
                    used.add(ext)
                    added = True
                    break
            if not added:
                break
    out = " ".join(words).rstrip(".,;:-—")
    if not out.endswith(("?", "!")):
        out += "."
    return polish_sentence(out)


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


def _pick_domain_lines(keyword: str, raw_query: str, mechanic_name: str, meme_line: str, tone: str = "deadpan") -> list[str]:
    q = f"{keyword} {raw_query}"
    is_hinglish = tone.lower() == "hinglish" or bool(re.search(r"\b(hinglish|hindi|desi|yaar|bhai|papa|mummy|dost|rishtedar)\b", q, re.I))
    is_bike_ad = bool(re.search(r"\b(bike|motorcycle|scooter|superbike|ev\s+scooter|helmet|exhaust|two-?wheeler)\b", q, re.I))
    is_car_ad = bool(re.search(r"\b(car|suv|sedan|supercar|engine|headlight|drift|highway|automobile|showroom|test drive)\b", q, re.I))
    is_event_promo = bool(re.search(r"\b(job fair|hiring|walk-?in|career|recruitment|event|expo|workshop|festival|college fest|fest|goa|promote|promo)\b", q, re.I))
    is_wedding = bool(re.search(r"\b(wedding|dj|baraat|sangeet|shaadi|dulha|dulhan)\b", q, re.I))
    is_landlord = bool(re.search(r"\b(landlord|deposits?|painting charges|broker|flatmate|pg|hostel warden)\b", q, re.I))
    is_family = bool(re.search(r"\b(dads?|papa|moms?|mummy|parents?|rishtedar|aunt|uncle|sharma|wifi|router|tv|ac|remote|air[\s-]*fryer)\b", q, re.I))
    is_dating = bool(re.search(r"\b(breakup|ex|crush|date|tinder|hinge|ghost|text|reply|love|situationship)\b", q, re.I))
    is_fitness = bool(re.search(r"\b(gym|protein|trainer|workout|leg day|diet|creatine|cardio|scam)\b", q, re.I))
    is_delivery = bool(re.search(r"\b(zomato|swiggy|zepto|blinkit|delivery|order|rider|coupon|parcel)\b", q, re.I))
    is_civic = bool(re.search(r"\b(monsoon|pothole|bmc|traffic|metro|auto|rickshaw|train|local|rain)\b", q, re.I))
    is_drink = bool(re.search(r"\b(chai|tea|coffee|cold brew|latte|espresso|matcha)\b", q, re.I))
    is_food = bool(re.search(r"\b(maggi|noodles|pasta|food|samosa|pizza|biryani|cafe|stall|hotel|snack)\b", q, re.I))
    is_brand_ad = bool(re.search(r"\b(brand|skincare|serum|sneaker|app|saas|ai\s+resume|builder|fintech|upi\s+app|d2c|launch|product)\b", q, re.I))
    is_money = bool(re.search(r"\b(invoice|client|salary|rent|tax|gst|upi|budget|startup|pitch|deck|founder)\b", q, re.I))
    is_marketing = bool(re.search(r"\b(social media|content|marketing|roas|growth|funnel|hook|algorithm)\b", q, re.I))

    payoff_tag = meme_line if meme_line else "System hang!"

    if is_event_promo:
        line2 = (
            "2D anime lightning cracks as recruiters open portfolios live."
            if re.search(r"\banime\b", q, re.I)
            else "Electric crowd energy builds as recruiters open portfolios live."
        )
        return [
            f"Skipping {keyword}? Bold move for your career.",
            line2,
            "Real-world venue, zero endless portals—just walk in and pitch.",
            "One app QR scan locks your interview slot in seconds.",
            "Your friend still refreshing job boards misses every callback.",
            f"Show up sharp—{keyword} spots do not wait.",
        ]

    if is_bike_ad:
        return [
            "Helmet visor snaps shut—the whole street goes quiet.",
            "Headlight cuts through wet midnight asphalt at full lean.",
            "One crisp downshift leaves bumper-to-bumper traffic frozen behind.",
            "Why does a daily commuter bike sound like a track machine?",
            "Zero chrome flex, pure midnight torque and balance.",
            "Book your test ride today before the first batch sells out.",
        ]

    if is_car_ad:
        return [
            "Everyone thinks it is a normal sedan until the headlights wake up.",
            "Twin beams slice across wet midnight asphalt in one sharp pan.",
            "One silent downshift leaves city traffic frozen behind.",
            "Why does a family car sound like a jet engine?",
            "Zero chrome flex, pure midnight aerodynamics.",
            "Book your test drive today before the showroom closes.",
        ]

    if is_wedding:
        return [
            f"1 AM at {keyword}—everyone ready to dance, then heartbreak drops.",
            "Uncle in a velvet blazer freezes mid-bhangra.",
            "The bride's cousin runs to the console waving fifty rupees.",
            "Bass drops straight into a 2009 heartbreak remix.",
            "Half the baraat starts crying over paneer tikka.",
            "One dhol beat later, the whole dance floor forgets everything.",
        ]

    if is_landlord:
        return [
            f"Moved out spotless—{keyword} suddenly needs a museum restoration.",
            "He points at one invisible scratch like it is a crime scene.",
            "Broker vanishes faster than Wi-Fi during a thunderstorm.",
            "Invoice arrives with three coats of imaginary Italian paint.",
            "You send the move-in photos from day one.",
            "Silence on WhatsApp—deposit lands in five minutes.",
        ]

    if is_hinglish and is_dating:
        return [
            "Raat 2 baje 'we need to talk' aaya.",
            "Screenshot teen group chats mein forward hua.",
            "Dost bole blue tick off kar, abhi.",
            "Typing dikh raha hai—phir gayab.",
            "Dil ki dhadkan 180 pe pahunch gayi.",
            f"Read receipt on, reply zero. {payoff_tag}",
        ]
    if is_hinglish:
        return [
            f"Bhai, {keyword} ka scene full serious hai.",
            "Plan simple tha—phir sab ulta pad gaya.",
            "Group chat mein sab expert ban rahe hain.",
            "Sab ek dusre ko dekh ke chup hain.",
            "Ab backup plan sirf chai aur dua hai.",
            f"Ek second mein game palat gaya. {payoff_tag}",
        ]
    if is_family:
        return [
            f"Dad touches {keyword} once—whole house loses signal.",
            "He blames my phone instead of the blinking red light.",
            "Mom yells from the kitchen to unplug everything.",
            "Everyone stands in the hallway holding phones up.",
            "Restarting takes ten minutes while dinner gets cold.",
            "It works after one slap—nobody questions physics.",
        ]
    if is_delivery:
        opener = (
            "Ordered dinner hungry—rider stuck in traffic."
            if len(keyword.split()) >= 4
            else f"Ordered {keyword} hungry—map shows rider in another timezone."
        )
        return [
            opener,
            "ETA jumps from eight minutes to forty-five.",
            "He calls from outside the gate with zero signal.",
            "Security guard joins the three-way phone call.",
            "Bag arrives hot, wrong item, extra cutlery.",
            "Five-star rating anyway because hunger won.",
        ]
    if is_fitness:
        return [
            f"Signed up for {keyword}—left with three supplements.",
            "Trainer says normal food is basically poison.",
            "First set feels fine until stairs appear.",
            "Legs shake walking down two stairs outside.",
            "Protein shaker leaks inside the gym bag.",
            "Still ordered cheese burst on the way home.",
        ]
    if is_civic:
        return [
            f"Stepped out for {keyword}—now swimming to the bus stop.",
            "Auto driver quotes double fare with a straight face.",
            "Google Maps suggests a boat across the junction.",
            "One giant splash hits only my clean shoes.",
            "Umbrella flips inside out on live camera.",
            "Reached office wet, late, still holding iced coffee.",
        ]
    if is_dating:
        return [
            f"Sent one risky {keyword}—now staring at three dots.",
            "Friends already drafted four toxic backup replies.",
            "Battery drops to two percent mid-wait.",
            "Three dots vanish—phone goes face down.",
            "Read at 11:04, still silent at midnight.",
            "Left on read; time to delete the app.",
        ]
    if is_drink:
        return [
            f"Promised {keyword} in two minutes—watch says twenty.",
            "The kettle screams like an alarm while nobody moves.",
            "Steam fogs up every camera lens in range.",
            "Three buyers stare at empty cups in silence.",
            "Extra ginger costs extra patience this morning.",
            "He slides a napkin over: still steeping.",
        ]
    if is_food:
        return [
            f"Promised {keyword} in two minutes—watch says twenty.",
            "The pan hisses while three hungry friends hover.",
            "Someone checks the kitchen every thirty seconds.",
            "Extra spice turns into an instant group debate.",
            "Every plate vanishes before anyone sits down.",
            "One late-night craving never stays simple.",
        ]
    if is_brand_ad:
        return [
            f"Why is everyone suddenly switching to {keyword}?",
            "Old routine takes twenty steps—this takes one tap.",
            "Watch the real-world side-by-side test in real time.",
            "Zero fake hype, just results you see in five seconds.",
            "Your group chat is already asking for the link.",
            f"Try {keyword} once before the drop sells out.",
        ]
    if is_money:
        return [
            f"Loved {keyword} Monday, vanished by invoice Friday.",
            "Everyone enters a week-long meeting with zero signature.",
            "Revised deck has seventeen fonts and zero numbers.",
            "Accounting asks for one more stamp before month-end.",
            "Weekend reminder email gets an out-of-office reply.",
            "One polite cutoff got the transfer in ten minutes.",
        ]
    if is_marketing:
        return [
            "Posting daily with zero hook pays rent to the algorithm.",
            "Everyone picked fonts while opening tension stayed zero.",
            "Ad spend burns overnight on a broken checkout button.",
            "One broken bio link leaked forty warm buyers.",
            "Comment section asks for the price nobody replied to.",
            "Fix the first line and watch saves double.",
        ]
    clean_subject = re.sub(
        r"^(?:3\s+signs\s+your|stop\s+making\s+this|the\s+weird\s+truth\s+about|the\s+hidden\s+(?:way|rule\s+behind)|the\s+5[\s-]+second|what\s+nobody\s+notices\s+about|what\s+happens\s+when\s+you\s+change)\s+",
        "",
        keyword,
        flags=re.I,
    )
    clean_subject = re.sub(r"\s+(?:mistake|fix|costs?\s+you|needs?\s+fixing)$", "", clean_subject, flags=re.I).strip()
    kw_words = keyword.split()
    subj_words = clean_subject.split() or kw_words
    short_kw = " ".join(subj_words[:3]) or "this"
    if len(kw_words) >= 4:
        pools = (
            [
                f"Why does {short_kw} go wrong fast?",
                "Most people rush past the first warning sign.",
                "One hidden habit quietly ruins the outcome.",
                "Fixing that one piece changes everything fast.",
                "Start small today instead of guessing.",
                f"Save this {short_kw} tip.",
            ],
            [
                f"What actually breaks {short_kw} in seconds?",
                "The first three seconds decide who stays.",
                "Adding more noise only pushes people away.",
                "One clear move beats ten complicated steps.",
                "Test the simple fix before spending more.",
                f"Share this {short_kw} fix.",
            ],
            [
                f"Here's what nobody says about {short_kw}.",
                "Doing it on autopilot wastes half your effort.",
                "One small tweak flips the whole result.",
                "Try the opposite approach just once today.",
                "Notice how fast things feel lighter.",
                f"Save this {short_kw} rule.",
            ],
        )
        chosen = list(random.Random().choice(pools))
        return chosen if not meme_line else [*chosen[:-1], f"{chosen[-1]} {payoff_tag}"]
    short_kw = " ".join(kw_words[:3]) or "this"
    return [
        f"Why does {short_kw} go sideways fast?",
        "Everything looks normal for three seconds.",
        "Then one tiny detail ruins it.",
        "Your friend just stares instead of helping.",
        "Backup plan is hoping nobody noticed.",
        f"That needs a plan. {payoff_tag}" if meme_line else "That is why you plan ahead.",
    ]


def _select_domain_lines(lines: list[str], count: int) -> list[str]:
    if count <= 2:
        return [" ".join(lines[:3]), " ".join(lines[3:6])]
    if count == 3:
        return [" ".join(lines[0:2]), " ".join(lines[2:4]), " ".join(lines[4:6])]
    if count == 4:
        return [lines[0], lines[1], lines[3], lines[-1]]
    if count == 5:
        return [lines[0], lines[1], lines[2], lines[3], lines[-1]]
    return lines[:6]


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
    wants_split, split_count = parse_requested_part_count(req.query)
    beat_count = split_count if wants_split else 4
    part_titles = [f"Part {i + 1}" for i in range(beat_count)]
    is_hinglish = req.tone.lower() == "hinglish" or bool(re.search(r"\b(hinglish|hindi|desi)\b", req.query, re.I))
    meme_line = _fetch_meme_payoff(keyword, is_hinglish)
    brief = synthesize_research_brief(keyword)
    resolved_hook = resolve_hook_type(req.hook_type, req.query)

    if isinstance(provider, MockLLMProvider):
        rng = random.Random()
        danger_labs = next((s for s in _RANDOM_BUSINESS_MARKETING_SCENARIOS if s["topic"].startswith("Danger.Labs")), None)
        biz_scenario = danger_labs if danger_labs and re.search(r"danger\s*\.\s*labs", req.query, re.I) else (
            rng.choice(_RANDOM_BUSINESS_MARKETING_SCENARIOS)
            if _is_random_business_marketing_query(req.query)
            else None
        )
        human_scenario = (
            pick_human_comedy_scenario(rng)
            if biz_scenario is None and is_relatable_human_query(req.query)
            else None
        )
        if biz_scenario is not None:
            keyword = str(biz_scenario["topic"])
        elif human_scenario is not None:
            keyword = str(human_scenario["topic"])
        char_a = rng.choice(_CHAR_A_POOL)
        char_b = rng.choice(_CHAR_B_POOL)
        motion = rng.choice(_MOTION_STYLES)
        mechanic = pick_mechanic()
        domain_lines = _select_domain_lines(
            list(biz_scenario["lines"])
            if biz_scenario is not None
            else (
                list(human_scenario["lines"])  # type: ignore[arg-type]
                if human_scenario is not None
                else _pick_domain_lines(keyword, req.query, mechanic.name, meme_line, tone=req.tone)
            ),
            beat_count,
        )

        base_per_beat = target_total_words // beat_count
        remainder = target_total_words % beat_count
        beats: list[KeywordScriptBeat] = []
        used_extensions: set[str] = set()
        cursor = 0.0
        step = target_sec / beat_count
        for i in range(beat_count):
            w_target = base_per_beat + (1 if i < remainder else 0)
            raw_line = domain_lines[i]
            if i == 0 and resolved_hook == "rage_bait":
                _, raw_line = apply_hook_archetype(keyword, raw_line, resolved_hook)
            beat_tag = assign_open_loop_tag(i, beat_count, resolved_hook)
            line = _pad_or_trim_words(raw_line, w_target, used_extensions=used_extensions, beat_tag=beat_tag)
            end_t = float(target_sec) if i == beat_count - 1 else min(float(target_sec), round(cursor + step, 1))
            beats.append(
                KeywordScriptBeat(
                    beat_number=i + 1,
                    beat_tag=beat_tag,
                    time_window=f"{round(cursor, 1)}s-{end_t}s",
                    spoken_line=line,
                    word_count=len(line.split()),
                )
            )
            cursor = end_t
        total_words = sum(b.word_count for b in beats)
        has_anime_real = bool(re.search(r"\b(anime|real[\s-]*world|cinematic|realistic)\b", req.query, re.I))
        is_event = bool(re.search(r"\b(job fair|hiring|walk-?in|career|recruitment|event|expo|workshop|festival|goa|promote)\b", req.query, re.I))
        transitions = ["hard-cut", "snap-zoom-in", "whip-pan", "deadpan-freeze", "match-cut", "crash-zoom"]
        cameras = ["low-angle tracking shot", "tight 35mm whip-pan", "dutch-tilt close-up", "static deadpan wide", "over-the-shoulder handheld", "macro screen punch-in"]

        if has_anime_real and is_event and re.search(r"\banime\b", req.query, re.I):
            char_a = "2D anime job-seeker in crisp casual blazer holding a glowing smartphone"
            char_b = "Real-world sunlit Goa venue hall with live recruiter booths and QR check-in kiosks"
            style_str = "2D anime cel-shaded character composited into photorealistic real-world Goa venue, cinematic lighting"
            sfx_line = "anime lightning whoosh, crowd hall ambience, crisp app QR scan chime, upbeat bass drop"
            actions = [
                f"2D anime character_a steps into real-world {keyword} hall as anime speedlines freeze the crowd",
                "Real-world recruiter scans character_a's app QR code while holographic slot badge pops in",
                "Split-frame contrast: 2D anime shock reaction beside real-world candidates shaking hands live",
                "character_a locks an on-the-spot interview slot on the marketing app screen",
                "Hand-drawn anime energy sparks around real-world venue exit banner",
                f"Final hero shot: character_a walks out smiling with an offer badge at {keyword}",
            ]
        elif has_anime_real and re.search(r"\banime\b", req.query, re.I):
            char_a = str(human_scenario["char_a"]) if human_scenario is not None else rng.choice(_ANIME_REAL_CHAR_A_POOL)
            char_b = str(human_scenario["char_b"]) if human_scenario is not None else rng.choice(_ANIME_REAL_CHAR_B_POOL)
            anime_cue = rng.choice(_ANIME_REAL_CUES)
            style_str = "2D anime speedlines + photorealistic real-world cinematic lighting, 9:16"
            sfx_line = "anime whoosh riser, crisp mechanical click, cinematic bass hit, deadpan room tone"
            actions = [
                f"2D anime character_a freezes in a real-world setting staring at '{keyword}'",
                f"character_b reacts in real-world lighting while {anime_cue}",
                "Anime speedlines frame character_a as a red warning badge snaps in",
                "character_b stares deadpan into the real-world lens without blinking",
                "Quick match-cut between 2D anime reaction and real-world close-up",
                f"Hero wide shot locking '{keyword}' payoff before the final cut",
            ]
        elif has_anime_real:
            is_bike_q = bool(re.search(r"\b(bike|motorcycle|scooter|superbike|helmet|exhaust|two-?wheeler)\b", req.query, re.I))
            char_a = (
                "Solo rider in matte black helmet and armored jacket on wet midnight asphalt"
                if is_bike_q
                else "Live-action protagonist in sharp rim-lit cinematic close-up"
            )
            char_b = (
                "Rain-slicked city flyover with warm sodium streetlamps and reflections"
                if is_bike_q
                else "Photorealistic real-world environment with shallow depth-of-field bokeh"
            )
            style_str = "Photorealistic cinematic lighting, anamorphic 9:16, shallow depth of field"
            sfx_line = "deep cinematic bass riser, crisp mechanical click, exhaust/ambient swell, clean cut"
            actions = [
                f"Low-angle cinematic tracking shot revealing '{keyword}' in moody wet-asphalt lighting",
                f"Tight 35mm close-up as {keyword} catches rim-light reflections",
                "Fast whip-pan across passing motion blur into a razor-sharp hero frame",
                f"Static deadpan wide shot locking '{keyword}' silhouette before the final cut",
                "Over-the-shoulder handheld shot tracking rapid movement",
                f"Macro detail punch-in on '{keyword}' before hard-cutting to black",
            ]
        else:
            style_str = f"{motion}, 1998 PS1 low-poly / 2D anime-meets-reality, flat shading"
            sfx_line = "1 crisp mechanical click, 1 kettle tension riser, deadpan room tone"
            actions = [
                f"character_a_only freezes staring at '{keyword}' about to go wrong",
                f"character_b_only slaps a crooked sticky note while {mechanic.visual_cue.lower()}",
                "character_a_only grips the frame as a red warning badge snaps in",
                "character_b_only stares deadpan into the lens without blinking",
                "character_a_only points at the timer hitting zero",
                f"character_b_only holds up the final '{keyword}' sign",
            ]

        title_kw = " ".join(w.capitalize() if w.islower() else w for w in keyword.split())
        q_all = f"{keyword} {req.query}"
        if re.search(r"\b(bike|motorcycle|scooter|superbike|ev\s+scooter|helmet|exhaust|two-?wheeler)\b", q_all, re.I):
            title_pool = ["Two Wheels, Zero Traffic", "Midnight Exhaust Roar", "Helmet Visor Drops, World Slows", "Street Commuter, Track Soul"]
            pov_pool = ["When the exhaust note wakes the street", "Visor down, city traffic frozen behind", "Nobody expected a commuter bike to move like this"]
        elif re.search(r"\b(car|suv|sedan|supercar|engine|headlight|drift|highway|automobile|showroom|test drive)\b", q_all, re.I):
            title_pool = ["Midnight Headlight Wake-Up", "Silent Sedan, Jet Engine Soul", "Traffic Stops When High-Beams Hit", "Showroom Sleeper Beast"]
            pov_pool = ["When the family sedan wakes up", "Wait till the headlights flicker on", "Nobody expected a family car to sound like this"]
        elif re.search(r"\b(job fair|hiring|walk-?in|career|recruitment|event|expo|workshop|festival|college fest|fest|goa|promote|promo)\b", q_all, re.I):
            title_pool = [f"{title_kw}: Walk-In Portfolio Shock", f"One QR Scan Beats 100 Portals ({title_kw})", f"Show Up Sharp at {title_kw}"]
            pov_pool = [f"Skipping {keyword} while everyone locks offers", "Live recruiters vs. 100 unread portals", "Walk in, scan QR, leave with an interview"]
        elif re.search(r"\b(dad|papa|mom|mummy|wifi|router)\b", q_all, re.I):
            title_pool = ["One Slap Fixes the Router", "Dad vs. The Blinking Red Light", "Whole House Offline in One Second"]
            pov_pool = ["Dad just touched the Wi-Fi router", "Blaming my phone for the blinking red light", "Why does one slap actually fix it?"]
        elif re.search(r"\b(chai|tea|coffee|cold brew|maggi|food|samosa|pizza|biryani|cafe|stall)\b", q_all, re.I):
            title_pool = [f"{title_kw}: 2-Minute Promise, 20-Minute Watch", f"The {title_kw} Kettle Alarm", f"Worth the Wait at {title_kw}"]
            pov_pool = [f"Waiting on a '2-minute' {keyword}", "Three customers staring at an empty cup", "Still steeping—zero apologies"]
        elif re.search(r"\b(wedding|dj|baraat|sangeet|shaadi)\b", q_all, re.I):
            title_pool = ["1 AM Heartbreak on the Baraat Floor", "Uncle Froze Mid-Bhangra", "50 Rupees to Save the Dance Floor"]
            pov_pool = ["DJ drops a sad song at 1 AM", "Half the baraat crying over paneer tikka", "One dhol beat fixes everything"]
        elif re.search(r"\b(landlord|deposit|painting charges|broker)\b", q_all, re.I):
            title_pool = ["The Imaginary Italian Paint Invoice", "Move-In Photos vs. The Broker", "Spotless Flat, Zero Deposit?"]
            pov_pool = ["Showing move-in photos to the landlord", "Suddenly one scratch needs museum restoration", "WhatsApp silence when you send the receipt"]
        else:
            clear_t, clear_p = build_clear_title_and_pov(keyword, req.query)
            title_pool = [clear_t]
            pov_pool = [clear_p]
        creative_title = (
            str(biz_scenario["title"])
            if biz_scenario is not None
            else (str(human_scenario["title"]) if human_scenario is not None else rng.choice(title_pool))
        )
        creative_pov = (
            str(biz_scenario["pov"])
            if biz_scenario is not None
            else (str(human_scenario["pov"]) if human_scenario is not None else rng.choice(pov_pool))
        )

        pov_lines = [
            f"POV: {creative_pov}" if i == 0 else (f"{creative_title.upper()}" if i == beat_count - 1 else f"PART {i + 1}: {creative_title}")
            for i in range(beat_count)
        ]

        signals = build_algorithm_signals(keyword, resolved_hook, [b.spoken_line for b in beats])
        signal_yaml = format_algorithm_signals_yaml(signals)

        if wants_split:
            blocks = []
            for i, b in enumerate(beats):
                part_lines = [
                    f'title: "{_yaml_str(creative_title)}"',
                    f'part: "{part_titles[i]} ({b.time_window})"',
                    f'hook_type: "{resolved_hook}"',
                    f'beat_tag: "{b.beat_tag}"',
                    f'duration: "{target_sec}s"',
                    'aspect_ratio: "9:16"',
                    f'style: "{_yaml_str(style_str)}"',
                    "colors:",
                    '  canvas: "#F7F4EF"',
                    '  ink: "#161618"',
                    '  accent: "#E85D2A"',
                    '  gold: "#D4A359"',
                    f'pov_overlay: "{_yaml_str(pov_lines[i])}"',
                    "characters:",
                    f'  character_a: "{_yaml_str(char_a)}"',
                    f'  character_b: "{_yaml_str(char_b)}"',
                    f'action: "{_yaml_str(actions[i % len(actions)])}"',
                    f'camera: "{cameras[i % len(cameras)]}"',
                    f'transition: "{transitions[i % len(transitions)]}"',
                    f'spoken: "{_yaml_str(b.spoken_line)}"',
                    f'sfx: "{_yaml_str(sfx_line)}"',
                    *(signal_yaml if i == beat_count - 1 else ()),
                ]
                blocks.append(f"#### {part_titles[i]} ({b.time_window})\n```yaml\n" + "\n".join(part_lines) + "\n```")
            full_script = "\n\n".join(blocks)
        else:
            lines = [
                f'title: "{_yaml_str(creative_title)}"',
                f'topic: "{_yaml_str(keyword)}"',
                f'hook_type: "{resolved_hook}"',
                f'duration: "{target_sec}s"',
                'aspect_ratio: "9:16"',
                f'style: "{_yaml_str(style_str)}"',
                "colors:",
                '  canvas: "#F7F4EF"',
                '  ink: "#161618"',
                '  accent: "#E85D2A"',
                '  gold: "#D4A359"',
                f'pov_overlay: "POV: {_yaml_str(creative_pov)}"',
                "characters:",
                f'  character_a: "{_yaml_str(char_a)}"',
                f'  character_b: "{_yaml_str(char_b)}"',
                "scenes:",
                *[
                    f'  - part: "{part_titles[i]} ({b.time_window})"\n    beat_tag: "{b.beat_tag}"\n    action: "{_yaml_str(actions[i % len(actions)])}"\n    camera: "{cameras[i % len(cameras)]}"\n    transition: "{transitions[i % len(transitions)]}"\n    spoken: "{_yaml_str(b.spoken_line)}"'
                    for i, b in enumerate(beats)
                ],
                f'sfx: "{_yaml_str(sfx_line)}"',
                *signal_yaml,
            ]
            full_script = "```yaml\n" + "\n".join(lines) + "\n```"
        return KeywordScriptResult(
            keyword=keyword,
            hook_type=resolved_hook,
            target_duration_seconds=target_sec,
            estimated_duration_seconds=round(total_words / WORDS_PER_SECOND, 1),
            total_words=total_words,
            beats=beats,
            algorithm_signals=signals,
            full_script=full_script,
        )

    meme_hint = f" Optional viral payoff cue: '{meme_line}'." if meme_line else ""
    return provider.generate_structured(
        system_prompt=(
            f"{build_3step_system_prompt(resolved_hook)}\n"
            f"Write a {target_sec}-second ({beat_count}-beat, ~{target_total_words} spoken words at 2.3 w/s) "
            f"viral comedy script for '{keyword}' in tone '{req.tone}'. "
            f"Creative angle: {brief.logical_angle}. Hook idea: {brief.hook_strategy}.{meme_hint} "
            "Do NOT output internal labels like viral_score, research_grounding, logical_angle, or CSS metrics. "
            "Keep product claims factual and the humor aimed at the situation, not the product. Replace profanity with [BEEP] and one brief beep SFX cue."
        ),
        user_prompt=(
            f"Keyword: {keyword}\nHook type: {resolved_hook}\nTarget duration: {target_sec} seconds\n"
            f"News context: {brief.google_news_signals}\nTarget total words: {target_total_words}"
        ),
        schema=KeywordScriptResult,
        temperature=0.85,
    )
