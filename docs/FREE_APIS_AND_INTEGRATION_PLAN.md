# Free APIs, SDKs, Databases & Integration Plan

A complete inventory of **zero-cost / free-tier APIs, SDKs, and databases**—what is already wired into **Absurd Studio**, what we can add next, and the exact integration plan.

---

## 1. Already Wired in Absurd Studio ($0)

| Layer | Resource / API | Where It Lives |
|---|---|---|
| **Client-Side AI** | Chrome Built-in AI (`LanguageModel` / Gemini Nano), Pollinations.ai (`text.pollinations.ai/openai`), BYOK (`Gemini`, `Groq`, `OpenRouter`) | `web/src/engine/chat/chat_providers.ts` |
| **Voice Dictation** | Browser Web Speech API (`SpeechRecognition`) | `web/src/engine/speech_dictation.ts` |
| **Local Storage & Encryption** | IndexedDB + `BroadcastChannel` + Web Crypto (`PBKDF2` + `AES-256-GCM`) | `web/src/engine/storage/` |
| **Backend Knowledge & Storage** | SQLite + FTS5 (`KnowledgeBaseDB`, `EpisodeStore`, Winners Memory) | `src/absurd_engine/knowledge_db.py`, `storage.py` |
| **Trend Sync** | Google Trends India RSS (`trends.google.com/trending/rss?geo=IN`) | `src/absurd_engine/trends.py` |
| **Agent Automation** | Custom 23-tool MCP Server (`stdio` + `POST /mcp` + `/ui/*`) | `src/absurd_engine/mcp_server.py`, `ui_controller.py` |
| **Hosting** | GitHub Pages + GitHub Actions CI | `.github/workflows/deploy-pages.yml` |

---

## 2. Free Online APIs, SDKs & Databases to Add

### A. Free-Tier LLMs & Inference
| API / SDK | Free Tier / Quota | Best Use in System |
|---|---|---|
| **Google Gemini API** (`google-genai`) | Free tier on `gemini-2.5-flash` & `2.5-flash-lite` | Primary backend & BYOK script/YAML director |
| **Groq** (`groq`) | Free rate-limited tier (`llama-3.3-70b-versatile`) | Ultra-fast A/B Hook Arena & chat punch-ups |
| **OpenRouter** (OpenAI SDK) | `:free` model pool (Llama, Qwen, DeepSeek, Mistral) | Multi-model fallback & diversity testing |
| **Cerebras Inference** | Free tier (~2,000+ tok/s) | Sub-second streaming script generation |
| **Ollama / LM Studio** | 100% free & unlimited locally | Offline zero-cost batch generation |
| **Hugging Face Inference API** | Free serverless tier | Viral/curiosity scoring & embeddings |

### B. Free Voiceover, TTS & Sound Effects
| API / Library | Free Tier / License | Best Use in System |
|---|---|---|
| **`edge-tts`** (Python) | 100% free, no API key (`hi-IN-MadhurNeural`, `hi-IN-SwaraNeural`, `en-IN-NeerjaNeural`) | Instant Hindi/Hinglish/English `.mp3` voiceovers from 4-part scripts |
| **Kokoro TTS / Piper TTS** | Open weights, local CPU/GPU | Offline batch voiceovers |
| **ElevenLabs Free Tier** | 10,000 chars/month | High-polish VO using exported `voiceover_srt` |
| **Freesound API** (`freesound.org/apiv2`) | Free API key (CC0 / CC-BY SFX) | Auto-fetch `sfx:` cues (kettle whistle, click, riser) |
| **Pixabay Audio / Mixkit** | Royalty-free | Background loops & foley beds |

### C. Free Visuals, Video Rendering & 3D
| SDK / API | Free Tier / License | Best Use in System |
|---|---|---|
| **FFmpeg** (`ffmpeg-python`) | 100% free CLI/SDK | Stitch frames + burn `.srt` captions + mux `edge-tts` audio to `9:16` `.mp4` |
| **Remotion** | Free for solo/small teams | Programmatic React `9:16` kinetic text & safe-zone renders |
| **Three.js** | MIT | Real-time 1998 PS1/N64 low-poly 3D preview (`NearestFilter`, flat shading) |
| **Pollinations Image** (`image.pollinations.ai`) | Free, no API key | Quick storyboard frame previews |
| **Pexels API & Unsplash API** | Free API keys | Real-world office/street plates for `Mixed Media / Collage` |

### D. Free Trend, Viral & Audience Research APIs
| Source | Free Access | Best Use in System |
|---|---|---|
| **Google Trends India RSS** | Unlimited, no key | Daily trending India topics |
| **Reddit Public JSON** (`reddit.com/r/indianmemes/.json`, `r/startups/.json`) | Free public JSON | Fresh slang, meme formats, and founder pain points |
| **Hacker News Algolia API** (`hn.algolia.com/api/v1`) | Free, no key | B2B / SaaS operational pain points for Danger.Labs |
| **YouTube Data API v3** | 10,000 units/day | Trending Shorts hooks & title patterns |
| **Wikimedia REST API** | Unlimited, no key | Historical/science facts for educational hooks |

### E. Free Cloud Databases & Backend Hosting
| Service | Free Tier | Best Use in System |
|---|---|---|
| **Turso (libSQL)** | 9 GB storage, 500 DBs | Hosted SQLite drop-in for `EpisodeStore` & Winners Memory |
| **Supabase** | 500 MB Postgres + Auth + 1 GB Storage | Cross-device sync for saved scripts & character locks |
| **Upstash Redis** | 10,000 commands/day | Caching & live SSE pub/sub for MCP ↔ Browser sync |
| **Render / Fly.io / HF Spaces** | Free Docker tiers | Host FastAPI + `POST /mcp` (`Dockerfile` already in repo) |

---

## 3. Concrete 4-Phase Integration Plan

1. **Phase 1 — Instant Free Voiceover (`edge-tts` + `.srt`):**
   - Add `POST /scripts/voiceover` in `src/absurd_engine/api.py` using `edge-tts` (`hi-IN-MadhurNeural` / `en-IN-NeerjaNeural`) to generate `.mp3` directly from the 4-part `spoken:` lines.
2. **Phase 2 — Live Multi-Source Trend Engine:**
   - Extend `src/absurd_engine/trends.py` with Reddit JSON (`r/indianmemes`, `r/india`) + HN Algolia (`hn.algolia.com/api/v1`) so `POST /anime-reels/random` and chat prompts pull live cultural & B2B pain points.
3. **Phase 3 — 1-Click `9:16` Video Assembly (`FFmpeg` + `Freesound`):**
   - Map `sfx:` cues to Freesound CC0 downloads and use `ffmpeg` to combine background plate + burned-in `.srt` kinetic captions + `edge-tts` audio into a ready-to-post `9:16` `.mp4`.
4. **Phase 4 — Cloud Backend + Persistent Sync:**
   - Deploy the existing `Dockerfile` to Render/Fly.io/HF Spaces with `ABSURD_GEMINI_API_KEY` or `ABSURD_GROQ_API_KEY` + Turso libSQL, and set `backendUrl` in the Settings drawer so the live GitHub Pages site uses full cloud AI + Winners Memory.
