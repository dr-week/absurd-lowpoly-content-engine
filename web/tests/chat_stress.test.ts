import { describe, it, expect } from 'vitest';
import { generateChatReply } from '../src/engine/chat/chat_engine';
import { compileScript } from '../src/engine/script/script_compiler';
import type { EngineConfig } from '../src/types';

const cfg: EngineConfig = {
  theme: 'studio',
  sourceMode: 'standalone',
  apiKey: '',
  model: 'gemini-2.5-flash',
  backendUrl: '',
};

describe('chatbot brutal stress suite', () => {
  const cases = [
    { niche: 'tech' as const, topic: 'why SQLite beats microservices?' },
    { niche: 'history' as const, topic: 'how ancient Roman concrete outlasted modern concrete' },
    { niche: 'growth' as const, topic: 'the reason 90% of Shorts lose viewers in 1.5 seconds' },
    { niche: 'science' as const, topic: 'what quantum tunneling does inside your SSD' },
    { niche: 'tech' as const, topic: 'Society lift maintenance fee & Pigeon GST' },
  ];

  it('produces structured, <=43-word 5-beat scripts for all 5 diverse topics', async () => {
    for (const c of cases) {
      const compiled = compileScript({ niche: c.niche, topic: c.topic, targetDurationSec: 20 });
      expect(compiled.beats).toHaveLength(5);
      expect(compiled.totalWords).toBeLessThanOrEqual(43);

      const reply = await generateChatReply(cfg, [
        { id: '1', role: 'user', content: `Create a 20s ${c.niche} script on: ${c.topic}`, createdAt: 1 },
      ]);
      expect(reply.trim().length).toBeGreaterThan(20);
      expect(reply).not.toMatch(/Your (why|how|what|the reason)\b/i);
      expect(reply).not.toMatch(/Mumbai Jumbo/i);
    }
  });

  it('survives empty, huge (300-word), and missing-key BYOK inputs without throwing', async () => {
    const empty = await generateChatReply(cfg, [{ id: 'e', role: 'user', content: '   ', createdAt: 1 }]);
    expect(empty.length).toBeGreaterThan(0);

    const huge = await generateChatReply(cfg, [{ id: 'h', role: 'user', content: 'complex '.repeat(300), createdAt: 1 }]);
    expect(huge.length).toBeGreaterThan(0);

    const noKey = await generateChatReply(
      { ...cfg, sourceMode: 'groq', apiKey: '' },
      [{ id: 'k', role: 'user', content: 'Punch up my hook', createdAt: 1 }],
    );
    expect(noKey.length).toBeGreaterThan(0);
  });
});
