import {
  fetchBackendSuggestions,
  getDropupSuggestions,
  pickRandomTopic,
  type DropupSuggestion,
} from '../../engine/chat/chat_suggestions.ts';
import { isSpeechDictationSupported, startVoiceDictation } from '../../engine/speech_dictation.ts';
import type { ScoredTopic } from '../../types.ts';
import { uiGlyphs } from '../glyphs.ts';

export function renderChatComposer(params: {
  activeTopic?: ScoredTopic;
  initialDraft?: string;
  backendUrl?: string;
  busy: boolean;
  onSubmit: (text: string) => void;
}): HTMLElement {
  const dock = Object.assign(document.createElement('form'), { className: 'chat-composer-dock' });

  const dropup = Object.assign(document.createElement('div'), {
    className: 'chat-suggest-dropup',
    hidden: true,
  });
  dropup.setAttribute('role', 'listbox');

  const input = Object.assign(document.createElement('textarea'), {
    placeholder: params.activeTopic ? params.activeTopic.title : 'Keyword + time... (or roll Dice)',
    value: params.initialDraft ?? '',
  });

  let variationSeed = Math.floor(Math.random() * 100);
  let activeIndex = -1;
  let currentItems: DropupSuggestion[] = [];
  let backendTimer: number | undefined;
  let backendCtrl: AbortController | undefined;
  let lastRolled = '';

  const hideDropup = () => {
    currentItems = [];
    activeIndex = -1;
    dropup.hidden = true;
    dropup.replaceChildren();
  };

  const acceptSuggestion = (item: DropupSuggestion) => {
    input.value = item.insertText;
    variationSeed += 1;
    hideDropup();
    input.focus();
  };

  const renderDropup = (items: DropupSuggestion[]) => {
    currentItems = items.slice(0, 5);
    activeIndex = -1;
    if (!currentItems.length) {
      hideDropup();
      return;
    }
    dropup.replaceChildren(
      ...currentItems.map((item, idx) => {
        const btn = Object.assign(document.createElement('button'), {
          type: 'button',
          className: 'chat-suggest-item',
        });
        btn.setAttribute('role', 'option');
        const lbl = Object.assign(document.createElement('span'), {
          className: 'chat-suggest-label',
          textContent: item.label,
        });
        const badge = Object.assign(document.createElement('span'), {
          className: `chat-suggest-badge chat-suggest-badge--${item.badge}`,
          textContent: item.badge,
        });
        btn.append(lbl, badge);
        btn.addEventListener('mousedown', (ev) => {
          ev.preventDefault();
          acceptSuggestion(item);
        });
        btn.addEventListener('mouseenter', () => {
          activeIndex = idx;
          syncActiveHighlight();
        });
        return btn;
      }),
    );
    dropup.hidden = false;
  };

  const syncActiveHighlight = () => {
    const children = [...dropup.querySelectorAll<HTMLElement>('.chat-suggest-item')];
    children.forEach((el, idx) => el.classList.toggle('is-active', idx === activeIndex));
  };

  const refreshSuggestions = () => {
    const draft = input.value;
    if (!draft.trim()) {
      hideDropup();
      return;
    }
    const local = getDropupSuggestions(draft, variationSeed);
    renderDropup(local);

    if (backendTimer) window.clearTimeout(backendTimer);
    if (backendCtrl) backendCtrl.abort();
    const base = (params.backendUrl || '').trim();
    if (base && draft.trim().length >= 2 && !draft.trim().startsWith('/')) {
      backendTimer = window.setTimeout(() => {
        backendCtrl = new AbortController();
        void fetchBackendSuggestions(base, draft, backendCtrl.signal).then((remote) => {
          if (!remote.length || input.value !== draft) return;
          const seen = new Set(local.map((x) => x.insertText.toLowerCase()));
          const merged = [...local, ...remote.filter((r) => !seen.has(r.insertText.toLowerCase()))].slice(0, 5);
          renderDropup(merged);
        });
      }, 180);
    }
  };

  const row = Object.assign(document.createElement('div'), { className: 'chat-composer-row' });

  const diceBtn = Object.assign(document.createElement('button'), {
    type: 'button',
    className: 'btn btn--icon chat-dice-btn',
    title: 'Roll random viral topic',
    ariaLabel: 'Random Viral Topic',
  });
  diceBtn.innerHTML = uiGlyphs.dice();
  diceBtn.addEventListener('click', () => {
    const next = pickRandomTopic(lastRolled || input.value);
    lastRolled = next;
    input.value = next;
    variationSeed += 1;
    refreshSuggestions();
    input.focus();
  });

  const sendBtn = Object.assign(document.createElement('button'), {
    type: 'submit',
    className: 'btn btn--primary',
    disabled: params.busy,
  });
  sendBtn.innerHTML = `${uiGlyphs.send()}<span>${params.busy ? '...' : 'Send'}</span>`;

  input.addEventListener('input', () => {
    variationSeed += 1;
    refreshSuggestions();
  });
  input.addEventListener('focus', () => {
    if (input.value.trim()) refreshSuggestions();
  });
  input.addEventListener('blur', () => {
    window.setTimeout(hideDropup, 120);
  });

  input.addEventListener('keydown', (ev) => {
    if (!dropup.hidden && currentItems.length) {
      if (ev.key === 'ArrowDown') {
        ev.preventDefault();
        activeIndex = (activeIndex + 1) % currentItems.length;
        syncActiveHighlight();
        return;
      }
      if (ev.key === 'ArrowUp') {
        ev.preventDefault();
        activeIndex = activeIndex <= 0 ? currentItems.length - 1 : activeIndex - 1;
        syncActiveHighlight();
        return;
      }
      if (ev.key === 'Escape') {
        ev.preventDefault();
        hideDropup();
        return;
      }
      if (ev.key === 'Tab' && !ev.shiftKey) {
        ev.preventDefault();
        acceptSuggestion(currentItems[activeIndex >= 0 ? activeIndex : 0]);
        return;
      }
      if (ev.key === 'Enter' && !ev.shiftKey && activeIndex >= 0) {
        ev.preventDefault();
        acceptSuggestion(currentItems[activeIndex]);
        return;
      }
    }
    if (ev.key === 'Enter' && !ev.shiftKey) {
      ev.preventDefault();
      hideDropup();
      params.onSubmit(input.value);
    }
  });

  dock.addEventListener('submit', (ev) => {
    ev.preventDefault();
    hideDropup();
    params.onSubmit(input.value);
  });

  row.appendChild(diceBtn);
  if (isSpeechDictationSupported()) {
    const micBtn = Object.assign(document.createElement('button'), {
      type: 'button',
      className: 'btn btn--icon',
      title: 'Voice Dictation (Web Speech API)',
      ariaLabel: 'Voice Dictation',
    });
    micBtn.innerHTML = uiGlyphs.mic();
    micBtn.addEventListener('click', () => {
      startVoiceDictation((transcript) => {
        input.value = input.value ? `${input.value} ${transcript}` : transcript;
        refreshSuggestions();
        input.focus();
      });
    });
    row.appendChild(micBtn);
  }
  row.append(input, sendBtn);
  dock.append(dropup, row);
  return dock;
}
