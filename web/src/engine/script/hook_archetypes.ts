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

export function applyHookArchetype(
  topic: string,
  baseLine: string,
  hookType: ResolvedHookType,
): string {
  const cleanTopic = topic.trim().replace(/[?.!]+$/, '') || 'this';
  const line = baseLine.trim();
  if (hookType === 'rage_bait') {
    if (line.includes('?') || /^(unpopular|stop |nobody |most )/i.test(line)) {
      return line;
    }
    const lowered = line.length > 1 ? line[0].toLowerCase() + line.slice(1) : line;
    return `Unpopular truth: most people ruin ${cleanTopic} in second one—${lowered}`;
  }
  return line;
}
