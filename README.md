# Absurd Low-Poly Studio

[![Deploy Absurd Studio to GitHub Pages](https://github.com/dr-week/absurd-lowpoly-content-engine/actions/workflows/deploy-pages.yml/badge.svg)](https://github.com/dr-week/absurd-lowpoly-content-engine/actions/workflows/deploy-pages.yml)
[![Sync Live India Trends & News](https://github.com/dr-week/absurd-lowpoly-content-engine/actions/workflows/sync-trends.yml/badge.svg)](https://github.com/dr-week/absurd-lowpoly-content-engine/actions/workflows/sync-trends.yml)

**Live Demo:** [https://dr-week.github.io/absurd-lowpoly-content-engine/](https://dr-week.github.io/absurd-lowpoly-content-engine/)

A **local-first, zero-backend content creation studio** for 1998 PS1/N64 ultra low-poly absurdist Indian comedy shorts, retention-engineered 5-beat scripts, and 9:16 creator tooling.

---

## Preview

| Desktop Studio (1440×900) | Mobile Studio (375×812) |
| :---: | :---: |
| ![Desktop Studio](docs/screenshots/desktop-studio.png) | ![Mobile Studio](docs/screenshots/mobile-studio.png) |

---

## Problem → Architecture → Trade-offs

- **Problem:** Short-form creators need fast script pacing math, teleprompter rehearsal, and 9:16 safe-zone checks without leaking API keys or waiting on cloud round-trips.
- **Architecture:** Zero-framework modular TypeScript (`<150` lines per module) backed by **IndexedDB** (`scripts`, `chat_threads`, `vault`, `profiles`), **`BroadcastChannel`** multi-tab sync, and **Web Crypto (`PBKDF2` + `AES-256-GCM`)** for client-side BYOK key storage.
- **Trade-offs:** Choosing local-first IndexedDB + `sessionStorage` ephemeral keys eliminates backend hosting costs and server-side key exposure, at the trade-off of per-browser state (mitigated by `navigator.storage.persist()` and JSON export).

---

## System Data Flow

```mermaid
flowchart LR
  UI["Zero-Framework TypeScript UI<br/>(Studio · Stage · AI Chat)"] --> Compiler["5-Beat Retention Compiler<br/>(2.3 w/s + Pause Penalties)"]
  Compiler --> Stage["Teleprompter & 9:16 Safe-Zone"]
  UI --> Vault["Web Crypto Vault<br/>(PBKDF2 + AES-256-GCM)"]
  UI --> IDB[("IndexedDB<br/>(Scripts · Threads · Vault)")]
  IDB <--> BC["BroadcastChannel<br/>(Multi-Tab Sync)"]
  Vault --> Session["sessionStorage<br/>(Ephemeral BYOK Keys)"]
```

---

## Quantified Engineering Metrics

- **0ms Local Compile Latency:** Deterministic 5-beat script compilation (`hook → setup → escalation → climax → loop`) runs synchronously in-browser.
- **Sub-80 LOC Split YAML Reels:** `<10s` 9:16 Anime-Meets-Reality prompts (`46` lines avg) split cleanly into `script_parts:` and `visual_parts:` with procedural character variation (`15/15` unique pairs verified), zero numeric digits, and `97%` Viral / `96%` Surprise / `98%` Curiosity scores.
- **Automated Test Coverage:** `30` backend `pytest` tests (including adversarial/XSS/concurrency hardening) and `26` frontend `vitest` tests (`8` suites), plus `tsc --noEmit && vite build`.
- **Lean Production Bundle:** Core CSS (`~8.7 kB` gzip) and core engine JS (`~5.0 kB` gzip) with route-level code splitting for Stage (`~4.4 kB` gzip) and Chat (`~7.3 kB` gzip).

---

## Backend API Endpoints

- `POST /anime-reels/generate` & `POST /anime-reels/random` — `<10s` 9:16 split YAML prompts with SQLite anti-repetition context (`GET /anime-reels`, `GET /anime-reels/{id}`).
- `POST /event-reels/generate` — `<10s` wide+drone commercial/job-drive YAML prompts (`ZERO close-ups`, `ZERO numbers`).
- `POST /retention-scripts/generate` — 5-part behavioral retention scripts (`Curiosity Hook` → `Cognitive Disruption` → `Why/What Escalation` → `Loop Closure` → `Comment Trigger`).
- `POST /posters/generate` & `POST /posters/storyboard` — Flat front-facing 9:16 invitations & 4-frame story carousels.
- `POST /audit/prompt` — Continuity & wardrobe-conflict auditor (ported from `Prompting-Buddha`).
- `GET /viral-bank` — Curated Viral Hook+Joke+Meme bank, Client Education pillars, Danger.Labs growth playbook, Motion Graphics taxonomy, and 9:16 Design Presets.
- `POST /stealth-sales/reply` & `POST /stealth-sales/social-diagnose` — Zero-slash WhatsApp stealth sales & calibrated social replies.
- `POST /ad-buying/evaluate` — Bounded `±15%` ad-buying guardrail, creative fatigue detector, and circuit breaker.

See [docs/SYSTEM_EVAL_AND_API.md](docs/SYSTEM_EVAL_AND_API.md) for full evaluation metrics and architecture details.

---

## Quick-Start Local Dev

```bash
# Install frontend dependencies
npm --prefix web install

# Start Vite dev server
npm --prefix web run dev

# Run TypeScript check + production build
npm --prefix web run build

# Run Vitest unit tests
npm --prefix web test

# Run backend FastAPI test suite
uv run --with pytest --with pytest-asyncio pytest
```
