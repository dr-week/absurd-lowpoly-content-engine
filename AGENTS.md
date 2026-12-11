# AGENTS.md — AI & Developer System Guide

Welcome to **Absurd Low-Poly & Anime-Meets-Reality Content Engine**. Read this file first before modifying or upgrading any code.

## 1. System Architecture
- **Backend (`src/absurd_engine/`):** FastAPI (`api.py`), Pydantic schemas (`schemas.py`), SQLite + FTS5 storage (`storage.py`, `knowledge_db.py`), safe internet learning (`research_learner.py`), and micro-modular script generators (`generators/`).
- **Frontend (`web/src/`):** Vite + TypeScript studio UI (`ui/chat/`, `ui/stage/`, `ui/logs_view.ts`) and client-side script/chat engines (`engine/script/`, `engine/chat/`).
- **Micro-Modular Core (3-Step Open-Loop + 6-Signal IG Optimizer):**
  - Hook Archetypes (`curiosity`, `rage_bait`, `auto`): `src/absurd_engine/generators/hook_archetypes.py` ↔ `web/src/engine/script/hook_archetypes.ts`
  - 3-Step Retention Pacing (`[ASK - ...]`, `[STRENGTHEN]`, `[ANSWER]`): `src/absurd_engine/generators/retention_pacing.py` ↔ `web/src/engine/script/retention_pacing.ts`
  - 6-Signal IG Optimizer & Validator (`views`, `likes`, `comments`, `shares`, `saves`, `follows`): `src/absurd_engine/generators/algorithm_signals.py` ↔ `web/src/engine/script/algorithm_signals.ts`
- **Auto-Indexed Reference:** See `docs/CODEBASE_INDEX.md` for a full symbol/file map.
- **Junior Developer Workflow:** See [`docs/JUNIOR_DEVELOPER_GUIDE.md`](docs/JUNIOR_DEVELOPER_GUIDE.md) for a small-step orientation, prompt rules, and safe verification workflow.

## 2. Non-Negotiable Engineering Rules
1. **Strict Micro-Modular Limit (< 150 Lines):** Every new module (and every isolated script-engine module listed above) must remain **strictly under 150 lines**. Split new responsibilities into focused helper modules rather than growing existing files.
2. **Backend ↔ Frontend 1:1 Parity:** Any change to hook archetypes, retention beat tags, 6-signal fields, or keyword/style parsing **must** be mirrored across both Python (`src/absurd_engine/`) and TypeScript (`web/src/engine/`).
3. **Anti-Leak & Clean Reply Rules:** Never emit internal scoring/debug markers (`viral_score:`, `research_grounding:`, `logical_angle:`, `hook_strategy:`, `cubic-bezier`, `1080x1920`) inside `full_script` / chat replies. Use `ig_signals:` in YAML text (while keeping `algorithm_signals` in JSON schemas) so anti-bleed tests stay clean.
4. **Pacing & Truncation Safety:** Spoken lines target `2.3 words/sec`. Keep hook variants concise (5–7 words) so 10-second scripts do not get chopped mid-phrase.
5. **Toolchain:** Use `uv run ...` for Python and `pnpm --dir web ...` (never `npm`) for frontend build/test commands.
6. **Git Hygiene:** Tests append to `logs/`. Run `git checkout -- logs/` before committing, and `git pull --rebase origin main` before pushing.

## 3. Quick Upgrade Recipes
- **Add a new Hook Archetype:** Update `HookType` + `apply_hook_archetype` in `hook_archetypes.py` and `hook_archetypes.ts`, then add a unit test in `tests/test_retention_3step_signals.py` and `web/tests/retention_signals.test.ts`.
- **Add a Business/Niche Scenario:** Add to `_RANDOM_BUSINESS_MARKETING_SCENARIOS` in `keyword_script_builder.py` and `bizScenarios` in `web/src/engine/chat/chat_prompts.ts`.
- **Add an API Endpoint:** Register route in `src/absurd_engine/api.py`, add request/response models in `src/absurd_engine/schemas.py`, and test with `TestClient(create_app(...))`.
- **Add a UI Component:** Create a focused view module (< 150 lines) under `web/src/ui/` and wire it into `chat_view.ts` or `stage_view.ts`.

## 4. Mandatory Verification Command
Run `./scripts/dev_check.sh` before every commit:
```bash
./scripts/dev_check.sh
```
This enforces the `< 150` line micro-module guard, runs all `pytest` backend tests, runs `tsc --noEmit && vite build`, runs `vitest`, and runs the 104-story `test:harness` check.
