import type { CompiledScript } from './script/script_types';

export interface YouTubeShortsMetadata {
  title: string;
  tags: [string, string, string];
  description: string;
}

export function buildYouTubeShortsMetadata(script: CompiledScript): YouTubeShortsMetadata {
  const cleanTitle = `${script.title} #Shorts`.slice(0, 100);
  const tags: [string, string, string] = [
    script.niche,
    'shorts',
    script.topic.toLowerCase().replace(/[^a-z0-9]+/g, '').slice(0, 24) || 'storytelling',
  ];
  const body = script.beats.map((b) => `${b.label}: ${b.spokenText}`).join('\n');
  return {
    title: cleanTitle,
    tags,
    description: `${body}\n\n#Shorts #${tags[0]} #${tags[2]}`,
  };
}

export async function exportScriptToGoogleDoc(
  script: CompiledScript,
  accessToken: string,
): Promise<string> {
  const createRes = await fetch('https://docs.googleapis.com/v1/documents', {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${accessToken}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ title: `${script.title} — 5-Beat Rehearsal Sheet` }),
  });
  if (!createRes.ok) throw new Error(`Docs create failed (${createRes.status})`);
  const doc = (await createRes.json()) as { documentId: string };
  const text = script.beats.map((b) => `[${b.label} · ${b.actualSec}s]\n${b.spokenText}\n`).join('\n');
  const updateRes = await fetch(`https://docs.googleapis.com/v1/documents/${doc.documentId}:batchUpdate`, {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${accessToken}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      requests: [{ insertText: { location: { index: 1 }, text } }],
    }),
  });
  if (!updateRes.ok) throw new Error(`Docs update failed (${updateRes.status})`);
  return `https://docs.google.com/document/d/${doc.documentId}/edit`;
}

function fmtSrtTime(totalSec: number): string {
  const ms = Math.max(0, Math.round(totalSec * 1000));
  const h = Math.floor(ms / 3600000);
  const m = Math.floor((ms % 3600000) / 60000);
  const s = Math.floor((ms % 60000) / 1000);
  const rem = ms % 1000;
  const pad = (n: number, w = 2) => String(n).padStart(w, '0');
  return `${pad(h)}:${pad(m)}:${pad(s)},${pad(rem, 3)}`;
}

export function buildSrtSubtitles(script: CompiledScript): string {
  let cursor = 0;
  return script.beats
    .map((b, idx) => {
      const dur = Math.max(1, b.targetSec || b.actualSec || 3);
      const start = fmtSrtTime(cursor);
      cursor += dur;
      const end = fmtSrtTime(cursor);
      return `${idx + 1}\n${start} --> ${end}\n${b.spokenText.trim()}`;
    })
    .join('\n\n');
}

export function buildStoryboardJson(script: CompiledScript): string {
  return JSON.stringify(
    {
      title: script.title,
      topic: script.topic,
      totalDurationSec: script.totalDurationSec ?? script.totalSec,
      wordCount: script.wordCount ?? script.totalWords,
      scenes: script.beats.map((b, idx) => ({
        index: idx + 1,
        label: b.label,
        durationSec: b.targetSec,
        transition: b.transition,
        visualCue: b.visualCue,
        spokenText: b.spokenText,
      })),
    },
    null,
    2,
  );
}

