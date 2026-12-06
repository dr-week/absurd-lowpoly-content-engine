"""Ultimate Randomized Chat, Research, Multi-Turn & Error-Finding Automation.

Runs 30 unseeded randomized prompts + multi-turn refinements + /chat/suggest +
/research/learn + /research/improve-db + /research/purge-learned, auto-writes
chat logs (`logs/chat/`), audit logs (`logs/audit/ultimate_automation_report.jsonl`),
and error-finding logs (`logs/errors/error_findings.jsonl`).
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
from scripts.run_random_brand_chat_audit import (
    BRAND_CAMPAIGNS,
    DANGLING_ENDINGS,
    DURATIONS,
    LEAK_MARKERS,
    PARTS,
    STYLES,
)


def run_ultimate_automation(count: int = 30) -> dict[str, object]:
    root = Path(__file__).resolve().parents[1]
    audit_path = root / "logs" / "audit" / "ultimate_automation_report.jsonl"
    error_path = root / "logs" / "errors" / "error_findings.jsonl"
    audit_path.parent.mkdir(parents=True, exist_ok=True)
    error_path.parent.mkdir(parents=True, exist_ok=True)

    rng = random.Random()
    passed = 0
    errors_found: list[dict[str, object]] = []

    with tempfile.TemporaryDirectory() as tmp:
        app = create_app(EngineSettings(llm_provider="mock", db_path=Path(tmp) / "ultimate.db"))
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
                json={"thread_id": "ultimate_auto", "messages": [{"role": "user", "content": prompt}]},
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

            # Also check /chat/suggest on the brand
            sug_res = client.get("/chat/suggest", params={"q": brand.split()[0]})
            if sug_res.status_code != 200:
                issues.append(f"suggest_http_{sug_res.status_code}")

            row = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "run": idx + 1,
                "prompt": prompt,
                "keyword": keyword,
                "target_sec": dur,
                "est_sec": est,
                "parts": len(script.get("beats", [])),
                "issues": issues,
                "passed": len(issues) == 0,
            }
            with audit_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

            if issues:
                errors_found.append(row)
                with error_path.open("a", encoding="utf-8") as efh:
                    efh.write(json.dumps(row, ensure_ascii=False) + "\n")
            else:
                passed += 1

        # Multi-turn refinement + learning & safe rollback verification
        t1 = client.post("/chat", json={"thread_id": "ultimate_auto", "messages": [{"role": "user", "content": "VoltX Urban EV Scooter 18s"}]}).json()
        t2 = client.post(
            "/chat",
            json={
                "thread_id": "ultimate_auto",
                "messages": [
                    {"role": "user", "content": "VoltX Urban EV Scooter 18s"},
                    {"role": "assistant", "content": t1["reply"]},
                    {"role": "user", "content": "split in 3 parts"},
                ],
            },
        ).json()
        multi_ok = len(t2.get("script", {}).get("beats", [])) == 3 and t2.get("script", {}).get("target_duration_seconds") == 18

        learn_res = client.post("/research/learn", json={"topic": "VoltX Urban EV Scooter"}).json()
        purge_res = client.post("/research/purge-learned").json()

    return {
        "total_runs": count,
        "passed": passed,
        "errors_count": len(errors_found),
        "multi_turn_ok": multi_ok,
        "learned_id": learn_res.get("rec_id"),
        "purged": purge_res,
        "audit_log": str(audit_path),
        "error_log": str(error_path),
    }


if __name__ == "__main__":
    summary = run_ultimate_automation(count=30)
    print(json.dumps(summary, indent=2))
    if summary["errors_count"] != 0 or not summary["multi_turn_ok"]:
        raise SystemExit(1)
