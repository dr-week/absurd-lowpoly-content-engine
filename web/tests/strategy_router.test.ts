import { describe, it, expect } from 'vitest';
import { routeContentStrategy } from '../src/engine/trendjack/strategy_router';

describe('multi-strategy backend router', () => {
  it('routes <48h high-emotion signals to trendjacking / contrarian-deconstruction', () => {
    expect(routeContentStrategy({ ageHours: 12, highEmotion: true })).toEqual([
      'trendjacking',
      'contrarian-deconstruction',
    ]);
  });

  it('routes tool/repo releases to release-wave / comparison-matrix', () => {
    expect(routeContentStrategy({ ageHours: 6, isToolOrRepoRelease: true })).toEqual([
      'release-wave',
      'comparison-matrix',
    ]);
  });

  it('routes user complaints to pain-point-mining / open-source-lead-magnet', () => {
    expect(routeContentStrategy({ ageHours: 72, isUserComplaint: true })).toEqual([
      'pain-point-mining',
      'open-source-lead-magnet',
    ]);
  });

  it('routes internal milestones to building-in-public / zero-to-one-challenge', () => {
    expect(routeContentStrategy({ ageHours: 1, isInternalMilestone: true })).toEqual([
      'building-in-public',
      'zero-to-one-challenge',
    ]);
  });
});
