# Upgrade & Extension Guide

This guide gives step-by-step contracts for safely extending the Absurd Studio content engine.

## 1. Script Generation Pipeline (3-Step Open Loop + 6-Signal Layer)
Every generated script flows through three isolated responsibilities:
1. **Hook Resolution (`hook_archetypes`):**
   - `resolve_hook_type(hook_type, query)` resolves `"auto"`, `"curiosity"`, or `"rage_bait"`.
   - `apply_hook_archetype(topic, base_line, hook_type)` produces a 5–7 word opening hook paired with `[ASK - CURIOSITY]` or `[ASK - RAGE BAIT]`.
2. **Retention Pacing (`retention_pacing`):**
   - Beat `0`: `[ASK - CURIOSITY]` or `[ASK - RAGE BAIT]` (0–3s open loop).
   - Middle beats `1..N-2`: `[STRENGTHEN]` (escalate stakes without resolving).
   - Final beat `N-1`: `[ANSWER]` (delayed payoff + niche follow promise).
3. **6-Signal Optimizer (`algorithm_signals`):**
   - Populates `AlgorithmSignals` (`views_hook`, `likes_relevance`, `comments_trigger`, `shares_relatability`, `saves_value`, `follows_cta`).
   - `validate_algorithm_signals(signals, beat_tags)` returns `[]` when all 3-step tags and all 6 signals are valid.

## 2. Chat & Feedback Endpoints (`src/absurd_engine/api.py`)
- `POST /chat`: Accepts `{ messages, message?, hook_type?, duration_seconds?, active_topic?, thread_id? }`. Returns `{ reply, is_mock, keyword, script }`.
- `POST /chat/feedback`: Accepts `{ message_id, vote ("up"|"down"), content }`. Logs to `logs/chat/feedback.jsonl` and routes `"down"` votes to `logs/errors/error_findings.jsonl`.
- `POST /research/learn` & `POST /research/improve-db`: Safely fetches/sanitizes external insights into SQLite FTS5 (`learned:*`) with rollback via `POST /research/purge-learned`.

## 3. Adding New Capabilities Safely
- **Keep modules < 150 lines:** Create a new micro-module rather than appending to large files.
- **Maintain parity:** Update both Python (`src/absurd_engine/`) and TypeScript (`web/src/engine/`).
- **Test before committing:** Always run `./scripts/dev_check.sh`.
