import { describe, expect, it } from 'vitest';
import { buildChatSystemPrompt, buildOfflineCowriterReply } from '../src/engine/chat/chat_prompts';
import { SCRIPT_BANS, SCRIPT_LAWS, SECTION_MARKS } from '../src/engine/chat/script_laws';
import { renderVideoText } from '../src/engine/prompt_renderer';
import { getKnowledgeDB } from '../src/engine/knowledge_db';

describe('chat prompt and offline draft', () => {
  it('puts the script laws, a named cast, three locations and a style into the system prompt', () => {
    const prompt = buildChatSystemPrompt(undefined, 'a wedding DJ fights a power cut');
    expect(prompt).toContain(SCRIPT_LAWS);
    expect(prompt).toContain(SCRIPT_BANS);
    expect(prompt).toContain('LOCKED CAST:');
    expect(prompt).toContain('LOCKED PLACE: wedding lawn');
    expect(prompt).toContain('LOCKED LOOK:');
    expect(prompt).toMatch(/real 4K street footage/);
    expect(prompt).toContain(SECTION_MARKS);
    expect(prompt).toContain('speaker:');
    expect(prompt).toContain('to:');
    expect(prompt).toContain('COMEDY CRAFT:');
    expect(prompt).toContain('recognizable human inconvenience');
  });

  it('offline draft carries named cast, location, speaker and addressee', () => {
    const reply = buildOfflineCowriterReply('Write a 10s script about a lift bill');
    expect(reply).toMatch(/cast:/);
    expect(reply).toMatch(/speaker: "/);
    expect(reply).toMatch(/to: "/);
    expect(reply).toMatch(/location: "/);
  });
});

describe('comedy reference knowledge', () => {
  it('indexes distilled, original mechanics for comedy, marketing, and visual direction', () => {
    const db = getKnowledgeDB();
    expect(db.search('visual punchline', 'mechanic')[0]?.id).toBe('mechanic_visual_punchline');
    expect(db.search('truthful product marketing', 'mechanic')[0]?.id).toBe('mechanic_brand_stunt_truth');
    expect(db.search('clean typography contrast', 'mechanic')[0]?.id).toBe('mechanic_visual_contrast');
  });
});

describe('video prompt speakers', () => {
  it('uses the named cast instead of PROTAGONIST and COUNTERPART', () => {
    const prompt = renderVideoText(
      [
        { shot: 1, visual: 'wide shot', sfx: 'click', hindi: 'Bro, bill late hai.' },
        { shot: 2, visual: 'counter shot', sfx: 'tap', hindi: 'Rule same hai, yaar.' },
        { shot: 3, visual: 'close up', sfx: 'hum', hindi: 'Board dekho.' },
        { shot: 4, visual: 'reaction', sfx: 'hum', hindi: 'Silence.' },
        { shot: 5, visual: 'exit', sfx: 'cut', hindi: 'Sorry bhai, khula rakho.' },
      ],
      undefined,
      'claymation-stopmo',
      1,
      undefined,
      { lead: 'Pappu', npc: 'Sharmaji' },
    );
    expect(prompt).toContain('Speaker [Pappu');
    expect(prompt).toContain('Speaker [Sharmaji');
    expect(prompt).not.toContain('PROTAGONIST');
    expect(prompt).not.toContain('COUNTERPART');
  });
});
