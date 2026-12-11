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

- **0ms Local Compile Latency:** Deterministic script & YAML generation runs synchronously in-browser, with optional FastAPI (`/scripts/from-keyword`), Chrome Gemini Nano (`LanguageModel`), and BYOK (`Gemini`, `Groq`, `OpenRouter`).
- **Structured Design-Language Prompts:** Outputs `9:16 (1080x1920)` YAML prompts with `design_language`, `colors`, `viral_mechanics` (`97%` Viral / `96%` Surprise / `98%` Curiosity), randomized `character_a` / `character_b`, `scenes` (`action`, `camera`, `transition`, `spoken`), and `sfx` — or splits into 4 titled copyable cards when asked (`split in 4 parts`).
- **Automated Test Coverage:** `37` backend `pytest` tests and `27` frontend `vitest` tests (`8` suites), plus `tsc --noEmit && vite build` (`127` modules) and sub-5ms `mcp_fast_smoke_test`.

---

## Backend API & 26-Tool MCP Server

- `POST /scripts/from-keyword` — Any-keyword, defaults to 10 seconds (`2.3 w/s`), honors explicit duration; structured YAML prompt or 4-part split script.
- `POST /anime-reels/generate`, `/anime-reels/random` & `/anime-reels/ab-arena` — `<10s` 9:16 split YAML prompts, 3-variant A/B Hook Arena, SQLite anti-repetition, Winners Memory (`/metrics`, `/winners`), and `/bundle` export.
- `POST /event-reels/generate`, `/retention-scripts/generate`, `/posters/generate`, `/posters/storyboard` — Commercial event reels, 5-part retention scripts, and 9:16 posters.
- `POST /audit/prompt`, `GET /viral-bank`, `POST /stealth-sales/*`, `POST /ad-buying/evaluate` — Continuity auditor, Danger.Labs bank, stealth sales, and bounded `±15%` ad-buying guardrails.
- `POST /mcp` & `absurd-mcp` (`stdio`) + `/ui/*` — 26-tool MCP server ([`mcp_config.example.json`](mcp_config.example.json)) controlling all generators, `UIController` buttons, `ui_batch_actions`, and `mcp_fast_smoke_test`.

**Docs:** [Codebase Index](docs/CODEBASE_INDEX.md) · [Junior Developer Guide](docs/JUNIOR_DEVELOPER_GUIDE.md) · [System Eval & API](docs/SYSTEM_EVAL_AND_API.md) · [Free APIs & Integration Plan](docs/FREE_APIS_AND_INTEGRATION_PLAN.md) · [Chatbot Stress Test](docs/CHATBOT_STRESS_TEST.md)

---

## How to Execute

```bash
# 1. Frontend Web App (http://localhost:5173)
pnpm --dir web install && pnpm --dir web dev

# 2. FastAPI Backend (http://localhost:8000)
uv run uvicorn absurd_engine.api:app --reload --port 8000

# 3. MCP Server (stdio for Cursor / Claude Desktop / CLI agents)
uv run python -m absurd_engine.mcp_server   # or: absurd-mcp

# 4. Run All Tests & Production Build
uv run --with pytest --with pytest-asyncio pytest -q
pnpm --dir web build && pnpm --dir web test
```
