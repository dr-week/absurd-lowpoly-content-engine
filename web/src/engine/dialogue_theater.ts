import type { GeneratedPrompts, VideoShotData } from '../types';

export type CastSlot = { speaker: string; voice: string; delivery: string };

export interface VoiceEnsemble {
  id: string;
  label: string;
  audioHeader: string;
  voice: CastSlot;
}

export const VOICE_ENSEMBLES: readonly VoiceEnsemble[] = [
  {
    id: 'narrator-dry', label: 'Solo Narrator — Dry Studio',
    audioHeader: 'One dry studio narrator voice. Speak only the exact dialogue assigned to this speaker; all other characters stay silent.',
    voice: { speaker: 'NARRATOR (V.O.)', voice: 'deep dry deadpan Indian male studio baritone, warm unhurried cadence', delivery: 'off-screen voiceover, crisp studio mic' },
  },
  {
    id: 'lead-confident', label: 'Solo Lead — Confident',
    audioHeader: 'One confident lead voice. Speak only the exact dialogue assigned to this speaker; all other characters stay silent.',
    voice: { speaker: 'PROTAGONIST', voice: 'confident mid-register conversational Indian voice, crisp diction', delivery: 'on-screen lip-sync, steady natural pacing' },
  },
  {
    id: 'narrator-documentary', label: 'Solo Narrator — Documentary',
    audioHeader: 'One solemn documentary narrator voice. Speak only the exact dialogue assigned to this speaker; all other characters stay silent.',
    voice: { speaker: 'NARRATOR (V.O.)', voice: 'grave documentary baritone, measured solemn tone', delivery: 'off-screen voiceover' },
  },
  {
    id: 'narrator-calm', label: 'Solo Narrator — Calm Deadpan',
    audioHeader: 'One calm deadpan narrator voice. Speak only the exact dialogue assigned to this speaker; all other characters stay silent.',
    voice: { speaker: 'NARRATOR (V.O.)', voice: 'calm dry deadpan Indian male narrator, unhurried baritone', delivery: 'off-screen voiceover' },
  },
  {
    id: 'narrator-noir', label: 'Solo Narrator — Noir Whisper',
    audioHeader: 'One quiet noir narrator voice. Speak only the exact dialogue assigned to this speaker; all other characters stay silent.',
    voice: { speaker: 'NARRATOR (V.O.)', voice: 'smoky low gravelly noir baritone, slow measured pace', delivery: 'off-screen voiceover' },
  },
];

export function pickVoiceEnsemble(seed = 0): VoiceEnsemble {
  return VOICE_ENSEMBLES[Math.abs(seed) % VOICE_ENSEMBLES.length];
}

export function pickSingleClipVoice(
  shots: VideoShotData[],
  ensembleSeed = 0,
  cast?: NamedCast,
): CastSlot {
  const firstScriptedShot = shots.find((shot) => shot.shot === 1 || shot.shot === 2 || shot.shot === 5);
  const firstTurn = firstScriptedShot?.turns?.[0];
  if (firstTurn) return { speaker: firstTurn.speaker, voice: firstTurn.voice, delivery: firstTurn.delivery };
  const slot = pickVoiceEnsemble(ensembleSeed).voice;
  return withNames(slot, cast);
}

export interface NamedCast {
  lead: string;
  npc: string;
}

function withNames(slot: CastSlot, cast?: NamedCast): CastSlot {
  if (!cast) return slot;
  if (slot.speaker === 'PROTAGONIST') return { ...slot, speaker: cast.lead };
  if (slot.speaker === 'COUNTERPART') return { ...slot, speaker: cast.npc };
  return slot;
}

/** Pins one speaking voice for every spoken line in the clip. */
export function buildVoiceCastBible(voice: CastSlot): string {
  return `[VOICE]\nSole speaker: ${voice.speaker}. Voice: ${voice.voice}. Delivery: ${voice.delivery}. Reuse this same speaker and voice for every dialogue line.\n[/VOICE]`;
}

export function formatShotDialogue(shot: VideoShotData, voice: CastSlot): string[] {
  const raw = shot.turns?.[0]?.hindi ?? shot.hindi;
  return [`DIALOGUE: ${voice.speaker} says: ${raw.replace(/[\u{1F300}-\u{1FAFF}\u2600-\u27BF]/gu, '').replace(/\s+/g, ' ').trim()}`];
}

const VOICE_CAST_RE = /^\[VOICE\][\s\S]*?\[\/VOICE\]$/m;
const SPEAKER_LINE_RE = /^DIALOGUE: (.+?) says: ([^\n]*)$/gm;

export function cycleVoiceEnsemble(prompts: GeneratedPrompts, step: number): { prompts: GeneratedPrompts; label: string } {
  const ens = pickVoiceEnsemble(step);
  const voice = ens.voice;
  const currentSpeaker = prompts.videoPrompt.match(/^DIALOGUE: (.+?) says:/m)?.[1];
  const speaker = currentSpeaker || voice.speaker;
  let nextVid = prompts.videoPrompt.replace(VOICE_CAST_RE, `[VOICE]\nSole speaker: ${speaker}. Voice: ${voice.voice}. Delivery: ${voice.delivery}. Reuse this same speaker and voice for every dialogue line.\n[/VOICE]`);
  nextVid = nextVid.replace(SPEAKER_LINE_RE, (_m, _oldSpeaker: string, line: string) => `DIALOGUE: ${speaker} says: ${line}`);
  return { label: ens.label, prompts: { ...prompts, videoPrompt: nextVid } };
}
