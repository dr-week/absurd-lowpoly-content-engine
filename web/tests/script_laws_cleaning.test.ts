import { describe, expect, it } from 'vitest';
import { GOOD } from './fixtures/script_laws_fixture';
import { cleanScriptReply, cleanSpokenLine, stripMarks, spokenBudgetLine } from '../src/engine/chat/script_laws';

describe('spoken line cleaning', () => {
  it('uses a 10-second default budget and honors explicit durations', () => {
    expect(spokenBudgetLine()).toContain('maximum 23 words for 10 seconds');
    expect(spokenBudgetLine('write a 15s script')).toContain('maximum 34 words for 15 seconds');
    expect(spokenBudgetLine('write a 20-second script')).toContain('maximum 46 words for 20 seconds');
  });

  it('removes brackets, cue words and field labels', () => {
    const out = cleanSpokenLine('spoken: [whispering] Bro, the lift bill is late, unhurried pace');
    expect(out).toBe('Bro, the lift bill is late,');
  });

  it('masks profanity with an explicit beep marker', () => {
    expect(cleanSpokenLine('Damn, this shit is late.')).toBe('[BEEP], this [BEEP] is late.');
  });

  it('adds a brief beep cue when profanity is censored in a script', () => {
    const reply = cleanScriptReply(GOOD.replace('one click', 'one click').replace('Bro, the lift bill is late again, yaar.', 'Damn, the lift bill is late again, yaar.'));
    expect(reply).toContain('[BEEP]');
    expect(reply).toMatch(/sfx:.*beep/i);
  });

  it('removes the section marks around a value', () => {
    expect(stripMarks('(Matlab, power cut, bhai.)')).toBe('Matlab, power cut, bhai.');
    expect(stripMarks('{Rinku}')).toBe('Rinku');
    expect(stripMarks('[wedding lawn | stage corner, 11 PM]')).toBe('wedding lawn | stage corner, 11 PM');
    expect(stripMarks('plain line')).toBe('plain line');
  });

  it('removes marks from metadata keys the model over-marks', () => {
    const out = cleanScriptReply('title: "{Exact Change}"\nstyle: "[bold vector]"');
    expect(out).toContain('title: "Exact Change"');
    expect(out).toContain('style: "bold vector"');
  });

  it('removes every timing field, so only shot numbers carry order', () => {
    const out = cleanScriptReply('duration: "12s"\ntime: "0-3s"\nscenes:\n  - shot: 1\n    spoken: "Bas, chalo."');
    expect(out).not.toContain('duration');
    expect(out).not.toContain('time:');
    expect(out).toContain('shot: 1');
  });

  it('keeps the (say) mark when it wraps the whole spoken value', () => {
    const out = cleanScriptReply('scenes:\n  - spoken: "(Bro, bill late again, yaar.)"');
    expect(out).toContain('spoken: "(Bro, bill late again, yaar.)"');
  });

  it('strips field labels from cast look lines', () => {
    const out = cleanScriptReply('cast:\n  - name: "Golu"\n    look: "24, denim jacket, fixed prop: earphones, verbal tic: repeats words"');
    expect(out).toContain('look: "24, denim jacket, earphones, repeats words"');
    const bare = cleanScriptReply('cast:\n  - name: "Rinku"\n    look: "34, teal saree, fixed jhola bag, says matlab"');
    expect(bare).toContain('look: "34, teal saree, jhola bag, says matlab"');
  });

  it('cleans spoken values inside a YAML reply, including list items', () => {
    const out = cleanScriptReply('scenes:\n  - spoken: "[SFX: door slam] Chalo, nikalte hain."');
    expect(out).toContain('"Chalo, nikalte hain."');
    expect(out).not.toContain('SFX');
  });
});\n