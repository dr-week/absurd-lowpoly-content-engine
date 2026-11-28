# Chatbot & 5-Beat Compiler Stress Test Report

## 1. Test Scope
Tested `generateChatReply()` (`web/src/engine/chat/chat_engine.ts`) and `compileScript()` (`web/src/engine/script/script_compiler.ts`) across **5 diverse topic options** plus **edge-case / failure inputs** (empty whitespace, 300-word complex prompt, and missing BYOK API key).

## 2. 5-Topic Results (20s Target, `2.3 w/s` Budget)

| Niche | Raw Input Topic | Normalized Topic | Spoken Words | Est. Duration | Status |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `tech` | `why SQLite beats microservices?` | `SQLite beats microservices` | 31 | 15.4s | PASS |
| `history` | `how ancient Roman concrete outlasted modern concrete` | `ancient Roman concrete outlasted modern concrete` | 33 | 16.3s | PASS |
| `growth` | `the reason 90% of Shorts lose viewers in 1.5 seconds` | `90% of Shorts lose viewers in 1.5 seconds` | 34 | 16.7s | PASS |
| `science` | `what quantum tunneling does inside your SSD` | `quantum tunneling does inside your SSD` | 32 | 15.8s | PASS |
| `tech` (Absurd) | `Society lift maintenance fee & Pigeon GST` | `Society lift maintenance fee & Pigeon GST` | 35 | 17.2s | PASS |

## 3. Stress & Failure Edge Cases
- **Empty / Whitespace Input (`"   "`)**: Handled gracefully (`81` chars), falls back to default premise without throwing.
- **300-Word Complex Prompt**: Handled cleanly (`130` chars), topic slice + normalization prevents runaway output.
- **Missing BYOK Key (`sourceMode: 'gemini'`, `apiKey: ''`)**: Falls back to local blueprint generator without hanging `busy` state.

## 4. UX Observations
- **Feel**: Instant (`0ms` local compile latency), deterministic 5-beat structure (`hook → setup → escalation → climax → loop`), and seamless loop pairing.
- **Limitation**: In offline/standalone mode, complex multi-constraint prompts use deterministic blueprint templates; unlocking a BYOK key (`Gemini` / `Groq` / `OpenRouter`) enables full LLM rewriting within the same `wordBudget`.
