# System Evaluation & Backend Architecture

## 1. Subagent Stress-Test Summary

| Pipeline | Runs / Cases | Pass Rate | Key Metrics |
| :--- | :---: | :---: | :--- |
| `POST /anime-reels/random` | 15 consecutive | 100% (`200 OK`) | `46` lines (`< 80`), `15/15` unique `character_a` & `character_b`, `97%` Viral / `96%` Surprise / `98%` Curiosity |
| `POST /event-reels/generate` | 6 matrix combinations | 100% (`200 OK`) | `34` lines (`< 80`), `32` words, zero close-ups, zero digits |
| `POST /retention-scripts/generate` | 6 topics/formats | 100% (`200 OK`) | `18/18` escalation question triggers valid (`?`), `6/6` comment triggers |
| `POST /posters/generate` & `/storyboard` | 7 payloads | 100% (`200 OK`) | Flat 9:16 framing, icon-only contact pill, 4-frame varied curved banners |
| `POST /stealth-sales/social-diagnose` | 4 situations | 100% (`200 OK`) | 3 calibrated angles, zero slashes, `<= 14` words per reply |
| `POST /ad-buying/evaluate` | 17 boundary & random | 100% (`200 OK`) | Bounded `±15%` shifts, HITL gate at `>= 500`, circuit breaker halt |
| `POST /audit/prompt` | 6 edge cases | 100% (`200 OK`) | Flags empty prompts, wardrobe transitions, generic identity, Flow mismatch |
| Adversarial & Concurrency (`pytest`) | 30 tests | 100% (`30/30`) | Quotes, newlines, `{braces}`, XSS/SQL payloads, 5-thread concurrent SQLite |
| Frontend (`vitest` + `vite build`) | 26 tests (`8` suites) | 100% (`26/26`) | `tsc --noEmit` + `vite build` (`127` modules) clean |

## 2. UI/UX & Chat Updates

- **Chat Composer Fix (`_chat_stream.scss`):** Switched `.chat-composer-row` from a broken 2-column grid to `flex` (`flex: 1 1 auto` textarea + `flex-shrink: 0` buttons) so the voice button, full-width textarea, and Send button align cleanly.
- **Minimal Header & Viewport (`chat_view.ts`, `_chat_layout.scss`, `_layout.scss`):** Removed duplicate `Prompt Studio` / `Stage & Teleprompter` topbar buttons, widened `.surface-main` to `1440px`, and removed the `820px` height cap on `.chat-workspace`.
- **Live Viral % Badge (`chat_stream.ts`) & Slash Chip (`chat_prompts.ts`):** Added `/ Anime Reel <10s` slash chip and live `Viral XX% · YYL` pill on assistant replies.
