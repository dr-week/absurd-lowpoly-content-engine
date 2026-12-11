import type { EngineConfig, GeneratedPrompts, StoryboardFrameData, TopicOption, VideoShotData, VisualStyle } from '../types';
import { detectCharacterLock, sanitizeCopyrightNames } from './alias_sanitizer';
import { pickSituationCast } from './character_variability';
import { buildVoiceCastBible, formatShotDialogue, pickVoiceEnsemble, type NamedCast } from './dialogue_theater';
import { generateFreeLiveScriptSpec } from './free_ai';
import { generateLiveScriptSpec } from './live_ai';
import { pickCinematographyRig } from './randomizer';
import { formatStorySpineHeader, pickStoryArc } from './story_craft_engine';
import { getVisualStyleMeta, VISUAL_STYLE_OPTIONS } from './visual_styles';

export { VISUAL_STYLE_OPTIONS };

const STORYBOARD_HEADER = (title: string, rigDirective: string, charLock: string, style: VisualStyle): string => {
  const m = getVisualStyleMeta(style);
  return `6-frame storyboard in a 3x2 grid on a plain dark background. Apply one unified style to ALL panels: ${m.sbDesc} ${rigDirective}${charLock ? ` ${charLock}` : ''} ${m.negRule} Place a short bold retro pixel-font Hinglish caption under each panel. Title at top: "${title}".`;
};

// Strictly NO time, NO duration, NO video size / aspect ratio mentions!
const VIDEO_HEADER = (rigDirective: string, charLock: string, style: VisualStyle, ensembleSeed = 0): string => {
  const m = getVisualStyleMeta(style);
  return `Absurdist comedy video. Apply one unified style throughout: ${m.vidDesc} ${rigDirective}${charLock ? ` ${charLock}` : ''} ${m.negRule} Minimal deadpan humor: make the situation absurd while presenting the product positively and accurately; one clear physical gag per shot, visual joke first, spoken line only as a short button. Fit all spoken lines within 10 seconds at natural conversational speed; keep silent shots silent and pauses brief. ${pickVoiceEnsemble(ensembleSeed).audioHeader}`;
};

export function renderStoryboardText(
  title: string,
  frames: StoryboardFrameData[],
  rigDirective?: string,
  visualStyle: VisualStyle = 'ps1-1998',
  castDirective?: string,
): string {
  const safeTitle = sanitizeCopyrightNames(title);
  const rig = rigDirective ?? pickCinematographyRig().directive;
  const lock = detectCharacterLock(`${safeTitle} ${frames.map((f) => f.action).join(' ')}`) || castDirective || '';
  const lines: string[] = [STORYBOARD_HEADER(safeTitle, rig, lock, visualStyle), ''];
  for (const frame of frames) {
    lines.push(`Frame ${frame.frame} (${frame.position}): ${frame.framing}. ${sanitizeCopyrightNames(frame.action)}`);
    lines.push(`Caption: "${sanitizeCopyrightNames(frame.caption)}"`);
    lines.push('');
  }
  return lines.join('\n').trim();
}

const FORBIDDEN_VID_RE = /\b(9:16|16:9|20-second|20 seconds?)\b|\[\d:\d{2}[^\]]*\]|[\u{1F300}-\u{1FAFF}\u2600-\u27BF]/giu;
const cleanVideoLine = (s: string): string => sanitizeCopyrightNames(s).replace(FORBIDDEN_VID_RE, '').replace(/\s{2,}/g, ' ').trim();

function condenseToFiveShots(shots: VideoShotData[]): VideoShotData[] {
  if (shots.length <= 5) return shots.map((s, idx) => ({ ...s, shot: idx + 1 }));
  // Keep Hook (1), Escalation (2), Shift (3), Build-up (5), and Payoff (6) as Shots 1-5
  const picked = [shots[0], shots[1], shots[2], shots[shots.length - 2], shots[shots.length - 1]];
  return picked.map((s, idx) => ({ ...s, shot: idx + 1 }));
}

export function renderVideoText(
  shots: VideoShotData[],
  rigDirective?: string,
  visualStyle: VisualStyle = 'ps1-1998',
  ensembleSeed = 0,
  castDirective?: string,
  namedCast?: NamedCast,
): string {
  const tightShots = condenseToFiveShots(shots);
  const rig = rigDirective ?? pickCinematographyRig().directive;
  const arc = pickStoryArc(ensembleSeed);
  const lock = detectCharacterLock(tightShots.map((s) => s.visual).join(' ')) || castDirective || '';
  const lines: string[] = [
    VIDEO_HEADER(rig, lock, visualStyle, ensembleSeed),
    formatStorySpineHeader(arc),
    '',
    buildVoiceCastBible(tightShots, ensembleSeed, namedCast),
    '',
  ];

  for (let i = 0; i < tightShots.length; i += 1) {
    const shot = tightShots[i];
    const isLast = i === tightShots.length - 1;
    const beat = arc.beats[Math.min(4, i)];
    const act = arc.actingCues[Math.min(4, i)];
    lines.push(`Shot ${shot.shot}: [${beat}] ${cleanVideoLine(shot.visual)} Acting: ${act}. SFX: ${cleanVideoLine(shot.sfx)}.`);

    // Ultra-crisp <10s pacing: 5 shots, exactly 3 spoken dialogues (Shot 1, Shot 2, Shot 5).
    // Shots 3 & 4 are strictly silent visual + SFX beats so speech never feels rushed or leaks stage directions.
    if (isLast || shot.shot === 1 || shot.shot === 2) {
      const turn = formatShotDialogue(shot, ensembleSeed, namedCast)[0];
      if (turn) lines.push(turn);
    } else {
      lines.push('Spoken Audio: NONE (strictly silent—visual action & SFX only, zero speech).');
    }
    lines.push('');
  }
  return lines.join('\n').trim();
}

export async function generatePromptsForTopic(
  topic: TopicOption,
  config: EngineConfig,
  visualStyle: VisualStyle = 'ps1-1998',
): Promise<GeneratedPrompts> {
  const rig = pickCinematographyRig().directive;
  const cast = pickSituationCast(topic, topic.title.length);
  const castDir = cast.directive;
  const namedCast: NamedCast = { lead: cast.leadName, npc: cast.npcName };

  if (config.sourceMode === 'gemini' || config.sourceMode === 'groq' || config.sourceMode === 'openrouter') {
    const spec = await generateLiveScriptSpec(config, topic);
    return {
      topicId: topic.id,
      topicTitle: topic.title,
      angle: topic.angle,
      brand: topic.brand,
      storyboardPrompt: renderStoryboardText(topic.title, spec.frames, rig, visualStyle, castDir),
      videoPrompt: renderVideoText(spec.shots, rig, visualStyle, topic.title.length, castDir, namedCast),
      generatedAt: new Date().toISOString(),
    };
  }

  if (config.sourceMode === 'backend' && config.backendUrl) {
    try {
      const resp = await fetch(`${config.backendUrl.replace(/\/$/, '')}/episodes/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ seed_topic: `${topic.title} — ${topic.pitch}`, mode: 'fused', visual_style: visualStyle, auto_repair: true, save_to_db: true }),
      });
      if (resp.ok) {
        const data = (await resp.json()) as { episode: { storyboard: { rendered_prompt: string }; video: { rendered_prompt: string } } };
        return {
          topicId: topic.id,
          topicTitle: sanitizeCopyrightNames(topic.title),
          angle: topic.angle,
          brand: topic.brand,
          storyboardPrompt: sanitizeCopyrightNames(data.episode.storyboard.rendered_prompt),
          videoPrompt: cleanVideoLine(data.episode.video.rendered_prompt),
          generatedAt: new Date().toISOString(),
        };
      }
    } catch {
      // Fall back cleanly
    }
  }

  const hasPrebuilt = (topic.frames?.length ?? 0) === 6 && (topic.shots?.length ?? 0) >= 5;
  const spec = hasPrebuilt ? { frames: topic.frames!, shots: topic.shots! } : await generateFreeLiveScriptSpec(topic);
  return {
    topicId: topic.id,
    topicTitle: topic.title,
    angle: topic.angle,
    brand: topic.brand,
    storyboardPrompt: renderStoryboardText(topic.title, spec.frames, rig, visualStyle, castDir),
    videoPrompt: renderVideoText(spec.shots, rig, visualStyle, topic.title.length, castDir, namedCast),
    generatedAt: new Date().toISOString(),
  };
}
