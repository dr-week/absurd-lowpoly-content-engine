import { polishSentence } from './sentence_polisher.ts';

const STOPWORDS = new Set([
  'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of',
  'with', 'by', 'from', 'is', 'are', 'was', 'were', 'be', 'been', 'this',
  'that', 'it', 'its', 'as', 'into', 'about', 'than', 'then', 'so', 'if',
]);

const CUE_WORDS = new Set([
  'why', 'because', 'never', 'always', 'stop', 'secret', 'instead', 'save',
  'fix', 'mistake', 'actually', 'truth', 'first', 'real', 'fast',
]);

export interface ScriptSummary {
  tldr: string;
  keyPoints: string[];
  wordCount: number;
  readTimeSec: number;
}

export function summarizeText(text: string, maxSentences = 2, maxWords = 42): string {
  const sentences = (text ?? '')
    .trim()
    .split(/(?<=[.!?])\s+|\n+/)
    .map((s) => s.trim())
    .filter((s) => s.length >= 4);
  if (sentences.length === 0) return '';
  if (sentences.length <= maxSentences) {
    const joined = sentences.map((s) => polishSentence(s)).join(' ');
    if (joined.split(/\s+/).filter(Boolean).length <= maxWords) return joined;
  }

  const freq = new Map<string, number>();
  const allTokens = text.match(/[A-Za-z0-9']+/g) ?? [];
  for (const raw of allTokens) {
    const w = raw.toLowerCase();
    if (w.length > 2 && !STOPWORDS.has(w)) {
      freq.set(w, (freq.get(w) ?? 0) + 1);
    }
  }

  const scored = sentences.map((sent, idx) => {
    const sWords = (sent.match(/[A-Za-z0-9']+/g) ?? []).map((w) => w.toLowerCase());
    const tf = sWords.reduce((acc, w) => acc + (freq.get(w) ?? 0), 0) / Math.max(1, sWords.length);
    const cue = sWords.reduce((acc, w) => acc + (CUE_WORDS.has(w) ? 0.35 : 0), 0);
    const pos = idx === 0 ? 0.5 : idx === sentences.length - 1 ? 0.35 : 0;
    return { score: tf + cue + pos, idx, sent };
  });

  const top = [...scored]
    .sort((a, b) => b.score - a.score)
    .slice(0, Math.max(1, maxSentences))
    .sort((a, b) => a.idx - b.idx);

  const out: string[] = [];
  let words = 0;
  for (const item of top) {
    const clean = polishSentence(item.sent);
    const wLen = clean.split(/\s+/).filter(Boolean).length;
    if (out.length > 0 && words + wLen > maxWords) break;
    out.push(clean);
    words += wLen;
  }
  return out.length > 0 ? out.join(' ') : polishSentence(top[0].sent);
}

export function summarizeScriptBeats(beats: string[], title = ''): ScriptSummary {
  const lines = beats.map((b) => polishSentence(b)).filter(Boolean);
  if (lines.length === 0) {
    return { tldr: '', keyPoints: [], wordCount: 0, readTimeSec: 0 };
  }
  const hook = lines[0];
  const payoff = lines.length > 1 ? lines[lines.length - 1] : '';
  const rawTldr = `${hook} ${payoff}`.trim();
  const tldr = polishSentence(title.trim() ? `${title.trim()}: ${rawTldr}` : rawTldr);
  const wordCount = lines.reduce((acc, l) => acc + l.split(/\s+/).filter(Boolean).length, 0);
  return {
    tldr,
    keyPoints: lines,
    wordCount,
    readTimeSec: Number((wordCount / 2.3).toFixed(1)),
  };
}

export function formatCowriterBrief(
  topic: string,
  hookType: 'curiosity' | 'rage_bait',
  tldr: string,
  tips: string[] = [],
): string {
  const style = hookType === 'rage_bait' ? 'a debate-starting rage-bait hook' : 'a curiosity open-loop hook';
  const nextTip = tips[0] ?? 'Deliver the opening line fast and hold a half-second pause before the payoff.';
  return `Here's the angle for ${topic}: it opens with ${style} and resolves cleanly at the end. TL;DR: ${polishSentence(tldr)} Next move: ${polishSentence(nextTip)}`;
}
