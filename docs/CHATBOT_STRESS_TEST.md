# Chatbot and Generation Stress Test

## Live baseline

Manually exercised the GitHub Pages app before these fixes. The composer showed a stale `24s` example. Eight dice rolls produced six distinct topics and durations from `10s` to `30s`; two topics repeated. Autocomplete offered longer defaults.

Two live AI requests showed major quality failures:

- A 10-second London office intern / printer request returned an unrelated waiter joke with 26 spoken words.
- A Danger.Labs marketing request copied much of the instruction into the title and spoken lines, then added an unsubstantiated “results in five seconds” claim.

The UI loaded cleanly, but generation did not reliably obey the topic, word budget, or product-claim rules. Live tests used the deployed pre-fix version; repeat after GitHub Pages updates.

## Changes and regression coverage

- Ten seconds is now the default for chat, dice, script compilation, keyword API, and MCP generation. Explicit durations and requested part counts remain honored, including hyphenated forms such as `15-second`.
- Dice prompts use a varied topic/angle pool, avoid recent repeats, and do not force a product pitch onto unrelated topics.
- Chat scripts treat the user’s named subject as authoritative. Off-topic, instruction-echoing, structurally invalid, or over-budget AI drafts fall back to a grounded local script rather than exposing internal audit notes.
- Script cleanup censors profanity with `[BEEP]`, adds a short beep SFX cue, and flags cinematography jargon and echoed instructions.
- Danger.Labs social and website services remain covered by API, MCP, and frontend tests.

## Verification

`python -m pytest -q` covers backend API, prompt, HTTP/stdio MCP, and 25-prompt MCP stress cases. `pnpm --dir web build`, `pnpm --dir web test`, and `pnpm --dir web test:harness` cover the client. The harness exercises 104 story examples across 15 reloads. These checks use the local mock provider; the free live provider is not part of automated tests.

The app emits text prompts and SFX cues. It does not render video or audio here, so actual visual timing and audible censor beeps need a downstream render check.
