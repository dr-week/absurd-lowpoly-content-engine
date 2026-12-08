import type { ResolvedHookType } from './hook_archetypes.ts';

export interface AlgorithmSignals {
  viewsHook: string;
  likesRelevance: string;
  commentsTrigger: string;
  sharesRelatability: string;
  savesValue: string;
  followsCta: string;
}

export function buildAlgorithmSignals(
  topic: string,
  hookType: ResolvedHookType,
  beats: string[],
): AlgorithmSignals {
  const cleanTopic = topic.trim().replace(/[?.!]+$/, '') || 'this topic';
  const first = beats[0] ?? `Pattern-interrupt open loop on ${cleanTopic}`;
  const mid = beats[Math.floor(beats.length / 2)] ?? `Relatable trap inside ${cleanTopic}`;
  const final = beats[beats.length - 1] ?? `Actionable rule for ${cleanTopic}`;

  return {
    viewsHook: `0-2s pattern-interrupt open loop: "${first.slice(0, 90)}"`,
    likesRelevance: `Direct callout to creators/operators struggling with ${cleanTopic}`,
    commentsTrigger:
      hookType === 'rage_bait'
        ? `Rage-bait hot take on ${cleanTopic} inviting viewers to debate or correct the claim`
        : `Unresolved curiosity gap on ${cleanTopic} prompting viewers to guess or weigh in`,
    sharesRelatability: `Send-to-a-friend "that's literally us" moment: "${mid.slice(0, 85)}"`,
    savesValue: `Bookmarkable takeaway & rule: "${final.slice(0, 90)}"`,
    followsCta: `Follow for daily ${cleanTopic} teardowns and 10s fix-it breakdowns`,
  };
}

export function validateAlgorithmSignals(
  signals: AlgorithmSignals | undefined,
  beatTags: string[],
): string[] {
  const issues: string[] = [];
  if (!beatTags.length || !beatTags[0].startsWith('[ASK - ')) {
    issues.push('missing [ASK - CURIOSITY] or [ASK - RAGE BAIT] on opening beat');
  }
  if (beatTags.length >= 3 && !beatTags.slice(1, -1).includes('[STRENGTHEN]')) {
    issues.push('missing [STRENGTHEN] on middle escalation beat');
  }
  if (!beatTags.length || beatTags[beatTags.length - 1] !== '[ANSWER]') {
    issues.push('missing [ANSWER] on final payoff beat');
  }
  if (!signals) {
    issues.push('missing algorithmSignals checklist');
    return issues;
  }
  const keys: Array<keyof AlgorithmSignals> = [
    'viewsHook',
    'likesRelevance',
    'commentsTrigger',
    'sharesRelatability',
    'savesValue',
    'followsCta',
  ];
  for (const key of keys) {
    if (!signals[key]?.trim()) issues.push(`empty algorithmSignals.${key}`);
  }
  return issues;
}
