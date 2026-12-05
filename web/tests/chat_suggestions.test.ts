import { describe, expect, it } from 'vitest';
import { getDropupSuggestions, pickRandomTopic } from '../src/engine/chat/chat_suggestions.ts';

describe('chat_suggestions (Dice & Google-style Drop-Up)', () => {
  it('pickRandomTopic returns varied structured prompts and avoids immediate repeats', () => {
    const first = pickRandomTopic();
    expect(first.length).toBeGreaterThan(10);
    const second = pickRandomTopic(first);
    expect(second).not.toBe(first);
  });

  it('getDropupSuggestions adapts to slash commands, partial niches, missing duration, and missing style', () => {
    const slash = getDropupSuggestions('/h');
    expect(slash.some((s) => s.insertText === '/hinglish')).toBe(true);

    const car = getDropupSuggestions('car', 0);
    expect(car.length).toBeGreaterThan(0);
    expect(car.some((s) => s.insertText.toLowerCase().includes('car'))).toBe(true);

    const withDur = getDropupSuggestions('chai stall 20s', 0);
    expect(withDur.some((s) => /split in \d+ parts|divided in \d+ parts/i.test(s.insertText))).toBe(true);

    const v0 = getDropupSuggestions('my custom brand', 0).map((s) => s.insertText);
    const v1 = getDropupSuggestions('my custom brand', 1).map((s) => s.insertText);
    expect(v0).not.toEqual(v1);
  });
});
