# Modular Codebase Index (Auto-Generated)

- **Backend Python Modules:** `71`
- **Frontend TypeScript Modules:** `155`
- **SCSS Stylesheets:** `14`
- **Total Indexed Files:** `240`

Run `uv run python -m absurd_engine.code_indexer` to refresh this index automatically.

## Backend (`src/absurd_engine/`)

| Module | Lines | Key Symbols | Purpose |
| :--- | :---: | :--- | :--- |
| `src/absurd_engine/__init__.py` | 3 | — | Absurd Low-Poly Content Engine — backend for PS1/N64 absurdist storyboards and video prompts. |
| `src/absurd_engine/ad_buying.py` | 78 | `AdCampaignMetrics`, `AdActionRecommendation`, `evaluate_ad_campaign` | Phase 1-2 Bounded Ad-Buying Guardrail, Fatigue Detector & HITL Decision Engine. |
| `src/absurd_engine/algo_api.py` | 30 | `build_algo_router` | Micro-module: /v1/algo/* Endpoints for Instagram Reels & YouTube Shorts Intelligence. |
| `src/absurd_engine/api.py` | 804 | `VideoFromIdeaRequest`, `EpisodeExportResponse`, `BatchExportResponse`, `LintEpisodeRequest`, `create_app` | FastAPI backend for the Absurd Low-Poly Content Engine (UI-ready REST API). |
| `src/absurd_engine/benchmark.py` | 172 | `estimate_tokens`, `BenchmarkComparison`, `run_token_benchmark` | Token efficiency benchmark: compares manual prompting, v1 modular, and v2 fused engine. |
| `src/absurd_engine/chat_logger.py` | 58 | `log_chat_turn`, `list_chat_logs` | Automatic Chat System Logger — writes structured JSONL logs into `logs/chat/`. |
| `src/absurd_engine/cli.py` | 294 | `trends`, `idea`, `generate`, `batch`, `history` | Typer + Rich CLI for generating PS1/N64 absurdist ideas, storyboards, 20s video prompts, trends, and |
| `src/absurd_engine/code_indexer.py` | 131 | `build_codebase_index`, `render_codebase_markdown`, `write_codebase_index_doc` | Automatic Modular Codebase Indexer for Absurd Low-Poly Content Engine. |
| `src/absurd_engine/config.py` | 45 | `EngineSettings` | — |
| `src/absurd_engine/dictionary/__init__.py` | 1 | — | Micro-modular Slang, Hinglish Idiom, Creator Term & Viral Dialog Packs. |
| `src/absurd_engine/dictionary/creator_dialogs.py` | 16 | — | Micro-module: Creator Retention & Viral Dialog Dictionary with Meanings. |
| `src/absurd_engine/dictionary/gen_z_slangs.py` | 21 | — | Micro-module: Gen-Z & Internet Slang Entries with Meanings and Example Dialogs. |
| `src/absurd_engine/dictionary/hinglish_idioms.py` | 18 | — | Micro-module: Hinglish & Desi Slang Dictionary with Meanings and Example Dialogs. |
| `src/absurd_engine/exporter.py` | 73 | `export_episode` | Export EpisodeBundle artifacts to disk (JSON, copy-paste TXT prompts, and Markdown). |
| `src/absurd_engine/generators/__init__.py` | 37 | — | Prompt generators and pipeline orchestrator. |
| `src/absurd_engine/generators/algorithm_signals.py` | 81 | `build_algorithm_signals`, `validate_algorithm_signals`, `format_algorithm_signals_yaml` | Micro-module: 6-Signal Instagram Algorithm Optimization & Validator. |
| `src/absurd_engine/generators/anime_reel_builder.py` | 477 | `render_anime_reel_yaml`, `render_voiceover_srt`, `generate_anime_reel` | Module: <10s 9:16 Anime-Meets-Reality Reel Script & Video Prompt Generator. |
| `src/absurd_engine/generators/event_reel_builder.py` | 134 | `render_event_reel_yaml`, `generate_event_reel` | Module: <10s 9:16 Wide+Drone Commercial / Event Reel Prompt Generator (<80 LOC). |
| `src/absurd_engine/generators/hook_archetypes.py` | 87 | `resolve_hook_type`, `get_ask_tag`, `apply_hook_archetype` | Micro-module: Selectable hook archetypes (curiosity, rage_bait, auto). |
| `src/absurd_engine/generators/human_comedy_scenarios.py` | 85 | `is_relatable_human_query`, `pick_human_comedy_scenario` | Micro-module: Relatable Human Behavior & Everyday POV Comedy Scenarios. |
| `src/absurd_engine/generators/idea_generator.py` | 67 | `build_idea_user_prompt`, `generate_ideas` | Module 1: Surreal & unpredictable Indian low-poly premise generator. |
| `src/absurd_engine/generators/keyword_script_builder.py` | 930 | `parse_keyword_and_duration`, `parse_requested_part_count`, `generate_keyword_script` | Module: Any-Keyword & Custom-Duration Script Generator (2.3 words/sec pacing). |
| `src/absurd_engine/generators/pipeline.py` | 178 | `generate_episode` | End-to-end episode generation pipeline: Fused (1-call) or Modular (3-call) + Auto-Repair Lint Loop. |
| `src/absurd_engine/generators/poster_builder.py` | 133 | `generate_poster_storyboard`, `generate_poster_prompt` | Module: Flat Front-Facing 9:16 Luxury Invitation & Poster Prompt Builder. |
| `src/absurd_engine/generators/retention_pacing.py` | 61 | `assign_open_loop_tag`, `tag_open_loop_beats`, `build_3step_system_prompt` | Micro-module: 3-Step Open-Loop Retention Pacing (Ask -> Strengthen -> Answer). |
| `src/absurd_engine/generators/retention_script_builder.py` | 73 | `generate_retention_script` | Module: 5-Part Behavioral Video Retention Architect & Scriptwriter. |
| `src/absurd_engine/generators/sentence_polisher.py` | 88 | `polish_sentence`, `pick_role_followup`, `polish_beat_sequence` | Micro-module: Natural Spoken Sentence Formation & Flow Polisher. |
| `src/absurd_engine/generators/storyboard_builder.py` | 73 | `render_storyboard_prompt`, `build_storyboard_user_prompt`, `generate_storyboard` | Module 2: 6-frame 3x2 Storyboard spec generator and canonical prompt renderer. |
| `src/absurd_engine/generators/summarizer.py` | 110 | `summarize_text`, `summarize_script_beats`, `format_cowriter_brief` | Micro-module: Zero-LLM Extractive Summarizer & Natural Co-Writer Communication. |
| `src/absurd_engine/generators/topic_improver.py` | 99 | `build_clear_title_and_pov`, `suggest_clear_topics` | Micro-module: Hybrid Combinatorial Topic & Title Generator (Zero Repeats). |
| `src/absurd_engine/generators/topic_quality_auditor.py` | 36 | `audit_topic_output` | Micro-module: Robotic Jargon & Topic Quality Auditor. |
| `src/absurd_engine/generators/trendjack_baits.py` | 85 | `build_topic_specific_hook_and_payoff`, `generate_trendjack_topics` | Micro-module: Trendjacking & Viral Bait Generator (Curiosity, Rage, FOMO, Relatable). |
| `src/absurd_engine/generators/video_builder.py` | 141 | `render_video_prompt`, `build_video_user_prompt`, `generate_video_script` | Module 3: 20-second 9:16 vertical Video Prompt generator and canonical renderer. |
| `src/absurd_engine/hybrid/__init__.py` | 1 | — | Micro-modular Zero-LLM Hybrid Content Engine (TF-IDF + FTS5 Retrieval + Constraints). |
| `src/absurd_engine/hybrid/design_languages.py` | 57 | `pick_design_language` | Micro-module: Randomized Visual Design Languages for Hybrid Scripts. |
| `src/absurd_engine/hybrid/hybrid_assembler.py` | 142 | `generate_hybrid_script` | Micro-module: Zero-Cost Hybrid Script Assembler (TF-IDF + Subject Arcs + Design Languages). |
| `src/absurd_engine/hybrid/intent_classifier.py` | 63 | `classify_intent` | Micro-module: Lightweight Pure-Python TF-IDF Intent & Niche Classifier (<1ms). |
| `src/absurd_engine/hybrid/match_math.py` | 141 | `PacingMetrics`, `RetentionScore`, `fuzzy_match_score`, `calculate_pacing_metrics`, `calculate_retention_score` | Micro-module: Mathematical Formulas, Structured Scoring & General System Calculators. |
| `src/absurd_engine/hybrid/platform_algo.py` | 75 | `score_platform_push`, `get_platform_insights` | Micro-module: Instagram Reels & YouTube Shorts Algorithm Push Intelligence. |
| `src/absurd_engine/hybrid/retrieval_ranker.py` | 74 | `load_feedback_weights`, `retrieve_ranked_dialogs` | Micro-module: FTS5 Meme/Slang Retrieval + Thumbs Up/Down Feedback Ranker. |
| `src/absurd_engine/hybrid/scene_action_builder.py` | 61 | `build_grounded_scene_actions`, `sync_yaml_actions_and_signals` | Micro-module: Topic-Grounded Visual Scene Action Builder (Zero Robotic Boilerplate). |
| `src/absurd_engine/hybrid/subject_beats.py` | 148 | `match_subject_beats` | Micro-module: Subject-Grounded Logical 4-Beat Story Arcs for the Hybrid Engine. |
| `src/absurd_engine/hybrid/subject_beats_extra.py` | 28 | `match_extra_subject_beats` | Micro-module: Additional Subject-Grounded 4-Beat Story Arcs. |
| `src/absurd_engine/knowledge_db.py` | 114 | `KnowledgeBaseDB` | SQLite FTS5 + JSON1 Structured Dictionary & Fast Knowledge-Base Engine. |
| `src/absurd_engine/llm/__init__.py` | 6 | — | Provider-agnostic LLM adapters. |
| `src/absurd_engine/llm/anthropic.py` | 55 | `AnthropicProvider` | Anthropic Messages API provider. |
| `src/absurd_engine/llm/base.py` | 89 | `LLMProviderError`, `extract_json_payload`, `BaseLLMProvider` | Provider-agnostic LLM interface with structured Pydantic v2 JSON parsing and retries. |
| `src/absurd_engine/llm/factory.py` | 51 | `create_provider` | Factory to instantiate the configured LLM provider. |
| `src/absurd_engine/llm/gemini.py` | 52 | `GeminiProvider` | Google Gemini REST API provider (structured JSON via responseMimeType). |
| `src/absurd_engine/llm/http_client.py` | 57 | `ResilientHTTPMixin` | Shared HTTP helper with connection reuse and exponential backoff for 429/503/timeouts. |
| `src/absurd_engine/llm/mock.py` | 578 | `MockLLMProvider` | Deterministic offline mock provider for instant testing without API keys. |
| `src/absurd_engine/llm/openai_compat.py` | 66 | `OpenAICompatProvider` | OpenAI-compatible provider (OpenAI, OpenRouter, Groq, Together, Ollama, vLLM, LM Studio). |
| `src/absurd_engine/mcp_server.py` | 716 | `handle_mcp_request`, `run_stdio_server`, `main` | Full JSON-RPC 2.0 Model Context Protocol (MCP) server for Absurd Low-Poly Content Engine. |
| `src/absurd_engine/mechanics.py` | 90 | `SurrealMechanic`, `get_mechanic`, `pick_mechanic` | Phase 2: Broken-Physics Mechanic Library for 1998 PS1/N64 absurdist variety. |
| `src/absurd_engine/meme_dialog_db.py` | 181 | `MemeDialogEntry`, `MemeDialogDB` | SQLite FTS5 Database of Famous Short Viral Meme, Instagram Reels & TikTok Dialogs. |
| `src/absurd_engine/parody.py` | 104 | `sanitize_parody_text`, `strip_video_forbidden`, `find_exact_proper_name_leaks`, `has_emoji` | Phonetic lookalike parody sanitizer, parallel-dimension rules, and forbidden-token strippers. |
| `src/absurd_engine/playbook.py` | 446 | `FrameSlot`, `BeatWindow`, `VisualStyleProfile` | Canonical Playbook rules, templates, timing windows, and aesthetic constraints. |
| `src/absurd_engine/prompt_auditor.py` | 97 | `PromptAuditIssue`, `PromptAuditRequest`, `PromptAuditResponse`, `audit_prompt_text` | Prompt Continuity & Quality Auditor (ported from Prompting-Buddha). |
| `src/absurd_engine/public_api.py` | 141 | `PublicScriptRequest`, `PublicValidateRequest`, `build_public_v1_router` | Micro-module: Public Versioned REST API (/v1) for external app integrations. |
| `src/absurd_engine/research_grounding.py` | 117 | `ResearchBrief`, `fetch_google_news_signals`, `synthesize_research_brief` | Research & Grounding Engine: combines SQLite FTS5 KnowledgeBase, Winners Memory, and free Google New |
| `src/absurd_engine/research_learner.py` | 271 | `is_allowed_research_url`, `sanitize_learned_text`, `research_and_persist`, `improve_database_from_logs`, `purge_learned_records` | Self-Improving Research & Database Learner with Strict Safety Guardrails. |
| `src/absurd_engine/schemas.py` | 543 | `TrendItem`, `IdeaRequest`, `PremiseIdea`, `IdeaBatch`, `StoryboardFrame` | Strict Pydantic v2 schemas for ideas, storyboards, video prompts, trends, and episodes. |
| `src/absurd_engine/slang_dictionary.py` | 85 | `DictionaryEntry`, `list_dictionary`, `lookup_word`, `add_dictionary_entry` | Micro-module: Creator Slang, Hinglish Idioms, Viral Dialogs & Word Meanings Dictionary. |
| `src/absurd_engine/stealth_sales.py` | 186 | `StealthReplyRequest`, `StealthReplyResponse`, `SocialDiagnoseRequest`, `SocialOption`, `SocialDiagnoseResponse` | Danger.Labs WhatsApp Stealth Sales, Konkani-English Rules & Trendjacking Pipeline Registry. |
| `src/absurd_engine/storage.py` | 266 | `EpisodeStore` | Phase 4: Lightweight SQLite Episode Store for history, lookup, and anti-duplicate memory. |
| `src/absurd_engine/summarize_api.py` | 50 | `SummarizeRequest`, `build_summarize_router` | Micro-module: Public Summarization & Communication REST Router (/v1/summarize). |
| `src/absurd_engine/topic_audit_api.py` | 103 | `build_topic_audit_router` | Micro-module: /v1/topics/audit & /v1/trends/baits Endpoints. |
| `src/absurd_engine/trends.py` | 144 | `RSSFeedSource`, `clean_headline`, `parse_rss_xml`, `fetch_india_trends` | Phase 1: Live India RSS Trend & Offbeat News Ingestor (zero API keys required). |
| `src/absurd_engine/ui_controller.py` | 347 | `UIButtonDef`, `UIControllerState`, `UIController` | Headless + Bridge UI/UX Controller so any AI agent can control every view and button via MCP. |
| `src/absurd_engine/validator.py` | 268 | `lint_episode` | Playbook Linter: validates premises, storyboards, and 20s video prompts against the canonical rules. |
| `src/absurd_engine/viral_bank.py` | 349 | `ViralTopicSeed`, `pick_random_viral_topic` | Curated Viral Hook + Joke + Meme Bank & Client Education Topics. |

## Frontend (`web/src/`)

| Module | Lines | Exported Symbols |
| :--- | :---: | :--- |
| `web/src/data/brands.ts` | 47 | `BRAND_SIGNALS`, `getBrandHeat` |
| `web/src/data/characters.ts` | 148 | `CharacterPreset`, `CHARACTER_ROSTER` |
| `web/src/data/characters_anime.ts` | 57 | `ANIME_CHARACTER_ROSTER` |
| `web/src/data/characters_movies_memes.ts` | 68 | `MOVIE_MEME_CHARACTER_ROSTER` |
| `web/src/data/creative_matrix.ts` | 118 | `BookFramework`, `DirectorsStack`, `BOOK_FRAMEWORKS`, `DIRECTORS_STACKS`, `pickDirectorsStack`, `detectActiveDirectorsStack` |
| `web/src/data/stories_anime_parody.ts` | 116 | `ANIME_PARODY_STORIES` |
| `web/src/data/stories_anticipation.ts` | 108 | `ANTICIPATION_STORIES` |
| `web/src/data/stories_craft_a.ts` | 100 | `CRAFT_STORIES_A` |
| `web/src/data/stories_craft_b.ts` | 100 | `CRAFT_STORIES_B` |
| `web/src/data/stories_craft_c.ts` | 100 | `CRAFT_STORIES_C` |
| `web/src/data/stories_debates.ts` | 108 | `DEBATE_STORIES` |
| `web/src/data/stories_gta.ts` | 100 | `GTA_STORIES` |
| `web/src/data/stories_iconic_b.ts` | 100 | `ICONIC_STORIES_B` |
| `web/src/data/stories_india_memes.ts` | 108 | `INDIA_MEME_STORIES` |
| `web/src/data/stories_lugan_b.ts` | 98 | `LUGAN_STORIES_B` |
| `web/src/data/stories_lugan_c.ts` | 98 | `LUGAN_STORIES_C` |
| `web/src/data/stories_lugan_d.ts` | 95 | `LUGAN_STORIES_D` |
| `web/src/data/stories_lugan_style.ts` | 98 | `LUGAN_STYLE_STORIES` |
| `web/src/data/stories_meme.ts` | 100 | `MEME_STORIES` |
| `web/src/data/stories_meme_b.ts` | 100 | `MEME_STORIES_B` |
| `web/src/data/stories_movies_memes.ts` | 116 | `MOVIE_MEME_STORIES` |
| `web/src/data/stories_movies_memes_b.ts` | 61 | `MOVIE_MEME_STORIES_B` |
| `web/src/data/stories_news.ts` | 100 | `NEWS_STORIES` |
| `web/src/data/stories_origin.ts` | 100 | `ORIGIN_STORIES` |
| `web/src/data/stories_overengineer.ts` | 100 | `OVERENGINEER_STORIES` |
| `web/src/data/stories_registry.ts` | 65 | `ALL_BESPOKE_STORIES` |
| `web/src/data/stories_science.ts` | 100 | `SCIENCE_STORIES` |
| `web/src/data/stories_slice_of_life.ts` | 108 | `SLICE_OF_LIFE_STORIES` |
| `web/src/data/stories_spiral.ts` | 100 | `SPIRAL_STORIES` |
| `web/src/data/stories_subversion_a.ts` | 82 | `SUBVERSION_STORIES_A` |
| `web/src/data/stories_subversion_b.ts` | 82 | `SUBVERSION_STORIES_B` |
| `web/src/data/stories_suspense.ts` | 104 | `SUSPENSE_STORIES` |
| `web/src/data/stories_swag_challenge.ts` | 108 | `SWAG_CHALLENGE_STORIES` |
| `web/src/data/stories_theater_a.ts` | 101 | `THEATER_STORIES_A` |
| `web/src/data/stories_theater_b.ts` | 104 | `THEATER_STORIES_B` |
| `web/src/data/stories_tutorial.ts` | 100 | `TUTORIAL_STORIES` |
| `web/src/data/visual_styles_catalog.ts` | 96 | `VisualStyleMeta`, `VISUAL_STYLE_OPTIONS` |
| `web/src/engine/accent_engine.ts` | 103 | `AccentProfile`, `ACCENT_PROFILES`, `pickAccentProfile`, `cycleAccentProfile` |
| `web/src/engine/alias_sanitizer.ts` | 96 | `sanitizeCopyrightNames`, `detectCharacterLock`, `sanitizeTopic` |
| `web/src/engine/backup_sync.ts` | 71 | `StudioBackupPayload`, `exportStudioBackup`, `restoreStudioBackup` |
| `web/src/engine/character_variability.ts` | 109 | `CharacterArchetype`, `formatCastPair`, `pickSituationCastDirective`, `cycleSituationCast` |
| `web/src/engine/chat/chat_engine.ts` | 109 | `sanitizeChatText`, `enforcePartLimit`, `generateChatReply` |
| `web/src/engine/chat/chat_prompts.ts` | 519 | `CHAT_STARTERS`, `CHAT_SLASH_CHIPS`, `buildChatSystemPrompt`, `buildOfflineCowriterReply` |
| `web/src/engine/chat/chat_providers.ts` | 112 | `callByokChatProvider`, `callFreeChatProvider`, `callChromeNanoProvider`, `fetchOnlineKeywordContext` |
| `web/src/engine/chat/chat_suggestions.ts` | 216 | `DropupSuggestion`, `pickRandomTopic`, `getDropupSuggestions`, `fetchBackendSuggestions` |
| `web/src/engine/chat/human_comedy_scenarios.ts` | 81 | `HumanComedyScenario`, `isRelatableHumanQuery`, `pickHumanComedyScenario` |
| `web/src/engine/chrome_nano.ts` | 46 | `isChromeNanoAvailable`, `generateWithChromeNano` |
| `web/src/engine/comedy_craft.ts` | 125 | `ComedyMechanism`, `COMEDY_MECHANISMS`, `pickComedyMechanism`, `WRITERS_ROOM_RULES`, `CraftScore`, `scoreComedyCraft` |
| `web/src/engine/custom_builder.ts` | 87 | `expandCustomIdeaLocally`, `buildCustomEpisode` |
| `web/src/engine/daily_pool.ts` | 51 | `loadDailyAiPool`, `pullUnseenDailyEpisodes` |
| `web/src/engine/desi_nomenclature.ts` | 100 | `DESI_NAME_VARIANTS`, `DESI_NOMENCLATURE_GUIDE`, `desiNameifyWord`, `pickDesiNameVariant`, `cycleDesiCharacterName` |
| `web/src/engine/dialogue_theater.ts` | 143 | `VoiceEnsemble`, `VOICE_ENSEMBLES`, `pickVoiceEnsemble`, `optimizeMicroDialogue`, `buildVoiceCastBible`, `formatShotDialogue` |
| `web/src/engine/export_creators.ts` | 96 | `YouTubeShortsMetadata`, `buildYouTubeShortsMetadata`, `exportScriptToGoogleDoc`, `buildSrtSubtitles`, `buildStoryboardJson` |
| `web/src/engine/free_ai.ts` | 149 | `generateFreshLiveNewsTopics`, `generateFreeLiveScriptSpec` |
| `web/src/engine/headline_filter.ts` | 30 | `RELIGIOUS_CONTENT_RE`, `isReligiousContent`, `scoreHeadlineComedyPotential` |
| `web/src/engine/knowledge_db.ts` | 107 | `KnowledgeKind`, `KnowledgeRecord`, `MASTER_BOOK_DICTIONARY`, `StructuredKnowledgeDB`, `getKnowledgeDB` |
| `web/src/engine/live_ai.ts` | 128 | `generateLiveTopics`, `generateLiveScriptSpec` |
| `web/src/engine/live_feeds.ts` | 61 | `LiveTrendItem`, `fetchHackerNewsTrends`, `fetchWikipediaTopTrends`, `fetchAllLiveTrends`, `loadLiveTrends`, `pickTrendChips` |
| `web/src/engine/live_news.ts` | 119 | `LiveHeadline`, `loadUsedHeadlines`, `saveUsedHeadlines`, `fetchFreshOnlineNews` |
| `web/src/engine/lugan_formats.ts` | 74 | `LuganContrastBlueprint`, `LUGAN_RECURRING_CAST`, `LUGAN_CONTRAST_BLUEPRINTS`, `applyLuganContrastMode` |
| `web/src/engine/marketing_gimmicks.ts` | 112 | `MarketingGimmick`, `MARKETING_GIMMICKS`, `pickMarketingGimmick`, `detectActiveGimmick`, `cycleMarketingGimmick` |
| `web/src/engine/marketing_growth.ts` | 98 | `GrowthMarketingPack`, `PLATFORM_OPTIONS`, `buildGrowthMarketingPack` |
| `web/src/engine/mashup_engine.ts` | 44 | `buildCrossoverEpisode` |
| `web/src/engine/model_compiler.ts` | 70 | `TARGET_MODEL_OPTIONS`, `compileForTargetModel` |
| `web/src/engine/news_mapper.ts` | 75 | `pickCleanLiveNewsStories` |
| `web/src/engine/prompt_renderer.ts` | 148 | `renderStoryboardText`, `renderVideoText`, `generatePromptsForTopic` |
| `web/src/engine/prompt_tools.ts` | 81 | `switchPromptVisualStyle`, `rerollCameraRig`, `cycleAlternatePunchline`, `exportSavedMarkdown` |
| `web/src/engine/randomizer.ts` | 62 | `CinematographyRig`, `CINEMATOGRAPHY_RIGS`, `cryptoRng`, `cryptoShuffle`, `pickCinematographyRig` |
| `web/src/engine/reel_overlays.ts` | 89 | `ReelOverlayPreset`, `buildReelOverlays`, `cycleReelOverlay` |
| `web/src/engine/saved_store.ts` | 85 | `loadSaved`, `saveSaved`, `loadGeneratedIds`, `saveGeneratedIds`, `saveLikedTopic`, `removeSavedTopic` |
| `web/src/engine/script/algorithm_signals.ts` | 65 | `AlgorithmSignals`, `buildAlgorithmSignals`, `validateAlgorithmSignals` |
| `web/src/engine/script/blueprints_comedy.ts` | 92 | `COMEDY_BLUEPRINTS`, `getBlueprintById` |
| `web/src/engine/script/blueprints_growth.ts` | 48 | `GROWTH_BLUEPRINT` |
| `web/src/engine/script/blueprints_history.ts` | 48 | `HISTORY_BLUEPRINT` |
| `web/src/engine/script/blueprints_science.ts` | 48 | `SCIENCE_BLUEPRINT` |
| `web/src/engine/script/blueprints_tech.ts` | 48 | `TECH_BLUEPRINT` |
| `web/src/engine/script/blueprints_types.ts` | 22 | `BeatRole`, `BlueprintBeat`, `ScriptBlueprint` |
| `web/src/engine/script/byok_router.ts` | 46 | `ByokProvider`, `compileWithByokOrFallback` |
| `web/src/engine/script/delivery_cues.ts` | 26 | `CueKind`, `DeliveryCue`, `DELIVERY_CUES`, `insertCueAtEnd`, `stripAllCues` |
| `web/src/engine/script/gemini_compiler.ts` | 56 | `compileWithGemini` |
| `web/src/engine/script/hook_archetypes.ts` | 62 | `HookType`, `ResolvedHookType`, `resolveHookType`, `getAskTag`, `applyHookArchetype` |
| `web/src/engine/script/intent_classifier.ts` | 54 | `classifyIntent` |
| `web/src/engine/script/match_math.ts` | 88 | `PacingMetrics`, `fuzzyMatchScore`, `calculatePacingMetrics` |
| `web/src/engine/script/pacing_calc.ts` | 38 | `WORDS_PER_SEC`, `PAUSE_1S_PENALTY_WORDS`, `PAUSE_2S_PENALTY_WORDS`, `countSpokenWords`, `countPausePenaltyWords`, `computeWordBudget` |
| `web/src/engine/script/platform_algo.ts` | 59 | `PlatformPushScore`, `PLATFORM_ALGO_INSIGHTS`, `scorePlatformPush` |
| `web/src/engine/script/retention_pacing.ts` | 36 | `RetentionBeatTag`, `assignRetentionTag`, `formatBeatWithRetentionTag`, `build3StepSystemInstruction` |
| `web/src/engine/script/script_compiler.ts` | 100 | `CompileOptions`, `normalizeTopic`, `compileScript`, `buildByokScriptPrompt` |
| `web/src/engine/script/script_types.ts` | 49 | `BeatId`, `BlueprintBeat`, `NicheBlueprint`, `CompiledBeat`, `CompiledScript` |
| `web/src/engine/script/sentence_polisher.ts` | 59 | `polishSentence`, `polishBeatSequence` |
| `web/src/engine/script/slang_creator.ts` | 12 | `CREATOR_SLANGS` |
| `web/src/engine/script/slang_dictionary.ts` | 33 | `SLANG_DICTIONARY`, `lookupSlang`, `searchSlangDictionary` |
| `web/src/engine/script/slang_genz.ts` | 18 | `GENZ_SLANGS` |
| `web/src/engine/script/slang_hinglish.ts` | 16 | `HINGLISH_SLANGS` |
| `web/src/engine/script/slang_types.ts` | 7 | `SlangDictionaryEntry` |
| `web/src/engine/script/summarizer.ts` | 94 | `ScriptSummary`, `summarizeText`, `summarizeScriptBeats`, `formatCowriterBrief` |
| `web/src/engine/script/topic_improver.ts` | 50 | `ClearTopicIdea`, `CLEAR_TOPICS`, `buildClearTitleAndPov` |
| `web/src/engine/script/visual_gate.ts` | 14 | `sanitizeAudioFirst`, `extractVisualCues` |
| `web/src/engine/sequel_engine.ts` | 37 | `buildPart2Topic` |
| `web/src/engine/speech_dictation.ts` | 39 | `isSpeechDictationSupported`, `startVoiceDictation` |
| `web/src/engine/storage/broadcast_sync.ts` | 53 | `SyncListener`, `StudioBroadcastBus`, `studioBus`, `publishSync`, `subscribeSync` |
| `web/src/engine/storage/crypto_vault.ts` | 85 | `setEphemeralKey`, `getEphemeralKey`, `clearEphemeralKey`, `encryptSecretWithPin`, `decryptSecretWithPin` |
| `web/src/engine/storage/google_drive_sync.ts` | 112 | `isGoogleSignedIn`, `loadGisScript`, `signInWithGoogle`, `signOutGoogle`, `backupToDriveAppData`, `restoreFromDriveAppData` |
| `web/src/engine/storage/idb_chat_store.ts` | 30 | `saveChatThread`, `getChatThread`, `listThreadsByProfile`, `deleteChatThread` |
| `web/src/engine/storage/idb_conn.ts` | 62 | `IDB_NAME`, `IDB_VERSION`, `STORE_SCRIPTS`, `STORE_VAULT`, `STORE_PROFILES`, `STORE_THREADS` |
| `web/src/engine/storage/idb_script_store.ts` | 47 | `saveScript`, `getScript`, `listScriptsByProfile`, `deleteScript` |
| `web/src/engine/storage/idb_vault_store.ts` | 32 | `saveVaultEntry`, `getVaultEntry`, `deleteVaultEntry` |
| `web/src/engine/storage/profile_manager.ts` | 49 | `requestPersistentStorage`, `ensureDefaultProfile`, `getActiveProfileId`, `requestStoragePersistence` |
| `web/src/engine/storage/storage_types.ts` | 70 | `ScriptNiche`, `ScriptRecord`, `ScriptBeatRecord`, `VaultEntry`, `StudioProfile`, `SyncMessageType` |
| `web/src/engine/story_craft_engine.ts` | 124 | `StoryArcBlueprint`, `STORY_ARC_BLUEPRINTS`, `pickStoryArc`, `formatStorySpineHeader`, `MASTER_SCRIPT_RULES` |
| `web/src/engine/taste_dna.ts` | 66 | `TasteDna`, `computeTasteDna` |
| `web/src/engine/taxonomy.ts` | 54 | `CategoryMeta`, `HOOK_CATEGORIES`, `SITUATION_CATEGORIES`, `getHookLabel`, `getSituationLabel`, `classifyHook` |
| `web/src/engine/telemetry.ts` | 146 | `DEFAULT_CONFIG`, `loadConfig`, `saveConfig`, `loadSeenPairs`, `saveSeenPairs`, `loadSeenTitles` |
| `web/src/engine/topic_generator.ts` | 132 | `STORY_FORMAT_PACKS`, `worldFamily`, `generateFreshDiverseBatch` |
| `web/src/engine/trend_synthesizer.ts` | 93 | `synthesizeTrendCard` |
| `web/src/engine/trendjack/strategy_router.ts` | 33 | `ContentStrategy`, `SignalInput`, `routeContentStrategy` |
| `web/src/engine/trendjack/trendjack_pipeline.ts` | 80 | `stripAiSlop`, `shouldHaltPipeline`, `runLocalTrendjackPipeline` |
| `web/src/engine/trendjack/trendjack_prompts.ts` | 34 | `buildNode1Prompt`, `buildNode2Prompt`, `buildNode3Prompt`, `buildNode4Prompt` |
| `web/src/engine/trendjack/trendjack_types.ts` | 53 | `TrendSignal`, `AngleOption`, `ValidatedAngle`, `ScriptRow`, `DraftScript`, `FinalScript` |
| `web/src/engine/twist_architect.ts` | 108 | `TwistBlueprint`, `TWIST_BLUEPRINTS`, `TWIST_ARCHITECT_GUIDE`, `detectTwistBlueprint`, `cycleTwistBlueprint` |
| `web/src/engine/viral_evaluator.ts` | 14 | `evaluateTopics` |
| `web/src/engine/viral_packaging.ts` | 74 | `ViralPackage`, `buildViralPackage` |
| `web/src/engine/visual_styles.ts` | 50 | `getVisualStyleMeta`, `assignDiverseVisualStyles` |
| `web/src/glyphs.ts` | 87 | `Glyphs` |
| `web/src/main.ts` | 182 | — |
| `web/src/types.ts` | 137 | `VoteValue`, `TargetKind`, `ActiveTab`, `SavedFilter`, `OutcomeTag`, `HookCategory` |
| `web/src/ui/analytics_view.ts` | 130 | `renderAnalyticsView`, `renderLogsView` |
| `web/src/ui/captions_section.ts` | 93 | `renderCaptionsSection` |
| `web/src/ui/chat/chat_composer.ts` | 253 | `renderChatComposer` |
| `web/src/ui/chat/chat_sidebar.ts` | 112 | `renderChatSidebar` |
| `web/src/ui/chat/chat_state.ts` | 155 | `extractSubjectLine`, `autoNameThread`, `chatStore` |
| `web/src/ui/chat/chat_stream.ts` | 317 | `renderChatStream` |
| `web/src/ui/chat/chat_view.ts` | 127 | `seedChatPrompt`, `renderChatView` |
| `web/src/ui/chat_composer_view.ts` | 38 | `ComposerState`, `renderChatComposer` |
| `web/src/ui/chat_thread_view.ts` | 33 | `ChatTurn`, `renderChatThread` |
| `web/src/ui/custom_bar.ts` | 22 | `renderCustomIdeaBar` |
| `web/src/ui/escape.ts` | 8 | `esc` |
| `web/src/ui/events.ts` | 160 | `AppState`, `bindAppEvents` |
| `web/src/ui/glyphs.ts` | 71 | `GlyphName`, `renderGlyph`, `uiGlyphs` |
| `web/src/ui/pacing_timeline.ts` | 30 | `renderPacingTimeline` |
| `web/src/ui/packaging_card.ts` | 29 | `renderViralPackagingCard` |
| `web/src/ui/profile_menu.ts` | 120 | `renderProfileAvatarHtml`, `bindProfileMenu` |
| `web/src/ui/safe_zone_view.ts` | 28 | `SafeZonePlatform`, `renderSafeZoneView` |
| `web/src/ui/saved_view.ts` | 81 | `renderSavedView` |
| `web/src/ui/script_card_view.ts` | 47 | `CopyMode`, `formatScriptForCopy`, `renderScriptCard` |
| `web/src/ui/script_chat_section.ts` | 122 | `mountScriptChatSection` |
| `web/src/ui/shell.ts` | 123 | `renderAppShell` |
| `web/src/ui/stage/pacing_timeline.ts` | 36 | `renderPacingTimeline` |
| `web/src/ui/stage/safe_zone_view.ts` | 55 | `renderSafeZoneView` |
| `web/src/ui/stage/script_card_view.ts` | 117 | `CopyMode`, `renderScriptCardView` |
| `web/src/ui/stage/script_saved_bar.ts` | 65 | `renderScriptSavedBar` |
| `web/src/ui/stage/stage_state.ts` | 168 | `SafeZonePlatform`, `stageStore` |
| `web/src/ui/stage/stage_view.ts` | 156 | `seedStageTopic`, `renderStageView` |
| `web/src/ui/stage/teleprompter_view.ts` | 101 | `renderTeleprompterView` |
| `web/src/ui/studio_view.ts` | 145 | `renderStudioView` |
| `web/src/ui/teleprompter_view.ts` | 48 | `TeleprompterState`, `highlightPauseTokens`, `renderTeleprompterView` |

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
