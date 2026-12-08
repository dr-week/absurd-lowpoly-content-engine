import type { SlangDictionaryEntry } from './slang_types.ts';

export const CREATOR_SLANGS: SlangDictionaryEntry[] = [
  { term: 'Rage Bait', category: 'creator', meaning: 'A polarizing hot take designed to trigger debate in comments.', exampleDialog: 'Hot take: most reels fail in the first two seconds.', bestBeat: 'hook' },
  { term: 'Open Loop', category: 'creator', meaning: 'An unresolved question or premise that keeps viewers watching.', exampleDialog: 'Wait—why did nobody notice the real mistake here?', bestBeat: 'hook' },
  { term: 'Pattern Interrupt', category: 'creator', meaning: 'A sudden visual or verbal shift in the first 2s that breaks scroll autopilot.', exampleDialog: 'Freeze the frame in second one—instant pattern interrupt.', bestBeat: 'hook' },
  { term: 'Retention Cliff', category: 'creator', meaning: 'The exact timestamp where most viewers swipe away.', exampleDialog: 'Your slow logo created a massive retention cliff at 0:02.', bestBeat: 'escalation' },
  { term: 'Loop Closure', category: 'creator', meaning: 'Answering the opening question in the final 3 seconds to reward watch time.', exampleDialog: 'Delay the answer until second eight for clean loop closure.', bestBeat: 'payoff' },
  { term: 'Let Him Cook', category: 'dialog', meaning: 'Let someone execute a bold or risky idea uninterrupted.', exampleDialog: 'Wait—nobody interrupt, just let him cook.', bestBeat: 'escalation' },
  { term: 'Callback', category: 'dialog', meaning: 'Bringing back an earlier joke or detail at the ending for a stronger laugh.', exampleDialog: 'And yes—the fridge is still empty.', bestBeat: 'payoff' },
  { term: 'POV Framing', category: 'dialog', meaning: "Second-person 'Point of View' caption putting the viewer inside the scene.", exampleDialog: "POV: You just said 'you too' to the waiter.", bestBeat: 'hook' },
];
