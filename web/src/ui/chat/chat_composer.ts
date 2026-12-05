import { isSpeechDictationSupported, startVoiceDictation } from '../../engine/speech_dictation.ts';
import type { ScoredTopic } from '../../types.ts';
import { uiGlyphs } from '../glyphs.ts';

const TAB_SUGGESTIONS = [
  'chai stall 15s',
  'freelancer invoice 45s',
  'gym trainer 30s',
  'metro rush 20s',
  '2am maggi 12s',
];

function findTabSuggestion(draft: string): string {
  const q = draft.trim().toLowerCase();
  if (!q) return '';
  return (
    TAB_SUGGESTIONS.find((s) => s.toLowerCase().startsWith(q) && s.toLowerCase() !== q) ??
    TAB_SUGGESTIONS.find((s) => s.toLowerCase().includes(q) && s.toLowerCase() !== q) ??
    ''
  );
}

export function renderChatComposer(params: {
  activeTopic?: ScoredTopic;
  initialDraft?: string;
  busy: boolean;
  onSubmit: (text: string) => void;
}): HTMLElement {
  const dock = Object.assign(document.createElement('form'), { className: 'chat-composer-dock' });

  const input = Object.assign(document.createElement('textarea'), {
    placeholder: params.activeTopic
      ? `Ask about "${params.activeTopic.title}"...`
      : 'Type any keyword + duration (e.g. chai stall 15s)...',
    value: params.initialDraft ?? '',
  });

  const tabHint = Object.assign(document.createElement('div'), { className: 'chat-tab-hint' });
  const syncTabHint = () => {
    const sug = findTabSuggestion(input.value);
    tabHint.textContent = sug ? `Tab ↹  ${sug}` : '';
    tabHint.style.display = sug ? 'block' : 'none';
  };
  syncTabHint();

  const row = Object.assign(document.createElement('div'), { className: 'chat-composer-row' });
  const sendBtn = Object.assign(document.createElement('button'), {
    type: 'submit',
    className: 'btn btn--primary',
    disabled: params.busy,
  });
  sendBtn.innerHTML = `${uiGlyphs.send()}<span>${params.busy ? '...' : 'Send'}</span>`;

  input.addEventListener('input', syncTabHint);
  input.addEventListener('keydown', (ev) => {
    if (ev.key === 'Tab' && !ev.shiftKey) {
      const sug = findTabSuggestion(input.value);
      if (sug) {
        ev.preventDefault();
        input.value = sug;
        syncTabHint();
      }
      return;
    }
    if (ev.key === 'Enter' && !ev.shiftKey) {
      ev.preventDefault();
      params.onSubmit(input.value);
    }
  });
  dock.addEventListener('submit', (ev) => {
    ev.preventDefault();
    params.onSubmit(input.value);
  });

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
        syncTabHint();
        input.focus();
      });
    });
    row.appendChild(micBtn);
  }
  row.append(input, sendBtn);
  dock.append(tabHint, row);
  return dock;
}
