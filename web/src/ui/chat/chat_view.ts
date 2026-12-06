import type { EngineConfig, ScoredTopic } from '../../types.ts';
import { uiGlyphs } from '../glyphs.ts';
import { renderChatComposer } from './chat_composer.ts';
import { renderChatSidebar } from './chat_sidebar.ts';
import { chatStore } from './chat_state.ts';
import { renderChatStream } from './chat_stream.ts';

export const seedChatPrompt = (txt: string): void => chatStore.seedPrompt(txt);

let threadSearchQuery = '';

export function renderChatView(opts: {
  config: EngineConfig;
  activeTopic?: ScoredTopic;
  initialDraft?: string;
  onSendToStudio: (ideaText: string) => void;
  onOpenInStage: (scriptTopic: string) => void;
  onJumpTab: (tab: 'studio' | 'stage') => void;
  onToast: (msg: string) => void;
}): HTMLElement {
  const wrap = Object.assign(document.createElement('section'), {
    className: 'zuari-surface-liquid chat-workspace',
    id: 'section-ai-chat',
  });

  const rerender = () => {
    const host = document.getElementById('section-ai-chat');
    if (host) host.replaceWith(renderChatView({ ...opts, initialDraft: '' }));
  };

  chatStore.ensureBound(rerender);

  const sidebar = renderChatSidebar({
    threads: chatStore.threads,
    activeThreadId: chatStore.activeThread?.id ?? null,
    searchQuery: threadSearchQuery,
    onSearchChange: (q) => {
      threadSearchQuery = q;
      rerender();
      const input = document.getElementById('chat-thread-search') as HTMLInputElement | null;
      if (input) {
        input.focus();
        input.setSelectionRange(q.length, q.length);
      }
    },
    onNewChat: () => {
      chatStore.startNewChat();
      rerender();
      document.getElementById('section-ai-chat')?.classList.remove('is-sidebar-open');
      document.querySelector<HTMLTextAreaElement>('#section-ai-chat textarea')?.focus();
      opts.onToast('New chat ready');
    },
    onSelectThread: (t) => { chatStore.activeThread = t; rerender(); },
    onRenameThread: (id, title) => { void chatStore.renameThread(id, title).then(() => { opts.onToast('Chat renamed'); rerender(); }); },
    onTogglePin: (id) => { void chatStore.togglePinThread(id).then(() => rerender()); },
    onDeleteThread: (id) => { void chatStore.removeThread(id).then(() => { opts.onToast('Thread deleted'); rerender(); }); },
  });

  const main = Object.assign(document.createElement('div'), { className: 'chat-main' });
  const topbar = Object.assign(document.createElement('div'), { className: 'chat-topbar' });
  const titleBox = Object.assign(document.createElement('div'), { className: 'chat-topbar__title' });
  const drawerToggleBtn = Object.assign(document.createElement('button'), {
    type: 'button',
    className: 'btn btn--icon',
    title: 'Toggle Chat Threads',
    ariaLabel: 'Toggle Chat Threads',
  });
  drawerToggleBtn.innerHTML = uiGlyphs.sliders();
  drawerToggleBtn.addEventListener('click', () => wrap.classList.toggle('is-sidebar-open'));
  titleBox.innerHTML = `${uiGlyphs.chat()}<span>${chatStore.activeThread?.title ?? 'Chat'}</span>`;
  titleBox.prepend(drawerToggleBtn);

  const shortcuts = Object.assign(document.createElement('div'), { className: 'chat-topbar__shortcuts' });
  if (opts.activeTopic) {
    shortcuts.appendChild(Object.assign(document.createElement('span'), { className: 'pill pill--accent', textContent: opts.activeTopic.title.slice(0, 28) }));
  }
  topbar.append(titleBox, shortcuts);

  const onSend = (txt: string) => void chatStore.sendTurn(txt, opts.config, opts.activeTopic, rerender);
  const onRegenerate = () => {
    const lastUser = [...(chatStore.activeThread?.messages ?? [])].reverse().find((m) => m.role === 'user');
    if (lastUser) void chatStore.sendTurn(lastUser.content, opts.config, opts.activeTopic, rerender);
  };

  const stream = renderChatStream({
    messages: chatStore.activeThread?.messages ?? [],
    busy: chatStore.busy,
    onSendStarter: onSend,
    onRegenerate,
    onEditPrompt: (txt) => {
      const box = document.querySelector<HTMLTextAreaElement>('#section-ai-chat textarea');
      if (box) {
        box.value = txt;
        box.focus();
        box.dispatchEvent(new Event('input', { bubbles: true }));
      }
    },
    onUpdateMessage: (msgId, nextContent) => {
      void chatStore.updateMessageContent(msgId, nextContent).then(() => rerender());
    },
    onSendToStudio: opts.onSendToStudio,
    onOpenInStage: opts.onOpenInStage,
    onFeedback: (msgId, vote, content) => {
      const base = (opts.config.backendUrl || '').trim().replace(/\/+$/, '');
      if (base) {
        void fetch(`${base}/chat/feedback`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ message_id: msgId, vote, content }),
        }).catch(() => {});
      }
    },
    onToast: opts.onToast,
  });

  const composer = renderChatComposer({
    activeTopic: opts.activeTopic,
    initialDraft: opts.initialDraft,
    backendUrl: opts.config.backendUrl,
    busy: chatStore.busy,
    onSubmit: onSend,
  });

  main.append(topbar, stream, composer);
  wrap.append(sidebar, main);
  return wrap;
}
