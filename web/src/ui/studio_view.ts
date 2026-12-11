import { compileForTargetModel, TARGET_MODEL_OPTIONS } from '../engine/model_compiler';
import { VISUAL_STYLE_OPTIONS } from '../engine/prompt_renderer';
import { getHookLabel, HOOK_CATEGORIES, SITUATION_CATEGORIES } from '../engine/taxonomy';
import { getVote } from '../engine/telemetry';
import { getVisualStyleMeta } from '../engine/visual_styles';
import { Glyphs } from '../glyphs';
import type { GeneratedPrompts, HookCategory, MarketingPlatform, RatingLogEntry, ScoredTopic, SituationCategory, TargetVideoModel, VisualStyle } from '../types';
import { renderCaptionsSection } from './captions_section';
import { renderCustomIdeaBar } from './custom_bar';
import { esc } from './escape';
import { renderViralPackagingCard } from './packaging_card';

function renderCodeRow(kind: 'storyboard' | 'video', label: string, meta: string, content: string, vote: 'up' | 'down' | null, copied: boolean): string {
  return `
    <div class="prompt-row">
      <div class="code-block-card">
        <div class="code-block-card__header">
          <span class="code-block-card__label">${esc(label)}</span>
          <span class="code-block-card__meta">${esc(meta)}</span>
        </div>
        <pre id="code-${kind}">${esc(content)}</pre>
      </div>
      <aside class="side-rail" aria-label="Rate ${kind}">
        <button type="button" class="vote-btn ${vote === 'up' ? 'is-up' : ''}" data-action="vote-prompt" data-kind="${kind}" data-vote="up" title="Good ${kind}">${Glyphs.thumbsUp(16)}</button>
        <button type="button" class="vote-btn ${vote === 'down' ? 'is-down' : ''}" data-action="vote-prompt" data-kind="${kind}" data-vote="down" title="Weak ${kind}">${Glyphs.thumbsDown(16)}</button>
        <button type="button" class="vote-btn" data-action="copy-prompt" data-kind="${kind}" title="Copy">${copied ? Glyphs.check(16) : Glyphs.copy(16)}</button>
      </aside>
    </div>
  `;
}

export function renderStudioView(params: {
  topics: ScoredTopic[]; logs: RatingLogEntry[]; generatedIds: Set<string>;
  selectedId: string | null; activeTopic?: ScoredTopic; prompts: GeneratedPrompts | null;
  visualStyle: VisualStyle; targetModel: TargetVideoModel; marketingPlatform: MarketingPlatform; brandProduct: string;
  loadingTopics: boolean; loading: boolean; seedQuery: string; customDraft: string;
  hookFilter: HookCategory | 'all'; situationFilter: SituationCategory | 'all'; liveTrends: string[];
  copiedTarget: string | null; openPanel: 'none' | 'filters' | 'custom';
}): string {
  const { topics, logs, generatedIds, selectedId, activeTopic, prompts, visualStyle, targetModel, marketingPlatform, brandProduct, loadingTopics, loading, seedQuery, customDraft, hookFilter, situationFilter, liveTrends, copiedTarget, openPanel } = params;

  const hookOpts = ['<option value="all">All Hooks</option>', ...HOOK_CATEGORIES.map((h) => `<option value="${h.id}" ${hookFilter === h.id ? 'selected' : ''}>${esc(h.label)}</option>`)].join('');
  const sitOpts = ['<option value="all">All Situations</option>', ...SITUATION_CATEGORIES.map((s) => `<option value="${s.id}" ${situationFilter === s.id ? 'selected' : ''}>${esc(s.label)}</option>`)].join('');
  const styleOpts = VISUAL_STYLE_OPTIONS.map((v) => `<option value="${v.id}" ${visualStyle === v.id ? 'selected' : ''}>${esc(v.label)}</option>`).join('');
  const modelOpts = TARGET_MODEL_OPTIONS.map((m) => `<option value="${m.id}" ${targetModel === m.id ? 'selected' : ''}>${esc(m.label)}</option>`).join('');
  const activeFilters = (hookFilter !== 'all' ? 1 : 0) + (situationFilter !== 'all' ? 1 : 0) + (seedQuery.trim() ? 1 : 0);

  const filterTray = openPanel === 'filters'
    ? `<div class="control-tray">
        <div class="control-tray__row"><span class="control-tray__label">Filter</span><select id="filter-hook" class="compact-select" aria-label="Hook category">${hookOpts}</select><select id="filter-situation" class="compact-select" aria-label="Situation category">${sitOpts}</select>${activeFilters ? `<button type="button" class="btn" data-action="clear-filters">${Glyphs.close(13)}<span>Reset</span></button>` : ''}</div>
        <div class="control-tray__row"><span class="control-tray__label">Types</span><div class="cat-rail" role="tablist" aria-label="Content Type Gradients"><button type="button" class="cat-pill ${hookFilter === 'all' ? 'is-active' : ''}" data-action="pick-hook" data-hook="all"><span class="cat-pill__dot"></span>All</button>${HOOK_CATEGORIES.map((c) => `<button type="button" class="cat-pill ${hookFilter === c.id ? 'is-active' : ''}" data-action="pick-hook" data-hook="${c.id}"><span class="cat-pill__dot"></span>${esc(c.label)}</button>`).join('')}</div></div>
        ${liveTrends.length ? `<div class="control-tray__row"><span class="control-tray__label">Trends</span><div class="trend-strip">${liveTrends.slice(0, 6).map((kw) => `<button type="button" class="pill ${seedQuery === kw ? 'pill--accent' : ''}" data-action="pick-trend" data-trend="${esc(kw)}">${esc(kw)}</button>`).join('')}</div></div>` : ''}
      </div>`
    : openPanel === 'custom' ? renderCustomIdeaBar(customDraft) : '';

  const cards = loadingTopics
    ? '<div class="empty-state" style="grid-column:1/-1;">Generating 8 fresh AI topics...</div>'
    : topics
        .map((t) => {
          const vote = getVote(logs, 'topic', t.id);
          const selected = selectedId === t.id;
          const isGen = generatedIds.has(t.id);
          const styleBadge = getVisualStyleMeta(t.visualStyle).badge;
          const cls = ['topic-card', selected ? 'is-selected' : '', vote === 'up' ? 'is-liked' : '', vote === 'down' ? 'is-disliked' : ''].filter(Boolean).join(' ');
          return `
            <article class="${cls}" data-hook="${esc(t.hookCategory)}" data-situation="${esc(t.situationCategory)}">
              <div class="topic-card__body">
                <div class="topic-card__top">
                  <span class="topic-card__tag">${esc(getHookLabel(t.hookCategory))} · ${esc(styleBadge)}</span>
                  <div class="vote-group">
                    ${isGen ? `<span class="pill pill--positive" title="Generated">${Glyphs.check(11)}</span>` : ''}
                    <span class="pill pill--accent" title="Viral score">${t.viralScore}</span>
                  </div>
                </div>
                <h3 class="topic-card__title">${esc(t.title)}</h3>
                <p class="topic-card__pitch">${esc(t.pitch)}</p>
              </div>
              <div class="topic-card__footer">
                <div class="vote-group">
                  <button type="button" class="vote-btn ${vote === 'up' ? 'is-up' : ''}" data-action="vote-topic" data-id="${esc(t.id)}" data-vote="up" title="Save">${Glyphs.thumbsUp(15)}</button>
                  <button type="button" class="vote-btn ${vote === 'down' ? 'is-down' : ''}" data-action="vote-topic" data-id="${esc(t.id)}" data-vote="down" title="Dislike">${Glyphs.thumbsDown(15)}</button>
                </div>
                <button type="button" class="btn ${selected ? 'btn--primary' : ''}" data-action="select-topic" data-id="${esc(t.id)}" title="Generate Prompts">${Glyphs.arrowRight(15)}</button>
              </div>
            </article>
          `;
        })
        .join('');

  let promptBody = '<div class="empty-state">Select a topic above</div>';
  if (loading) {
    promptBody = '<div class="empty-state">Generating...</div>';
  } else if (prompts) {
    const sbVote = getVote(logs, 'storyboard', prompts.topicId);
    const vidVote = getVote(logs, 'video', prompts.topicId);
    const compiled = compileForTargetModel(prompts, targetModel, activeTopic);
    promptBody = `
      <div class="remix-bar">
        <span class="remix-bar__label">Remix Lab</span>
        <button type="button" class="btn" data-action="reroll-voice" title="Swap Voice Cast">${Glyphs.mic(14)}<span>Voice</span></button><button type="button" class="btn" data-action="reroll-accent" title="Swap Accent">${Glyphs.fileText(14)}<span>Accent</span></button><button type="button" class="btn" data-action="reroll-twist" title="Swap Twist">${Glyphs.shuffle(14)}<span>Twist</span></button>
        <button type="button" class="btn" data-action="reroll-stack" title="Swap Film Stack">${Glyphs.film(14)}<span>Film</span></button><button type="button" class="btn" data-action="reroll-cast" title="Swap Cast">${Glyphs.layers(14)}<span>Cast</span></button>
        <button type="button" class="btn" data-action="reroll-name" title="Cycle Parody Name">${Glyphs.user(14)}<span>Name</span></button>
        <button type="button" class="btn" data-action="reroll-rig" title="Swap Camera Rig">${Glyphs.camera(14)}<span>Camera</span></button>
        <button type="button" class="btn" data-action="reroll-punchline" title="Swap Punchline">${Glyphs.zap(14)}<span>Punchline</span></button><button type="button" class="btn" data-action="reroll-promo" title="Inject Product Gimmick">${Glyphs.sparkle(14)}<span>Promo</span></button><button type="button" class="btn" data-action="reroll-overlay" title="Cycle Native IG Reels / Story Overlay Sticker">${Glyphs.bookmark(14)}<span>Overlay</span></button>
      </div>
      <div class="prompt-stack">
        ${renderCodeRow('storyboard', 'Storyboard (3x2)', prompts.topicTitle, prompts.storyboardPrompt, sbVote, copiedTarget === 'storyboard')}
        ${renderCodeRow('video', compiled.label, compiled.meta, compiled.videoOutput, vidVote, copiedTarget === 'video')}
        ${renderViralPackagingCard(activeTopic, prompts, copiedTarget === 'packaging')}
      </div>
    `;
  }

  return `
    <section class="section-card zuari-surface-elevated" id="section-topics">
      <div class="section-header">
        <div class="section-header__title-group"><span class="section-header__step">01</span><h2>Topics</h2></div>
        <div class="section-header__actions">
          <input type="text" id="seed-input" class="compact-input" placeholder="Search topic..." value="${esc(seedQuery)}" />
          <button type="button" class="btn ${openPanel === 'filters' || activeFilters ? 'btn--active' : ''}" data-action="toggle-panel" data-panel="filters" title="Filter by type, situation & live trends">${Glyphs.sliders(14)}<span>Filters${activeFilters ? ` · ${activeFilters}` : ''}</span></button>
          <button type="button" class="btn ${openPanel === 'custom' ? 'btn--active' : ''}" data-action="toggle-panel" data-panel="custom" title="Write your own 1-line idea">${Glyphs.sparkle(14)}<span>Custom</span></button>
          ${activeFilters ? `<button type="button" class="btn btn--icon" data-action="clear-filters" title="Clear all filters">${Glyphs.close(14)}</button>` : ''}
          <button type="button" class="btn btn--primary" data-action="regenerate-topics" title="Roll 8 fresh, varied topics (Shortcut: R)" aria-label="Roll fresh topic ideas">${Glyphs.refresh(15)}<span>Roll ideas</span></button>
        </div>
      </div>
      ${filterTray}
      <div class="topics-grid">${cards}</div>
    </section>

    <section class="section-card zuari-surface-elevated" id="section-prompts">
      <div class="section-header">
        <div class="section-header__title-group"><span class="section-header__step">02</span><h2>Prompts</h2></div>
        <div class="section-header__actions">
          <select id="target-model" class="compact-select" aria-label="Target Video Model" title="Compile Prompt for Target AI Model">${modelOpts}</select>
          <select id="visual-style" class="compact-select" aria-label="Visual Engine Style" title="Switch Visual Engine">${styleOpts}</select>
          <button type="button" class="btn" data-action="jump-chat" title="Co-write this premise in AI Chat">${Glyphs.messageSquare(14)}<span>Chat</span></button>
          <button type="button" class="btn" data-action="jump-stage" title="Rehearse in 5-Beat Stage & Teleprompter">${Glyphs.stage(14)}<span>Stage</span></button>
          ${prompts ? `<button type="button" class="btn" data-action="copy-all" title="Copy Storyboard + Video + Viral Pack">${Glyphs.copy(14)}<span>Copy All</span></button><button type="button" class="btn btn--primary" data-action="make-sequel" title="Generate Part 2 Callback Sequel">${Glyphs.arrowRight(14)}<span>Part 2</span></button>` : ''}
        </div>
      </div>
      ${promptBody}
    </section>
    <div id="studio-script-chat-mount"></div>${renderCaptionsSection(activeTopic, prompts, copiedTarget, marketingPlatform, brandProduct)}
  `;
}
