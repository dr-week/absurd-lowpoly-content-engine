import { autoNameThread } from '../src/ui/chat/chat_state';
import { buildOfflineCowriterReply } from '../src/engine/chat/chat_prompts';
import { afterEach, describe, it, expect, vi } from 'vitest';
import { enforcePartLimit, generateChatReply } from '../src/engine/chat/chat_engine';
import type { EngineConfig } from '../src/types';

const baseConfig: EngineConfig = {
  theme: 'studio',
  sourceMode: 'standalone',
  apiKey: '',
  model: 'gemini-2.5-flash',
  backendUrl: '',
};

describe('chat_engine (bot replies)', () => {
  afterEach(() => vi.unstubAllGlobals());

  it('replaces an off-topic or over-budget AI draft with a grounded offline version', async () => {
    vi.stubGlobal('fetch', vi.fn(async (input: RequestInfo | URL) => {
      if (String(input).endsWith('/chat/log')) return new Response('{}', { status: 200 });
      return new Response(JSON.stringify({ reply: 'Waiter says enjoy—I say you too. Humanity is buffering.' }), { status: 200 });
    }));
    const reply = await generateChatReply(
      { ...baseConfig, sourceMode: 'backend', backendUrl: 'https://example.test' },
      [{ id: 'bad', role: 'user', content: 'Write a 10s script: a London office intern vs the printer at 5 PM; maximum 23 spoken words.', createdAt: 1 }],
    );
    expect(reply.toLowerCase()).toContain('printer');
    expect(reply.toLowerCase()).not.toContain('waiter');
    expect(reply).not.toContain('# SCRIPT CHECK');
  });

  it('keeps a named Danger.Labs request grounded in its social and website services', () => {
    const reply = buildOfflineCowriterReply('Write a 10-second marketing script for Danger.Labs social media and website services.');
    expect(reply).toContain('Danger.Labs');
    expect(reply.toLowerCase()).toContain('website');
    expect(reply.toLowerCase()).not.toContain('10-second marketing script');
    const spoken = [...reply.matchAll(/^\s*spoken:\s*["']?(.*?)["']?$/gim)].map((match) => match[1]);
    expect(spoken.join(' ').split(/\s+/).filter(Boolean).length).toBeLessThanOrEqual(23);
  });

  it('keeps a named office-printer topic instead of swapping in a generic relatable scenario', () => {
    const reply = buildOfflineCowriterReply('Invent a random, specific topic, then write the script: a London office intern vs the printer at 5 PM. 10 seconds, maximum 23 spoken words, deadpan and relatable.');
    expect(reply.toLowerCase()).toContain('printer');
    expect(reply.toLowerCase()).not.toContain('waiter');
    expect(reply.toLowerCase()).not.toContain('maximum 23 spoken words');
    const spoken = [...reply.matchAll(/^\s*spoken:\s*["']?(.*?)["']?$/gim)].map((match) => match[1]);
    expect(spoken.join(' ').split(/\s+/).filter(Boolean).length).toBeLessThanOrEqual(23);
  });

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
    expect(autoNameThread('Write a funny 10-second script about a London office intern battling a printer at 5 PM. Keep the joke clear and under 23 spoken words.'))
      .toBe('London Office Intern Battling Printer 5PM · 10s');
  });

  it('splits into exact requested part count and caps runaway parts', () => {
    const two = buildOfflineCowriterReply('chai stall 12s split in 2 parts');
    expect([...two.matchAll(/#### Part \d/g)].length).toBe(2);
    const three = buildOfflineCowriterReply('gym trainer 18s divide into 3 parts');
    expect([...three.matchAll(/#### Part \d/g)].length).toBe(3);
    const runaway = Array.from({ length: 8 }, (_, i) => `#### Part ${i + 1}\n\`\`\`text\nLine ${i + 1}\n\`\`\``).join('\n\n');
    const capped = enforcePartLimit(runaway, 'chai stall split in 3 parts');
    expect([...capped.matchAll(/#### Part \d/g)].length).toBe(3);
  });

  it('produces even timelines and full YAML metadata in standalone split mode', () => {
    const out = buildOfflineCowriterReply('car viral ad 20s divided in 2 parts anime + real world');
    expect(out).toContain('#### Part 1');
    expect(out).toContain('#### Part 2');
    expect(out).not.toMatch(/#### Part \d \(/);
    expect(out).toContain('shot: 1');
    expect(out).toContain('style:');
    expect(out).toContain('cast:');
    expect(out).toContain('action:');
    expect(out).toContain('sfx:');
  });

  it('exports valid SRT subtitles and Storyboard JSON from compiled scripts', async () => {
    const { compileScript } = await import('../src/engine/script/script_compiler');
    const { buildSrtSubtitles, buildStoryboardJson } = await import('../src/engine/export_creators');
    const script = compileScript({ topic: 'chai stall', niche: 'tech' });
    const srt = buildSrtSubtitles(script);
    expect(srt).toContain('00:00:00,000 -->');
    const sb = JSON.parse(buildStoryboardJson(script));
    expect(sb.scenes.length).toBe(script.beats.length);
  });

  it('resolves random business marketing failure + anime+real without prompt echo or PS1 fog', () => {
    const out = buildOfflineCowriterReply(
      'I NEED A RANDOM BUSINESS WHY FAIL IN MARKETING PROBLEMS RANDOM , 10 SEC SCRIPT , ANIME+REAL ANIMATION',
    );
    const lower = out.toLowerCase();
    expect(out).not.toContain('duration:');
    expect(out).toContain('shot:');
    expect(lower).not.toContain('need a random');
    expect(lower).not.toContain('real animation');
    expect(lower).not.toContain('ps1');
    expect(lower).not.toContain('1998 fog');
    expect(lower).toContain('2d anime');
    expect(lower).toContain('real place');
    expect(lower).toMatch(/topic: "a (wedding dj|gym beginner|street dog|bank cashier|friday 5)/);
  });

  it('generates relatable human POV comedy instead of shopkeeper/ad-invoice mad-libs', () => {
    const out = buildOfflineCowriterReply(
      'anime+real, what makes us human, funny, relatable,  POV comedy 10 sec',
    );
    const lower = out.toLowerCase();
    expect(out).not.toContain('duration:');
    expect(out).toContain('shot:');
    expect(out).toContain('scenes:');
    expect(out).toContain('spoken:');
    expect(lower).not.toContain('abrupt scale glitch');
    expect(lower).not.toContain('ad invoices');
    expect(lower).not.toContain('shop owner');
    expect(lower).not.toContain('would be quick');
    expect(lower).toContain('real place');
  });

  it('does not let the word hook hijack a timed 10s script request', () => {
    const out = buildOfflineCowriterReply('D2C skincare ad with strong hook 10s');
    expect(out).not.toContain('duration:');
    expect(out).toContain('shot:');
    expect(out).toContain('spoken:');
    expect(out).toContain('cast:');
  });
});
