const CONTRACTIONS: Array<[RegExp, string]> = [
  [/\bThat is\b/g, "That's"],
  [/\bthat is\b/g, "that's"],
  [/\bIt is\b/g, "It's"],
  [/\bit is\b/g, "it's"],
  [/\bDo not\b/g, "Don't"],
  [/\bdo not\b/g, "don't"],
  [/\bYou are\b/g, "You're"],
  [/\byou are\b/g, "you're"],
  [/\bCannot\b/g, "Can't"],
  [/\bcannot\b/g, "can't"],
  [/\bIn order to\b/g, 'To'],
  [/\bin order to\b/g, 'to'],
  [/\bDue to the fact that\b/g, 'Because'],
  [/\bdue to the fact that\b/g, 'because'],
];

export function polishSentence(text: string): string {
  let s = (text ?? '').replace(/\s+/g, ' ').trim();
  if (!s) return '';
  for (const [pat, repl] of CONTRACTIONS) {
    s = s.replace(pat, repl);
  }
  s = s.replace(/\s*—\s*/g, '—');
  s = s.replace(/\s+([,.!?])/g, '$1');
  s = s.replace(/([.!?]){2,}/g, '$1');
  s = s.replace(/—\./g, '.');
  s = s[0].toUpperCase() + s.slice(1);
  if (!/[.!?]$/.test(s)) {
    s = `${s.replace(/[,;:\-—]+$/, '')}.`;
  }
  return s;
}

export function polishBeatSequence(lines: string[]): string[] {
  const polished = lines.map((line) => polishSentence(line));
  let prevFirst = '';
  const bridges = ['Meanwhile, ', 'Plus, ', 'Still, '];
  let bridgeIdx = 0;

  for (let i = 0; i < polished.length; i += 1) {
    const words = polished[i].split(/\s+/).filter(Boolean);
    const first = words[0]?.toLowerCase().replace(/[.,!?—]+$/, '') ?? '';
    if (
      i > 0 &&
      first &&
      first === prevFirst &&
      words.length >= 4 &&
      !['why', 'how', 'what', 'wait', 'stop'].includes(first)
    ) {
      const lowered = polished[i][0].toLowerCase() + polished[i].slice(1);
      polished[i] = `${bridges[bridgeIdx % bridges.length]}${lowered}`;
      bridgeIdx += 1;
    }
    const nextWords = polished[i].split(/\s+/).filter(Boolean);
    prevFirst = nextWords[0]?.toLowerCase().replace(/[.,!?—]+$/, '') ?? '';
  }
  return polished;
}
