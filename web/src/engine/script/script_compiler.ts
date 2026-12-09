import type { ScriptNiche } from '../storage/storage_types';
import { TECH_BLUEPRINT } from './blueprints_tech';
import { HISTORY_BLUEPRINT } from './blueprints_history';
import { GROWTH_BLUEPRINT } from './blueprints_growth';
import { SCIENCE_BLUEPRINT } from './blueprints_science';
import {
  computeWordBudget,
  countSpokenWords,
  estimateSpokenSeconds,
} from './pacing_calc';
import { sanitizeAudioFirst } from './visual_gate';
import { buildAlgorithmSignals } from './algorithm_signals.ts';
import { resolveHookType, type HookType } from './hook_archetypes.ts';
import { build3StepSystemInstruction, formatBeatWithRetentionTag } from './retention_pacing.ts';
import { polishSentence } from './sentence_polisher.ts';
import type { CompiledBeat, CompiledScript, NicheBlueprint } from './script_types';
export type { CompiledScript };

const BLUEPRINTS: Record<ScriptNiche, NicheBlueprint> = {
  tech: TECH_BLUEPRINT,
  history: HISTORY_BLUEPRINT,
  growth: GROWTH_BLUEPRINT,
  science: SCIENCE_BLUEPRINT,
};

export interface CompileOptions {
  niche: ScriptNiche;
  topic: string;
  blueprintId?: string;
  targetDurationSec?: number;
  includeVisuals?: boolean;
  hookType?: HookType;
}

export function normalizeTopic(raw: string): string {
  const trimmed = raw.trim().replace(/[?.!]+$/, '');
  const stripped = trimmed.replace(/^(why|how|what|the reason)\s+/i, '').trim();
  return stripped || 'local-first software';
}

export function compileScript(opts: CompileOptions): CompiledScript {
  const nicheKey = opts.niche && BLUEPRINTS[opts.niche] ? opts.niche : 'tech';
  const bp = BLUEPRINTS[nicheKey];
  const cleanTopic = normalizeTopic(opts.topic);
  const targetDurationSec = Math.max(15, Math.min(90, opts.targetDurationSec ?? 20));
  const includeVisuals = opts.includeVisuals ?? false;
  const scale = targetDurationSec / 20;
  const resolvedHookType = resolveHookType(opts.hookType, opts.topic);

  const beats: CompiledBeat[] = bp.beats.map((b, idx) => {
    const raw = b.template.replace(/\{topic\}/g, cleanTopic);
    const withVisual = includeVisuals ? `${raw} ${b.visualCue}` : raw;
    const sanitized = sanitizeAudioFirst(withVisual, includeVisuals);
    const tagged = formatBeatWithRetentionTag(idx, bp.beats.length, cleanTopic, sanitized, resolvedHookType);
    const polishedText = polishSentence(tagged.spokenText);
    const targetSec = Math.max(2, Math.round(b.targetSec * scale));
    return {
      id: b.id,
      beatTag: tagged.beatTag,
      label: b.label,
      transition: b.transition,
      spokenText: polishedText,
      visualCue: b.visualCue,
      targetSec,
      actualSec: estimateSpokenSeconds(polishedText),
      wordCount: countSpokenWords(polishedText),
    };
  });

  const combinedText = beats.map((b) => b.spokenText).join(' ');
  const totalWords = beats.reduce((acc, b) => acc + b.wordCount, 0);
  const totalSec = Number(beats.reduce((acc, b) => acc + b.actualSec, 0).toFixed(1));
  const algorithmSignals = buildAlgorithmSignals(cleanTopic, resolvedHookType, beats.map((b) => b.spokenText));

  return {
    id: `scr_${Date.now().toString(36)}`,
    niche: opts.niche,
    topic: cleanTopic,
    title: `${bp.titlePrefix}: ${cleanTopic}`,
    resolvedHookType,
    beats,
    algorithmSignals,
    totalWords,
    totalSec,
    targetDurationSec,
    wordBudget: computeWordBudget(targetDurationSec, combinedText),
  };
}

export function buildByokScriptPrompt(compiled: CompiledScript): string {
  const hookType = compiled.resolvedHookType ?? 'curiosity';
  return JSON.stringify({
    task: `${build3StepSystemInstruction(hookType)} Keep total spoken words <= wordBudget and preserve [PAUSE - 1s] cues.`,
    niche: compiled.niche,
    topic: compiled.topic,
    hookType,
    wordBudget: compiled.wordBudget,
    beats: compiled.beats.map((b) => ({ id: b.id, beatTag: b.beatTag, spokenText: b.spokenText })),
  });
}
