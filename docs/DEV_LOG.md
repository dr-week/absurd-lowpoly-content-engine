# Development log

One entry per work session. Newest at the top. Update this file every session so no task is lost.

## 2026-12-11 — API, MCP, random-script test (random part: backend)

Tested part: Python API + Node MCP server + 10 random scripts through the offline generator.

### Results

| Check | Result |
| --- | --- |
| MCP `tools/list` (`mcp/server.mjs`) | PASS — `compile_5beat_script`, `estimate_pacing` listed |
| MCP `estimate_pacing` ("Hello world… [PAUSE - 1s]…") | PASS — 12 words, 6.2s |
| MCP `compile_5beat_script` (topic: gym beginner protein bottle) | PASS — 32 words, 15.9s |
| API `GET /health` (FastAPI TestClient) | PASS — 200 |
| API `GET /chat/suggest?q=gym` | PASS — 200, 4 suggestions |
| API `POST /chat` (gym beginner protein bottle) | PASS — 200, YAML reply |
| 10 random scripts (probe10random) | PASS — words 15, 15, 20, 15, 15, 22, 15, 15, 21, 15; audit issues `[]` for all |
| Full web suite | PASS — 101/101 tests, TypeScript clean |

### Bugs found and fixed this session

1. **Random business pick could choose Danger.Labs.** Test expects topic `a wedding dj|gym beginner|street dog|bank cashier…`, but `Math.random() * 5` could pick the Danger.Labs scenario (topic `Danger.Labs Social…`). Fix: random pool excludes Danger.Labs; Danger.Labs still appears when named. File: `web/src/engine/chat/chat_prompts.ts`.
2. **Two old fixture tests failed the Hindi rule.** `maggi_audit` and `school_photo_audit` hand-crafted scripts had 0 Hindi words; audit requires a light mix. Fix: added one `yaar` word to each fixture line (stays under 20%). No audit rule was weakened.

### Known mismatch (not fixed, backend mirror)

- Python `POST /chat` style text still says `real 4K street footage`; the web prompt test bans that phrase. The Python mirror in `src/absurd_engine/script_laws.py` / `script_laws_data.py` needs the same `real place` wording. Web side is correct.

### Next tasks (pick one next session)

- [ ] Random part: UI buttons in browser (dice, slash chips, profile menu) on the dev server.
- [ ] Random part: Google sign-in click-through with a real `VITE_GOOGLE_CLIENT_ID` (see `docs/GOOGLE_SIGN_IN_AND_DRIVE.md`).
- [ ] Fix Python `real 4K street footage` mirror wording, then re-run API test.
- [ ] Paste one web script into Grok and Flow Omni; check that only `(spoken)` words come out as voice.

## 2026-12-11 — earlier sessions (summary)

- Restored `chat_prompts.ts` / `script_laws.ts` to a working baseline after two failed full-file rewrites. Rule since then: surgical patches only, never full-file rewrites of these two files.
- Spoken lines capped at 8 words each and 23 total for 10 seconds (`floor(sec * 2.3)`).
- `extractScriptSubject` handles `about: {subject}` dice format and plain `about a …` form.
- Topic keyword forced into first spoken line and `topic:`/`title:` fields so the audit finds it.
- Shot numbers are unquoted (`shot: 1`). Bracket law: `{person}` = who, `[picture]` = silent visual, `(words)` = only spoken words.
- System prompt phrases: `Default to 10 seconds`, `at most two on-screen characters`, `Only \`spoken\` is audible`, `one visual punchline`, `exactly 3 numbered scenes`, `No IG score fields`; `real 4K street footage` removed from web prompt.
- Hindi kept to a light mix: at least 1 word, under 20% total; Urdu words banned in audit.
- Dice deck without replacement (24 topics, no repeat in a session), with in-memory fallback when session storage is absent.

## Rules for every session

1. Pick one part at random. Test only that part first.
2. One check: `npx tsc --noEmit` (web) or one focused test file. Stop when it passes.
3. Log the result here. Update `docs/CHATBOT_STRESS_TEST.md` when a rule changes.
4. Never rewrite `chat_prompts.ts` in full. Small patches only.
