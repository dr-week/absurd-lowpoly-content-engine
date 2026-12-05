import type { EngineConfig, ScoredTopic } from '../../types.ts';
import type { ChatMessage } from '../storage/storage_types.ts';
import { buildChatSystemPrompt, buildOfflineCowriterReply } from './chat_prompts.ts';
import {
  callByokChatProvider,
  callChromeNanoProvider,
  callFreeChatProvider,
  fetchOnlineKeywordContext,
} from './chat_providers.ts';

const EMOJI_RE = /[\p{Extended_Pictographic}\uFE0F]/gu;

export function sanitizeChatText(raw: string): string {
  return raw.replace(EMOJI_RE, '').replace(/\n{3,}/g, '\n\n').trim();
}

export async function generateChatReply(
  config: EngineConfig,
  messages: ChatMessage[],
  activeTopic?: ScoredTopic,
): Promise<string> {
  const lastUser = [...messages].reverse().find((m) => m.role === 'user')?.content ?? '';
  const system = buildChatSystemPrompt(activeTopic);

  try {
    const base = (config.backendUrl || '').trim().replace(/\/+$/, '');
    if (base && lastUser) {
      const ctrl = new AbortController();
      const timer = setTimeout(() => ctrl.abort(), 3000);
      try {
        const res = await fetch(`${base}/scripts/from-keyword`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ query: lastUser }),
          signal: ctrl.signal,
        });
        if (res.ok) {
          const data = (await res.json()) as { full_script?: string };
          if (data.full_script?.trim()) return sanitizeChatText(data.full_script);
        }
      } finally {
        clearTimeout(timer);
      }
    }
    if (config.sourceMode === 'gemini' || config.sourceMode === 'groq' || config.sourceMode === 'openrouter') {
      const out = await callByokChatProvider(config, system, messages);
      if (out.trim()) return sanitizeChatText(out);
    }
    if (config.sourceMode === 'chrome-nano') {
      const nanoOut = await callChromeNanoProvider(system, messages);
      if (nanoOut.trim()) return sanitizeChatText(nanoOut);
    }
    if (config.sourceMode !== 'standalone') {
      const freeOut = await callFreeChatProvider(system, messages);
      if (freeOut) return sanitizeChatText(freeOut);
    }
  } catch {
    // Fall back to deterministic offline comedy co-writer + optional online context
  }

  const onlineCtx = config.sourceMode === 'standalone' ? '' : await fetchOnlineKeywordContext(lastUser);
  return sanitizeChatText(buildOfflineCowriterReply(lastUser, activeTopic, onlineCtx));
}
