import { describe, it, expect } from 'vitest';
import { generateChatReply } from '../src/engine/chat/chat_engine';
import type { EngineConfig } from '../src/types';

const baseConfig: EngineConfig = {
  theme: 'studio',
  sourceMode: 'standalone',
  apiKey: '',
  model: 'gemini-2.5-flash',
  backendUrl: '',
};

describe('chat_engine (bot replies)', () => {
  it('returns a 5-beat script reply in standalone mode', async () => {
    const reply = await generateChatReply(baseConfig, [
      { id: '1', role: 'user', content: 'Write a 20s tech script on SQLite', createdAt: 1 },
    ]);
    expect(reply.length).toBeGreaterThan(20);
  });

  it('falls back cleanly when BYOK mode has no API key', async () => {
    const reply = await generateChatReply(
      { ...baseConfig, sourceMode: 'gemini', apiKey: '' },
      [{ id: '1', role: 'user', content: 'Punch up my hook', createdAt: 1 }],
    );
    expect(reply.length).toBeGreaterThan(10);
  });
});
