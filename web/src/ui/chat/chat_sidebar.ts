import type { ChatThread } from '../../engine/storage/storage_types.ts';
import { uiGlyphs } from '../glyphs.ts';

export function renderChatSidebar(params: {
  threads: ChatThread[];
  activeThreadId: string | null;
  searchQuery?: string;
  onSearchChange?: (q: string) => void;
  onNewChat: () => void;
  onSelectThread: (thread: ChatThread) => void;
  onRenameThread?: (id: string, title: string) => void;
  onTogglePin?: (id: string) => void;
  onDeleteThread: (id: string) => void;
}): HTMLElement {
  const aside = Object.assign(document.createElement('aside'), { className: 'chat-sidebar' });
  aside.setAttribute('aria-label', 'Chat Threads');

  const top = Object.assign(document.createElement('div'), { className: 'chat-sidebar__top' });
  const newBtn = Object.assign(document.createElement('button'), {
    type: 'button',
    id: 'btn-new-chat',
    className: 'btn btn--primary chat-sidebar__new-btn',
  });
  newBtn.innerHTML = `${uiGlyphs.plus()}<span>New Chat</span>`;
  newBtn.addEventListener('click', params.onNewChat);
  top.appendChild(newBtn);

  const searchInput = Object.assign(document.createElement('input'), {
    type: 'search',
    id: 'chat-thread-search',
    className: 'chat-sidebar__search',
    placeholder: 'Search chats...',
    value: params.searchQuery ?? '',
  });
  searchInput.addEventListener('input', () => params.onSearchChange?.(searchInput.value));

  const query = (params.searchQuery ?? '').trim().toLowerCase();
  const visibleThreads = query
    ? params.threads.filter((t) => t.title.toLowerCase().includes(query) || t.messages.some((m) => m.content.toLowerCase().includes(query)))
    : params.threads;

  const label = Object.assign(document.createElement('div'), {
    className: 'chat-sidebar__section-label',
    textContent: visibleThreads.length ? `Recent Chats (${visibleThreads.length})` : 'Recent Chats',
  });

  const list = Object.assign(document.createElement('div'), { className: 'chat-sidebar__list' });
  if (!visibleThreads.length) {
    const empty = Object.assign(document.createElement('div'), {
      className: 'chat-thread-item__meta',
      textContent: query ? 'No matching chats.' : 'No saved threads yet. Start chatting to auto-save locally.',
    });
    empty.style.padding = '8px 6px';
    list.appendChild(empty);
  } else {
    for (const t of visibleThreads) {
      const row = Object.assign(document.createElement('div'), {
        className: `chat-thread-item${t.id === params.activeThreadId ? ' is-active' : ''}${t.pinned ? ' is-pinned' : ''}`,
      });
      const selectBtn = Object.assign(document.createElement('button'), {
        type: 'button',
        className: 'chat-thread-item__select',
      });
      selectBtn.append(
        Object.assign(document.createElement('span'), {
          className: 'chat-thread-item__title',
          textContent: `${t.pinned ? '★ ' : ''}${t.title || 'Untitled Chat'}`,
        }),
        Object.assign(document.createElement('span'), { className: 'chat-thread-item__meta', textContent: `${t.messages.length} msgs` }),
      );
      selectBtn.addEventListener('click', () => params.onSelectThread(t));

      const pinBtn = Object.assign(document.createElement('button'), {
        type: 'button',
        className: 'chat-thread-item__del',
        title: t.pinned ? 'Unpin thread' : 'Pin thread',
        textContent: t.pinned ? '★' : '☆',
      });
      pinBtn.addEventListener('click', (ev) => {
        ev.stopPropagation();
        params.onTogglePin?.(t.id);
      });

      const renameBtn = Object.assign(document.createElement('button'), {
        type: 'button',
        className: 'chat-thread-item__del',
        title: 'Rename thread',
        textContent: '✎',
      });
      renameBtn.addEventListener('click', (ev) => {
        ev.stopPropagation();
        const next = window.prompt('Rename chat:', t.title);
        if (next && next.trim()) params.onRenameThread?.(t.id, next.trim());
      });

      const delBtn = Object.assign(document.createElement('button'), {
        type: 'button',
        className: 'chat-thread-item__del',
        title: 'Delete thread',
      });
      delBtn.innerHTML = uiGlyphs.close();
      delBtn.addEventListener('click', (ev) => {
        ev.stopPropagation();
        params.onDeleteThread(t.id);
      });
      row.append(selectBtn, pinBtn, renameBtn, delBtn);
      list.appendChild(row);
    }
  }
  aside.append(top, searchInput, label, list);
  return aside;
}
