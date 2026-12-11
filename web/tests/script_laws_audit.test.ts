import { describe, expect, it } from 'vitest';
import { GOOD } from './fixtures/script_laws_fixture';
import { auditScriptReply, ensureScriptLook, hasHindi, pickScriptStyle, SCRIPT_LOOK_TEXT } from '../src/engine/chat/script_laws';

describe('script audit', () => {
  it('passes a labelled, English-first script', () => {
    expect(auditScriptReply(GOOD, 'write a script about a lift bill')).toEqual([]);
  });

  it('passes a marked script with {who} and (say) sections', () => {
    const marked = [
      'cast:',
      '  - name: "{Arjun}"',
      '    look: "[thin man, 29, Indian, mustard kurta, steel tiffin]"',
      '  - name: "{Vikram}"',
      '    look: "[round man, 52, Indian, safari shirt, red rubber stamp]"',
      'scenes:',
      '  - shot: "[1]"',
      '    location: "[society lift lobby, 8 AM, tubelight]"',
      '    speaker: "{Arjun}"',
      '    to: "{Vikram}"',
      '    sfx: "[one click]"',
      '    spoken: "(Bro, the lift bill is late again, yaar.)"',
      '  - shot: "[2]"',
      '    location: "[bank counter, noon, token machine]"',
      '    speaker: "{Vikram}"',
      '    to: "{Arjun}"',
      '    sfx: "[one squeak]"',
      '    spoken: "(Late bill means lift walks. Simple.)"',
    ].join('\n');
    expect(auditScriptReply(marked, 'write a script about a lift bill')).toEqual([]);
  });

  it('adds the locked look when the script has no style line', () => {
    expect(ensureScriptLook('```yaml\ntitle: "X"\n```')).toContain(SCRIPT_LOOK_TEXT);
    const kept = '```yaml\nstyle: "mine"\n```';
    expect(ensureScriptLook(kept)).toBe(kept);
    expect(auditScriptReply('```yaml\ntitle: "X"\ncast:\n  - name: "A"\n    look: "man, 30, cap"\n```', 'x')).toContain('no style line');
  });

  it('honours a 2D or 3D anime request', () => {
    expect(pickScriptStyle(0.1, '3D anime characters in a real place').id).toBe('hybrid-3d-real');
    expect(pickScriptStyle(0.1, '2D anime characters in a real place').id).toBe('hybrid-2d-real');
  });

  it('flags POV text inside a scene field', () => {
    const bad = GOOD.replace('location: "society lift lobby', 'location: "POV: society lift lobby');
    expect(auditScriptReply(bad, 'lift bill')).toContain('POV text in scene');
  });

  it('flags timing fields, missing shot numbers and a blended gender look', () => {
    const withTiming = GOOD.replace('scenes:', 'duration: "12s"\nscenes:').replace(/shot: \d/g, '');
    const out = auditScriptReply(withTiming, 'lift bill');
    expect(out).toContain('timing field in script (use shot numbers)');
    expect(out).toContain('no shot numbers');
    const blended = GOOD.replace('man, 33, British', 'androgynous figure, 33');
    expect(auditScriptReply(blended, 'lift bill')).toContain('unclear gender in cast look');
});
});
