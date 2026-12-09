const FILLER_TIGHTENERS: Array<[RegExp, string]> = [
  [/\bcompletely\s+/gi, ''],
  [/\bactually\s+/gi, ''],
  [/\bsuddenly\s+/gi, ''],
  [/\busually\s+/gi, ''],
  [/\bquietly\s+/gi, ''],
  [/\bevery\s+single\s+/gi, 'every '],
  [/\bevery\s+time\s+you\s+/gi, 'when you '],
  [/\bright\s+away\b/gi, 'fast'],
  [/\bthat\s+is\s+why\b/gi, 'so'],
  [/\bthat's\s+why\b/gi, 'so'],
];

const PREMATURE_CTA_RE = /\b(save this|share this|follow for|send this|bookmark this)\b/i;

export function tightenWordplay(line: string): string {
  let s = line ?? '';
  for (const [pat, repl] of FILLER_TIGHTENERS) {
    s = s.replace(pat, repl);
  }
  s = s.replace(/\s+/g, ' ').replace(/\s+([,.!?])/g, '$1').trim();
  return s ? s[0].toUpperCase() + s.slice(1) : '';
}

export function fitBeatsToDuration(beats: string[], targetSec = 10): string[] {
  const budget = Math.max(8, Math.round(targetSec * 2.3));
  const out = beats.map((b) => b.trim());
  const countAll = () => out.reduce((acc, b) => acc + b.split(/\s+/).filter(Boolean).length, 0);
  if (countAll() <= budget) return out;

  for (let i = 0; i < out.length; i += 1) {
    out[i] = tightenWordplay(out[i]);
    if (countAll() <= budget) return out;
  }
  for (let i = 1; i < Math.max(1, out.length - 1); i += 1) {
    if (out[i].includes('—')) {
      const head = out[i].split('—')[0].trim();
      if (head.split(/\s+/).length >= 4) {
        out[i] = `${head.replace(/[.,;:\-]+$/, '')}.`;
      }
    }
    if (countAll() <= budget) return out;
  }
  return out;
}

export function checkEndingStructure(beats: string[]): {
  hasPrematureEnding: boolean;
  hasCleanClosure: boolean;
} {
  if (beats.length === 0) return { hasPrematureEnding: false, hasCleanClosure: false };
  const hasPrematureEnding = beats.slice(0, -1).some((b) => PREMATURE_CTA_RE.test(b));
  const last = beats[beats.length - 1].trim();
  const hasCleanClosure = Boolean(last) && !last.endsWith('?') && last.split(/\s+/).length >= 3;
  return { hasPrematureEnding, hasCleanClosure };
}
