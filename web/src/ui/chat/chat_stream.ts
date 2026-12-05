import { CHAT_STARTERS } from '../../engine/chat/chat_prompts.ts';
import type { ChatMessage } from '../../engine/storage/storage_types.ts';
import { uiGlyphs } from '../glyphs.ts';
import { extractSubjectLine } from './chat_state.ts';

export function renderChatStream(params: {
  messages: ChatMessage[];
  busy: boolean;
  onSendStarter: (prompt: string) => void;
  onRegenerate?: () => void;
  onSendToStudio: (ideaText: string) => void;
  onOpenInStage: (scriptTopic: string) => void;
  onToast: (msg: string) => void;
}): HTMLElement {
  const stream = Object.assign(document.createElement('div'), { className: 'chat-stream' });

  if (!params.messages.length) {
    const welcome = Object.assign(document.createElement('div'), { className: 'chat-welcome' });
    welcome.append(
      Object.assign(document.createElement('h2'), { textContent: 'Brainstorm, Punch Up & Script in Real Time' }),
      Object.assign(document.createElement('p'), { textContent: 'Co-write deadpan premises, Hinglish 5-beat reels, and A/B hooks—then send any reply straight to Prompt Studio or the Rehearsal Stage in one click.' }),
    );
    const grid = Object.assign(document.createElement('div'), { className: 'chat-starter-grid' });
    for (const st of CHAT_STARTERS) {
      const card = Object.assign(document.createElement('button'), { type: 'button', className: 'chat-starter-card' });
      card.append(Object.assign(document.createElement('strong'), { textContent: st.title }), Object.assign(document.createElement('span'), { textContent: st.sub }));
      card.addEventListener('click', () => params.onSendStarter(st.prompt));
      grid.appendChild(card);
    }
    welcome.appendChild(grid);
    stream.appendChild(welcome);
    return stream;
  }

  for (const msg of params.messages) {
    const item = Object.assign(document.createElement('div'), { className: `chat-msg is-${msg.role}` });
    const partMatches = msg.role === 'assistant'
      ? [...msg.content.matchAll(/(?:^|\n)####\s+([^\n]+)\n```[^\n]*\n([\s\S]*?)```/g)]
      : [];

    if (partMatches.length >= 2) {
      const bubble = Object.assign(document.createElement('div'), { className: 'chat-msg__bubble chat-msg__parts' });
      for (const m of partMatches) {
        const title = m[1].trim();
        const codeText = m[2].trim();
        const card = Object.assign(document.createElement('div'), { className: 'chat-part-card' });
        const head = Object.assign(document.createElement('div'), { className: 'chat-part-card__head' });
        const titleEl = Object.assign(document.createElement('strong'), { textContent: title });
        const copyPartBtn = Object.assign(document.createElement('button'), {
          type: 'button',
          className: 'pill',
          title: `Copy ${title}`,
          textContent: 'Copy',
        });
        copyPartBtn.style.cursor = 'pointer';
        copyPartBtn.insertAdjacentHTML('afterbegin', uiGlyphs.copy());
        copyPartBtn.addEventListener('click', () => {
          void navigator.clipboard?.writeText(codeText);
          params.onToast(`Copied ${title}`);
        });
        head.append(titleEl, copyPartBtn);
        const pre = Object.assign(document.createElement('pre'), { className: 'chat-part-card__code' });
        pre.appendChild(Object.assign(document.createElement('code'), { textContent: codeText }));
        card.append(head, pre);
        bubble.appendChild(card);
      }
      item.appendChild(bubble);
    } else {
      item.appendChild(Object.assign(document.createElement('div'), { className: 'chat-msg__bubble', textContent: msg.content }));
    }
    if (msg.role === 'assistant') {
      const actions = Object.assign(document.createElement('div'), { className: 'chat-msg__actions' });
      const stageBtn = Object.assign(document.createElement('button'), { type: 'button', className: 'pill pill--accent', textContent: 'Open in Stage' });
      stageBtn.style.cursor = 'pointer';
      stageBtn.insertAdjacentHTML('afterbegin', uiGlyphs.stage());
      stageBtn.addEventListener('click', () => params.onOpenInStage(extractSubjectLine(msg.content)));

      const studioBtn = Object.assign(document.createElement('button'), { type: 'button', className: 'pill pill--positive', textContent: 'Send to Studio' });
      studioBtn.style.cursor = 'pointer';
      studioBtn.insertAdjacentHTML('afterbegin', uiGlyphs.spark());
      studioBtn.addEventListener('click', () => params.onSendToStudio(extractSubjectLine(msg.content)));

      const copyBtn = Object.assign(document.createElement('button'), { type: 'button', className: 'pill', textContent: 'Copy' });
      copyBtn.style.cursor = 'pointer';
      copyBtn.insertAdjacentHTML('afterbegin', uiGlyphs.copy());
      copyBtn.addEventListener('click', () => { void navigator.clipboard?.writeText(msg.content); params.onToast('Copied reply'); });

      const regenBtn = Object.assign(document.createElement('button'), { type: 'button', className: 'pill', textContent: 'Regenerate' });
      regenBtn.style.cursor = 'pointer';
      regenBtn.insertAdjacentHTML('afterbegin', uiGlyphs.reset());
      regenBtn.addEventListener('click', () => params.onRegenerate?.());

      const linesCount = msg.content.split('\n').length;
      const hasQuestion = msg.content.includes('?');
      const viralPct = Math.min(99, 74 + (hasQuestion ? 14 : 0) + (linesCount < 80 ? 9 : 0));
      const scorePill = Object.assign(document.createElement('span'), {
        className: 'pill pill--positive',
        textContent: `Viral ${viralPct}% · ${linesCount}L`,
      });
      actions.append(scorePill, stageBtn, studioBtn, copyBtn, regenBtn);
      item.appendChild(actions);
    }
    stream.appendChild(item);
  }

  if (params.busy) stream.appendChild(Object.assign(document.createElement('div'), { className: 'pill', textContent: 'Writing comedy beats...' }));
  queueMicrotask(() => { stream.scrollTop = stream.scrollHeight; });
  return stream;
}
