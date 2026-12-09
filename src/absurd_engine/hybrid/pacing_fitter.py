"""Micro-module: 10s Duration Fitter, Wordplay Tightener & Premature-Ending Guard."""

from __future__ import annotations

import re

_FILLER_TIGHTENERS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bcompletely\s+", re.I), ""),
    (re.compile(r"\bactually\s+", re.I), ""),
    (re.compile(r"\bsuddenly\s+", re.I), ""),
    (re.compile(r"\busually\s+", re.I), ""),
    (re.compile(r"\bquietly\s+", re.I), ""),
    (re.compile(r"\bevery\s+single\s+", re.I), "every "),
    (re.compile(r"\bright\s+away\b", re.I), "fast"),
    (re.compile(r"\bevery\s+time\s+you\s+", re.I), "when you "),
    (re.compile(r"\bin\s+bulk\b", re.I), ""),
    (re.compile(r"\bthat\s+is\s+why\b", re.I), "so"),
    (re.compile(r"\bthat's\s+why\b", re.I), "so"),
    (re.compile(r"\bbefore\s+work\s+even\s+starts\b", re.I), "before work starts"),
    (re.compile(r"\byour\s+focus\s+lasts\s+twice\s+longer\b", re.I), "focus lasts twice longer"),
    (re.compile(r"\bfresh\s+food\s+every\s+time\b", re.I), "fresher food"),
    (re.compile(r"\byour\s+deposit\s+lands\s+in\s+minutes\b", re.I), "deposit lands fast"),
)

_PREMATURE_CTA_RE = re.compile(r"\b(save this|share this|follow for|send this|bookmark this)\b", re.I)


def tighten_wordplay(line: str) -> str:
    """Trim padding adverbs and wordy connectors while keeping natural rhythm."""
    s = line
    for pat, repl in _FILLER_TIGHTENERS:
        s = pat.sub(repl, s)
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s+([,.!?])", r"\1", s)
    return s[0].upper() + s[1:] if s else ""


def fit_beats_to_duration(beats: list[str], target_sec: int = 10) -> list[str]:
    """Fit spoken beats to ~2.3 words/sec budget without chopping sentences mid-thought."""
    budget = max(8, round(target_sec * 2.3))
    out = [b.strip() for b in beats]
    if sum(len(b.split()) for b in out) <= budget:
        return out

    for i in range(len(out)):
        out[i] = tighten_wordplay(out[i])
        if sum(len(b.split()) for b in out) <= budget:
            return out

    # Second pass: drop secondary clause after em-dash or comma on middle beats only (preserve hook & ending)
    for i in range(1, max(1, len(out) - 1)):
        for sep in ("—", ", "):
            if sep in out[i]:
                head = out[i].split(sep, 1)[0].strip()
                if len(head.split()) >= 4:
                    out[i] = head.rstrip(".,;:-") + "."
                    break
    # Third pass: trim trailing prepositional phrase on middle beats if still over budget
    for i in range(1, max(1, len(out) - 1)):
        for prep in (" during ", " before ", " without ", " instead "):
            if prep in out[i]:
                head = out[i].split(prep, 1)[0].strip()
                if len(head.split()) >= 3:
                    out[i] = head.rstrip(".,;:-") + "."
                    break
        if sum(len(b.split()) for b in out) <= budget:
            return out
    return out


def check_ending_structure(beats: list[str]) -> dict[str, bool | str]:
    """Verify middle beats don't resolve prematurely and final beat lands a decisive closure."""
    if not beats:
        return {"has_premature_ending": False, "has_clean_closure": False, "note": "No beats"}
    premature = any(bool(_PREMATURE_CTA_RE.search(b)) for b in beats[:-1])
    last = beats[-1].strip()
    clean_closure = bool(last) and not last.endswith("?") and len(last.split()) >= 3
    note = (
        "Premature CTA in middle beat; keep payoff for final [ANSWER]."
        if premature
        else ("Clean open-loop closure on final [ANSWER] beat." if clean_closure else "Final beat needs a decisive statement.")
    )
    return {"has_premature_ending": premature, "has_clean_closure": clean_closure, "note": note}
