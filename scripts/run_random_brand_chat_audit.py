"""Automated Random Brand & Viral Marketing Chat Audit Script.

Generates random brand marketing scripts across varied durations, part counts,
and visual styles via POST /chat, audits quality/YAML/leaks/pacing, and writes
structured JSONL logs to `logs/audit/random_brand_chat_audit.jsonl` (in addition
to automatic `logs/chat/` turn logs).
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
)

BRAND_CAMPAIGNS: list[tuple[str, str]] = [
    ("KalaBrew Cold Brew Coffee", "D2C beverage launch"),
    ("GlowDrop Vitamin-C Serum", "skincare before/after"),
    ("VoltX Urban EV Scooter", "auto commercial"),
    ("CareerSnap AI Resume Builder", "SaaS product demo"),
    ("CrunchLab Protein Bar", "fitness snack"),
    ("ChaiTapri Express", "quick-commerce food"),
    ("SwiftPay Zero-Fee UPI App", "fintech app"),
    ("KicksVault Sneaker Drop", "streetwear hype"),
    ("Goa Tech Job Fair", "event promo"),
    ("Pune Indie College Fest", "event promo"),
]

STYLES = ["anime + real world", "cinematic", "in Hinglish", "deadpan"]
DURATIONS = [10, 12, 15, 20, 24, 30]
PARTS = [2, 3, 4, 5]


def run_audit(count: int = 12, seed: int | None = None) -> list[dict[str, object]]:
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
            templates = [
                f"Create a {dur}s viral ad for {brand} divided into {parts} parts, {style}",
                f"Write a {dur}s {parts}-part {campaign_type} script for {brand} with {style}",
                f"{parts} parts, {dur} sec, {brand} {style}",
            ]
            prompt = rng.choice(templates)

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
            if len(script.get("beats", [])) != parts:
                issues.append(f"part_count_mismatch:{len(script.get('beats', []))}!={parts}")

            est = float(script.get("estimated_duration_seconds", 0.0))
            if abs(est - dur) > 3.5:
                issues.append(f"pacing_drift:{est}s_vs_{dur}s")

            for marker in LEAK_MARKERS:
                if marker.lower() in reply.lower():
                    issues.append(f"leak:{marker}")

            for beat in script.get("beats", []):
                spoken = str(beat.get("spoken_line", "")).strip().lower()
                last_tok = spoken.split()[-1] if spoken.split() else ""
                if last_tok in DANGLING_ENDINGS:
                    issues.append(f"truncated:{spoken}")

            yaml_blocks = re.findall(r"```yaml\s*\n([\s\S]*?)```", reply)
            if not yaml_blocks:
                issues.append("missing_yaml")
            for yb in yaml_blocks:
                try:
                    yaml.safe_load(yb)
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
    rows = run_audit(count=12, seed=42)
    passed = sum(1 for r in rows if r["passed"])
    print(f"Random Brand Chat Audit: {passed}/{len(rows)} passed")
    for r in rows:
        status = "PASS" if r["passed"] else f"FAIL {r['issues']}"
        print(f"  [{r['run']:02d}] {status} | {r['brand']} ({r['target_sec']}s/{r['parts']}p) -> kw={r['extracted_keyword']!r}")
