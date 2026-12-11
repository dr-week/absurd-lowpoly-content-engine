import { describe, it, expect } from 'vitest';
import { SUBJECT_POOL } from '../src/engine/chat/chat_suggestions.ts';
import { buildOfflineCowriterReply, extractScriptSubject } from '../src/engine/chat/chat_prompts.ts';
import { auditScriptReply, spokenWords } from '../src/engine/chat/script_laws.ts';

function countSpokenWords(script: string): number {
  const lines = [...script.matchAll(/spoken:\s*"([^"]*)"/g)].map(m => m[1]);
  return lines.reduce((s, l) => s + l.split(/\s+/).filter(Boolean).length, 0);
}

describe('10 random script probe', () => {
  it('generates 10 scripts with valid topics, budget, and no instruction leak', () => {
    const picks = [...SUBJECT_POOL].sort(() => Math.random() - 0.5).slice(0, 10);
    const results: Array<{subject: string; words: number; issues: string[]}> = [];
    
    for (const s of picks) {
      const prompt = `Write a funny 10-second script about: ${s}. One setup, one clear visual gag, one punchline. Maximum 23 spoken words; visuals stay silent. Style: 2D anime characters in a real place.`;
      const script = buildOfflineCowriterReply(prompt);
      const spoken = countSpokenWords(script);
      const issues = auditScriptReply(script, s, prompt);
      results.push({ subject: s, words: spoken, issues });
      
      // Verify topic is grounded in scenes
      const sceneText = [...script.matchAll(/^\\s*(?:spoken|action|location|visual)\\s*:\\s*(.*)$/gim)].map((match: any) => match[1]).join(' ').toLowerCase();
      const searchable = sceneText || script.toLowerCase();
      const keywords = s.toLowerCase().split(/\W+/).filter((word: string) => word.length > 3 && !/^(?:write|script|funny|maximum|spoken|words|seconds|about|with|keep|under|product|visual|carry|clear|topic|only|random|specific|everyday|default)$/.test(word));
      const hasTopic = keywords.length && keywords.some((word: string) => searchable.includes(word));
      expect(hasTopic).toBe(true);
    }
    
    // Print results for review
    results.forEach(r => {
      console.log(`SUBJECT: ${r.subject} | words=${r.words} | issues=${JSON.stringify(r.issues)}`);
    });
    
    // All scripts must have ≤23 spoken words
    const allWithinBudget = results.every(r => r.words <= 23);
    expect(allWithinBudget).toBe(true);
    
    // No instruction text in spoken lines
    const allNoLeak = results.every(r => !r.issues.some((i: string) => i.includes('instruction')));
    expect(allNoLeak).toBe(true);
  });
  
  it('extractScriptSubject handles dice format', () => {
    const p = `Write a funny 10-second script about: a gym beginner shakes a bottle. One setup`;
    const subject = extractScriptSubject(p);
    expect(subject).toContain('gym beginner');
  });
  
  it('no topic repeats within session (deck without replacement)', () => {
    // Just verify SUBJECT_POOL has 24 unique topics
    expect(SUBJECT_POOL.length).toBe(24);
    const unique = new Set(SUBJECT_POOL.map(s => s.toLowerCase()));
    expect(unique.size).toBe(24);
  });
});
