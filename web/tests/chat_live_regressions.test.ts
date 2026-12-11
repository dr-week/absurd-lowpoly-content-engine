import { afterEach, describe, expect, it, vi } from 'vitest';
import { buildOfflineCowriterReply, extractScriptSubject } from '../src/engine/chat/chat_prompts';
import { auditScriptReply, cleanScriptReply } from '../src/engine/chat/script_laws';
import { generateChatReply } from '../src/engine/chat/chat_engine';
import type { EngineConfig } from '../src/types';

function spokenWords(script: string): number {
  return [...script.matchAll(/^\s*(?:-\s*)?spoken\s*:\s*(.*)$/gim)]
    .map((match) => match[1].replace(/\[[^\]]+\]/g, ''))
    .join(' ').split(/\s+/).filter(Boolean).length;
}

describe('live chat failure regressions', () => {
  afterEach(() => vi.unstubAllGlobals());

  it('extracts the subject without duration and style instructions', () => {
    expect(extractScriptSubject('Write a funny 10-second script about a London office intern battling a printer at 5 PM. Keep the joke clear and under 23 spoken words.'))
      .toBe('a London office intern battling a printer at 5 PM');
  });

  it('keeps the printer scene on-topic and inside the 10-second budget', () => {
    const prompt = 'Write a funny 10-second script about a London office intern battling a printer at 5 PM. Keep the joke clear and under 23 spoken words.';
    const script = cleanScriptReply(buildOfflineCowriterReply(prompt));
    expect(script.toLowerCase()).toContain('printer');
    expect(script.toLowerCase()).not.toContain('keep the joke clear');
    expect(spokenWords(script)).toBeLessThanOrEqual(23);
    expect(auditScriptReply(script, extractScriptSubject(prompt), prompt)).toEqual([]);
  });

  it('keeps generated random premises specific, short, and limited to two young characters', () => {
    const prompts = [
      'Use this random topic only: a street dog following an IT engineer to the office. Write one coherent tiny social disaster as a 10-second script, maximum 23 spoken words, 2D anime characters in a real place. Let the visual gag carry the joke. Market a product only if the user names one.',
      'Use this random topic only: a bank cashier counting 2000 coins at closing time. Write one coherent tiny social disaster as a 10-second script, maximum 23 spoken words, 3D anime characters in a real place. Let the visual gag carry the joke. Market a product only if the user names one.',
      'Use this random topic only: a gym trainer selling protein to a tired beginner. Write one coherent tiny social disaster as a 10-second script, maximum 23 spoken words, 3D anime characters in a real place. Let the visual gag carry the joke. Market a product only if the user names one.',
      'Write a funny 10-second script about: a wedding DJ playing sad songs at 1 AM. One setup, one clear visual gag, one punchline. Maximum 23 spoken words; visuals stay silent. Style: 3D anime characters in a real place.',
    ];
    for (const prompt of prompts) {
      const script = cleanScriptReply(buildOfflineCowriterReply(prompt));
      const subject = extractScriptSubject(prompt).toLowerCase();
      expect(script.toLowerCase()).toContain(`topic: "${subject}"`);
      expect(script.toLowerCase()).toContain(`title: "${subject}`);
      expect(script).not.toMatch(/old woman|old man|elderly|\b[5-9]\d[- ]year[- ]old\b/i);
      expect([...script.matchAll(/^\s*-\s*name\s*:/gim)].length).toBeLessThanOrEqual(2);
      expect(spokenWords(script)).toBeLessThanOrEqual(23);
      expect(auditScriptReply(script, subject, prompt), `${subject}\n${script}`).toEqual([]);
    }
  });

  it('markets Danger.Labs with the requested bio-link gag and no invented results', () => {
    const prompt = 'Write a funny 10-second ad for Danger.Labs social media and website services. Visual: a confusing bio link becomes a tiny side quest, then the site gets neatly organized. Keep Danger.Labs competent. Maximum 23 spoken words.';
    const script = cleanScriptReply(buildOfflineCowriterReply(prompt));
    expect(script).toContain('Danger.Labs');
    expect(script.toLowerCase()).toContain('side quest');
    expect(script.toLowerCase()).not.toMatch(/buyers|saves double|results in five seconds/);
    expect(script.toLowerCase()).not.toContain('maximum 23 spoken words');
    expect(spokenWords(script)).toBeLessThanOrEqual(23);
    expect(auditScriptReply(script, extractScriptSubject(prompt), prompt)).toEqual([]);
  });

  it('uses the user topic when a backend returns an unrelated draft', async () => {
    vi.stubGlobal('fetch', vi.fn(async (input: RequestInfo | URL) => {
      const reply = String(input).endsWith('/chat/log') ? '{}' : JSON.stringify({ reply: 'Waiter says enjoy—I say you too. Humanity is buffering.' });
      return new Response(reply, { status: 200 });
    }));
    const config: EngineConfig = { theme: 'studio', sourceMode: 'backend', apiKey: '', model: '', backendUrl: 'https://example.test' };
    const reply = await generateChatReply(config, [{
      id: 'danger', role: 'user', content: 'Write a funny 10-second ad for Danger.Labs social media and website services. Visual: a confusing bio link becomes a tiny side quest, then the site gets neatly organized. Maximum 23 spoken words.', createdAt: 1,
    }]);
    expect(reply.toLowerCase()).toContain('side quest');
    expect(reply.toLowerCase()).not.toContain('waiter');
    expect(reply.toLowerCase()).not.toMatch(/buyers|saves double|results in five seconds/);
    expect(spokenWords(reply)).toBeLessThanOrEqual(23);
  });

  it('keeps generic product ads free of invented performance metrics', () => {
    const prompt = 'Write a funny 10-second ad for GlowDrop Vitamin-C Serum.';
    const script = cleanScriptReply(buildOfflineCowriterReply(prompt));
    expect(script.toLowerCase()).toContain('glowdrop');
    expect(script.toLowerCase()).not.toMatch(/doubled|tripled|buyers|results in five seconds/);
    expect(spokenWords(script)).toBeLessThanOrEqual(23);
    expect(auditScriptReply(script, extractScriptSubject(prompt), prompt)).toEqual([]);
  });

  it('adds a beep marker when the prompt requests censorship of a swear', () => {
    const prompt = 'Write a funny 10-second office script where an employee blurts out the f-word at a frozen laptop. Bleep the swear word with [BEEP], keep it under 23 spoken words.';
    const script = cleanScriptReply(buildOfflineCowriterReply(prompt));
    expect(script).toContain('[BEEP]');
    expect(script).toMatch(/sfx:.*beep/i);
    expect(script.toLowerCase()).toContain('laptop');
    expect(spokenWords(script)).toBeLessThanOrEqual(23);
    expect(auditScriptReply(script, extractScriptSubject(prompt), prompt)).toEqual([]);
  });

  it('rejects invented performance claims in marketing scripts', () => {
    const claim = 'title: "Danger Labs"\nstyle: "low-poly"\nscenes:\n  - shot: 1\n    location: "website"\n    speaker: "A"\n    to: "B"\n    spoken: "We doubled sales overnight, yaar."';
    expect(auditScriptReply(claim, 'Danger.Labs website services', 'Write an ad for Danger.Labs website services.'))
      .toContain('unsupported marketing claim');
  });

  it('rejects echoed instructions in script metadata', () => {
    const echoed = 'title: "Lift Bill — maximum 23 spoken words"\nstyle: "low-poly"\nscenes:\n  - shot: 1\n    location: "lift"\n    speaker: "A"\n    to: "B"\n    spoken: "The lift bill is late, yaar."';
    expect(auditScriptReply(echoed, 'lift bill', 'Write a 10s script about lift bill; maximum 23 spoken words.'))
      .toContain('prompt instructions leaked into output');
  });
});
