import { autoNameThread } from '../src/ui/chat/chat_state';
import { buildOfflineCowriterReply } from '../src/engine/chat/chat_prompts';
import { describe, it, expect } from 'vitest';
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
    expect(out).toContain('#### Part 1 (0.0s-10.0s)');
    expect(out).toContain('#### Part 2 (10.0s-20.0s)');
    expect(out).toContain('pov_overlay:');
    expect(out).toContain('characters:');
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
    expect(out).toContain('duration: "10s"');
    expect(lower).not.toContain('need a random');
    expect(lower).not.toContain('real animation');
    expect(lower).not.toContain('ps1');
    expect(lower).not.toContain('1998 fog');
    expect(lower).toContain('2d anime');
    expect(lower).toContain('real-world');
  });

  it('generates relatable human POV comedy instead of shopkeeper/ad-invoice mad-libs', () => {
    const out = buildOfflineCowriterReply(
      'anime+real, what makes us human, funny, relatable,  POV comedy 10 sec',
    );
    const lower = out.toLowerCase();
    expect(out).toContain('duration: "10s"');
    expect(out).toContain('[ASK - CURIOSITY]');
    expect(out).toContain('ig_signals:');
    expect(lower).not.toContain('abrupt scale glitch');
    expect(lower).not.toContain('ad invoices');
    expect(lower).not.toContain('shop owner');
    expect(lower).not.toContain('would be quick');
    expect(lower).toContain('real-world');
  });

  it('does not let the word hook hijack a timed 10s script request', () => {
    const out = buildOfflineCowriterReply('D2C skincare ad with strong hook 10s');
    expect(out).toContain('duration: "10s"');
    expect(out).toContain('spoken:');
    expect(out).toContain('ig_signals:');
  });
});
