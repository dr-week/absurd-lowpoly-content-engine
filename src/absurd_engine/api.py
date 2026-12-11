"""FastAPI backend for the Absurd Low-Poly Content Engine (UI-ready REST API)."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from absurd_engine import __version__
from absurd_engine.ad_buying import (
    AdActionRecommendation,
    AdCampaignMetrics,
    evaluate_ad_campaign,
)
from absurd_engine.config import EngineSettings
from absurd_engine.exporter import export_episode
from absurd_engine.generators import (
    generate_anime_reel,
    generate_episode,
    generate_event_reel,
    generate_ideas,
    generate_keyword_script,
    generate_poster_prompt,
    generate_poster_storyboard,
    generate_retention_script,
    generate_storyboard,
    generate_video_script,
    render_storyboard_prompt,
    render_video_prompt,
)
from absurd_engine.knowledge_db import KnowledgeBaseDB, MARKETING_AND_STORY_BOOKS
from absurd_engine.llm import LLMProviderError, create_provider
from absurd_engine.mechanics import MECHANICS_CATALOG, pick_mechanic
from absurd_engine.playbook import BOOK_FRAMEWORKS, DIRECTORS_STACKS, VISUAL_STYLE_PROFILES
from absurd_engine.prompt_auditor import (
    PromptAuditRequest,
    PromptAuditResponse,
    audit_prompt_text,
)
from absurd_engine.schemas import (
    AnimeReelABResponse,
    AnimeReelRequest,
    AnimeReelResult,
    AnimeReelSummary,
    BatchGenerateRequest,
    EpisodeBundle,
    EpisodeGenerateRequest,
    EpisodeSummary,
    EventReelRequest,
    EventReelResult,
    IdeaRequest,
    KeywordScriptRequest,
    KeywordScriptResult,
    LintReport,
    PosterRequest,
    PosterResult,
    PosterStoryboardRequest,
    PosterStoryboardResult,
    PremiseIdea,
    ProductionBundleResponse,
    ReelMetricsRecord,
    ReelMetricsRequest,
    RetentionScriptRequest,
    RetentionScriptSpec,
    StoryboardResult,
    StoryboardSpec,
    TrendItem,
    VideoResult,
    VideoScriptSpec,
)
from absurd_engine.stealth_sales import (
    STEALTH_SALES_RULES,
    SocialDiagnoseRequest,
    SocialDiagnoseResponse,
    StealthReplyRequest,
    StealthReplyResponse,
    build_stealth_reply,
    diagnose_social_reply,
)
from absurd_engine.storage import EpisodeStore
from absurd_engine.trends import fetch_india_trends
from absurd_engine.validator import lint_episode
from absurd_engine.viral_bank import (
    CLIENT_EDUCATION_PILLARS,
    DANGER_LABS_GROWTH_PLAYBOOK,
    DESIGN_SYSTEM_PRESETS,
    MOTION_GRAPHICS_TAXONOMY,
    VIRAL_TOPIC_BANK,
    ViralCategory,
    ViralTopicSeed,
    pick_random_viral_topic,
)


class VideoFromIdeaRequest(BaseModel):
    idea: PremiseIdea
    storyboard: StoryboardSpec | None = None


class EpisodeExportResponse(BaseModel):
    episode: EpisodeBundle
    exported_to: str | None = None


class BatchExportResponse(BaseModel):
    count: int
    episodes: list[EpisodeExportResponse]


class LintEpisodeRequest(BaseModel):
    idea: PremiseIdea
    storyboard: StoryboardResult
    video: VideoResult


def create_app(settings: EngineSettings | None = None) -> FastAPI:
    cfg = settings or EngineSettings()
    provider = create_provider(cfg)
    store = EpisodeStore(cfg.db_path)
    kb = KnowledgeBaseDB()

    app = FastAPI(
        title="Absurd Low-Poly Content Engine API",
        version=__version__,
        description=(
            "Text-only backend script & prompt engine for multi-style viral comedy "
            "storyboards (3x2) and deadpan Hindi/Hinglish short videos."
        ),
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["https://dr-week.github.io", "http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:4173", "http://127.0.0.1:4173"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health")
    async def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "version": __version__,
            "provider": cfg.llm_provider,
            "model": cfg.llm_model,
            "default_mode": cfg.default_pipeline_mode,
        }

    @app.get("/mechanics")
    async def list_mechanics() -> list[dict[str, str]]:
        return [
            {"key": m.key, "name": m.name, "rule": m.rule, "visual_cue": m.visual_cue}
            for m in MECHANICS_CATALOG
        ]

    @app.get("/styles")
    async def list_styles() -> list[dict[str, Any]]:
        return [
            {"key": p.key, "label": p.label, "required_tokens": list(p.required_tokens)}
            for p in VISUAL_STYLE_PROFILES.values()
        ]

    @app.get("/creative-matrix")
    async def get_creative_matrix() -> dict[str, Any]:
        return {
            "books": list(BOOK_FRAMEWORKS),
            "directors_stacks": list(DIRECTORS_STACKS),
            "visual_styles_count": len(VISUAL_STYLE_PROFILES),
        }

    @app.get("/knowledge/books")
    async def list_knowledge_books() -> list[dict[str, str]]:
        return list(MARKETING_AND_STORY_BOOKS)

    @app.get("/knowledge/search")
    async def search_knowledge(q: str = "", kind: str | None = None, limit: int = 12) -> list[dict[str, Any]]:
        return kb.search(q, kind=kind, limit=max(1, min(50, limit)))

    @app.get("/trends", response_model=list[TrendItem])
    async def api_trends(limit: int = 8) -> list[TrendItem]:
        return await fetch_india_trends(limit=max(1, min(20, limit)))

    @app.post("/ideas/generate", response_model=list[PremiseIdea])
    async def api_generate_ideas(req: IdeaRequest) -> list[PremiseIdea]:
        try:
            return await generate_ideas(provider, req)
        except LLMProviderError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

    @app.post("/storyboards/generate", response_model=StoryboardResult)
    async def api_generate_storyboard(idea: PremiseIdea) -> StoryboardResult:
        try:
            return await generate_storyboard(provider, idea)
        except LLMProviderError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

    @app.post("/storyboards/render")
    async def api_render_storyboard(spec: StoryboardSpec) -> dict[str, str]:
        return {"rendered_prompt": render_storyboard_prompt(spec)}

    @app.post("/videos/generate", response_model=VideoResult)
    async def api_generate_video(req: VideoFromIdeaRequest) -> VideoResult:
        try:
            return await generate_video_script(provider, req.idea, storyboard=req.storyboard)
        except LLMProviderError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

    @app.post("/videos/render")
    async def api_render_video(spec: VideoScriptSpec) -> dict[str, str]:
        return {"rendered_prompt": render_video_prompt(spec)}

    @app.post("/anime-reels/generate", response_model=AnimeReelResult)
    async def api_generate_anime_reel(req: AnimeReelRequest) -> AnimeReelResult:
        ctx = store.recent_anime_reel_context(limit=10)
        try:
            result = generate_anime_reel(
                provider,
                req.topic,
                pov_line=req.pov_line,
                avoid_characters=ctx["avoid_characters"],
                avoid_story_logic=ctx["avoid_story_logic"],
                avoid_topics=ctx["avoid_topics"],
                locked_character_a=req.locked_character_a,
                locked_character_b=req.locked_character_b,
            )
        except LLMProviderError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        if req.save_to_db:
            result = store.save_anime_reel(result)
        return result

    @app.get("/anime-reels", response_model=list[AnimeReelSummary])
    async def api_list_anime_reels(limit: int = 20) -> list[AnimeReelSummary]:
        return store.list_anime_reels(limit=limit)

    @app.get("/anime-reels/winners", response_model=list[ReelMetricsRecord])
    async def api_list_winning_reels(limit: int = 10) -> list[ReelMetricsRecord]:
        return store.list_winning_reels(limit=limit)

    @app.get("/anime-reels/{reel_id}", response_model=AnimeReelResult)
    async def api_get_anime_reel(reel_id: str) -> AnimeReelResult:
        item = store.get_anime_reel(reel_id)
        if item is None:
            raise HTTPException(status_code=404, detail="Anime reel not found")
        return item

    @app.post("/anime-reels/{reel_id}/metrics", response_model=ReelMetricsRecord)
    async def api_record_reel_metrics(reel_id: str, metrics: ReelMetricsRequest) -> ReelMetricsRecord:
        if store.get_anime_reel(reel_id) is None:
            raise HTTPException(status_code=404, detail="Anime reel not found")
        return store.save_reel_metrics(reel_id, metrics)

    @app.get("/anime-reels/{reel_id}/bundle", response_model=ProductionBundleResponse)
    async def api_get_production_bundle(reel_id: str) -> ProductionBundleResponse:
        item = store.get_anime_reel(reel_id)
        if item is None:
            raise HTTPException(status_code=404, detail="Anime reel not found")
        sfx_list = [s.strip() for s in item.spec.ambience_sfx.split(",") if s.strip()]
        return ProductionBundleResponse(
            reel_id=reel_id,
            topic=item.topic,
            yaml_prompt=item.yaml_prompt,
            voiceover_srt=item.voiceover_srt,
            character_lock={
                "character_a": item.spec.character_a,
                "character_b": item.spec.character_b,
            },
            sfx_checklist=sfx_list,
        )

    @app.get("/viral-bank")
    async def api_list_viral_bank(category: ViralCategory | None = None) -> dict[str, Any]:
        topics: list[ViralTopicSeed] = [
            t for t in VIRAL_TOPIC_BANK if category is None or t.category == category
        ]
        return {
            "count": len(topics),
            "topics": [t.model_dump() for t in topics],
            "client_education_pillars": CLIENT_EDUCATION_PILLARS,
            "danger_labs_growth_playbook": DANGER_LABS_GROWTH_PLAYBOOK,
            "motion_graphics_taxonomy": MOTION_GRAPHICS_TAXONOMY,
            "design_system_presets": DESIGN_SYSTEM_PRESETS,
        }

    @app.post("/anime-reels/random", response_model=AnimeReelResult)
    async def api_generate_random_anime_reel(
        category: ViralCategory | None = None,
        save_to_db: bool = True,
    ) -> AnimeReelResult:
        ctx = store.recent_anime_reel_context(limit=15)
        seed = pick_random_viral_topic(category=category, avoid_topics=ctx["avoid_topics"])
        try:
            result = generate_anime_reel(
                provider,
                seed.topic,
                pov_line=seed.pov_line,
                avoid_characters=ctx["avoid_characters"],
                avoid_story_logic=ctx["avoid_story_logic"],
                avoid_topics=ctx["avoid_topics"],
            )
        except LLMProviderError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        if save_to_db:
            result = store.save_anime_reel(result)
        return result

    @app.post("/anime-reels/ab-arena", response_model=AnimeReelABResponse)
    async def api_anime_reel_ab_arena(req: AnimeReelRequest) -> AnimeReelABResponse:
        ctx = store.recent_anime_reel_context(limit=10)
        avoid_chars = list(ctx["avoid_characters"])
        avoid_topics = list(ctx["avoid_topics"])
        variants: list[AnimeReelResult] = []
        for idx in range(3):
            try:
                res = generate_anime_reel(
                    provider,
                    req.topic,
                    pov_line=req.pov_line,
                    avoid_characters=avoid_chars,
                    avoid_story_logic=ctx["avoid_story_logic"],
                    avoid_topics=avoid_topics + [f"ab-{idx}"],
                )
            except LLMProviderError as exc:
                raise HTTPException(status_code=502, detail=str(exc)) from exc
            avoid_chars.extend([res.spec.character_a, res.spec.character_b])
            variants.append(res)
        winner_idx = max(range(3), key=lambda i: (variants[i].viral_score, variants[i].surprise_factor))
        return AnimeReelABResponse(topic=req.topic, winner_index=winner_idx, variants=variants)

    @app.post("/event-reels/generate", response_model=EventReelResult)
    async def api_generate_event_reel(req: EventReelRequest) -> EventReelResult:
        try:
            return generate_event_reel(
                provider,
                req.brief,
                palette=req.palette,
                office_only=req.office_only,
                no_map=req.no_map,
            )
        except LLMProviderError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

    @app.post("/posters/generate", response_model=PosterResult)
    async def api_generate_poster(req: PosterRequest) -> PosterResult:
        try:
            return generate_poster_prompt(provider, req)
        except LLMProviderError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

    @app.post("/posters/storyboard", response_model=PosterStoryboardResult)
    async def api_generate_poster_storyboard(req: PosterStoryboardRequest) -> PosterStoryboardResult:
        try:
            return generate_poster_storyboard(provider, req)
        except LLMProviderError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

    @app.post("/retention-scripts/generate", response_model=RetentionScriptSpec)
    async def api_generate_retention_script(req: RetentionScriptRequest) -> RetentionScriptSpec:
        try:
            return generate_retention_script(provider, req)
        except LLMProviderError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

    @app.post("/scripts/from-keyword", response_model=KeywordScriptResult)
    async def api_generate_keyword_script(req: KeywordScriptRequest) -> KeywordScriptResult:
        try:
            return generate_keyword_script(provider, req)
        except LLMProviderError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

    @app.get("/stealth-sales/playbook")
    async def api_stealth_playbook() -> dict[str, Any]:
        return STEALTH_SALES_RULES

    @app.post("/stealth-sales/reply", response_model=StealthReplyResponse)
    async def api_stealth_reply(req: StealthReplyRequest) -> StealthReplyResponse:
        return build_stealth_reply(req)

    @app.post("/stealth-sales/social-diagnose", response_model=SocialDiagnoseResponse)
    async def api_social_diagnose(req: SocialDiagnoseRequest) -> SocialDiagnoseResponse:
        return diagnose_social_reply(req)

    @app.post("/ad-buying/evaluate", response_model=AdActionRecommendation)
    async def api_evaluate_ad_campaign(metrics: AdCampaignMetrics) -> AdActionRecommendation:
        return evaluate_ad_campaign(metrics)

    @app.post("/audit/prompt", response_model=PromptAuditResponse)
    async def api_audit_prompt(req: PromptAuditRequest) -> PromptAuditResponse:
        issues = audit_prompt_text(req.prompt, platform=req.platform)
        return PromptAuditResponse(
            passed=not any(i.severity == "critical" for i in issues),
            issue_count=len(issues),
            issues=issues,
        )

    @app.post("/episodes/generate", response_model=EpisodeExportResponse)
    async def api_generate_episode(req: EpisodeGenerateRequest) -> EpisodeExportResponse:
        recent_titles = store.recent_titles(limit=15)
        recent_mechs = store.recent_mechanics(limit=4)
        chosen_mech = pick_mechanic(req.mechanic, exclude_keys=recent_mechs).key
        try:
            bundle = await generate_episode(
                provider,
                idea_request=IdeaRequest(
                    seed_topic=req.seed_topic,
                    setting_hint=req.setting_hint,
                    news_hook=req.news_hook,
                    mechanic=chosen_mech,
                    avoid_titles=recent_titles,
                    count=1,
                ),
                mode=req.mode,
                auto_repair=req.auto_repair,
                visual_style=req.visual_style,
            )
        except LLMProviderError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

        if req.save_to_db:
            store.save(bundle)

        exported_path: str | None = None
        if req.export:
            exported_path = str(export_episode(bundle, cfg.output_dir))

        return EpisodeExportResponse(episode=bundle, exported_to=exported_path)

    @app.post("/episodes/batch", response_model=BatchExportResponse)
    async def api_batch_episodes(req: BatchGenerateRequest) -> BatchExportResponse:
        trends = await fetch_india_trends(limit=req.count) if req.from_trends else []
        results: list[EpisodeExportResponse] = []
        used_titles = store.recent_titles(limit=20)
        used_mechs = store.recent_mechanics(limit=4)

        for i in range(req.count):
            mech = pick_mechanic(exclude_keys=used_mechs, index=i).key
            used_mechs.append(mech)
            seed = req.seed_topics[i] if i < len(req.seed_topics) else None
            hook = trends[i].title if i < len(trends) else None
            try:
                bundle = await generate_episode(
                    provider,
                    idea_request=IdeaRequest(
                        seed_topic=seed,
                        news_hook=hook,
                        mechanic=mech,
                        avoid_titles=used_titles,
                        count=1,
                    ),
                    mode=req.mode,
                    auto_repair=req.auto_repair,
                    visual_style=req.visual_style,
                )
            except LLMProviderError as exc:
                raise HTTPException(status_code=502, detail=str(exc)) from exc

            used_titles.append(bundle.idea.title)
            if req.save_to_db:
                store.save(bundle)
            exported = str(export_episode(bundle, cfg.output_dir)) if req.export else None
            results.append(EpisodeExportResponse(episode=bundle, exported_to=exported))

        return BatchExportResponse(count=len(results), episodes=results)

    @app.get("/episodes", response_model=list[EpisodeSummary])
    async def api_list_episodes(limit: int = 20) -> list[EpisodeSummary]:
        return store.list_recent(limit=max(1, min(100, limit)))

    @app.get("/episodes/{episode_id}", response_model=EpisodeBundle)
    async def api_get_episode(episode_id: str) -> EpisodeBundle:
        found = store.get(episode_id)
        if found is None:
            raise HTTPException(status_code=404, detail=f"Episode '{episode_id}' not found.")
        return found

    @app.post("/lint", response_model=LintReport)
    async def api_lint_episode(req: LintEpisodeRequest) -> LintReport:
        return lint_episode(req.idea, req.storyboard, req.video)

    @app.post("/mcp")
    async def api_mcp(payload: dict[str, Any]) -> dict[str, Any]:
        from absurd_engine.mcp_server import handle_mcp_request

        resp = await handle_mcp_request(payload, cfg)
        return resp or {"jsonrpc": "2.0", "result": None}

    @app.get("/ui/state")
    async def api_ui_state() -> dict[str, Any]:
        from absurd_engine.mcp_server import _get_ui_controller

        return _get_ui_controller(cfg).get_state()

    @app.get("/ui/controls")
    async def api_ui_controls() -> list[dict[str, str]]:
        from absurd_engine.mcp_server import _get_ui_controller

        return _get_ui_controller(cfg).list_controls()

    @app.post("/ui/command")
    async def api_ui_command(payload: dict[str, Any]) -> dict[str, Any]:
        from absurd_engine.mcp_server import _get_ui_controller

        ctrl = _get_ui_controller(cfg)
        button_id = str(payload.get("button_id", ""))
        return ctrl.click_button(button_id, payload=payload.get("payload"))

    @app.post("/ui/batch")
    async def api_ui_batch(payload: dict[str, Any]) -> dict[str, Any]:
        from absurd_engine.mcp_server import _get_ui_controller

        ctrl = _get_ui_controller(cfg)
        return ctrl.run_batch(list(payload.get("actions") or []))

    @app.post("/research/ground")
    async def api_research_ground(payload: dict[str, Any]) -> dict[str, Any]:
        from absurd_engine.research_grounding import synthesize_research_brief

        topic = str(payload.get("topic") or payload.get("query") or "everyday chaos")
        return synthesize_research_brief(topic, cfg).model_dump(mode="json")

    @app.post("/research/learn")
    async def api_research_learn(payload: dict[str, Any]) -> dict[str, Any]:
        from absurd_engine.research_learner import research_and_persist

        topic = str(payload.get("topic") or payload.get("query") or "everyday chaos")
        return research_and_persist(topic, cfg)

    @app.post("/research/improve-db")
    async def api_research_improve_db() -> dict[str, Any]:
        from absurd_engine.research_learner import improve_database_from_logs

        return improve_database_from_logs(cfg)

    @app.post("/research/purge-learned")
    async def api_research_purge_learned() -> dict[str, int]:
        from absurd_engine.research_learner import purge_learned_records

        return purge_learned_records(cfg)

    @app.get("/research/learned")
    async def api_research_learned(limit: int = 30) -> dict[str, Any]:
        from absurd_engine.research_learner import list_learned_records

        return list_learned_records(cfg, limit=limit)

    @app.get("/codebase/index")
    async def api_codebase_index() -> dict[str, Any]:
        from absurd_engine.code_indexer import build_codebase_index

        return build_codebase_index()

    @app.post("/chat")
    async def api_chat(payload: dict[str, Any]) -> dict[str, Any]:
        import re
        from absurd_engine.chat_logger import log_chat_turn
        from absurd_engine.generators.keyword_script_builder import (
            parse_keyword_and_duration,
            parse_requested_part_count,
        )
        from absurd_engine.llm.mock import MockLLMProvider

        raw_messages = payload.get("messages") if isinstance(payload.get("messages"), list) else []
        last_user = str(payload.get("message") or "").strip()
        if not last_user and raw_messages:
            for msg in reversed(raw_messages):
                if isinstance(msg, dict) and msg.get("role") == "user":
                    last_user = str(msg.get("content") or msg.get("text") or "").strip()
                    if last_user:
                        break
        if not last_user:
            raise HTTPException(status_code=422, detail="message or messages is required")

        thread_id = str(payload.get("thread_id") or "web_chat")
        active_topic = str(payload.get("active_topic") or "").strip()
        dur_raw = payload.get("duration_seconds")
        duration_seconds = int(dur_raw) if dur_raw is not None else None

        is_refinement = bool(
            re.search(
                r"\b(hinglish|hindi|punch\s*up|funnier|twist|shorter|longer|3\s*hooks|make\s+it|rewrite|split|divide|\d*\s*parts?)\b|^/(hinglish|twist|3-hooks|5-beat)",
                last_user,
                re.I,
            )
        )
        refinement_re = re.compile(
            r"\b(hinglish|hindi|punch\s*up|funnier|twist|shorter|longer|3\s*hooks|make\s+it|rewrite|split|divide|\d*\s*parts?)\b|^/(hinglish|twist|3-hooks|5-beat)",
            re.I,
        )
        effective_topic = active_topic
        history_user_msgs: list[str] = []
        for msg in raw_messages:
            if isinstance(msg, dict) and msg.get("role") == "user":
                cand = str(msg.get("content") or msg.get("text") or "").strip()
                if cand and cand != last_user:
                    history_user_msgs.append(cand)
                    if not effective_topic and not refinement_re.search(cand):
                        effective_topic = cand
        if not effective_topic and history_user_msgs:
            effective_topic = history_user_msgs[0]

        if re.search(r"\b3\s*hooks\b|^/3-hooks", last_user, re.I):
            topic = effective_topic or "everyday chaos"
            hooks = [
                f"1. Wait—nobody told you what happens when {topic} goes wrong at 1 AM?",
                f"2. Everyone flexes {topic} until the bill lands on the table.",
                f"3. Three seconds into {topic}, and the whole plan is already on fire.",
            ]
            reply = "#### 3 Hook Variants\n```text\n" + "\n".join(hooks) + "\n```"
            log_chat_turn(thread_id, last_user, reply, meta={"intent": "3_hooks", "topic": topic})
            return {"reply": reply, "is_mock": isinstance(provider, MockLLMProvider), "keyword": topic}

        query_for_gen = last_user
        tone = "deadpan"
        if is_refinement and effective_topic:
            if duration_seconds is None:
                if re.search(r"\b\d{1,3}[\s-]*(?:s|sec|secs|second|seconds)\b", last_user, re.I):
                    _, duration_seconds = parse_keyword_and_duration(last_user, None)
                else:
                    for prev in reversed(history_user_msgs):
                        if re.search(r"\b\d{1,3}[\s-]*(?:s|sec|secs|second|seconds)\b", prev, re.I):
                            _, duration_seconds = parse_keyword_and_duration(prev, None)
                            break
            wants_split, split_count = parse_requested_part_count(last_user)
            if not wants_split:
                for prev in reversed(history_user_msgs):
                    prev_split, prev_count = parse_requested_part_count(prev)
                    if prev_split:
                        wants_split, split_count = True, prev_count
                        break
            clean_topic, _ = parse_keyword_and_duration(effective_topic, None)
            query_for_gen = f"{clean_topic} split in {split_count} parts" if wants_split else clean_topic
            if re.search(r"\b(hinglish|hindi)\b|^/hinglish", last_user, re.I):
                tone = "hinglish"
            elif re.search(r"\b(punch\s*up|funnier|twist)\b|^/twist", last_user, re.I):
                tone = "savage"

        leak_markers = (
            "viral_score:", "surprise_score:", "curiosity_score:",
            "research_grounding:", "logical_angle:", "hook_strategy:",
            "cubic-bezier", "1080x1920",
        )
        raw_hook_type = str(payload.get("hook_type") or "auto").strip().lower().replace("-", "_")
        hook_type = raw_hook_type if raw_hook_type in ("curiosity", "rage_bait", "auto") else "auto"
        req_obj = KeywordScriptRequest(
            query=query_for_gen,
            duration_seconds=duration_seconds,
            tone=tone,
            hook_type=hook_type,  # type: ignore[arg-type]
        )
        try:
            res = generate_keyword_script(provider, req_obj)
            if not isinstance(provider, MockLLMProvider):
                lower_out = res.full_script.lower()
                if any(m in lower_out for m in leak_markers):
                    res = generate_keyword_script(MockLLMProvider(), req_obj)
        except LLMProviderError:
            res = generate_keyword_script(MockLLMProvider(), req_obj)

        data = res.model_dump(mode="json")
        from absurd_engine.script_laws import apply_script_laws

        data["full_script"] = apply_script_laws(
            data["full_script"], f"{data.get('keyword') or ''} {last_user}".strip()
        )
        log_chat_turn(
            thread_id,
            last_user,
            data["full_script"],
            meta={
                "keyword": data["keyword"],
                "target_duration_seconds": data["target_duration_seconds"],
                "total_words": data["total_words"],
                "is_refinement": is_refinement,
            },
        )
        return {
            "reply": data["full_script"],
            "is_mock": isinstance(provider, MockLLMProvider),
            "keyword": data["keyword"],
            "script": data,
        }

    @app.get("/chat/suggest")
    async def api_chat_suggest(q: str = "", limit: int = 5) -> dict[str, Any]:
        import os
        from urllib.parse import quote
        from absurd_engine.knowledge_db import KnowledgeBaseDB
        from absurd_engine.meme_dialog_db import MemeDialogDB

        query = q.strip()
        if len(query) < 2:
            return {"suggestions": []}

        suggestions: list[dict[str, str]] = []
        seen: set[str] = set()

        def _push(label: str, insert_text: str, badge: str) -> None:
            key = insert_text.strip().lower()
            if key and key not in seen and key != query.lower():
                seen.add(key)
                suggestions.append({"label": label, "insertText": insert_text, "badge": badge})

        if not os.getenv("PYTEST_CURRENT_TEST") and os.getenv("ABSURD_FAST_MODE") != "1":
            try:
                import httpx

                resp = httpx.get(
                    f"https://suggestqueries.google.com/complete/search?client=firefox&q={quote(query)}",
                    timeout=0.6,
                )
                if resp.status_code == 200:
                    payload = resp.json()
                    if isinstance(payload, list) and len(payload) > 1 and isinstance(payload[1], list):
                        for item in payload[1][:3]:
                            text = str(item).strip()
                            if text:
                                _push(f"{text} 15s viral reel", f"{text} 15s viral reel", "google")
            except Exception:
                pass

        for hit in MemeDialogDB(cfg.db_path).search(query, limit=2):
            line = hit.get("dialog_line") if isinstance(hit, dict) else getattr(hit, "dialog_line", "")
            if line:
                _push(f"{query} 15s — \"{line}\"", f"{query} 15s", "meme")

        for kb in KnowledgeBaseDB(cfg.db_path).search(query, limit=2):
            principle = kb.get("principle") if isinstance(kb, dict) else getattr(kb, "principle", "")
            if principle:
                _push(f"{query} 20s ({str(principle)[:42]})", f"{query} 20s split in 2 parts", "hook")

        return {"suggestions": suggestions[: max(1, min(8, limit))]}

    @app.post("/chat/log")
    async def api_log_chat(payload: dict[str, Any]) -> dict[str, Any]:
        from absurd_engine.chat_logger import log_chat_turn

        log_path = log_chat_turn(
            thread_id=str(payload.get("thread_id") or "web_chat"),
            user_prompt=str(payload.get("user_prompt") or ""),
            assistant_reply=str(payload.get("assistant_reply") or ""),
            meta=payload.get("meta") if isinstance(payload.get("meta"), dict) else {},
        )
        return {"logged": True, "path": str(log_path)}

    @app.post("/chat/feedback")
    async def api_chat_feedback(payload: dict[str, Any]) -> dict[str, Any]:
        import json
        from datetime import datetime, timezone
        from pathlib import Path

        vote = str(payload.get("vote") or "").lower()
        if vote not in ("up", "down"):
            raise HTTPException(status_code=422, detail="vote must be 'up' or 'down'")
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "message_id": str(payload.get("message_id") or ""),
            "vote": vote,
            "content": str(payload.get("content") or "")[:1200],
        }
        root = Path(__file__).resolve().parents[2] / "logs"
        fb_path = root / "chat" / "feedback.jsonl"
        fb_path.parent.mkdir(parents=True, exist_ok=True)
        with fb_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        if vote == "down":
            err_path = root / "errors" / "error_findings.jsonl"
            err_path.parent.mkdir(parents=True, exist_ok=True)
            with err_path.open("a", encoding="utf-8") as efh:
                efh.write(json.dumps({**entry, "source": "user_thumbs_down"}, ensure_ascii=False) + "\n")
        return {"logged": True, "vote": vote}

    @app.get("/chat/logs")
    async def api_list_chat_logs() -> list[dict[str, Any]]:
        from absurd_engine.chat_logger import list_chat_logs

        return list_chat_logs()

    @app.get("/meme-dialogs")
    async def api_list_meme_dialogs(platform: str | None = None, best_beat: str | None = None, limit: int = 50) -> list[dict[str, Any]]:
        from absurd_engine.meme_dialog_db import MemeDialogDB

        return MemeDialogDB(cfg.db_path).list_all(platform=platform, best_beat=best_beat, limit=limit)

    @app.get("/meme-dialogs/search")
    async def api_search_meme_dialogs(q: str, limit: int = 10) -> list[dict[str, Any]]:
        from absurd_engine.meme_dialog_db import MemeDialogDB

        return MemeDialogDB(cfg.db_path).search(q, limit=limit)

    @app.post("/meme-dialogs")
    async def api_add_meme_dialog(payload: dict[str, Any]) -> dict[str, Any]:
        from absurd_engine.meme_dialog_db import MemeDialogDB, MemeDialogEntry

        entry = MemeDialogEntry(**payload)
        return MemeDialogDB(cfg.db_path).add_dialog(entry)

    from absurd_engine.algo_api import build_algo_router
    from absurd_engine.public_api import build_public_v1_router
    from absurd_engine.summarize_api import build_summarize_router
    from absurd_engine.topic_audit_api import build_topic_audit_router

    app.include_router(build_public_v1_router(provider))
    app.include_router(build_topic_audit_router())
    app.include_router(build_algo_router())
    app.include_router(build_summarize_router())
    return app


app = create_app()
