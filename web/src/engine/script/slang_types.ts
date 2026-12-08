export interface SlangDictionaryEntry {
  term: string;
  category: 'slang' | 'hinglish' | 'creator' | 'dialog';
  meaning: string;
  exampleDialog: string;
  bestBeat: 'hook' | 'escalation' | 'payoff';
}
