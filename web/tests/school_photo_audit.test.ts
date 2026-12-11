import { describe, expect, it } from 'vitest';
import { auditScriptReply } from '../src/engine/chat/script_laws';

describe('school photo day audit', () => {
  it('passes a school photo day script', () => {
    const script = [
      'cast:',
      '  - name: "Ken"',
      '    look: "young man, black jacket, red backpack, verbal tic: hmm"',
      '  - name: "Maya"',
      '    look: "young woman, school uniform, blonde hair, verbal tic: okay"',
      'scenes:',
      '  - shot: 1',
      '    location: "school photo day backdrop, camera tripod"',
      '    left: "Ken"',
      '    right: "Maya"',
      '    speaker: "Ken"',
      '    to: "Maya"',
      '    sfx: "camera shutter"',
      '    spoken: "Say cheese, Maya, yaar!"',
      '  - shot: 2',
      '    location: "school photo day backdrop, camera tripod"',
      '    left: "Ken"',
      '    right: "Maya"',
      '    speaker: "Maya"',
      '    to: "Ken"',
      '    sfx: "camera shutter"',
      '    spoken: "Everyone reset!"',
    ].join('\n');
    
    const issues = auditScriptReply(script, 'school photo day starts when one person blinks and the whole class resets');
    console.log('Issues:', issues);
    expect(issues).toEqual([]);
  });
});