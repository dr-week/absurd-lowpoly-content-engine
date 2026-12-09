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
    viewsHook: `0-2s scroll-stopper: "${first.slice(0, 90)}"`,
    likesRelevance: `Speaks directly to people dealing with ${cleanTopic}`,
    commentsTrigger:
      hookType === 'rage_bait'
        ? `Bold hot take on ${cleanTopic} inviting viewers to agree or argue`
        : `Open question on ${cleanTopic} making viewers guess the ending`,
    sharesRelatability: `Relatable "that's literally me" moment: "${mid.slice(0, 85)}"`,
    savesValue: `Clear takeaway worth saving: "${final.slice(0, 90)}"`,
    followsCta: `Follow for more quick 10-second stories on ${cleanTopic}`,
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
