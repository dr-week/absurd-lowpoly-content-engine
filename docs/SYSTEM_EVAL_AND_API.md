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
| `POST /scripts/from-keyword` | 4+ durations (`10s`–`30s`) | 100% (`200 OK`) | Structured `design_language` YAML by default, 4-part split on demand, `0` audit issues |
| `POST /mcp` (`23` tools) & `absurd-mcp` | `stdio` + HTTP + `ui_batch_actions` | 100% (`200 OK`) | Sub-5ms `mcp_fast_smoke_test`, full `UIController` button & chat automation |
| Adversarial & Concurrency (`pytest`) | 37 tests | 100% (`37/37`) | Quotes, newlines, `{braces}`, XSS/SQL payloads, 5-thread concurrent SQLite |
| Frontend (`vitest` + `vite build`) | 27 tests (`8` suites) | 100% (`27/27`) | `tsc --noEmit` + `vite build` (`127` modules) clean |

## 2. Minimalist UI/UX & Execution Flow

- **3-Tab Dock + Profile Menu (`shell.ts`, `profile_menu.ts`):** Bottom dock streamlined to `Chat`, `Stage`, and `Saved`; `Settings & Tools` (`Studio`, `Viral Stats`, `Logs`) and `Theme` (`Studio` / `Noir`) live inside the single top-right Profile popover.
- **Minimal Chat Workspace (`chat_composer.ts`, `chat_stream.ts`, `chat_sidebar.ts`):** Clean `42px`-aligned composer with silent `Tab` autocomplete, `autoNameThread`, thread search/pin/rename, hover-reveal controls, and `More ▾` export (`.txt` / `.srt`).
