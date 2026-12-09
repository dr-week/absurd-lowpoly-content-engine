"""Micro-module: Subject-Grounded Logical 4-Beat Story Arcs for the Hybrid Engine."""

from __future__ import annotations

import re

_SUBJECT_BEATS: tuple[tuple[str, tuple[str, str, str, str]], ...] = (
    (r"\b(white\s+shirts?|laundry|stain|bleach)\b", (
        "Hot water locks shirt stains in forever.",
        "Bleach actually turns white cotton yellow fast.",
        "Most people scrub hard and ruin fabric.",
        "Soak in cold water and baking soda.",
    )),
    (r"\b(food\s+delivery|delivery|swiggy|zomato|rider)\b", (
        "Why does food delivery always double ETA?",
        "Your order sits ready while riders stack.",
        "Cold fries arrive forty minutes after hunger.",
        "Order direct nearby—hot food in fifteen.",
    )),
    (r"\b(midnight\s+scrolling|scrolling|bed|doomscroll)\b", (
        "Phone light at midnight tricks your brain.",
        "Your eyes see noon instead of sleep.",
        "One short clip turns into two hours.",
        "Charge your phone across the room tonight.",
    )),
    (r"\b(home\s+pasta|pasta|noodles)\b", (
        "Stop rinsing cooked pasta under cold water.",
        "You wash away the starch holding sauce.",
        "That is why sauce slides right off.",
        "Save pasta water and toss it hot.",
    )),
    (r"\b(online\s+carts?|carts?|checkout|shopping)\b", (
        "That cart timer is completely fake pressure.",
        "Stores reset countdowns every time you refresh.",
        "Urgency tricks make you skip price checks.",
        "Wait twenty-four hours—half the hype fades.",
    )),
    (r"\b(morning\s+coffee|coffee)\b", (
        "Coffee right after waking crashes your energy.",
        "Morning cortisol already peaks in hour one.",
        "Caffeine too early causes a 2 PM crash.",
        "Wait sixty minutes—your focus lasts twice longer.",
    )),
    (r"\b(phone\s+charging|charging|battery)\b", (
        "Charging to 100% overnight ages your battery.",
        "Heat at full charge wears cells fastest.",
        "One cheap cable heats twice as much.",
        "Unplug around eighty—your battery lasts years.",
    )),
    (r"\b(job\s+interviews?|interviews?|resume)\b", (
        "Memorized interview answers lose you the offer.",
        "Hiring managers hear the exact same script.",
        "Sharing one real mistake builds instant trust.",
        "Tell a 20-second story with real numbers.",
    )),
    (r"\b(day-?one\s+workouts?|workouts?|gym)\b", (
        "Two-hour workouts on day one make you quit.",
        "Extreme soreness kills momentum by day three.",
        "Consistency beats intensity every single week.",
        "Do twenty minutes today—show up tomorrow.",
    )),
    (r"\b(desk\s+clutter|clutter|messy\s+desk)\b", (
        "A messy desk quietly drains your focus.",
        "Your eyes keep scanning every loose paper.",
        "Mental fatigue hits before work even starts.",
        "Clear three items tonight—start sharp tomorrow.",
    )),
    (r"\b(work\s+emails?|emails?)\b", (
        "Long work emails never get read fully.",
        "Busy teammates skim only the first line.",
        "Burying the ask delays replies for days.",
        "Put your exact question in line one.",
    )),
    (r"\b(grocery\s+bills?|grocery)\b", (
        "Shopping hungry doubles your grocery bill.",
        "Eye-level shelves always hide the priciest packs.",
        "Bottom shelves carry the exact same quality.",
        "Shop with a list—save twenty percent.",
    )),
    (r"\b(cheap\s+earbuds|earbuds|headphones)\b", (
        "Cheap earbuds secretly push you louder.",
        "Weak bass makes you crank the volume.",
        "High volume tires your ears in minutes.",
        "Fit snug tips—clear sound at half volume.",
    )),
    (r"\b(weekend\s+flights?|flights?)\b", (
        "Booking flights Friday night costs the most.",
        "Weekend browsers trigger instant dynamic price jumps.",
        "Cleared cookies alone rarely drop the fare.",
        "Check Tuesday mornings—same seat, lower price.",
    )),
    (r"\b(exam\s+notes|study|notes)\b", (
        "Rereading notes twice tricks your brain.",
        "Familiar words feel like real memory.",
        "Blank-page tests expose gaps right away.",
        "Close the book—write everything you recall.",
    )),
    (r"\b(car\s+ac|ac)\b", (
        "Blasting car AC instantly traps hot air.",
        "Cabin heat needs thirty seconds to escape.",
        "Recirculate mode cools stale air slower first.",
        "Crack two windows first—cool down twice faster.",
    )),
    (r"\b(slow\s+wi-?fi|wi-?fi|router)\b", (
        "Hiding your router behind a TV kills Wi-Fi.",
        "Thick walls and metal block half your signal.",
        "Floor placement wastes range into the ground.",
        "Move it chest-high—instant speed boost.",
    )),
    (r"\b(alarm\s+snoozing|snooze)\b", (
        "Hitting snooze makes you twice as tired.",
        "Nine-minute naps restart a broken sleep cycle.",
        "Sleep inertia lingers for the next hour.",
        "Set one alarm—put it across the room.",
    )),
    (r"\b(first\s+impressions?|impressions?)\b", (
        "People judge first impressions in three seconds.",
        "Rushed posture signals stress before you speak.",
        "Warm eye contact calms the whole room.",
        "Pause one beat, smile, then say hello.",
    )),
    (r"\b(running\s+shoes|shoes)\b", (
        "Tight running shoes cause half of foot pain.",
        "Feet swell during long walks and runs.",
        "Soft foam wears out before the sole.",
        "Leave a thumb-width gap at the toe.",
    )),
    (r"\b(plastic\s+bottles?|bottles?)\b", (
        "Hot car sun breaks down plastic bottles.",
        "Warmth speeds up chemical leaching into water.",
        "Refilling disposable bottles breeds bacteria in cracks.",
        "Switch to steel—cleaner water, zero waste.",
    )),
    (r"\b(milk\s+tea|chai|tea)\b", (
        "Boiling tea leaves too long turns bitter.",
        "High heat pulls harsh tannins out fast.",
        "Adding milk first blocks real leaf flavor.",
        "Simmer gently two minutes—smooth cup every time.",
    )),
)


def match_subject_beats(prompt: str) -> list[str] | None:
    """Return a logical, jargon-free 4-beat arc if prompt matches a known subject."""
    for pattern, beats in _SUBJECT_BEATS:
        if re.search(pattern, prompt, re.IGNORECASE):
            return list(beats)
    return None
