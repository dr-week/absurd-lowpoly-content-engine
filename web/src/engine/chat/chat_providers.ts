import type { EngineConfig } from '../../types.ts';
import { assertFreeAiReady, isFreeAiQuotaError, noteFreeAiCall, noteRetryAfterFromBody } from '../ai_gate.ts';
import type { ChatMessage } from '../storage/storage_types.ts';

const POLLINATIONS_CHAT_URL = 'https://text.pollinations.ai/openai';

export async function callByokChatProvider(
  config: EngineConfig,
  system: string,
  history: ChatMessage[],
): Promise<string> {
  const key = config.apiKey.trim();
  if (!key) throw new Error('Missing API key');

  if (config.sourceMode === 'gemini') {
    const model = config.model.trim() || 'gemini-2.5-flash';
    const url = `https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent?key=${encodeURIComponent(key)}`;
    const contents = history.slice(-10).map((m) => ({
      role: m.role === 'assistant' ? 'model' : 'user',
      parts: [{ text: m.content }],
    }));
    const resp = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ system_instruction: { parts: [{ text: system }] }, contents }),
    });
    if (!resp.ok) throw new Error(`Gemini ${resp.status}`);
    const data = (await resp.json()) as { candidates?: Array<{ content?: { parts?: Array<{ text?: string }> } }> };
    return data.candidates?.[0]?.content?.parts?.[0]?.text ?? '';
  }

  const base = config.sourceMode === 'groq' ? 'https://api.groq.com/openai/v1' : 'https://openrouter.ai/api/v1';
  const fallbackModel = config.sourceMode === 'groq' ? 'llama-3.3-70b-versatile' : 'google/gemini-2.5-flash';
  const resp = await fetch(`${base}/chat/completions`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${key}` },
    body: JSON.stringify({
      model: config.model.trim() || fallbackModel,
      messages: [
        { role: 'system', content: system },
        ...history.slice(-10).map((m) => ({ role: m.role, content: m.content })),
      ],
    }),
  });
  if (!resp.ok) throw new Error(`LLM ${resp.status}`);
  const data = (await resp.json()) as { choices?: Array<{ message?: { content?: string } }> };
  return data.choices?.[0]?.message?.content ?? '';
}

export async function callFreeChatProvider(
  system: string,
  history: ChatMessage[],
  timeoutMs = 32000,
): Promise<string> {
  assertFreeAiReady();
  noteFreeAiCall();
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const resp = await fetch(POLLINATIONS_CHAT_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      signal: ctrl.signal,
      body: JSON.stringify({
        model: 'openai-fast',
        messages: [
          { role: 'system', content: system },
          ...history.slice(-8).map((m) => ({ role: m.role, content: m.content })),
        ],
      }),
    });
    if (!resp.ok) {
      const body = await resp.text().catch(() => '');
      if (isFreeAiQuotaError(resp.status, body)) noteRetryAfterFromBody(body);
      throw new Error(`Free AI ${resp.status}`);
    }
    const data = (await resp.json()) as { choices?: Array<{ message?: { content?: string } }> };
    return data.choices?.[0]?.message?.content?.trim() ?? '';
  } finally {
    clearTimeout(timer);
  }
}

export async function callChromeNanoProvider(system: string, history: ChatMessage[]): Promise<string> {
  const g = globalThis as unknown as {
    LanguageModel?: { create?: (opts?: { systemPrompt?: string }) => Promise<{ prompt: (s: string) => Promise<string> }> };
    ai?: { languageModel?: { create?: (opts?: { systemPrompt?: string }) => Promise<{ prompt: (s: string) => Promise<string> }> } };
  };
  const factory = g.LanguageModel ?? g.ai?.languageModel;
  if (!factory?.create) return '';
  const session = await factory.create({ systemPrompt: system });
  const lastUser = [...history].reverse().find((m) => m.role === 'user')?.content ?? '';
  const out = await session.prompt(lastUser);
  return (out ?? '').trim();
}

export async function fetchOnlineKeywordContext(query: string, timeoutMs = 1200): Promise<string> {
  const clean = (query ?? '')
    .replace(/\b\d{1,3}\s*(?:s|sec|secs|second|seconds)\b/gi, '')
    .trim();
  if (!clean || clean.length < 2) return '';
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const slug = encodeURIComponent(clean.replace(/\s+/g, '_'));
    const resp = await fetch(`https://en.wikipedia.org/api/rest_v1/page/summary/${slug}`, {
      signal: ctrl.signal,
      headers: { Accept: 'application/json' },
    });
    if (!resp.ok) return '';
    const data = (await resp.json()) as { extract?: string };
    const sentence = (data.extract ?? '').split(/(?<=[.!?])\s+/)[0]?.trim() ?? '';
    return sentence.slice(0, 140);
  } catch {
    return '';
  } finally {
    clearTimeout(timer);
  }
}
