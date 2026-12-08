import { applyHookArchetype, getAskTag, type ResolvedHookType } from './hook_archetypes.ts';

export type RetentionBeatTag = '[ASK - CURIOSITY]' | '[ASK - RAGE BAIT]' | '[STRENGTHEN]' | '[ANSWER]';

export function assignRetentionTag(
  index: number,
  totalBeats: number,
  hookType: ResolvedHookType,
): RetentionBeatTag {
  if (index === 0) return getAskTag(hookType);
  if (index >= Math.max(1, totalBeats - 1)) return '[ANSWER]';
  return '[STRENGTHEN]';
}

export function formatBeatWithRetentionTag(
  index: number,
  totalBeats: number,
  topic: string,
  spokenText: string,
  hookType: ResolvedHookType,
): { beatTag: RetentionBeatTag; spokenText: string } {
  const beatTag = assignRetentionTag(index, totalBeats, hookType);
  if (index === 0 && hookType === 'rage_bait') {
    return { beatTag, spokenText: applyHookArchetype(topic, spokenText, hookType) };
  }
  return { beatTag, spokenText: spokenText.trim() };
}

export function build3StepSystemInstruction(hookType: ResolvedHookType): string {
  return (
    `Use 3-Step Open-Loop Retention Pacing (hook_type=${hookType}): ` +
    'Beat 1 [ASK - CURIOSITY] or [ASK - RAGE BAIT] (0-3s pattern-interrupt open loop), ' +
    'Middle [STRENGTHEN] (escalate stakes without resolving), ' +
    'Final [ANSWER] (delayed payoff + niche follow promise), plus 6-signal Instagram optimization.'
  );
}
