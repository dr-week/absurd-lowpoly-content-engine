export interface SlangDictionaryEntry {
  term: string;
  category: 'slang' | 'hinglish' | 'creator' | 'dialog';
  meaning: string;
  exampleDialog: string;
  bestBeat: 'hook' | 'escalation' | 'payoff';
}

export const SLANG_DICTIONARY: SlangDictionaryEntry[] = [
  { term: 'Delulu', category: 'slang', meaning: 'Playfully delusional confidence despite obvious reality.', exampleDialog: 'Being this delulu should honestly require a license.', bestBeat: 'payoff' },
  { term: 'Cooked', category: 'slang', meaning: 'Completely doomed, exhausted, or caught in an impossible spot.', exampleDialog: 'One glance at the timer—we are officially cooked.', bestBeat: 'escalation' },
  { term: 'Let Him Cook', category: 'dialog', meaning: 'Let someone execute a bold or risky idea uninterrupted.', exampleDialog: 'Wait—nobody interrupt, just let him cook.', bestBeat: 'escalation' },
  { term: 'Jugaad', category: 'hinglish', meaning: 'Clever, improvised hack or workaround using minimal resources.', exampleDialog: 'Held the entire launch together with pure tape and jugaad.', bestBeat: 'payoff' },
  { term: 'Kalesh', category: 'hinglish', meaning: 'Sudden dramatic argument, household chaos, or petty conflict.', exampleDialog: 'One innocent comment started full-scale kalesh at 11 PM.', bestBeat: 'escalation' },
  { term: 'Bhasad', category: 'hinglish', meaning: 'Total confusion, messy crowd chaos, or disorganized panic.', exampleDialog: 'Two seconds after opening gates, pure bhasad broke out.', bestBeat: 'escalation' },
  { term: 'Scene Sort Hai', category: 'hinglish', meaning: 'Everything is handled, under control, or smoothly arranged.', exampleDialog: 'Relax bhai, scene sort hai—mostly.', bestBeat: 'payoff' },
  { term: 'Paisa Vasool', category: 'hinglish', meaning: 'Completely worth every rupee spent; high value.', exampleDialog: 'Ten seconds of pure chaos—total paisa vasool.', bestBeat: 'payoff' },
  { term: 'Rent Free', category: 'slang', meaning: 'An idea or awkward memory stuck in your head nonstop.', exampleDialog: "That 'you too' reply still lives rent free at 3 AM.", bestBeat: 'payoff' },
  { term: 'Rage Bait', category: 'creator', meaning: 'A polarizing hot take designed to trigger debate in comments.', exampleDialog: 'Hot take: most reels fail in the first two seconds.', bestBeat: 'hook' },
  { term: 'Open Loop', category: 'creator', meaning: 'An unresolved question or premise that keeps viewers watching.', exampleDialog: 'Wait—why did nobody notice the real mistake here?', bestBeat: 'hook' },
  { term: 'No Cap', category: 'slang', meaning: 'No lie; stating something genuinely without exaggeration.', exampleDialog: 'No cap, that single line doubled our watch time.', bestBeat: 'payoff' },
  { term: 'Lowkey', category: 'slang', meaning: 'Quietly, subtly, or secretly true.', exampleDialog: 'Lowkey everyone checks the fridge twice hoping food spawned.', bestBeat: 'escalation' },
  { term: 'Touch Grass', category: 'slang', meaning: 'Step outside and disconnect from screens or online drama.', exampleDialog: "Fourteen minutes editing 'haha okay'—go touch grass.", bestBeat: 'payoff' },
];

export function lookupSlang(term: string): SlangDictionaryEntry | undefined {
  const target = term.trim().toLowerCase();
  return SLANG_DICTIONARY.find((e) => e.term.toLowerCase() === target);
}

export function searchSlangDictionary(query = '', category?: SlangDictionaryEntry['category']): SlangDictionaryEntry[] {
  const q = query.trim().toLowerCase();
  return SLANG_DICTIONARY.filter((e) => {
    if (category && e.category !== category) return false;
    if (!q) return true;
    return (
      e.term.toLowerCase().includes(q) ||
      e.meaning.toLowerCase().includes(q) ||
      e.exampleDialog.toLowerCase().includes(q)
    );
  });
}
