import { autoNameThread } from '../src/ui/chat/chat_state';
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

  it('auto-names threads cleanly with topic and duration tag', () => {
    expect(autoNameThread('chai stall 15s')).toBe('Chai Stall · 15s');
    expect(autoNameThread('/anime-reel freelancer invoice 45 sec')).toBe('Freelancer Invoice · 45s');
    expect(autoNameThread('metro rush')).toBe('Metro Rush');
  });
});
