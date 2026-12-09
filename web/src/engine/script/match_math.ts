export interface PacingMetrics {
  wordCount: number;
  targetWords: number;
  wordsPerBeat: number;
  avgWordLength: number;
  effectiveWps: number;
  targetSeconds: number;
  estimatedSeconds: number;
  deltaSeconds: number;
  pacingRatio: number;
  pacingGaussian: number;
  fitStatus: 'under' | 'optimal' | 'over';
}

const STOP = new Set(['the', 'a', 'an', 'is', 'are', 'to', 'of', 'in', 'on', 'for', 'with', 'and', 'or', 'this', 'that']);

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
  const rawQ = tokens(query);
  const rawT = tokens(target);
  const qToks = new Set((rawQ.filter((t) => !STOP.has(t)).length ? rawQ.filter((t) => !STOP.has(t)) : rawQ).map(stem));
  const tToks = new Set((rawT.filter((t) => !STOP.has(t)).length ? rawT.filter((t) => !STOP.has(t)) : rawT).map(stem));
  if (!qToks.size || !tToks.size) return 0;

  let hit = 0;
  for (const t of qToks) if (tToks.has(t)) hit += 1 + 0.15 * Math.min(6, t.length);
  const baseSet = qToks.size <= tToks.size ? qToks : tToks;
  let den = 0;
  for (const t of baseSet) den += 1 + 0.15 * Math.min(6, t.length);
  const tokSim = hit / Math.max(1e-6, den);

  const qC = query.toLowerCase().trim().replace(/\s+/g, ' ');
  const tC = target.toLowerCase().trim().replace(/\s+/g, ' ');
  const bigrams = (s: string): Set<string> => {
    const out = new Set<string>();
    for (let i = 0; i < s.length - 1; i++) out.add(s.slice(i, i + 2));
    return out;
  };
  const qBi = bigrams(qC);
  const tBi = bigrams(tC);
  let biInter = 0;
  for (const b of qBi) if (tBi.has(b)) biInter++;
  const dice = qBi.size && tBi.size ? (2 * biInter) / (qBi.size + tBi.size) : 0;
  const phraseBonus = qC.includes(tC) || tC.includes(qC) ? 0.18 : 0;
  return Number(Math.min(1, 0.65 * tokSim + 0.25 * dice + phraseBonus).toFixed(3));
}

export function calculatePacingMetrics(
  textOrWords: string | number,
  targetSeconds = 10,
  beatCount = 4,
  baseWps = 2.3,
): PacingMetrics {
  const toks = typeof textOrWords === 'number' ? [] : tokens(textOrWords);
  const wordCount = typeof textOrWords === 'number' ? textOrWords : toks.length;
  const avgWordLength = toks.length ? Number((toks.reduce((a, t) => a + t.length, 0) / toks.length).toFixed(2)) : 4.8;
  const effectiveWps = Number(Math.max(1.8, Math.min(2.6, baseWps - Math.max(0, avgWordLength - 5.2) * 0.12)).toFixed(2));
  const targetSec = Math.max(3, Math.min(180, targetSeconds));
  const beats = Math.max(1, Math.min(12, beatCount));
  const targetWords = Math.max(4, Math.round(targetSec * effectiveWps));
  const estimatedSeconds = Number((wordCount / effectiveWps).toFixed(1));
  const pacingRatio = Number((wordCount / Math.max(1, targetWords)).toFixed(2));
  const pacingGaussian = Number(Math.exp(-((pacingRatio - 1) ** 2) / (2 * 0.28 ** 2)).toFixed(3));
  const fitStatus = pacingRatio >= 0.75 && pacingRatio <= 1.15 ? 'optimal' : pacingRatio < 0.75 ? 'under' : 'over';
  return {
    wordCount,
    targetWords,
    wordsPerBeat: Number((targetWords / beats).toFixed(1)),
    avgWordLength,
    effectiveWps,
    targetSeconds: targetSec,
    estimatedSeconds,
    deltaSeconds: Number((estimatedSeconds - targetSec).toFixed(1)),
    pacingRatio,
    pacingGaussian,
    fitStatus,
  };
}
