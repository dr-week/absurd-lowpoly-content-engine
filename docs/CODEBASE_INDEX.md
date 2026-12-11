# Modular Codebase Index (Auto-Generated)

- **Backend Python Modules:** `78`
- **Frontend TypeScript Modules:** `160`
- **SCSS Stylesheets:** `14`
- **Backend Test Suites:** `22`
- **Total Indexed Files:** `252`

Run `uv run python -m absurd_engine.code_indexer` to refresh this index automatically.

## Backend (`src/absurd_engine/`)

| Module | Lines | <150 | Key Symbols | Purpose |
| :--- | :---: | :---: | :--- | :--- |
| `src/absurd_engine/__init__.py` | 3 | OK | — | Absurd Low-Poly Content Engine — backend for PS1/N64 absurdist storyboards and video prompts. |
| `src/absurd_engine/ad_buying.py` | 78 | OK | `AdCampaignMetrics`, `AdActionRecommendation`, `evaluate_ad_campaign` | Phase 1-2 Bounded Ad-Buying Guardrail, Fatigue Detector & HITL Decision Engine. |
| `src/absurd_engine/algo_api.py` | 39 | OK | `build_algo_router` | Micro-module: /v1/algo/* Endpoints for Instagram Reels & YouTube Shorts Intelligence. |
| `src/absurd_engine/api.py` | 809 | LARGE | `VideoFromIdeaRequest`, `EpisodeExportResponse`, `BatchExportResponse`, `LintEpisodeRequest`, `create_app` | FastAPI backend for the Absurd Low-Poly Content Engine (UI-ready REST API). |
| `src/absurd_engine/benchmark.py` | 172 | LARGE | `estimate_tokens`, `BenchmarkComparison`, `run_token_benchmark` | Token efficiency benchmark: compares manual prompting, v1 modular, and v2 fused engine. |
| `src/absurd_engine/chat_logger.py` | 58 | OK | `log_chat_turn`, `list_chat_logs` | Automatic Chat System Logger — writes structured JSONL logs into `logs/chat/`. |
| `src/absurd_engine/cli.py` | 294 | LARGE | `trends`, `idea`, `generate`, `batch`, `history` | Typer + Rich CLI for generating PS1/N64 absurdist ideas, storyboards, 20s video prompts, trends, and |
| `src/absurd_engine/code_indexer.py` | 137 | OK | `build_codebase_index`, `render_codebase_markdown`, `write_codebase_index_doc` | Automatic Modular Codebase Indexer for Absurd Low-Poly Content Engine. |
| `src/absurd_engine/config.py` | 45 | OK | `EngineSettings` | — |
| `src/absurd_engine/dictionary/__init__.py` | 1 | OK | — | Micro-modular Slang, Hinglish Idiom, Creator Term & Viral Dialog Packs. |
| `src/absurd_engine/dictionary/creator_dialogs.py` | 16 | OK | — | Micro-module: Creator Retention & Viral Dialog Dictionary with Meanings. |
| `src/absurd_engine/dictionary/gen_z_slangs.py` | 21 | OK | — | Micro-module: Gen-Z & Internet Slang Entries with Meanings and Example Dialogs. |
| `src/absurd_engine/dictionary/hinglish_idioms.py` | 18 | OK | — | Micro-module: Hinglish & Desi Slang Dictionary with Meanings and Example Dialogs. |
| `src/absurd_engine/exporter.py` | 73 | OK | `export_episode` | Export EpisodeBundle artifacts to disk (JSON, copy-paste TXT prompts, and Markdown). |
| `src/absurd_engine/generators/__init__.py` | 37 | OK | — | Prompt generators and pipeline orchestrator. |
| `src/absurd_engine/generators/algorithm_signals.py` | 81 | OK | `build_algorithm_signals`, `validate_algorithm_signals`, `format_algorithm_signals_yaml` | Micro-module: 6-Signal Instagram Algorithm Optimization & Validator. |
| `src/absurd_engine/generators/anime_reel_builder.py` | 490 | LARGE | `render_anime_reel_yaml`, `render_voiceover_srt`, `generate_anime_reel` | Module: <10s 9:16 Anime-Meets-Reality Reel Script & Video Prompt Generator. |
| `src/absurd_engine/generators/event_reel_builder.py` | 134 | OK | `render_event_reel_yaml`, `generate_event_reel` | Module: <10s 9:16 Wide+Drone Commercial / Event Reel Prompt Generator (<80 LOC). |
| `src/absurd_engine/generators/hook_archetypes.py` | 87 | OK | `resolve_hook_type`, `get_ask_tag`, `apply_hook_archetype` | Micro-module: Selectable hook archetypes (curiosity, rage_bait, auto). |
| `src/absurd_engine/generators/human_comedy_scenarios.py` | 85 | OK | `is_relatable_human_query`, `pick_human_comedy_scenario` | Micro-module: Relatable Human Behavior & Everyday POV Comedy Scenarios. |
| `src/absurd_engine/generators/idea_generator.py` | 67 | OK | `build_idea_user_prompt`, `generate_ideas` | Module 1: Surreal & unpredictable Indian low-poly premise generator. |
| `src/absurd_engine/generators/keyword_script_builder.py` | 949 | LARGE | `parse_keyword_and_duration`, `parse_requested_part_count`, `generate_keyword_script` | Module: Any-Keyword & Custom-Duration Script Generator (2.3 words/sec pacing). |
| `src/absurd_engine/generators/pipeline.py` | 178 | LARGE | `generate_episode` | End-to-end episode generation pipeline: Fused (1-call) or Modular (3-call) + Auto-Repair Lint Loop. |
| `src/absurd_engine/generators/poster_builder.py` | 133 | OK | `generate_poster_storyboard`, `generate_poster_prompt` | Module: Flat Front-Facing 9:16 Luxury Invitation & Poster Prompt Builder. |
| `src/absurd_engine/generators/retention_pacing.py` | 61 | OK | `assign_open_loop_tag`, `tag_open_loop_beats`, `build_3step_system_prompt` | Micro-module: 3-Step Open-Loop Retention Pacing (Ask -> Strengthen -> Answer). |
| `src/absurd_engine/generators/retention_script_builder.py` | 73 | OK | `generate_retention_script` | Module: 5-Part Behavioral Video Retention Architect & Scriptwriter. |
| `src/absurd_engine/generators/sentence_polisher.py` | 90 | OK | `polish_sentence`, `pick_role_followup`, `polish_beat_sequence` | Micro-module: Natural Spoken Sentence Formation & Flow Polisher. |
| `src/absurd_engine/generators/storyboard_builder.py` | 73 | OK | `render_storyboard_prompt`, `build_storyboard_user_prompt`, `generate_storyboard` | Module 2: 6-frame 3x2 Storyboard spec generator and canonical prompt renderer. |
| `src/absurd_engine/generators/summarizer.py` | 110 | OK | `summarize_text`, `summarize_script_beats`, `format_cowriter_brief` | Micro-module: Zero-LLM Extractive Summarizer & Natural Co-Writer Communication. |
| `src/absurd_engine/generators/topic_improver.py` | 124 | OK | `build_clear_title_and_pov`, `suggest_clear_topics` | Micro-module: Hybrid Combinatorial Topic & Title Generator (Zero Repeats). |
| `src/absurd_engine/generators/topic_quality_auditor.py` | 36 | OK | `audit_topic_output` | Micro-module: Robotic Jargon & Topic Quality Auditor. |
| `src/absurd_engine/generators/trendjack_baits.py` | 85 | OK | `build_topic_specific_hook_and_payoff`, `generate_trendjack_topics` | Micro-module: Trendjacking & Viral Bait Generator (Curiosity, Rage, FOMO, Relatable). |
| `src/absurd_engine/generators/video_builder.py` | 141 | OK | `render_video_prompt`, `build_video_user_prompt`, `generate_video_script` | Module 3: 20-second 9:16 vertical Video Prompt generator and canonical renderer. |
| `src/absurd_engine/hybrid/__init__.py` | 1 | OK | — | Micro-modular Zero-LLM Hybrid Content Engine (TF-IDF + FTS5 Retrieval + Constraints). |
| `src/absurd_engine/hybrid/db_unified.py` | 112 | OK | `UnifiedContentDB` | Micro-module: Unified FTS5 Knowledge, Meme, Slang & Winning Scripts DB Facade. |
| `src/absurd_engine/hybrid/design_languages.py` | 57 | OK | `pick_design_language` | Micro-module: Randomized Visual Design Languages for Hybrid Scripts. |
| `src/absurd_engine/hybrid/duration_categorizer.py` | 48 | OK | `categorize_duration`, `categorize_topic` | Micro-module: Topic & Script Categorization by Duration Tier and Niche. |
| `src/absurd_engine/hybrid/hybrid_assembler.py` | 133 | OK | `generate_hybrid_script` | Micro-module: Zero-Cost Hybrid Script Assembler (TF-IDF + Subject Arcs + Design Languages). |
| `src/absurd_engine/hybrid/intent_classifier.py` | 63 | OK | `classify_intent` | Micro-module: Lightweight Pure-Python TF-IDF Intent & Niche Classifier (<1ms). |
| `src/absurd_engine/hybrid/match_math.py` | 141 | OK | `PacingMetrics`, `RetentionScore`, `fuzzy_match_score`, `calculate_pacing_metrics`, `calculate_retention_score` | Micro-module: Mathematical Formulas, Structured Scoring & General System Calculators. |
| `src/absurd_engine/hybrid/online_research_auto.py` | 55 | OK | `auto_research_topics`, `get_or_learn_grounding` | Micro-module: Automated Online Research Integration for Hybrid Engine & Unified DB. |
| `src/absurd_engine/hybrid/pacing_fitter.py` | 83 | OK | `tighten_wordplay`, `fit_beats_to_duration`, `check_ending_structure` | Micro-module: 10s Duration Fitter, Wordplay Tightener & Premature-Ending Guard. |
| `src/absurd_engine/hybrid/platform_algo.py` | 75 | OK | `score_platform_push`, `get_platform_insights` | Micro-module: Instagram Reels & YouTube Shorts Algorithm Push Intelligence. |
| `src/absurd_engine/hybrid/retrieval_ranker.py` | 74 | OK | `load_feedback_weights`, `retrieve_ranked_dialogs` | Micro-module: FTS5 Meme/Slang Retrieval + Thumbs Up/Down Feedback Ranker. |
| `src/absurd_engine/hybrid/scene_action_builder.py` | 61 | OK | `build_grounded_scene_actions`, `sync_yaml_actions_and_signals` | Micro-module: Topic-Grounded Visual Scene Action Builder (Zero Robotic Boilerplate). |
| `src/absurd_engine/hybrid/subject_beats.py` | 148 | OK | `match_subject_beats` | Micro-module: Subject-Grounded Logical 4-Beat Story Arcs for the Hybrid Engine. |
| `src/absurd_engine/hybrid/subject_beats_extra.py` | 64 | OK | `extract_vs_subject`, `match_extra_subject_beats` | Micro-module: Extra Subject Arcs, 'vs' Framing & Fuzzy Subject Matching. |
| `src/absurd_engine/knowledge_db.py` | 114 | OK | `KnowledgeBaseDB` | SQLite FTS5 + JSON1 Structured Dictionary & Fast Knowledge-Base Engine. |
| `src/absurd_engine/llm/__init__.py` | 6 | OK | — | Provider-agnostic LLM adapters. |
| `src/absurd_engine/llm/anthropic.py` | 55 | OK | `AnthropicProvider` | Anthropic Messages API provider. |
| `src/absurd_engine/llm/base.py` | 89 | OK | `LLMProviderError`, `extract_json_payload`, `BaseLLMProvider` | Provider-agnostic LLM interface with structured Pydantic v2 JSON parsing and retries. |
| `src/absurd_engine/llm/factory.py` | 51 | OK | `create_provider` | Factory to instantiate the configured LLM provider. |
| `src/absurd_engine/llm/gemini.py` | 52 | OK | `GeminiProvider` | Google Gemini REST API provider (structured JSON via responseMimeType). |
| `src/absurd_engine/llm/http_client.py` | 57 | OK | `ResilientHTTPMixin` | Shared HTTP helper with connection reuse and exponential backoff for 429/503/timeouts. |
| `src/absurd_engine/llm/mock.py` | 578 | LARGE | `MockLLMProvider` | Deterministic offline mock provider for instant testing without API keys. |
| `src/absurd_engine/llm/openai_compat.py` | 66 | OK | `OpenAICompatProvider` | OpenAI-compatible provider (OpenAI, OpenRouter, Groq, Together, Ollama, vLLM, LM Studio). |
| `src/absurd_engine/mcp_server.py` | 716 | LARGE | `handle_mcp_request`, `run_stdio_server`, `main` | Full JSON-RPC 2.0 Model Context Protocol (MCP) server for Absurd Low-Poly Content Engine. |
| `src/absurd_engine/mechanics.py` | 90 | OK | `SurrealMechanic`, `get_mechanic`, `pick_mechanic` | Phase 2: Broken-Physics Mechanic Library for 1998 PS1/N64 absurdist variety. |
| `src/absurd_engine/meme_dialog_db.py` | 181 | LARGE | `MemeDialogEntry`, `MemeDialogDB` | SQLite FTS5 Database of Famous Short Viral Meme, Instagram Reels & TikTok Dialogs. |
| `src/absurd_engine/parody.py` | 104 | OK | `sanitize_parody_text`, `strip_video_forbidden`, `find_exact_proper_name_leaks`, `has_emoji` | Phonetic lookalike parody sanitizer, parallel-dimension rules, and forbidden-token strippers. |
| `src/absurd_engine/playbook.py` | 446 | LARGE | `FrameSlot`, `BeatWindow`, `VisualStyleProfile` | Canonical Playbook rules, templates, timing windows, and aesthetic constraints. |
| `src/absurd_engine/prompt_auditor.py` | 113 | OK | `PromptAuditIssue`, `PromptAuditRequest`, `PromptAuditResponse`, `audit_prompt_text` | Prompt Continuity & Quality Auditor (ported from Prompting-Buddha). |
| `src/absurd_engine/public_api.py` | 141 | OK | `PublicScriptRequest`, `PublicValidateRequest`, `build_public_v1_router` | Micro-module: Public Versioned REST API (/v1) for external app integrations. |
| `src/absurd_engine/research_grounding.py` | 117 | OK | `ResearchBrief`, `fetch_google_news_signals`, `synthesize_research_brief` | Research & Grounding Engine: combines SQLite FTS5 KnowledgeBase, Winners Memory, and free Google New |
| `src/absurd_engine/research_learner.py` | 271 | LARGE | `is_allowed_research_url`, `sanitize_learned_text`, `research_and_persist`, `improve_database_from_logs`, `purge_learned_records` | Self-Improving Research & Database Learner with Strict Safety Guardrails. |
| `src/absurd_engine/schemas.py` | 567 | LARGE | `TrendItem`, `IdeaRequest`, `PremiseIdea`, `IdeaBatch`, `StoryboardFrame` | Strict Pydantic v2 schemas for ideas, storyboards, video prompts, trends, and episodes. |
| `src/absurd_engine/script_laws.py` | 164 | LARGE | `pick_cast`, `pick_venue`, `apply_script_laws` | Backend mirror of `web/src/engine/chat/script_laws.ts`. |
| `src/absurd_engine/script_laws_data.py` | 144 | OK | — | Cast, venue and paint-style data pools for the backend script laws. |
| `src/absurd_engine/script_laws_format.py` | 29 | OK | `mark_sections` | Small helpers that label script sections for the front-end chat renderer. |
| `src/absurd_engine/slang_dictionary.py` | 85 | OK | `DictionaryEntry`, `list_dictionary`, `lookup_word`, `add_dictionary_entry` | Micro-module: Creator Slang, Hinglish Idioms, Viral Dialogs & Word Meanings Dictionary. |
| `src/absurd_engine/stealth_sales.py` | 186 | LARGE | `StealthReplyRequest`, `StealthReplyResponse`, `SocialDiagnoseRequest`, `SocialOption`, `SocialDiagnoseResponse` | Danger.Labs WhatsApp Stealth Sales, Konkani-English Rules & Trendjacking Pipeline Registry. |
| `src/absurd_engine/storage.py` | 266 | LARGE | `EpisodeStore` | Phase 4: Lightweight SQLite Episode Store for history, lookup, and anti-duplicate memory. |
| `src/absurd_engine/summarize_api.py` | 50 | OK | `SummarizeRequest`, `build_summarize_router` | Micro-module: Public Summarization & Communication REST Router (/v1/summarize). |
| `src/absurd_engine/topic_audit_api.py` | 103 | OK | `build_topic_audit_router` | Micro-module: /v1/topics/audit & /v1/trends/baits Endpoints. |
| `src/absurd_engine/trends.py` | 144 | OK | `RSSFeedSource`, `clean_headline`, `parse_rss_xml`, `fetch_india_trends` | Phase 1: Live India RSS Trend & Offbeat News Ingestor (zero API keys required). |
| `src/absurd_engine/ui_controller.py` | 347 | LARGE | `UIButtonDef`, `UIControllerState`, `UIController` | Headless + Bridge UI/UX Controller so any AI agent can control every view and button via MCP. |
| `src/absurd_engine/validator.py` | 268 | LARGE | `lint_episode` | Playbook Linter: validates premises, storyboards, and 20s video prompts against the canonical rules. |
| `src/absurd_engine/viral_bank.py` | 349 | LARGE | `ViralTopicSeed`, `pick_random_viral_topic` | Curated Viral Hook + Joke + Meme Bank & Client Education Topics. |

## Frontend (`web/src/`)

| Module | Lines | <150 | Exported Symbols |
| :--- | :---: | :---: | :--- |
| `web/src/data/brands.ts` | 47 | OK | `BRAND_SIGNALS`, `getBrandHeat` |
| `web/src/data/characters.ts` | 148 | OK | `CharacterPreset`, `CHARACTER_ROSTER` |
| `web/src/data/characters_anime.ts` | 57 | OK | `ANIME_CHARACTER_ROSTER` |
| `web/src/data/characters_movies_memes.ts` | 68 | OK | `MOVIE_MEME_CHARACTER_ROSTER` |
| `web/src/data/creative_matrix.ts` | 118 | OK | `BookFramework`, `DirectorsStack`, `BOOK_FRAMEWORKS`, `DIRECTORS_STACKS`, `pickDirectorsStack`, `detectActiveDirectorsStack` |
| `web/src/data/stories_anime_parody.ts` | 116 | OK | `ANIME_PARODY_STORIES` |
| `web/src/data/stories_anticipation.ts` | 108 | OK | `ANTICIPATION_STORIES` |
| `web/src/data/stories_craft_a.ts` | 100 | OK | `CRAFT_STORIES_A` |
| `web/src/data/stories_craft_b.ts` | 100 | OK | `CRAFT_STORIES_B` |
| `web/src/data/stories_craft_c.ts` | 100 | OK | `CRAFT_STORIES_C` |
| `web/src/data/stories_debates.ts` | 108 | OK | `DEBATE_STORIES` |
| `web/src/data/stories_gta.ts` | 100 | OK | `GTA_STORIES` |
| `web/src/data/stories_iconic_b.ts` | 100 | OK | `ICONIC_STORIES_B` |
| `web/src/data/stories_india_memes.ts` | 108 | OK | `INDIA_MEME_STORIES` |
| `web/src/data/stories_lugan_b.ts` | 98 | OK | `LUGAN_STORIES_B` |
| `web/src/data/stories_lugan_c.ts` | 98 | OK | `LUGAN_STORIES_C` |
| `web/src/data/stories_lugan_d.ts` | 95 | OK | `LUGAN_STORIES_D` |
| `web/src/data/stories_lugan_style.ts` | 98 | OK | `LUGAN_STYLE_STORIES` |
| `web/src/data/stories_meme.ts` | 100 | OK | `MEME_STORIES` |
| `web/src/data/stories_meme_b.ts` | 100 | OK | `MEME_STORIES_B` |
| `web/src/data/stories_movies_memes.ts` | 116 | OK | `MOVIE_MEME_STORIES` |
| `web/src/data/stories_movies_memes_b.ts` | 61 | OK | `MOVIE_MEME_STORIES_B` |
| `web/src/data/stories_news.ts` | 100 | OK | `NEWS_STORIES` |
| `web/src/data/stories_origin.ts` | 100 | OK | `ORIGIN_STORIES` |
| `web/src/data/stories_overengineer.ts` | 100 | OK | `OVERENGINEER_STORIES` |
| `web/src/data/stories_registry.ts` | 65 | OK | `ALL_BESPOKE_STORIES` |
| `web/src/data/stories_science.ts` | 100 | OK | `SCIENCE_STORIES` |
| `web/src/data/stories_slice_of_life.ts` | 108 | OK | `SLICE_OF_LIFE_STORIES` |
| `web/src/data/stories_spiral.ts` | 100 | OK | `SPIRAL_STORIES` |
| `web/src/data/stories_subversion_a.ts` | 82 | OK | `SUBVERSION_STORIES_A` |
| `web/src/data/stories_subversion_b.ts` | 82 | OK | `SUBVERSION_STORIES_B` |
| `web/src/data/stories_suspense.ts` | 104 | OK | `SUSPENSE_STORIES` |
| `web/src/data/stories_swag_challenge.ts` | 108 | OK | `SWAG_CHALLENGE_STORIES` |
| `web/src/data/stories_theater_a.ts` | 101 | OK | `THEATER_STORIES_A` |
| `web/src/data/stories_theater_b.ts` | 104 | OK | `THEATER_STORIES_B` |
| `web/src/data/stories_tutorial.ts` | 100 | OK | `TUTORIAL_STORIES` |
| `web/src/data/visual_styles_catalog.ts` | 96 | OK | `VisualStyleMeta`, `VISUAL_STYLE_OPTIONS` |
| `web/src/engine/accent_engine.ts` | 103 | OK | `AccentProfile`, `ACCENT_PROFILES`, `pickAccentProfile`, `cycleAccentProfile` |
| `web/src/engine/ai_gate.ts` | 51 | OK | `FreeAiCoolingError`, `waitMsUntilFreeAi`, `noteFreeAiCall`, `assertFreeAiReady`, `noteRetryAfterFromBody`, `isFreeAiQuotaError` |
| `web/src/engine/alias_sanitizer.ts` | 96 | OK | `sanitizeCopyrightNames`, `detectCharacterLock`, `sanitizeTopic` |
| `web/src/engine/backup_sync.ts` | 71 | OK | `StudioBackupPayload`, `exportStudioBackup`, `restoreStudioBackup` |
| `web/src/engine/character_variability.ts` | 134 | OK | `CharacterArchetype`, `SituationCast`, `formatCastPair`, `pickSituationCast`, `pickSituationCastDirective`, `cycleSituationCast` |
| `web/src/engine/chat/chat_engine.ts` | 178 | LARGE | `sanitizeChatText`, `enforcePartLimit`, `generateChatReply` |
| `web/src/engine/chat/chat_prompts.ts` | 618 | LARGE | `CHAT_STARTERS`, `CHAT_SLASH_CHIPS`, `extractScriptSubject`, `buildChatSystemPrompt`, `buildOfflineCowriterReply` |
| `web/src/engine/chat/chat_providers.ts` | 119 | OK | `callByokChatProvider`, `callFreeChatProvider`, `callChromeNanoProvider`, `fetchOnlineKeywordContext` |
| `web/src/engine/chat/chat_suggestions.ts` | 209 | LARGE | `DropupSuggestion`, `pickRandomTopic`, `getDropupSuggestions`, `fetchBackendSuggestions` |
| `web/src/engine/chat/human_comedy_scenarios.ts` | 81 | OK | `HumanComedyScenario`, `isRelatableHumanQuery`, `pickHumanComedyScenario` |
| `web/src/engine/chat/script_cast_pool.ts` | 128 | OK | `CastEntry`, `ScriptCast`, `LEAD_MEN`, `LEAD_WOMEN`, `NPC_MEN`, `NPC_WOMEN` |
| `web/src/engine/chat/script_laws.ts` | 150 | LARGE | `ScriptVenue`, `ScriptStyle`, `SCRIPT_LOOK_TEXT`, `SCRIPT_LAWS`, `SCRIPT_BANS`, `SECTION_MARKS` |
| `web/src/engine/chrome_nano.ts` | 46 | OK | `isChromeNanoAvailable`, `generateWithChromeNano` |
| `web/src/engine/comedy_craft.ts` | 125 | OK | `ComedyMechanism`, `COMEDY_MECHANISMS`, `pickComedyMechanism`, `WRITERS_ROOM_RULES`, `CraftScore`, `scoreComedyCraft` |
| `web/src/engine/custom_builder.ts` | 87 | OK | `expandCustomIdeaLocally`, `buildCustomEpisode` |
| `web/src/engine/daily_pool.ts` | 51 | OK | `loadDailyAiPool`, `pullUnseenDailyEpisodes` |
| `web/src/engine/desi_nomenclature.ts` | 100 | OK | `DESI_NAME_VARIANTS`, `DESI_NOMENCLATURE_GUIDE`, `desiNameifyWord`, `pickDesiNameVariant`, `cycleDesiCharacterName` |
| `web/src/engine/dialogue_theater.ts` | 157 | LARGE | `VoiceEnsemble`, `VOICE_ENSEMBLES`, `pickVoiceEnsemble`, `optimizeMicroDialogue`, `NamedCast`, `buildVoiceCastBible` |
| `web/src/engine/export_creators.ts` | 96 | OK | `YouTubeShortsMetadata`, `buildYouTubeShortsMetadata`, `exportScriptToGoogleDoc`, `buildSrtSubtitles`, `buildStoryboardJson` |
| `web/src/engine/free_ai.ts` | 160 | LARGE | `generateFreshLiveNewsTopics`, `generateFreeLiveScriptSpec` |
| `web/src/engine/headline_filter.ts` | 30 | OK | `RELIGIOUS_CONTENT_RE`, `isReligiousContent`, `scoreHeadlineComedyPotential` |
| `web/src/engine/knowledge_db.ts` | 115 | OK | `KnowledgeKind`, `KnowledgeRecord`, `MASTER_BOOK_DICTIONARY`, `StructuredKnowledgeDB`, `getKnowledgeDB` |
| `web/src/engine/live_ai.ts` | 128 | OK | `generateLiveTopics`, `generateLiveScriptSpec` |
| `web/src/engine/live_feeds.ts` | 61 | OK | `LiveTrendItem`, `fetchHackerNewsTrends`, `fetchWikipediaTopTrends`, `fetchAllLiveTrends`, `loadLiveTrends`, `pickTrendChips` |
| `web/src/engine/live_news.ts` | 119 | OK | `LiveHeadline`, `loadUsedHeadlines`, `saveUsedHeadlines`, `fetchFreshOnlineNews` |
| `web/src/engine/lugan_formats.ts` | 74 | OK | `LuganContrastBlueprint`, `LUGAN_RECURRING_CAST`, `LUGAN_CONTRAST_BLUEPRINTS`, `applyLuganContrastMode` |
| `web/src/engine/marketing_gimmicks.ts` | 112 | OK | `MarketingGimmick`, `MARKETING_GIMMICKS`, `pickMarketingGimmick`, `detectActiveGimmick`, `cycleMarketingGimmick` |
| `web/src/engine/marketing_growth.ts` | 98 | OK | `GrowthMarketingPack`, `PLATFORM_OPTIONS`, `buildGrowthMarketingPack` |
| `web/src/engine/mashup_engine.ts` | 44 | OK | `buildCrossoverEpisode` |
| `web/src/engine/model_compiler.ts` | 70 | OK | `TARGET_MODEL_OPTIONS`, `compileForTargetModel` |
| `web/src/engine/news_mapper.ts` | 75 | OK | `pickCleanLiveNewsStories` |
| `web/src/engine/prompt_renderer.ts` | 151 | LARGE | `renderStoryboardText`, `renderVideoText`, `generatePromptsForTopic` |
| `web/src/engine/prompt_tools.ts` | 81 | OK | `switchPromptVisualStyle`, `rerollCameraRig`, `cycleAlternatePunchline`, `exportSavedMarkdown` |
| `web/src/engine/randomizer.ts` | 62 | OK | `CinematographyRig`, `CINEMATOGRAPHY_RIGS`, `cryptoRng`, `cryptoShuffle`, `pickCinematographyRig` |
| `web/src/engine/reel_overlays.ts` | 89 | OK | `ReelOverlayPreset`, `buildReelOverlays`, `cycleReelOverlay` |
| `web/src/engine/saved_store.ts` | 85 | OK | `loadSaved`, `saveSaved`, `loadGeneratedIds`, `saveGeneratedIds`, `saveLikedTopic`, `removeSavedTopic` |
| `web/src/engine/script/algorithm_signals.ts` | 65 | OK | `AlgorithmSignals`, `buildAlgorithmSignals`, `validateAlgorithmSignals` |
| `web/src/engine/script/blueprints_comedy.ts` | 92 | OK | `COMEDY_BLUEPRINTS`, `getBlueprintById` |
| `web/src/engine/script/blueprints_growth.ts` | 48 | OK | `GROWTH_BLUEPRINT` |
| `web/src/engine/script/blueprints_history.ts` | 48 | OK | `HISTORY_BLUEPRINT` |
| `web/src/engine/script/blueprints_science.ts` | 48 | OK | `SCIENCE_BLUEPRINT` |
| `web/src/engine/script/blueprints_tech.ts` | 48 | OK | `TECH_BLUEPRINT` |
| `web/src/engine/script/blueprints_types.ts` | 22 | OK | `BeatRole`, `BlueprintBeat`, `ScriptBlueprint` |
| `web/src/engine/script/byok_router.ts` | 46 | OK | `ByokProvider`, `compileWithByokOrFallback` |
| `web/src/engine/script/delivery_cues.ts` | 26 | OK | `CueKind`, `DeliveryCue`, `DELIVERY_CUES`, `insertCueAtEnd`, `stripAllCues` |
| `web/src/engine/script/duration_categorizer.ts` | 28 | OK | `DurationTier`, `DurationCategory`, `categorizeDuration`, `categorizeTopic` |
| `web/src/engine/script/gemini_compiler.ts` | 56 | OK | `compileWithGemini` |
| `web/src/engine/script/hook_archetypes.ts` | 62 | OK | `HookType`, `ResolvedHookType`, `resolveHookType`, `getAskTag`, `applyHookArchetype` |
| `web/src/engine/script/intent_classifier.ts` | 54 | OK | `classifyIntent` |
| `web/src/engine/script/match_math.ts` | 88 | OK | `PacingMetrics`, `fuzzyMatchScore`, `calculatePacingMetrics` |
| `web/src/engine/script/pacing_calc.ts` | 38 | OK | `WORDS_PER_SEC`, `PAUSE_1S_PENALTY_WORDS`, `PAUSE_2S_PENALTY_WORDS`, `countSpokenWords`, `countPausePenaltyWords`, `computeWordBudget` |
| `web/src/engine/script/pacing_fitter.ts` | 56 | OK | `tightenWordplay`, `fitBeatsToDuration`, `checkEndingStructure` |
| `web/src/engine/script/platform_algo.ts` | 59 | OK | `PlatformPushScore`, `PLATFORM_ALGO_INSIGHTS`, `scorePlatformPush` |
| `web/src/engine/script/retention_pacing.ts` | 36 | OK | `RetentionBeatTag`, `assignRetentionTag`, `formatBeatWithRetentionTag`, `build3StepSystemInstruction` |
| `web/src/engine/script/script_compiler.ts` | 100 | OK | `CompileOptions`, `normalizeTopic`, `compileScript`, `buildByokScriptPrompt` |
| `web/src/engine/script/script_types.ts` | 49 | OK | `BeatId`, `BlueprintBeat`, `NicheBlueprint`, `CompiledBeat`, `CompiledScript` |
| `web/src/engine/script/sentence_polisher.ts` | 59 | OK | `polishSentence`, `polishBeatSequence` |
| `web/src/engine/script/slang_creator.ts` | 12 | OK | `CREATOR_SLANGS` |
| `web/src/engine/script/slang_dictionary.ts` | 33 | OK | `SLANG_DICTIONARY`, `lookupSlang`, `searchSlangDictionary` |
| `web/src/engine/script/slang_genz.ts` | 18 | OK | `GENZ_SLANGS` |
| `web/src/engine/script/slang_hinglish.ts` | 16 | OK | `HINGLISH_SLANGS` |
| `web/src/engine/script/slang_types.ts` | 7 | OK | `SlangDictionaryEntry` |
| `web/src/engine/script/summarizer.ts` | 94 | OK | `ScriptSummary`, `summarizeText`, `summarizeScriptBeats`, `formatCowriterBrief` |
| `web/src/engine/script/topic_improver.ts` | 50 | OK | `ClearTopicIdea`, `CLEAR_TOPICS`, `buildClearTitleAndPov` |
| `web/src/engine/script/visual_gate.ts` | 14 | OK | `sanitizeAudioFirst`, `extractVisualCues` |
| `web/src/engine/sequel_engine.ts` | 37 | OK | `buildPart2Topic` |
| `web/src/engine/speech_dictation.ts` | 39 | OK | `isSpeechDictationSupported`, `startVoiceDictation` |
| `web/src/engine/storage/broadcast_sync.ts` | 53 | OK | `SyncListener`, `StudioBroadcastBus`, `studioBus`, `publishSync`, `subscribeSync` |
| `web/src/engine/storage/crypto_vault.ts` | 85 | OK | `setEphemeralKey`, `getEphemeralKey`, `clearEphemeralKey`, `encryptSecretWithPin`, `decryptSecretWithPin` |
| `web/src/engine/storage/google_drive_sync.ts` | 112 | OK | `isGoogleSignedIn`, `loadGisScript`, `signInWithGoogle`, `signOutGoogle`, `backupToDriveAppData`, `restoreFromDriveAppData` |
| `web/src/engine/storage/idb_chat_store.ts` | 30 | OK | `saveChatThread`, `getChatThread`, `listThreadsByProfile`, `deleteChatThread` |
| `web/src/engine/storage/idb_conn.ts` | 62 | OK | `IDB_NAME`, `IDB_VERSION`, `STORE_SCRIPTS`, `STORE_VAULT`, `STORE_PROFILES`, `STORE_THREADS` |
| `web/src/engine/storage/idb_script_store.ts` | 47 | OK | `saveScript`, `getScript`, `listScriptsByProfile`, `deleteScript` |
| `web/src/engine/storage/idb_vault_store.ts` | 32 | OK | `saveVaultEntry`, `getVaultEntry`, `deleteVaultEntry` |
| `web/src/engine/storage/profile_manager.ts` | 49 | OK | `requestPersistentStorage`, `ensureDefaultProfile`, `getActiveProfileId`, `requestStoragePersistence` |
| `web/src/engine/storage/storage_types.ts` | 70 | OK | `ScriptNiche`, `ScriptRecord`, `ScriptBeatRecord`, `VaultEntry`, `StudioProfile`, `SyncMessageType` |
| `web/src/engine/story_craft_engine.ts` | 124 | OK | `StoryArcBlueprint`, `STORY_ARC_BLUEPRINTS`, `pickStoryArc`, `formatStorySpineHeader`, `MASTER_SCRIPT_RULES` |
| `web/src/engine/taste_dna.ts` | 66 | OK | `TasteDna`, `computeTasteDna` |
| `web/src/engine/taxonomy.ts` | 54 | OK | `CategoryMeta`, `HOOK_CATEGORIES`, `SITUATION_CATEGORIES`, `getHookLabel`, `getSituationLabel`, `classifyHook` |
| `web/src/engine/telemetry.ts` | 146 | OK | `DEFAULT_CONFIG`, `loadConfig`, `saveConfig`, `loadSeenPairs`, `saveSeenPairs`, `loadSeenTitles` |
| `web/src/engine/topic_generator.ts` | 132 | OK | `STORY_FORMAT_PACKS`, `worldFamily`, `generateFreshDiverseBatch` |
| `web/src/engine/trend_synthesizer.ts` | 93 | OK | `synthesizeTrendCard` |
| `web/src/engine/trendjack/strategy_router.ts` | 33 | OK | `ContentStrategy`, `SignalInput`, `routeContentStrategy` |
| `web/src/engine/trendjack/trendjack_pipeline.ts` | 80 | OK | `stripAiSlop`, `shouldHaltPipeline`, `runLocalTrendjackPipeline` |
| `web/src/engine/trendjack/trendjack_prompts.ts` | 34 | OK | `buildNode1Prompt`, `buildNode2Prompt`, `buildNode3Prompt`, `buildNode4Prompt` |
| `web/src/engine/trendjack/trendjack_types.ts` | 53 | OK | `TrendSignal`, `AngleOption`, `ValidatedAngle`, `ScriptRow`, `DraftScript`, `FinalScript` |
| `web/src/engine/twist_architect.ts` | 108 | OK | `TwistBlueprint`, `TWIST_BLUEPRINTS`, `TWIST_ARCHITECT_GUIDE`, `detectTwistBlueprint`, `cycleTwistBlueprint` |
| `web/src/engine/viral_evaluator.ts` | 14 | OK | `evaluateTopics` |
| `web/src/engine/viral_packaging.ts` | 74 | OK | `ViralPackage`, `buildViralPackage` |
| `web/src/engine/visual_styles.ts` | 50 | OK | `getVisualStyleMeta`, `assignDiverseVisualStyles` |
| `web/src/glyphs.ts` | 87 | OK | `Glyphs` |
| `web/src/main.ts` | 182 | LARGE | — |
| `web/src/types.ts` | 137 | OK | `VoteValue`, `TargetKind`, `ActiveTab`, `SavedFilter`, `OutcomeTag`, `HookCategory` |
| `web/src/ui/analytics_view.ts` | 130 | OK | `renderAnalyticsView`, `renderLogsView` |
| `web/src/ui/captions_section.ts` | 93 | OK | `renderCaptionsSection` |
| `web/src/ui/chat/chat_composer.ts` | 253 | LARGE | `renderChatComposer` |
| `web/src/ui/chat/chat_sidebar.ts` | 112 | OK | `renderChatSidebar` |
| `web/src/ui/chat/chat_state.ts` | 158 | LARGE | `extractSubjectLine`, `autoNameThread`, `chatStore` |
| `web/src/ui/chat/chat_stream.ts` | 317 | LARGE | `renderChatStream` |
| `web/src/ui/chat/chat_view.ts` | 127 | OK | `seedChatPrompt`, `renderChatView` |
| `web/src/ui/chat_composer_view.ts` | 38 | OK | `ComposerState`, `renderChatComposer` |
| `web/src/ui/chat_thread_view.ts` | 33 | OK | `ChatTurn`, `renderChatThread` |
| `web/src/ui/custom_bar.ts` | 22 | OK | `renderCustomIdeaBar` |
| `web/src/ui/escape.ts` | 8 | OK | `esc` |
| `web/src/ui/events.ts` | 160 | LARGE | `AppState`, `bindAppEvents` |
| `web/src/ui/glyphs.ts` | 71 | OK | `GlyphName`, `renderGlyph`, `uiGlyphs` |
| `web/src/ui/pacing_timeline.ts` | 30 | OK | `renderPacingTimeline` |
| `web/src/ui/packaging_card.ts` | 29 | OK | `renderViralPackagingCard` |
| `web/src/ui/profile_menu.ts` | 120 | OK | `renderProfileAvatarHtml`, `bindProfileMenu` |
| `web/src/ui/safe_zone_view.ts` | 28 | OK | `SafeZonePlatform`, `renderSafeZoneView` |
| `web/src/ui/saved_view.ts` | 81 | OK | `renderSavedView` |
| `web/src/ui/script_card_view.ts` | 47 | OK | `CopyMode`, `formatScriptForCopy`, `renderScriptCard` |
| `web/src/ui/script_chat_section.ts` | 122 | OK | `mountScriptChatSection` |
| `web/src/ui/shell.ts` | 123 | OK | `renderAppShell` |
| `web/src/ui/stage/pacing_timeline.ts` | 36 | OK | `renderPacingTimeline` |
| `web/src/ui/stage/safe_zone_view.ts` | 55 | OK | `renderSafeZoneView` |
| `web/src/ui/stage/script_card_view.ts` | 117 | OK | `CopyMode`, `renderScriptCardView` |
| `web/src/ui/stage/script_saved_bar.ts` | 65 | OK | `renderScriptSavedBar` |
| `web/src/ui/stage/stage_state.ts` | 172 | LARGE | `SafeZonePlatform`, `stageStore` |
| `web/src/ui/stage/stage_view.ts` | 156 | LARGE | `seedStageTopic`, `renderStageView` |
| `web/src/ui/stage/teleprompter_view.ts` | 101 | OK | `renderTeleprompterView` |
| `web/src/ui/studio_view.ts` | 145 | OK | `renderStudioView` |
| `web/src/ui/teleprompter_view.ts` | 48 | OK | `TeleprompterState`, `highlightPauseTokens`, `renderTeleprompterView` |

## Stylesheets (`web/src/styles/`)

| File | Lines |
| :--- | :---: |
| `web/src/styles/_cards.scss` | 118 |
| `web/src/styles/_chat_layout.scss` | 116 |
| `web/src/styles/_chat_stream.scss` | 367 |
| `web/src/styles/_controls.scss` | 146 |
| `web/src/styles/_flashcards.scss` | 98 |
| `web/src/styles/_glass.scss` | 53 |
| `web/src/styles/_gradients.scss` | 181 |
| `web/src/styles/_layout.scss` | 111 |
| `web/src/styles/_planes.scss` | 143 |
| `web/src/styles/_stage_monitors.scss` | 138 |
| `web/src/styles/_stage_script.scss` | 118 |
| `web/src/styles/_studio.scss` | 456 |
| `web/src/styles/_tokens.scss` | 87 |
| `web/src/styles/main.scss` | 13 |
