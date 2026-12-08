import { CREATOR_SLANGS } from './slang_creator.ts';
import { GENZ_SLANGS } from './slang_genz.ts';
import { HINGLISH_SLANGS } from './slang_hinglish.ts';
import type { SlangDictionaryEntry } from './slang_types.ts';

export type { SlangDictionaryEntry };

export const SLANG_DICTIONARY: SlangDictionaryEntry[] = [
  ...GENZ_SLANGS,
  ...HINGLISH_SLANGS,
  ...CREATOR_SLANGS,
];

export function lookupSlang(term: string): SlangDictionaryEntry | undefined {
  const target = term.trim().toLowerCase();
  return SLANG_DICTIONARY.find((e) => e.term.toLowerCase() === target);
}

export function searchSlangDictionary(
  query = '',
  category?: SlangDictionaryEntry['category'],
): SlangDictionaryEntry[] {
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
