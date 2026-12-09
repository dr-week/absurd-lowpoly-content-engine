export type HookType = 'curiosity' | 'rage_bait' | 'auto';
export type ResolvedHookType = 'curiosity' | 'rage_bait';

const RAGE_BAIT_HINT_RE = /\b(rage[\s_-]*bait|hot\s*take|unpopular|wrong|lie|scam|myth|stop\s+doing|overrated|fail|trap)\b/i;

export function resolveHookType(hookType: HookType | undefined, topicOrPrompt: string): ResolvedHookType {
  if (hookType === 'rage_bait') return 'rage_bait';
  if (hookType === 'curiosity') return 'curiosity';
  return RAGE_BAIT_HINT_RE.test(topicOrPrompt) ? 'rage_bait' : 'curiosity';
}

export function getAskTag(hookType: ResolvedHookType): '[ASK - CURIOSITY]' | '[ASK - RAGE BAIT]' {
  return hookType === 'rage_bait' ? '[ASK - RAGE BAIT]' : '[ASK - CURIOSITY]';
}

function shortSubject(topic: string): string {
  const words = topic.trim().replace(/[?.!]+$/, '').split(/\s+/).filter(Boolean);
  return words.slice(0, 3).join(' ') || 'this';
}

export function applyHookArchetype(
  topic: string,
  baseLine: string,
  hookType: ResolvedHookType,
): string {
  const words = topic.trim().replace(/[?.!]+$/, '').split(/\s+/).filter(Boolean);
  const subj = shortSubject(topic);
  const line = baseLine.trim();
  const seed = [...topic].reduce((acc, ch) => acc + ch.charCodeAt(0), 0);

  if (hookType === 'rage_bait') {
    if (words.length >= 5) {
      const sentenceVariants = [
        'Most people get this completely backwards.',
        'Stop believing this common myth today.',
        'You are doing this wrong daily.',
        'Hot take: this fails in 2s.',
      ];
      return sentenceVariants[seed % sentenceVariants.length];
    }
    const variants = [
      `Stop ruining ${subj} with bad hooks.`,
      `Most ${subj} advice is completely backwards.`,
      `Hot take: ${subj} fails in 2s.`,
      `Your ${subj} strategy burns money daily.`,
    ];
    return variants[seed % variants.length];
  }

  if (line.includes('?') && line.split(/\s+/).length <= 8) {
    return line;
  }
  if (words.length >= 5) {
    return 'Wait—why does almost everyone miss this?';
  }
  const curiosityVariants = [
    `Why does ${subj} fail in 2s?`,
    `Nobody spotted this ${subj} trap yet.`,
    `Wait—what actually broke ${subj} here?`,
  ];
  return curiosityVariants[seed % curiosityVariants.length];
}
