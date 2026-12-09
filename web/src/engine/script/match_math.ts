export interface PacingMetrics {
  wordCount: number;
  targetWords: number;
  wordsPerBeat: number;
  targetSeconds: number;
  estimatedSeconds: number;
  deltaSeconds: number;
  pacingRatio: number;
  fitStatus: 'under' | 'optimal' | 'over';
}

function tokens(text: string): string[] {
  return text.toLowerCase().match(/[a-z0-9']+/g) ?? [];
}

function stem(tok: string): string {
  if (tok.length > 4 && (tok.endsWith('ing') || tok.endsWith('ies'))) return tok.slice(0, -3);
  if (tok.length > 3 && (tok.endsWith('es') || tok.endsWith('ed'))) return tok.slice(0, -2);
  if (tok.length > 3 && tok.endsWith('s')) return tok.slice(0, -1);
  return tok;
}

export function fuzzyMatchScore(query: string, target: string): number {
  const qToks = new Set(tokens(query).map(stem));
  const tToks = new Set(tokens(target).map(stem));
  if (!qToks.size || !tToks.size) return 0;
  let inter = 0;
  for (const t of qToks) if (tToks.has(t)) inter++;
  const tokOverlap = inter / Math.min(qToks.size, tToks.size);

  const qClean = query.toLowerCase().trim().replace(/\s+/g, ' ');
  const tClean = target.toLowerCase().trim().replace(/\s+/g, ' ');
  const bigrams = (s: string): Set<string> => {
    const out = new Set<string>();
    for (let i = 0; i < s.length - 1; i++) out.add(s.slice(i, i + 2));
    return out;
  };
  const qBi = bigrams(qClean);
  const tBi = bigrams(tClean);
  let biInter = 0;
  for (const b of qBi) if (tBi.has(b)) biInter++;
  const biSim = qBi.size && tBi.size ? biInter / (qBi.size + tBi.size - biInter) : 0;
  const substrBonus = qClean.includes(tClean) || tClean.includes(qClean) ? 0.2 : 0;
  return Number(Math.min(1, 0.65 * tokOverlap + 0.25 * biSim + substrBonus).toFixed(3));
}

export function calculatePacingMetrics(
  textOrWords: string | number,
  targetSeconds = 10,
  beatCount = 4,
  wordsPerSec = 2.3,
): PacingMetrics {
  const wordCount = typeof textOrWords === 'number' ? textOrWords : tokens(textOrWords).length;
  const targetSec = Math.max(3, Math.min(180, targetSeconds));
  const beats = Math.max(1, Math.min(12, beatCount));
  const targetWords = Math.max(4, Math.round(targetSec * wordsPerSec));
  const estimatedSeconds = Number((wordCount / wordsPerSec).toFixed(1));
  const pacingRatio = Number((wordCount / Math.max(1, targetWords)).toFixed(2));
  const fitStatus = pacingRatio >= 0.75 && pacingRatio <= 1.15 ? 'optimal' : pacingRatio < 0.75 ? 'under' : 'over';
  return {
    wordCount,
    targetWords,
    wordsPerBeat: Number((targetWords / beats).toFixed(1)),
    targetSeconds: targetSec,
    estimatedSeconds,
    deltaSeconds: Number((estimatedSeconds - targetSec).toFixed(1)),
    pacingRatio,
    fitStatus,
  };
}
