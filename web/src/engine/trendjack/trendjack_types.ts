export interface TrendSignal {
  trend_id: string;
  headline: string;
  core_trigger: string;
  public_sentiment: string;
  velocity_score: number;
  shelf_life_hours: number;
  source_urls: string[];
}

export interface AngleOption {
  framework: 'Contrarian Flip' | 'Hidden Mechanism' | 'Direct Application';
  core_thesis: string;
  curiosity_gap: string;
}

export interface ValidatedAngle {
  trend_id: string;
  bridge_strength_score: number;
  rejection_reason: string | null;
  angles: AngleOption[];
}

export interface ScriptRow {
  timestamp: string;
  visual: string;
  spoken: string;
  pacing: string;
}

export interface DraftScript {
  title: string;
  coverText: string;
  targetDuration: string;
  rows: ScriptRow[];
}

export interface FinalScript extends DraftScript {
  hooks: {
    warning: string;
    secret: string;
    absurd: string;
  };
}

export interface TrendjackJob {
  job_id: string;
  raw_trends: TrendSignal[];
  scored_angles: ValidatedAngle[];
  draft_script: DraftScript | null;
  final_script: FinalScript | null;
  haltedReason?: string;
}
