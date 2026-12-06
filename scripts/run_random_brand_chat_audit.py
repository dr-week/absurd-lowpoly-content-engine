"""Automated Random Brand & Messy Human Prompt Chat Audit Script.

Fuzzes POST /chat across random brands, bikes/cars, messy human phrasings
(e.g. 'Need script for cinematic viral bike ads , of 10 sec'), varied
durations, and part counts. Checks YAML validity, leaks, dangling endings,
subject-domain accuracy, style accuracy, relatable titles, and pacing, and
logs results to `logs/audit/random_brand_chat_audit.jsonl`.
"""

from __future__ import annotations

import json
import random
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import yaml
from fastapi.testclient import TestClient

from absurd_engine.api import create_app
from absurd_engine.config import EngineSettings

LEAK_MARKERS = (
    "viral_score:",
    "surprise_score:",
    "curiosity_score:",
    "research_grounding:",
    "logical_angle:",
    "hook_strategy:",
    "cubic-bezier",
    "1080x1920",
)

DANGLING_ENDINGS = (
    "the.", "a.", "an.", "in.", "on.", "at.", "to.", "for.", "of.",
    "with.", "into.", "while.", "now.", "and.", "or.", "but.", "like.",
    "before.", "after.", "until.", "unless.", "when.", "if.",
)

BRAND_CAMPAIGNS: list[tuple[str, str]] = [
    ("KalaBrew Cold Brew Coffee", "D2C beverage launch"),
    ("GlowDrop Vitamin-C Serum", "skincare before/after"),
    ("VoltX Urban EV Scooter", "bike commercial"),
    ("ApexR 300 Superbike", "bike ads"),
    ("Veloce Turbo Sedan", "car ad"),
    ("CareerSnap AI Resume Builder", "SaaS product demo"),
    ("CrunchLab Protein Bar", "fitness snack"),
    ("ChaiTapri Express", "quick-commerce food"),
    ("SwiftPay Zero-Fee UPI App", "fintech app"),
    ("Goa Tech Job Fair", "event promo"),
    ("Pune Indie College Fest", "event promo"),
]

STYLES = ["anime + real world", "cinematic", "in Hinglish", "deadpan"]
DURATIONS = [10, 12, 15, 20, 24, 30]
PARTS = [2, 3, 4, 5]


def run_audit(count: int = 20, seed: int | None = None) -> list[dict[str, object]]:
    rng = random.Random(seed)
    root = Path(__file__).resolve().parents[1]
    audit_path = root / "logs" / "audit" / "random_brand_chat_audit.jsonl"
    audit_path.parent.mkdir(parents=True, exist_ok=True)

    results: list[dict[str, object]] = []
    with tempfile.TemporaryDirectory() as tmp:
        app = create_app(EngineSettings(llm_provider="mock", db_path=Path(tmp) / "brand_audit.db"))
        client = TestClient(app)

        for idx in range(count):
            brand, campaign_type = rng.choice(BRAND_CAMPAIGNS)
            dur = rng.choice(DURATIONS)
            parts = rng.choice(PARTS)
            style = rng.choice(STYLES)
            use_split = rng.random() > 0.25
            templates = [
                f"Need script for {style} viral {brand} , of {dur} sec",
                f"I need script for {brand} of {dur} sec {parts} parts",
                f"Create a {dur}s viral ad for {brand} divided into {parts} parts, {style}",
                f"Write a {dur}s {parts}-part {campaign_type} script for {brand} with {style}",
                f"{parts} parts, {dur} sec, {brand} {style}",
                f"Give me {dur}s {style} reel for {brand}",
            ]
            prompt = rng.choice(templates) if use_split else rng.choice([templates[0], templates[5]])
            _, expected_parts = (
                (True, parts)
                if re.search(r"\b(\d+)[\s-]*parts?\b", prompt, re.I)
                else (False, 4)
            )

            res = client.post(
                "/chat",
                json={"thread_id": "brand_audit", "messages": [{"role": "user", "content": prompt}]},
            )
            data = res.json()
            script = data.get("script", {})
            reply = str(data.get("reply", ""))
            keyword = str(data.get("keyword", ""))

            issues: list[str] = []
            if res.status_code != 200:
                issues.append(f"http_{res.status_code}")
            if script.get("target_duration_seconds") != dur:
                issues.append(f"duration_mismatch:{script.get('target_duration_seconds')}!={dur}")
            if len(script.get("beats", [])) != expected_parts:
                issues.append(f"part_count_mismatch:{len(script.get('beats', []))}!={expected_parts}")

            est = float(script.get("estimated_duration_seconds", 0.0))
            if abs(est - dur) > 3.5:
                issues.append(f"pacing_drift:{est}s_vs_{dur}s")

            for marker in LEAK_MARKERS:
                if marker.lower() in reply.lower():
                    issues.append(f"leak:{marker}")

            # Subject-domain & style accuracy checks
            if re.search(r"\b(bike|scooter|superbike)\b", prompt, re.I) and "sedan" in reply.lower():
                issues.append("domain_mismatch:bike_got_sedan")
            if "cinematic" in prompt.lower() and "anime" not in prompt.lower() and "2d anime" in reply.lower():
                issues.append("style_mismatch:cinematic_forced_anime")

            for beat in script.get("beats", []):
                spoken = str(beat.get("spoken_line", "")).strip()
                low = spoken.lower()
                last_tok = low.split()[-1] if low.split() else ""
                if last_tok in DANGLING_ENDINGS:
                    issues.append(f"truncated:{low}")
                if re.search(r"\bWait\s+[A-Z]", spoken):
                    issues.append(f"missing_punct:{spoken}")

            yaml_blocks = re.findall(r"```yaml\s*\n([\s\S]*?)```", reply)
            if not yaml_blocks:
                issues.append("missing_yaml")
            for yb in yaml_blocks:
                try:
                    parsed = yaml.safe_load(yb)
                    title = str(parsed.get("title", "")).strip()
                    if not title or title.lower() == keyword.lower():
                        issues.append("unrelatable_or_missing_title")
                except Exception as exc:
                    issues.append(f"invalid_yaml:{exc}")

            entry: dict[str, object] = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "run": idx + 1,
                "brand": brand,
                "campaign_type": campaign_type,
                "prompt": prompt,
                "extracted_keyword": keyword,
                "target_sec": dur,
                "est_sec": est,
                "parts": len(script.get("beats", [])),
                "issues": issues,
                "passed": len(issues) == 0,
            }
            results.append(entry)
            with audit_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")

    return results


if __name__ == "__main__":
    rows = run_audit(count=20)
    passed = sum(1 for r in rows if r["passed"])
    print(f"Random Brand Chat Audit: {passed}/{len(rows)} passed")
    for r in rows:
        status = "PASS" if r["passed"] else f"FAIL {r['issues']}"
        print(f"  [{r['run']:02d}] {status} | {r['brand']} ({r['target_sec']}s/{r['parts']}p) -> kw={r['extracted_keyword']!r}")
