import { describe, it, expect } from 'vitest';
import {
  runLocalTrendjackPipeline,
  shouldHaltPipeline,
  stripAiSlop,
} from '../src/engine/trendjack/trendjack_pipeline';

describe('4-node trendjacking pipeline', () => {
  it('completes all 4 nodes when bridge_strength_score >= 7', () => {
    const job = runLocalTrendjackPipeline({ topic: 'SQLite sync', niche: 'tech', bridgeScore: 8 });
    expect(job.haltedReason).toBeUndefined();
    expect(job.final_script).not.toBeNull();
    expect(job.final_script?.hooks.warning).toContain('SQLite sync');
  });

  it('halts pipeline between Node 2 and Node 3 when bridge_strength_score < 7', () => {
    const job = runLocalTrendjackPipeline({ topic: 'Random meme', niche: 'tech', bridgeScore: 5 });
    expect(job.haltedReason).toBeTruthy();
    expect(job.draft_script).toBeNull();
    expect(job.final_script).toBeNull();
    expect(shouldHaltPipeline(job.scored_angles[0])).toBe(true);
  });

  it('strips AI clichés in Node 4 anti-slop pass', () => {
    expect(stripAiSlop("In today's fast-paced world this is a game-changer.")).toBe('this is a .');
  });
});
