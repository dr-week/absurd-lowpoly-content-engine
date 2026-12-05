import type { EngineConfig, ScoredTopic } from '../../types.ts';
import type { ChatMessage } from '../storage/storage_types.ts';
import { buildChatSystemPrompt, buildOfflineCowriterReply } from './chat_prompts.ts';
import {
  callByokChatProvider,
  callChromeNanoProvider,
  callFreeChatProvider,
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
  let system = buildChatSystemPrompt(activeTopic);

  try {
    const base = (config.backendUrl || '').trim().replace(/\/+$/, '');
    if (base && lastUser) {
      const ctrl = new AbortController();
      const timer = setTimeout(() => ctrl.abort(), 3000);
      try {
        if (config.sourceMode === 'backend' || config.sourceMode === 'standalone' || config.sourceMode === 'live-free') {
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
        } else {
          const gRes = await fetch(`${base}/research/ground`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ topic: lastUser }),
            signal: ctrl.signal,
          });
          if (gRes.ok) {
            const brief = (await gRes.json()) as { domain?: string; logical_angle?: string; hook_strategy?: string };
            if (brief.logical_angle) {
              system += ` Grounding (${brief.domain ?? 'general'}): ${brief.logical_angle} Hook strategy: ${brief.hook_strategy ?? ''}.`;
            }
          }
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
      if (freeOut && freeOut.includes('design_language:')) return sanitizeChatText(freeOut);
    }
  } catch {
    // Fall back to deterministic structured script generator
  }

  return sanitizeChatText(buildOfflineCowriterReply(lastUser, activeTopic));
}
