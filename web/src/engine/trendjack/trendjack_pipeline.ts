import type { DraftScript, FinalScript, TrendSignal, TrendjackJob, ValidatedAngle } from './trendjack_types';

const SLOP_RE = /\b(in today's fast-paced world|game-changer|delve|tapestry|let's break it down)\b/gi;

export function stripAiSlop(text: string): string {
  return text.replace(SLOP_RE, '').replace(/\s{2,}/g, ' ').trim();
}

export function shouldHaltPipeline(angle: ValidatedAngle): boolean {
  return angle.bridge_strength_score < 7;
}

export function runLocalTrendjackPipeline(opts: {
  topic: string;
  niche: string;
  bridgeScore?: number;
}): TrendjackJob {
  const job_id = `tj_${Date.now().toString(36)}`;
  const raw_trends: TrendSignal[] = [
    {
      trend_id: 'T1',
      headline: opts.topic,
      core_trigger: `Surge in ${opts.niche} discussions around ${opts.topic}`,
      public_sentiment: 'Debating speed vs complexity',
      velocity_score: 8,
      shelf_life_hours: 48,
      source_urls: [],
    },
  ];

  const score = opts.bridgeScore ?? 8;
  const scored_angles: ValidatedAngle[] = [
    {
      trend_id: 'T1',
      bridge_strength_score: score,
      rejection_reason: score < 7 ? 'Weak niche bridge (< 7)' : null,
      angles: [
        {
          framework: 'Contrarian Flip',
          core_thesis: `Everyone overcomplicates ${opts.topic}; local-first wins.`,
          curiosity_gap: 'Why do teams pay for latency they do not need?',
        },
      ],
    },
  ];

  if (shouldHaltPipeline(scored_angles[0])) {
    return {
      job_id,
      raw_trends,
      scored_angles,
      draft_script: null,
      final_script: null,
      haltedReason: scored_angles[0].rejection_reason ?? 'Bridge score below 7',
    };
  }

  const draft_script: DraftScript = {
    title: `${opts.topic} (${opts.niche})`,
    coverText: 'STOP DOING THIS',
    targetDuration: '20s',
    rows: [
      { timestamp: '0:00-0:03', visual: 'PS1 wireframe zoom', spoken: `Everyone gets ${opts.topic} wrong.`, pacing: 'Fast, deadpan' },
      { timestamp: '0:03-0:10', visual: 'Latency spike chart', spoken: 'Teams ship bloated stacks before measuring.', pacing: 'Steady' },
      { timestamp: '0:10-0:20', visual: 'Local DB glow', spoken: 'Keep state local and sync asynchronously—which is why', pacing: 'Snap loop' },
    ],
  };

  const final_script: FinalScript = {
    ...draft_script,
    rows: draft_script.rows.map((r) => ({ ...r, spoken: stripAiSlop(r.spoken) })),
    hooks: {
      warning: `Stop wasting hours on ${opts.topic}.`,
      secret: `The hidden mechanism behind ${opts.topic}.`,
      absurd: `${opts.topic} is just a 1998 memory card with Wi-Fi.`,
    },
  };

  return { job_id, raw_trends, scored_angles, draft_script, final_script };
}
