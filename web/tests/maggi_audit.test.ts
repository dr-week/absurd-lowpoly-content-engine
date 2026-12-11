import { describe, expect, it } from 'vitest';
import { auditScriptReply } from '../src/engine/chat/script_laws';

describe('hostel Maggi audit', () => {
  it('passes a hostel Maggi queue script', () => {
    const script = [
      'cast:',
      '  - name: "Rahul"',
      '    look: "young man, white t-shirt, steel plate, verbal tic: hmm"',
      '  - name: "Soo"',
      '    look: "young woman, hoodie, wooden chopsticks, verbal tic: okay"',
      'scenes:',
      '  - shot: 1',
      '    location: "hostel kitchen, night, Maggi stove"',
      '    left: "Rahul"',
      '    right: "Soo"',
      '    speaker: "Rahul"',
      '    to: "Soo"',
      '    sfx: "water boil"',
      '    spoken: "Last fork, yaar?"',
      '  - shot: 2',
      '    location: "hostel kitchen, night, Maggi stove"',
      '    left: "Rahul"',
      '    right: "Soo"',
      '    speaker: "Soo"',
      '    to: "Rahul"',
      '    sfx: "fork click"',
      '    spoken: "My fork!"',
    ].join('\n');
    
    const issues = auditScriptReply(script, 'hostel Maggi queue forms a committee to decide who owns the last fork');
    console.log('Issues:', issues);
    expect(issues).toEqual([]);
  });
});