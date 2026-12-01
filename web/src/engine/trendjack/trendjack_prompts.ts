import type { AngleOption, DraftScript, TrendSignal } from './trendjack_types';

export function buildNode1Prompt(region: string, categories: string[], blacklist: string[]): string {
  return [
    '# ROLE: Real-time cultural intelligence & trend-velocity analyst (24-72h window).',
    `# INPUTS: Region=${region} | Categories=${categories.join(', ')} | Exclude=${blacklist.join(', ')}`,
    '# TASK: Return strict JSON { "trends": TrendSignal[] } with velocity_score, shelf_life_hours, source_urls.',
  ].join('\n');
}

export function buildNode2Prompt(trends: TrendSignal[], niche: string, painPoints: string, tone: string): string {
  return [
    '# ROLE: Viral trendjacking strategist. Reject weak stretches (bridge_strength_score < 7).',
    `# INPUTS: Niche=${niche} | PainPoints=${painPoints} | Tone=${tone}`,
    `# TRENDS: ${JSON.stringify(trends)}`,
    '# OUTPUT: Strict JSON { "validated_angles": ValidatedAngle[] } with Contrarian Flip, Hidden Mechanism, Direct Application.',
  ].join('\n');
}

export function buildNode3Prompt(angle: AngleOption, format = '60s Vertical Short', language = 'Hinglish'): string {
  return [
    '# ROLE: High-retention short-form scriptwriter (3-Second Rule, Context <15w, Re-Hook every 12-15s, Loop ending).',
    `# INPUTS: Format=${format} | Language=${language} | Angle=${JSON.stringify(angle)}`,
    '# OUTPUT: Strict JSON { title, coverText, targetDuration, rows: [{ timestamp, visual, spoken, pacing }] }.',
  ].join('\n');
}

export function buildNode4Prompt(draft: DraftScript): string {
  return [
    '# ROLE: Ruthless executive script editor. Strip AI clichés, passive voice, and >18-word sentences.',
    `# DRAFT: ${JSON.stringify(draft)}`,
    '# OUTPUT: Strict JSON { ...finalScript, hooks: { warning, secret, absurd } }.',
  ].join('\n');
}
