import { describe, expect, it } from 'vitest';
import { GOOD } from './fixtures/script_laws_fixture';
import { auditScriptReply, hasHindi } from '../src/engine/chat/script_laws';

describe('script audit edge cases', () => {
  it('flags leaked instruction text', () => {
    const bad = GOOD.replace('"Bro, the lift bill is late again, yaar."', '"Bro, the lift bill is late, yaar [Camera: zoom]"');
    expect(auditScriptReply(bad, 'lift bill')).toContain('instruction text in script');
  });

  it('flags unnecessary camera jargon', () => {
    const jargon = GOOD.replace('camera:', 'camera:').replace('location: "society lift lobby, 8 AM, tubelight"', 'location: "society lift lobby, 8 AM, tubelight"\n    camera: "dutch-tilt 35mm whip-pan"');
    expect(auditScriptReply(jargon, 'lift bill')).toContain('cinematography jargon');
  });

  it('flags instructions echoed into dialogue and speech over the requested budget', () => {
    const echoed = GOOD.replace('Bro, the lift bill is late again, yaar.', 'Product must look competent; visual gag carries the joke.');
    expect(auditScriptReply(echoed, 'write a 10s script about lift bill')).toContain('instruction text in spoken line');
    const tooLong = GOOD.replace('Late bill means lift walks. Simple.', 'Late bill means lift walks, everyone waits, then the guard brings a chair and starts charging rent.');
    expect(auditScriptReply(tooLong, 'write a 10s script about lift bill')).toContain('10-second spoken budget exceeded');
  });

  it('flags a thinking dump that has no spoken lines', () => {
    const dump = 'Need comply conflicting laws. 5 scenes locked corners. First beat prop. Spoken lines total <=24 words.';
    expect(auditScriptReply(dump, 'bank coins')).toContain('no YAML script block');
  });

  it('flags missing speaker and addressee labels', () => {
    const bad = GOOD.replace(/\n    speaker: "[^"]+"/g, '').replace(/\n    to: "[^"]+"/g, '');
    const out = auditScriptReply(bad, 'lift bill');
    expect(out).toContain('no speaker label per scene');
    expect(out).toContain('no addressee label per scene');
  });

  it('flags a script with no Hindi words', () => {
    const bad = GOOD.replace(', yaar', '').replace('Late bill means lift walks. Simple.', 'The bill is late again.');
    expect(auditScriptReply(bad, 'lift bill')).toContain('no Hindi words (needs a light mix)');
  });

  it('flags too much Hindi', () => {
    const bad = GOOD.replace(
      'Bro, the lift bill is late again, yaar.',
      'Bhai sahab, lift ka bill bahut late hai, phir kya karein.',
    ).replace('Late bill means lift walks. Simple.', 'Ab main kya karun bolo.');
    expect(auditScriptReply(bad, 'lift bill')).toContain('too much Hindi (keep it under 20%)');
  });

  it('flags Urdu words and long lines', () => {
    const bad = GOOD.replace('"Late bill means lift walks. Simple."', '"Zindagi mein sab kuch chalta hai bhai, tension mat le yaar please."');
    const out = auditScriptReply(bad, 'lift bill');
    expect(out).toContain('Urdu word in script');
    expect(out).toContain('spoken line too long');
  });

  it('flags a lost topic keyword', () => {
    expect(auditScriptReply(GOOD, 'wedding dj power cut')).toContain('topic missing from scenes');
  });

  it('detects Hindi and Hinglish', () => {
    expect(hasHindi('भाई, लिफ्ट का बिल लेट है।')).toBe(true);
    expect(hasHindi('Bro, the lift bill is late, yaar')).toBe(true);
    expect(hasHindi('The bill is late again')).toBe(false);
  });
});
