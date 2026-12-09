export interface PlatformPushScore {
  instagramScore: number;
  youtubeScore: number;
  recommendedPlatform: 'instagram_reels' | 'youtube_shorts';
  improviseTips: string[];
}

export const PLATFORM_ALGO_INSIGHTS = {
  instagram: {
    name: 'Instagram Reels',
    topSignals: [
      'Sends per Reach (DM shares) — #1 non-follower discovery signal',
      'Watch Time & Replay Loop — seamless loop closure boosts reach',
      'Likes per Reach & Saves — niche relevance and bookmarkable value',
    ],
  },
  youtube: {
    name: 'YouTube Shorts',
    topSignals: [
      'Viewed vs. Swiped Away (>75% staying past 0-3s)',
      'Average Percentage Viewed (>100% via replay loop)',
      'Comment Velocity & Subscribers per 1k Views',
    ],
  },
};

export function scorePlatformPush(
  beats: string[],
  beatTags: string[],
  pacingRatio = 1.0,
  hookType: 'curiosity' | 'rage_bait' = 'curiosity',
): PlatformPushScore {
  const hook = beats[0] ?? '';
  const hookWords = hook.trim().split(/\s+/).filter(Boolean).length;
  const hasAsk = Boolean(beatTags[0]?.startsWith('[ASK - '));
  const hasAnswer = beatTags[beatTags.length - 1] === '[ANSWER]';
  const pacingFit = Math.exp(-((pacingRatio - 1) ** 2) / (2 * 0.28 ** 2));

  const combined = beats.join(' ').toLowerCase();
  const igShareCue = /\b(friend|you|everyone|save|share|send)\b/.test(combined);
  const igScore = Math.round(Math.min(100, (hasAsk ? 35 : 15) + (igShareCue ? 25 : 10) + (hasAnswer ? 20 : 5) + 20 * pacingFit));

  const ytStay = hasAsk && hookWords >= 3 && hookWords <= 9 ? 38 : 18;
  const ytLoop = hasAnswer && beats.length >= 3 ? 32 : 15;
  const ytDebate = hookType === 'rage_bait' || hook.includes('?') ? 15 : 10;
  const ytScore = Math.round(Math.min(100, ytStay + ytLoop + ytDebate + 15 * pacingFit));

  const improviseTips: string[] = [];
  if (!igShareCue) improviseTips.push("IG Push Tip: Add a relatable 'send to a friend' or 'save this' payoff.");
  if (hookWords > 9) improviseTips.push('YT Push Tip: Trim opening hook under 8 words to lift Viewed-vs-Swiped.');
  if (!hasAnswer) improviseTips.push('Loop Tip: Close the opening question in the final beat ([ANSWER]).');

  return {
    instagramScore: igScore,
    youtubeScore: ytScore,
    recommendedPlatform: ytScore > igScore ? 'youtube_shorts' : 'instagram_reels',
    improviseTips,
  };
}
