import { describe, expect, it } from 'vitest';
import { buildChatSystemPrompt, buildOfflineCowriterReply } from '../src/engine/chat/chat_prompts';
import { SCRIPT_BANS, SCRIPT_LAWS, SECTION_MARKS } from '../src/engine/chat/script_laws';
import { renderVideoText } from '../src/engine/prompt_renderer';
import { getKnowledgeDB } from '../src/engine/knowledge_db';
import { cycleVoiceEnsemble } from '../src/engine/dialogue_theater';
import { compileForTargetModel, TARGET_MODEL_OPTIONS } from '../src/engine/model_compiler';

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
  it('groups ordered clips and keeps exact dialogue under one speaker', () => {
    const prompt = renderVideoText(
      [
        { shot: 1, visual: 'wide shot [camera note]', sfx: 'click', hindi: 'unused', turns: [{ speaker: 'Pappu', role: 'protagonist', voice: 'dry', delivery: 'calm', hindi: 'Printer, please wake up before my salary does.' }] },
        { shot: 2, visual: 'counter shot', sfx: 'tap', hindi: 'unused', turns: [{ speaker: 'Sharmaji', role: 'npc1', voice: 'booming', delivery: 'loud', hindi: 'Rule same hai, yaar.' }] },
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
    expect(prompt).toContain('[GLOBAL]');
    expect(prompt).toContain('[STYLE]');
    expect(prompt).toContain('[CLIP 1]');
    expect(prompt).toContain('[CLIP 5]');
    expect(prompt).toContain('TITLE: HOOK');
    expect(prompt).toContain('Maximum 2 visible characters.');
    expect(prompt).toContain('TIME: 0-2 seconds.');
    expect(prompt).toContain('TIME: 8-10 seconds.');
    expect(prompt).toContain('TRANSITION: Direct cut to CLIP 2');
    expect(prompt).toContain('Printer, please wake up before my salary does.');
    expect(prompt).not.toContain('[camera note]');
    expect(prompt).not.toContain('Sharmaji says:');
    expect(prompt).not.toContain('booming');
    expect(prompt.match(/^\[DIALOGUE\]$/gm)).toHaveLength(3);
    expect(prompt.match(/^DIALOGUE: Pappu says:/gm)).toHaveLength(3);
    expect(prompt).toContain('DIALOGUE STATUS: Silent; SFX only.');
    expect(prompt).not.toContain('"Printer, please wake up before my salary does."');
  });

  it('keeps one speaker and exact dialogue through voice remix; strips audio for visual-only targets', () => {
    const videoPrompt = renderVideoText([
      { shot: 1, visual: 'desk wide', sfx: 'click', hindi: 'A longer exact sentence stays unchanged, please.' },
      { shot: 2, visual: 'printer closeup', sfx: 'tap', hindi: 'Still the same speaker.' },
      { shot: 3, visual: 'paper slides', sfx: 'scrape', hindi: 'silent' },
      { shot: 4, visual: 'screen blinks', sfx: 'beep', hindi: 'silent' },
      { shot: 5, visual: 'cut to black', sfx: 'thump', hindi: 'That was the whole plan.' },
    ], undefined, 'ps1-1998', 0);
    const prompts = { topicId: 't1', topicTitle: 'Printer', angle: '', brand: '', storyboardPrompt: '', videoPrompt, generatedAt: '' };
    const remixed = cycleVoiceEnsemble(prompts, 2).prompts.videoPrompt;
    const spokenLines = [...remixed.matchAll(/^DIALOGUE: (.+?) says: (.+)$/gm)];
    expect(new Set(spokenLines.map((match) => match[1])).size).toBe(1);
    expect(spokenLines[0]?.[2]).toBe('A longer exact sentence stays unchanged, please.');
    expect(spokenLines).toHaveLength(3);
    expect(compileForTargetModel({ ...prompts, videoPrompt: remixed }, 'sora-2').videoOutput).not.toMatch(/DIALOGUE|SFX:|AUDIO CONTROL|\[VOICE\]/);
    expect(TARGET_MODEL_OPTIONS.find((target) => target.id === 'veo-3-flow')?.label).toContain('Grok Imagine + Flow Omni');
  });
});
