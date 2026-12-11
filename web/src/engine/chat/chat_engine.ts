import type { EngineConfig, ScoredTopic } from '../../types.ts';
import type { ChatMessage } from '../storage/storage_types.ts';
import { buildChatSystemPrompt, buildOfflineCowriterReply, extractScriptSubject } from './chat_prompts.ts';
import {
  callByokChatProvider,
  callChromeNanoProvider,
  callFreeChatProvider,
} from './chat_providers.ts';
import { auditScriptReply, cleanScriptReply, ensureScriptLook } from './script_laws.ts';
import { FreeAiCoolingError } from '../ai_gate.ts';

const EMOJI_RE = /[\p{Extended_Pictographic}\uFE0F]/gu;

export function sanitizeChatText(raw: string): string {
  return raw.replace(EMOJI_RE, '').replace(/\n{3,}/g, '\n\n').trim();
}

export function enforcePartLimit(reply: string, userPrompt: string): string {
  const wordMap: Record<string, number> = { two: 2, three: 3, four: 4, five: 5, six: 6 };
  const m = userPrompt.match(/\b(\d+|two|three|four|five|six)[\s-]*parts?\b/i);
  const parsed = m ? (wordMap[m[1].toLowerCase()] ?? parseInt(m[1], 10)) : 4;
  const maxParts = Math.max(2, Math.min(6, parsed));
  const parts = [...reply.matchAll(/(?:^|\n)####\s+([^\n]+)\n```[^\n]*\n([\s\S]*?)```/g)];
  if (parts.length <= maxParts) return reply;
  return parts
    .slice(0, maxParts)
    .map((p, idx) => `#### Part ${idx + 1}\n\`\`\`text\n${p[2].trim()}\n\`\`\``)
    .join('\n\n');
}

async function callFreeChatWithQuotaWait(system: string, messages: ChatMessage[]): Promise<string> {
  try {
    return await callFreeChatProvider(system, messages);
  } catch (err) {
    const cooling = err instanceof FreeAiCoolingError ? err.waitMs : 0;
    const quotaHit = cooling > 0 || /Free AI (402|429)/.test(err instanceof Error ? err.message : '');
    const waitMs = cooling > 0 ? cooling : quotaHit ? 46000 : 0;
    if (!waitMs || waitMs > 52000) throw err;
    await new Promise((r) => setTimeout(r, waitMs + 500));
    return callFreeChatProvider(system, messages);
  }
}

function isUsableScript(text: string): boolean {
  if (!text.trim()) return false;
  const fenced = /```ya?ml\s*\n[\s\S]+```/i.test(text);
  const hasSceneBlock = /^\s*scenes\s*:/m.test(text);
  const spokenCount = (text.match(/^\s*spoken\s*:/gim) ?? []).length;
  return (fenced || hasSceneBlock) && spokenCount >= 3 && /^\s*speaker\s*:/m.test(text);
}

function logChatTurnAsync(base: string, userPrompt: string, reply: string): void {
  if (!base) return;
  void fetch(`${base}/chat/log`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ thread_id: 'web_chat', user_prompt: userPrompt, assistant_reply: reply }),
  }).catch(() => {});
}

export async function generateChatReply(
  config: EngineConfig,
  messages: ChatMessage[],
  activeTopic?: ScoredTopic,
): Promise<string> {
  const lastUser = [...messages].reverse().find((m) => m.role === 'user')?.content ?? '';
  const requestedTopic = extractScriptSubject(lastUser) || activeTopic?.title || lastUser;
  let system = buildChatSystemPrompt(activeTopic, lastUser);
  const base = (config.backendUrl || '').trim().replace(/\/+$/, '');

  const finalize = (raw: string) => {
    const cleaned = cleanScriptReply(sanitizeChatText(raw));
    const scriptRequest = /\b(?:script|reel|video|storyboard|yaml|ad|advert)\b/i.test(lastUser);
    const audited = scriptRequest ? auditScriptReply(cleaned, requestedTopic, lastUser) : [];
    const fallback = audited.length ? cleanScriptReply(buildOfflineCowriterReply(lastUser, activeTopic)) : '';
    const fallbackIssues = fallback ? auditScriptReply(fallback, requestedTopic, lastUser) : [];
    const out = audited.length && fallbackIssues.length
      ? 'I could not make a grounded script for that request. Try again with one clear topic and visual gag; I will keep the 10-second default and honor any duration or part count you specify.'
      : ensureScriptLook(enforcePartLimit(audited.length ? fallback : cleaned, lastUser));
    logChatTurnAsync(base, lastUser, out);
    return out;
  };

  try {
    if (base && lastUser) {
      const ctrl = new AbortController();
      const timer = setTimeout(() => ctrl.abort(), 15000);
      try {
        if (config.sourceMode === 'backend' || config.sourceMode === 'standalone' || config.sourceMode === 'live-free') {
          const res = await fetch(`${base}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              messages: messages.map((m) => ({ role: m.role, content: m.content })),
              message: lastUser,
              active_topic: activeTopic?.title ?? '',
            }),
            signal: ctrl.signal,
          });
          if (res.ok) {
            const data = (await res.json()) as { reply?: string; is_mock?: boolean };
            const shouldUseBackend = config.sourceMode !== 'live-free' || data.is_mock === false;
            if (shouldUseBackend && data.reply?.trim()) return finalize(data.reply);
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
              system += ` Internal creative direction (do NOT echo these labels in output): ${brief.logical_angle} ${brief.hook_strategy ?? ''}.`;
            }
          }
        }
      } catch {
        // Local backend offline: continue to the browser AI providers.
      } finally {
        clearTimeout(timer);
      }
    }
    if (config.sourceMode === 'gemini' || config.sourceMode === 'groq' || config.sourceMode === 'openrouter') {
      const out = await callByokChatProvider(config, system, messages);
      if (out.trim()) return finalize(out);
    }
    if (config.sourceMode === 'chrome-nano') {
      const nanoOut = await callChromeNanoProvider(system, messages);
      if (nanoOut.trim()) return finalize(nanoOut);
    }
    if (config.sourceMode !== 'standalone') {
      const freeOut = await callFreeChatWithQuotaWait(system, messages);
      if (isUsableScript(freeOut)) {
        const draft = cleanScriptReply(freeOut);
        const problems = auditScriptReply(draft, requestedTopic, lastUser);
        if (problems.length >= 3) {
          const repairMessages: ChatMessage[] = [
            ...messages,
            { id: 'draft', role: 'assistant', content: freeOut.slice(0, 3000), createdAt: Date.now() },
            {
              id: 'repair',
              role: 'user',
              content: `REPAIR PASS. This draft broke these rules: ${problems.join('; ')}. Rewrite the whole script on the same topic, fix every listed break, and return one \`\`\`yaml block.`,
              createdAt: Date.now(),
            },
          ];
          try {
            const repaired = await callFreeChatWithQuotaWait(system, repairMessages);
            if (repaired && auditScriptReply(repaired, requestedTopic, lastUser).length < problems.length) {
              return finalize(repaired);
            }
          } catch {
            // Quota or timeout: keep the cleaned draft.
          }
        }
        return finalize(draft);
      }
      if (freeOut.trim()) {
        return finalize(
          `# OFFLINE SCAFFOLD (AI wrote notes, not a script). This is a template, not AI output. Press Regen to retry.\n${buildOfflineCowriterReply(lastUser, activeTopic)}`,
        );
      }
    }
  } catch (err) {
    // Fall back to the deterministic scaffold, but say why in the reply.
    const msg = err instanceof Error ? err.message : '';
    const reason = /cool/i.test(msg)
      ? 'free AI quota still cooling down, wait about 45s'
      : /abort/i.test(msg)
        ? 'free AI reply timed out, press Regen to retry'
        : 'free AI unreachable';
    return finalize(`# OFFLINE SCAFFOLD (${reason}). This is a template, not AI output. Rewrite the spoken lines for your topic.\n${buildOfflineCowriterReply(lastUser, activeTopic)}`);
  }

  return finalize(`# OFFLINE SCAFFOLD (no AI reply). This is a template, not AI output. Rewrite the spoken lines for your topic.\n${buildOfflineCowriterReply(lastUser, activeTopic)}`);
}
