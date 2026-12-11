import { afterEach, describe, expect, it, vi } from 'vitest';
import { getDropupSuggestions, pickRandomTopic } from '../src/engine/chat/chat_suggestions.ts';

describe('chat_suggestions (Dice & Google-style Drop-Up)', () => {
  afterEach(() => vi.restoreAllMocks());

  it('pickRandomTopic returns varied structured prompts and avoids immediate repeats', () => {
    const first = pickRandomTopic();
    expect(first.length).toBeGreaterThan(10);
    const second = pickRandomTopic(first);
    expect(second).not.toBe(first);
    for (const prompt of [first, second]) {
      expect(prompt).toMatch(/10-second script/);
      expect(prompt).toMatch(/Maximum 23 spoken words/);
      expect(prompt).toMatch(/visuals stay silent/);
      expect(prompt).not.toMatch(/Use this random topic only|Market a product only/);
    }
  });

  it('samples varied topic premises without repeats and keeps the 10-second default', () => {
    const recent = new Map<string, string>();
    vi.stubGlobal('sessionStorage', {
      getItem: (key: string) => recent.get(key) ?? null,
      setItem: (key: string, value: string) => recent.set(key, value),
    });
    const draws = Array.from({ length: 8 }, (_, index) => (index + 0.1) / 24)
      .flatMap((value) => [value, 0.2, 0.3]);
    vi.spyOn(Math, 'random').mockImplementation(() => draws.shift() ?? 0);
    const prompts = Array.from({ length: 8 }, () => pickRandomTopic());
    expect(new Set(prompts).size).toBe(8);
    expect(prompts.every((prompt) => /10-second script/.test(prompt))).toBe(true);
    expect(prompts.every((prompt) => /One setup, one clear visual gag, one punchline/.test(prompt))).toBe(true);
  });

  it('getDropupSuggestions adapts to slash commands, partial niches, missing duration, and missing style', () => {
    const slash = getDropupSuggestions('/h');
    expect(slash.some((s) => s.insertText === '/hinglish')).toBe(true);

    const car = getDropupSuggestions('car', 0);
    expect(car.length).toBeGreaterThan(0);
    expect(car.some((s) => s.insertText.toLowerCase().includes('car'))).toBe(true);
    expect(getDropupSuggestions('coffee', 0).some((s) => /\b(?:12|15|18|20|24|30)s\b/i.test(s.insertText))).toBe(false);

    const withDur = getDropupSuggestions('chai stall 20s', 0);
    expect(withDur.some((s) => /split in \d+ parts|divided in \d+ parts/i.test(s.insertText))).toBe(true);

    const v0 = getDropupSuggestions('my custom brand', 0).map((s) => s.insertText);
    const v1 = getDropupSuggestions('my custom brand', 1).map((s) => s.insertText);
    expect(v0).not.toEqual(v1);
  });
});
