"""Micro-module: Creator Slang, Hinglish Idioms, Viral Dialogs & Word Meanings Dictionary."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from absurd_engine.dictionary.creator_dialogs import CREATOR_DIALOGS
from absurd_engine.dictionary.gen_z_slangs import GEN_Z_SLANGS
from absurd_engine.dictionary.hinglish_idioms import HINGLISH_IDIOMS


class DictionaryEntry(BaseModel):
    term: str = Field(..., min_length=1)
    category: Literal["slang", "hinglish", "creator", "dialog"] = "slang"
    meaning: str = Field(..., min_length=2)
    example_dialog: str = Field(..., min_length=2)
    best_beat: Literal["hook", "escalation", "payoff"] = "payoff"


_CORE_DICTIONARY: list[DictionaryEntry] = [
    DictionaryEntry(term="Delulu", category="slang", meaning="Playfully delusional confidence despite obvious reality.", example_dialog="Being this delulu should honestly require a license.", best_beat="payoff"),
    DictionaryEntry(term="Cooked", category="slang", meaning="Completely doomed, exhausted, or caught in an impossible situation.", example_dialog="One glance at the timer—we are officially cooked.", best_beat="escalation"),
    DictionaryEntry(term="Let Him Cook", category="dialog", meaning="Let someone execute a bold or risky idea uninterrupted.", example_dialog="Wait—nobody interrupt, just let him cook.", best_beat="escalation"),
    DictionaryEntry(term="Jugaad", category="hinglish", meaning="Clever, improvised hack or workaround using minimal resources.", example_dialog="Held the entire launch together with pure tape and jugaad.", best_beat="payoff"),
    DictionaryEntry(term="Kalesh", category="hinglish", meaning="Sudden dramatic argument, household chaos, or petty conflict.", example_dialog="One innocent comment started full-scale kalesh at 11 PM.", best_beat="escalation"),
    DictionaryEntry(term="Bhasad", category="hinglish", meaning="Total confusion, messy crowd chaos, or disorganized panic.", example_dialog="Two seconds after opening gates, pure bhasad broke out.", best_beat="escalation"),
    DictionaryEntry(term="Scene Sort Hai", category="hinglish", meaning="Everything is handled, under control, or smoothly arranged.", example_dialog="Relax bhai, scene sort hai—mostly.", best_beat="payoff"),
    DictionaryEntry(term="Paisa Vasool", category="hinglish", meaning="Completely worth every rupee spent; high value.", example_dialog="Ten seconds of pure chaos—total paisa vasool.", best_beat="payoff"),
    DictionaryEntry(term="Chalta Hai", category="hinglish", meaning="Casual 'good enough' attitude that ignores small flaws.", example_dialog="Famous last words before launch: chalta hai yaar.", best_beat="hook"),
    DictionaryEntry(term="Main Character", category="slang", meaning="Acting as if the entire world revolves around your dramatic moment.", example_dialog="Walking out in slow motion like the main character.", best_beat="hook"),
    DictionaryEntry(term="Rent Free", category="slang", meaning="An idea or awkward memory stuck in your head nonstop.", example_dialog="That 'you too' reply still lives rent free at 3 AM.", best_beat="payoff"),
    DictionaryEntry(term="Ghosting", category="slang", meaning="Suddenly stopping all replies and vanishing without explanation.", example_dialog="Loved the pitch on Monday, full ghosting by Friday.", best_beat="escalation"),
    DictionaryEntry(term="Rage Bait", category="creator", meaning="A polarizing hot take designed to trigger debate in comments.", example_dialog="Hot take: most reels fail in the first two seconds.", best_beat="hook"),
    DictionaryEntry(term="Open Loop", category="creator", meaning="An unresolved question or premise that keeps viewers watching.", example_dialog="Wait—why did nobody notice the real mistake here?", best_beat="hook"),
    DictionaryEntry(term="Thumb-Stop", category="creator", meaning="An opening visual or line that halts fast scrolling immediately.", example_dialog="Stop scrolling—this three-second flaw costs half your views.", best_beat="hook"),
    DictionaryEntry(term="No Cap", category="slang", meaning="No lie; stating something genuinely or without exaggeration.", example_dialog="No cap, that single line doubled our watch time.", best_beat="payoff"),
    DictionaryEntry(term="Lowkey", category="slang", meaning="Quietly, subtly, or secretly true.", example_dialog="Lowkey everyone checks the fridge twice hoping food spawned.", best_beat="escalation"),
    DictionaryEntry(term="Vibe Check", category="slang", meaning="Quickly testing the mood or energy of a person or room.", example_dialog="Walked in for a vibe check, walked out confused.", best_beat="hook"),
    DictionaryEntry(term="Touch Grass", category="slang", meaning="Step outside and disconnect from screens or online drama.", example_dialog="Fourteen minutes editing 'haha okay'—go touch grass.", best_beat="payoff"),
    DictionaryEntry(term="Ratio", category="slang", meaning="When replies or disagreements outnumber likes on a post.", example_dialog="Posted a bold claim and got ratioed in four minutes.", best_beat="payoff"),
    DictionaryEntry(term="Plot Twist", category="dialog", meaning="An unexpected turn that flips the setup upside down.", example_dialog="Plot twist: the bug was actually our best feature.", best_beat="escalation"),
    DictionaryEntry(term="Deadpan", category="creator", meaning="Delivering absurd or chaotic lines with a completely straight face.", example_dialog="Staring deadpan into the lens while the timer hits zero.", best_beat="payoff"),
    *[DictionaryEntry(**item) for item in (*GEN_Z_SLANGS, *HINGLISH_IDIOMS, *CREATOR_DIALOGS)],  # type: ignore[arg-type]
]

_CUSTOM_ENTRIES: list[DictionaryEntry] = []


def list_dictionary(q: str = "", category: str | None = None) -> list[DictionaryEntry]:
    """Search or list slang, Hinglish, creator terms, dialogs, and word meanings."""
    items = [*_CORE_DICTIONARY, *_CUSTOM_ENTRIES]
    if category:
        cat = category.strip().lower()
        items = [e for e in items if e.category == cat]
    needle = q.strip().lower()
    if needle:
        items = [
            e
            for e in items
            if needle in e.term.lower()
            or needle in e.meaning.lower()
            or needle in e.example_dialog.lower()
        ]
    return items


def lookup_word(term: str) -> DictionaryEntry | None:
    """Look up exact meaning and example dialog for a word or slang term."""
    target = term.strip().lower()
    for entry in [*_CORE_DICTIONARY, *_CUSTOM_ENTRIES]:
        if entry.term.lower() == target:
            return entry
    return None


def add_dictionary_entry(entry: DictionaryEntry) -> DictionaryEntry:
    """Add or update a custom word, slang, meaning, and dialog in memory."""
    for idx, existing in enumerate(_CUSTOM_ENTRIES):
        if existing.term.lower() == entry.term.lower():
            _CUSTOM_ENTRIES[idx] = entry
            return entry
    _CUSTOM_ENTRIES.append(entry)
    return entry
