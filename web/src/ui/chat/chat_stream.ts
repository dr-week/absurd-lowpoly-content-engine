import type { ChatMessage } from '../../engine/storage/storage_types.ts';
import { uiGlyphs } from '../glyphs.ts';
import { extractSubjectLine } from './chat_state.ts';

const VOTE_STORAGE_KEY = 'absurd_chat_votes_v1';

function loadChatVotes(): Record<string, 'up' | 'down'> {
  try {
    const raw = window.localStorage.getItem(VOTE_STORAGE_KEY);
    return raw ? (JSON.parse(raw) as Record<string, 'up' | 'down'>) : {};
  } catch {
    return {};
  }
}

function saveChatVote(msgId: string, vote: 'up' | 'down' | null): void {
  try {
    const votes = loadChatVotes();
    if (vote) {
      votes[msgId] = vote;
    } else {
      delete votes[msgId];
    }
    window.localStorage.setItem(VOTE_STORAGE_KEY, JSON.stringify(votes));
  } catch {
    // ignore storage errors
  }
}

export function renderChatStream(params: {
  messages: ChatMessage[];
  busy: boolean;
  onSendStarter: (prompt: string) => void;
  onRegenerate?: () => void;
  onEditPrompt?: (prompt: string) => void;
  onUpdateMessage?: (msgId: string, nextContent: string) => void;
  onSendToStudio: (ideaText: string) => void;
  onOpenInStage: (scriptTopic: string) => void;
  onFeedback?: (msgId: string, vote: 'up' | 'down', content: string) => void;
  onToast: (msg: string) => void;
}): HTMLElement {
  const stream = Object.assign(document.createElement('div'), { className: 'chat-stream' });

  if (!params.messages.length) {
    const welcome = Object.assign(document.createElement('div'), { className: 'chat-welcome' });
    welcome.append(
      Object.assign(document.createElement('h2'), { textContent: 'New Script' }),
      Object.assign(document.createElement('p'), { textContent: 'Type a topic and duration (10 seconds by default), or press Tab for suggestions. [BEEP] and SFX are text cues; this app does not render audio.' }),
    );
    stream.appendChild(welcome);
    return stream;
  }

  for (const msg of params.messages) {
    const item = Object.assign(document.createElement('div'), { className: `chat-msg is-${msg.role}` });
    const partMatches = msg.role === 'assistant'
      ? [...msg.content.matchAll(/(?:^|\n)####\s+([^\n]+)\n```[^\n]*\n([\s\S]*?)```/g)]
      : [];
    const codeMatches = msg.role === 'assistant' && partMatches.length < 2
      ? [...msg.content.matchAll(/```([^\n`]*)\n([\s\S]*?)```/g)]
      : [];

    if (partMatches.length >= 2) {
      const bubble = Object.assign(document.createElement('div'), { className: 'chat-msg__bubble chat-msg__parts' });
      partMatches.forEach((m, idx) => {
        const title = m[1].trim();
        const codeText = m[2].trim();
        const card = Object.assign(document.createElement('div'), { className: 'chat-part-card' });
        const head = Object.assign(document.createElement('div'), { className: 'chat-part-card__head' });
        const titleEl = Object.assign(document.createElement('strong'), { textContent: title });
        const btnGroup = Object.assign(document.createElement('div'), { style: 'display:flex;gap:5px;align-items:center;' });

        const editPartBtn = Object.assign(document.createElement('button'), { type: 'button', className: 'pill', title: `Edit ${title}`, textContent: 'Edit' });
        editPartBtn.style.cursor = 'pointer';

        const regenPartBtn = Object.assign(document.createElement('button'), { type: 'button', className: 'pill', title: `Punch up ${title}`, textContent: '↻' });
        regenPartBtn.style.cursor = 'pointer';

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

        const pre = Object.assign(document.createElement('pre'), { className: 'chat-part-card__code' });
        pre.appendChild(Object.assign(document.createElement('code'), { textContent: codeText }));

        editPartBtn.addEventListener('click', () => {
          const existing = card.querySelector('textarea');
          if (existing) return;
          const editor = Object.assign(document.createElement('textarea'), {
            className: 'chat-part-card__code',
            value: codeText,
            rows: 3,
          });
          editor.style.width = '100%';
          editor.style.border = '0';
          editor.style.background = 'var(--nova-color-surface-elevated)';
          editor.style.color = 'var(--nova-color-text)';
          const saveBtn = Object.assign(document.createElement('button'), { type: 'button', className: 'pill pill--positive', textContent: 'Save' });
          saveBtn.style.cursor = 'pointer';
          saveBtn.addEventListener('click', () => {
            const nextVal = editor.value.trim();
            if (!nextVal) return;
            const rebuilt = partMatches
              .map((pm, pIdx) => `#### ${pm[1].trim()}\n\`\`\`text\n${pIdx === idx ? nextVal : pm[2].trim()}\n\`\`\``)
              .join('\n\n');
            params.onUpdateMessage?.(msg.id, rebuilt);
            params.onToast(`Saved ${title}`);
          });
          pre.replaceWith(editor);
          btnGroup.prepend(saveBtn);
          editor.focus();
        });

        regenPartBtn.addEventListener('click', () => {
          const twists = [
            'Wait—check the screen again. The timer just jumped backwards.',
            'Deadpan silence. Nobody blinks while the meter keeps climbing.',
            'Plot twist: the receipt prints 400 pages before anyone can stop it.',
            'Hard cut to a tiny sticky note that changes the entire deal.',
          ];
          const punched = `${codeText} ${twists[(idx + Date.now()) % twists.length]}`;
          const rebuilt = partMatches
            .map((pm, pIdx) => `#### ${pm[1].trim()}\n\`\`\`text\n${pIdx === idx ? punched : pm[2].trim()}\n\`\`\``)
            .join('\n\n');
          params.onUpdateMessage?.(msg.id, rebuilt);
          params.onToast(`Punched up ${title}`);
        });

        const extraGroup = Object.assign(document.createElement('span'), { className: 'chat-part-card__extra' });
        extraGroup.append(editPartBtn, regenPartBtn);
        btnGroup.append(extraGroup, copyPartBtn);
        head.append(titleEl, btnGroup);
        card.append(head, pre);
        bubble.appendChild(card);
      });
      item.appendChild(bubble);
    } else if (codeMatches.length >= 1) {
      const bubble = Object.assign(document.createElement('div'), { className: 'chat-msg__bubble chat-msg__parts' });
      const prose = msg.content.replace(/```[^\n`]*\n[\s\S]*?```/g, '').trim();
      if (prose) {
        bubble.appendChild(Object.assign(document.createElement('div'), { textContent: prose }));
      }
      codeMatches.forEach((m, idx) => {
        const lang = (m[1] || 'text').trim() || 'text';
        const codeText = m[2].trim();
        const card = Object.assign(document.createElement('div'), { className: 'chat-part-card' });
        const head = Object.assign(document.createElement('div'), { className: 'chat-part-card__head' });
        head.appendChild(Object.assign(document.createElement('strong'), { textContent: `${lang.toUpperCase()} · Block ${idx + 1}` }));
        const copyBlockBtn = Object.assign(document.createElement('button'), { type: 'button', className: 'pill', textContent: 'Copy' });
        copyBlockBtn.style.cursor = 'pointer';
        copyBlockBtn.insertAdjacentHTML('afterbegin', uiGlyphs.copy());
        copyBlockBtn.addEventListener('click', () => {
          void navigator.clipboard?.writeText(codeText);
          params.onToast(`Copied ${lang} block`);
        });
        head.appendChild(copyBlockBtn);
        const pre = Object.assign(document.createElement('pre'), { className: 'chat-part-card__code' });
        pre.appendChild(Object.assign(document.createElement('code'), { textContent: codeText }));
        card.append(head, pre);
        bubble.appendChild(card);
      });
      item.appendChild(bubble);
    } else {
      item.appendChild(Object.assign(document.createElement('div'), { className: 'chat-msg__bubble', textContent: msg.content }));
    }

    if (msg.role === 'user') {
      const uActions = Object.assign(document.createElement('div'), { className: 'chat-msg__actions' });
      const editBtn = Object.assign(document.createElement('button'), { type: 'button', className: 'pill', textContent: 'Edit' });
      editBtn.style.cursor = 'pointer';
      editBtn.addEventListener('click', () => params.onEditPrompt?.(msg.content));
      const uCopyBtn = Object.assign(document.createElement('button'), { type: 'button', className: 'pill', textContent: 'Copy' });
      uCopyBtn.style.cursor = 'pointer';
      uCopyBtn.insertAdjacentHTML('afterbegin', uiGlyphs.copy());
      uCopyBtn.addEventListener('click', () => { void navigator.clipboard?.writeText(msg.content); params.onToast('Copied prompt'); });
      uActions.append(editBtn, uCopyBtn);
      item.appendChild(uActions);
    }

    if (msg.role === 'assistant') {
      const actions = Object.assign(document.createElement('div'), { className: 'chat-msg__actions' });
      const stageBtn = Object.assign(document.createElement('button'), { type: 'button', className: 'pill pill--accent', textContent: 'Open in Stage' });
      stageBtn.style.cursor = 'pointer';
      stageBtn.insertAdjacentHTML('afterbegin', uiGlyphs.stage());
      stageBtn.addEventListener('click', () => params.onOpenInStage(msg.content));

      const studioBtn = Object.assign(document.createElement('button'), { type: 'button', className: 'pill pill--positive', textContent: 'Send to Studio' });
      studioBtn.style.cursor = 'pointer';
      studioBtn.insertAdjacentHTML('afterbegin', uiGlyphs.spark());
      studioBtn.addEventListener('click', () => params.onSendToStudio(extractSubjectLine(msg.content)));

      const copyBtn = Object.assign(document.createElement('button'), { type: 'button', className: 'pill', textContent: 'Copy' });
      copyBtn.style.cursor = 'pointer';
      copyBtn.insertAdjacentHTML('afterbegin', uiGlyphs.copy());
      copyBtn.addEventListener('click', () => { void navigator.clipboard?.writeText(msg.content); params.onToast('Copied reply'); });

      let currentVote: 'up' | 'down' | null = loadChatVotes()[msg.id] ?? null;
      const thumbsUpBtn = Object.assign(document.createElement('button'), {
        type: 'button',
        className: 'pill',
        title: 'Good response',
      });
      thumbsUpBtn.setAttribute('aria-label', 'Mark response good');
      thumbsUpBtn.style.cursor = 'pointer';
      thumbsUpBtn.insertAdjacentHTML('afterbegin', uiGlyphs.thumbsUp());

      const thumbsDownBtn = Object.assign(document.createElement('button'), {
        type: 'button',
        className: 'pill',
        title: 'Bad response',
      });
      thumbsDownBtn.setAttribute('aria-label', 'Mark response bad');
      thumbsDownBtn.style.cursor = 'pointer';
      thumbsDownBtn.insertAdjacentHTML('afterbegin', uiGlyphs.thumbsDown());

      const syncVoteUi = () => {
        thumbsUpBtn.classList.toggle('pill--positive', currentVote === 'up');
        thumbsUpBtn.setAttribute('aria-pressed', currentVote === 'up' ? 'true' : 'false');
        thumbsDownBtn.classList.toggle('pill--danger', currentVote === 'down');
        thumbsDownBtn.style.borderColor = currentVote === 'down' ? '#e11d48' : '';
        thumbsDownBtn.style.color = currentVote === 'down' ? '#e11d48' : '';
        thumbsDownBtn.setAttribute('aria-pressed', currentVote === 'down' ? 'true' : 'false');
      };
      syncVoteUi();

      thumbsUpBtn.addEventListener('click', () => {
        currentVote = currentVote === 'up' ? null : 'up';
        saveChatVote(msg.id, currentVote);
        syncVoteUi();
        if (currentVote === 'up') {
          params.onToast('Marked good');
          params.onFeedback?.(msg.id, 'up', msg.content);
        }
      });

      thumbsDownBtn.addEventListener('click', () => {
        currentVote = currentVote === 'down' ? null : 'down';
        saveChatVote(msg.id, currentVote);
        syncVoteUi();
        if (currentVote === 'down') {
          params.onToast('Marked bad');
          params.onFeedback?.(msg.id, 'down', msg.content);
        }
      });

      const exportBtn = Object.assign(document.createElement('button'), { type: 'button', className: 'pill', textContent: 'Export .txt' });
      exportBtn.style.cursor = 'pointer';
      exportBtn.addEventListener('click', () => {
        const blob = new Blob([msg.content], { type: 'text/plain;charset=utf-8' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `absurd-script-${Date.now()}.txt`;
        a.click();
        URL.revokeObjectURL(url);
        params.onToast('Exported script .txt');
      });

      const exportSrtBtn = Object.assign(document.createElement('button'), { type: 'button', className: 'pill', textContent: 'Export .srt' });
      exportSrtBtn.style.cursor = 'pointer';
      exportSrtBtn.addEventListener('click', () => {
        const fmt = (s: number) => {
          const hrs = String(Math.floor(s / 3600)).padStart(2, '0');
          const mins = String(Math.floor((s % 3600) / 60)).padStart(2, '0');
          const secs = String(Math.floor(s % 60)).padStart(2, '0');
          return `${hrs}:${mins}:${secs},000`;
        };
        const blocks = partMatches.length >= 2
          ? partMatches.map((pm, idx) => `${idx + 1}\n${fmt(idx * 4)} --> ${fmt((idx + 1) * 4)}\n${pm[2].trim()}`)
          : [`1\n00:00:00,000 --> 00:00:15,000\n${msg.content.trim()}`];
        const blob = new Blob([blocks.join('\n\n') + '\n'], { type: 'text/plain;charset=utf-8' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `absurd-voiceover-${Date.now()}.srt`;
        a.click();
        URL.revokeObjectURL(url);
        params.onToast('Exported ElevenLabs .srt');
      });

      const regenBtn = Object.assign(document.createElement('button'), { type: 'button', className: 'pill', textContent: 'Regen' });
      regenBtn.style.cursor = 'pointer';
      regenBtn.insertAdjacentHTML('afterbegin', uiGlyphs.reset());
      regenBtn.addEventListener('click', () => params.onRegenerate?.());

      const moreMenu = Object.assign(document.createElement('details'), { className: 'chat-export-menu' });
      const moreSummary = Object.assign(document.createElement('summary'), { className: 'pill', textContent: 'More ▾' });
      const moreList = Object.assign(document.createElement('div'), { className: 'chat-export-menu__list' });
      moreList.append(studioBtn, exportBtn, exportSrtBtn);
      moreMenu.append(moreSummary, moreList);

      const linesCount = msg.content.split('\n').length;
      const hasQuestion = msg.content.includes('?');
      const viralPct = Math.min(99, 74 + (hasQuestion ? 14 : 0) + (linesCount < 80 ? 9 : 0));
      const scorePill = Object.assign(document.createElement('span'), {
        className: 'pill pill--positive',
        textContent: `Viral ${viralPct}%`,
      });
      actions.append(scorePill, copyBtn, thumbsUpBtn, thumbsDownBtn, stageBtn, regenBtn, moreMenu);
      item.appendChild(actions);
    }
    stream.appendChild(item);
  }

  if (params.busy) stream.appendChild(Object.assign(document.createElement('div'), { className: 'pill', textContent: 'Writing comedy beats...' }));
  queueMicrotask(() => { stream.scrollTop = stream.scrollHeight; });
  return stream;
}
