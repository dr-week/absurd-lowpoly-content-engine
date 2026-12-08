import type { ScriptNiche } from '../storage/storage_types';
import type { AlgorithmSignals } from './algorithm_signals.ts';
import type { ResolvedHookType } from './hook_archetypes.ts';

export type BeatId = 'hook' | 'setup' | 'escalation' | 'climax' | 'loop';

export interface BlueprintBeat {
  id: BeatId;
  label: string;
  transition: string;
  targetSec: number;
  template: string;
  visualCue: string;
}

export interface NicheBlueprint {
  niche: ScriptNiche;
  titlePrefix: string;
  beats: BlueprintBeat[];
}

export interface CompiledBeat {
  id: BeatId;
  beatTag?: string;
  label: string;
  transition: string;
  spokenText: string;
  visualCue: string;
  targetSec: number;
  actualSec: number;
  wordCount: number;
}

export interface CompiledScript {
  id: string;
  niche: ScriptNiche;
  topic: string;
  title: string;
  resolvedHookType?: ResolvedHookType;
  beats: CompiledBeat[];
  algorithmSignals?: AlgorithmSignals;
  totalWords: number;
  totalSec: number;
  targetDurationSec: number;
  wordBudget: number;
  totalDurationSec?: number;
  wordCount?: number;
  rehearsalText?: string;
}
