export type ContentStrategy =
  | 'trendjacking'
  | 'contrarian-deconstruction'
  | 'release-wave'
  | 'comparison-matrix'
  | 'pain-point-mining'
  | 'open-source-lead-magnet'
  | 'building-in-public'
  | 'zero-to-one-challenge';

export interface SignalInput {
  ageHours: number;
  highEmotion?: boolean;
  isToolOrRepoRelease?: boolean;
  isUserComplaint?: boolean;
  isInternalMilestone?: boolean;
}

export function routeContentStrategy(signal: SignalInput): [ContentStrategy, ContentStrategy] {
  if (signal.isInternalMilestone) {
    return ['building-in-public', 'zero-to-one-challenge'];
  }
  if (signal.isUserComplaint) {
    return ['pain-point-mining', 'open-source-lead-magnet'];
  }
  if (signal.isToolOrRepoRelease) {
    return ['release-wave', 'comparison-matrix'];
  }
  if (signal.ageHours < 48 && signal.highEmotion) {
    return ['trendjacking', 'contrarian-deconstruction'];
  }
  return ['contrarian-deconstruction', 'comparison-matrix'];
}
