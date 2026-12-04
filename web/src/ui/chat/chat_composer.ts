import { CHAT_SLASH_CHIPS } from '../../engine/chat/chat_prompts.ts';
import { isSpeechDictationSupported, startVoiceDictation } from '../../engine/speech_dictation.ts';
import type { ScoredTopic } from '../../types.ts';
import { uiGlyphs } from '../glyphs.ts';

const TAB_SUGGESTIONS = [
  'Anime Reel YAML (<10s, <80 lines) for: POV: Sir Untracked Ad Spend guesses which post brought sales',
  'Anime Reel YAML (<10s, <80 lines) for: POV: Captain Unupdated Menu scares hungry customers away',
  'Write a 20s 5-Beat script on: Gym Bro treating a heavy backpack like leg day',
  'Convert into deadpan Hinglish with cues: Society secretary auditing lift posture',
  'Give me 3 cold-open hooks for: Why smart founders overcomplicate simple funnels',
];

function findTabSuggestion(draft: string): string {
  const q = draft.trim().toLowerCase();
  if (!q) return TAB_SUGGESTIONS[0];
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
  const slashBar = Object.assign(document.createElement('div'), { className: 'chat-slash-bar' });

  const input = Object.assign(document.createElement('textarea'), {
    placeholder: params.activeTopic
      ? `Ask to riff on "${params.activeTopic.title}" or press Tab for a suggestion...`
      : 'Ask for premises, <10s Anime Reels, Hinglish rewrites — press Tab to autocomplete...',
    value: params.initialDraft ?? '',
  });

  const tabHint = Object.assign(document.createElement('div'), { className: 'chat-tab-hint' });
  const syncTabHint = () => {
    const sug = findTabSuggestion(input.value);
    tabHint.textContent = sug ? `Tab ↹  ${sug.slice(0, 78)}${sug.length > 78 ? '…' : ''}` : '';
    tabHint.style.display = sug ? 'block' : 'none';
  };
  syncTabHint();

  for (const ch of CHAT_SLASH_CHIPS) {
    const chip = Object.assign(document.createElement('button'), {
      type: 'button',
      className: 'pill',
      textContent: `/ ${ch.label}`,
    });
    chip.style.cursor = 'pointer';
    chip.addEventListener('click', () => {
      input.value = `${ch.prefix}${input.value.trim() || params.activeTopic?.title || ''}`;
      syncTabHint();
      input.focus();
    });
    slashBar.appendChild(chip);
  }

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
    micBtn.innerHTML = uiGlyphs.chat();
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
  dock.append(slashBar, tabHint, row);
  return dock;
}
