import { generateChatReply } from '../../engine/chat/chat_engine.ts';
import { extractScriptSubject } from '../../engine/chat/chat_prompts.ts';
import { publishSync, subscribeSync } from '../../engine/storage/broadcast_sync.ts';
import { deleteChatThread, listThreadsByProfile, saveChatThread } from '../../engine/storage/idb_chat_store.ts';
import { getActiveProfileId } from '../../engine/storage/profile_manager.ts';
import type { ChatThread } from '../../engine/storage/storage_types.ts';
import type { EngineConfig, ScoredTopic } from '../../types.ts';

export function extractSubjectLine(text: string): string {
  const first = text.split('\n').map((l) => l.replace(/\[[^\]]+\]/g, '').trim()).find(Boolean) ?? 'Custom Comedy Idea';
  return first.slice(0, 72);
}

export function autoNameThread(rawText: string): string {
  const cleaned = (extractScriptSubject(rawText) || rawText)
    .replace(/^\/(anime-reel|5-beat|hinglish|twist|3-hooks|script)\b\s*/i, '')
    .replace(/^(need\s+a\s+script\s+for|script\s+for|make\s+a\s+script\s+for|write\s+a\s+script\s+for)\s+/i, '')
    .replace(/\b(?:split|divide)?\s*(?:into|in)?\s*(?:4\s*)?parts?\b/gi, '')
    .trim();
  const durMatch = rawText.match(/\b(\d{1,3})[\s-]*(?:s|sec|secs|second|seconds)\b/i);
  const durTag = durMatch ? ` · ${durMatch[1]}s` : '';
  const core = cleaned
    .replace(/\b\d{1,3}\s*(?:s|sec|secs|second|seconds)\b/gi, '')
    .replace(/\b(\d{1,2})\s*(am|pm)\b/gi, '$1$2')
    .replace(/\b(?:a|an|the|at|in|on|for|about)\b/gi, '')
    .replace(/\s+/g, ' ')
    .trim();
  if (!core) return `Script${durTag || ' Draft'}`;
  const titled = core
    .split(' ')
    .slice(0, 6)
    .map((w) => (w.length ? w[0].toUpperCase() + w.slice(1) : w))
    .join(' ');
  return `${titled.slice(0, 44)}${durTag}`;
}

class ChatStore {
  activeThread: ChatThread | null = null;
  threads: ChatThread[] = [];
  busy = false;
  private synced = false;
  private loadedOnce = false;
  private explicitNew = false;

  private sortThreads(list: ChatThread[]): ChatThread[] {
    return [...list].sort((a, b) => Number(Boolean(b.pinned)) - Number(Boolean(a.pinned)) || b.updatedAt - a.updatedAt);
  }

  ensureBound(onChange: () => void): void {
    if (!this.synced) {
      this.synced = true;
      subscribeSync((m) => {
        if (m.type === 'chat_updated') void this.reload(onChange);
      });
    }
    if (!this.loadedOnce) {
      this.loadedOnce = true;
      void this.reload(onChange);
    }
  }

  startNewChat(): void {
    this.explicitNew = true;
    this.activeThread = null;
    this.busy = false;
  }

  async reload(onChange?: () => void): Promise<void> {
    const list = this.sortThreads(await listThreadsByProfile(getActiveProfileId()).catch(() => []));
    this.threads = list;
    if (!this.activeThread && !this.explicitNew && list.length) this.activeThread = list[0];
    onChange?.();
  }

  seedPrompt(promptText: string): void {
    const profileId = getActiveProfileId();
    const now = Date.now();
    this.explicitNew = false;
    this.activeThread = {
      id: `thd_${now.toString(36)}`,
      profileId,
      title: autoNameThread(promptText),
      messages: [],
      updatedAt: now,
    };
  }

  async renameThread(id: string, title: string): Promise<void> {
    const trimmed = title.trim();
    if (!trimmed) return;
    const target = this.threads.find((t) => t.id === id) ?? (this.activeThread?.id === id ? this.activeThread : null);
    if (!target) return;
    target.title = trimmed.slice(0, 64);
    target.updatedAt = Date.now();
    await saveChatThread(target).catch(() => {});
    this.threads = this.sortThreads(this.threads);
    publishSync('chat_updated', id);
  }

  async togglePinThread(id: string): Promise<void> {
    const target = this.threads.find((t) => t.id === id) ?? (this.activeThread?.id === id ? this.activeThread : null);
    if (!target) return;
    target.pinned = !target.pinned;
    await saveChatThread(target).catch(() => {});
    this.threads = this.sortThreads(this.threads);
    publishSync('chat_updated', id);
  }

  async sendTurn(rawText: string, config: EngineConfig, activeTopic: ScoredTopic | undefined, onUpdate: () => void): Promise<void> {
    const text = rawText.trim();
    if (!text || this.busy) return;
    this.busy = true;
    const now = Date.now();
    const profileId = getActiveProfileId();
    if (!this.activeThread) this.seedPrompt(text);
    this.activeThread!.messages.push({ id: `m_${now}`, role: 'user', content: text, createdAt: now });
    onUpdate();

    try {
      const reply = await generateChatReply(config, this.activeThread!.messages, activeTopic);
      this.activeThread!.messages.push({ id: `m_${Date.now()}`, role: 'assistant', content: reply, createdAt: Date.now() });
      await saveChatThread(this.activeThread!).catch(() => {});
      this.threads = await listThreadsByProfile(profileId).catch(() => [this.activeThread!]);
      publishSync('chat_updated', this.activeThread!.id);
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Failed to generate reply';
      this.activeThread!.messages.push({
        id: `m_${Date.now()}`,
        role: 'system',
        content: `Error: ${msg}`,
        createdAt: Date.now(),
      });
    } finally {
      this.busy = false;
      onUpdate();
    }
  }

  async updateMessageContent(msgId: string, nextContent: string): Promise<void> {
    if (!this.activeThread) return;
    const msg = this.activeThread.messages.find((m) => m.id === msgId);
    if (!msg) return;
    msg.content = nextContent;
    this.activeThread.updatedAt = Date.now();
    await saveChatThread(this.activeThread).catch(() => {});
    publishSync('chat_updated', this.activeThread.id);
  }

  async removeThread(id: string): Promise<void> {
    const profileId = getActiveProfileId();
    await deleteChatThread(id);
    publishSync('chat_updated', id);
    this.threads = await listThreadsByProfile(profileId).catch(() => []);
    if (this.activeThread?.id === id) this.activeThread = this.threads[0] ?? null;
  }
}

export const chatStore = new ChatStore();
