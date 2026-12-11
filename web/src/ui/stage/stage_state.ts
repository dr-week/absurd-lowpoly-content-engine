import { COMEDY_BLUEPRINTS } from '../../engine/script/blueprints_comedy.ts';
import { compileScript, type CompiledScript } from '../../engine/script/script_compiler.ts';
import { publishSync } from '../../engine/storage/broadcast_sync.ts';
import { saveScript } from '../../engine/storage/idb_script_store.ts';
import { ensureDefaultProfile, getActiveProfileId, requestStoragePersistence } from '../../engine/storage/profile_manager.ts';
import type { ScriptRecord } from '../../engine/storage/storage_types.ts';
import type { ScoredTopic } from '../../types.ts';

export type SafeZonePlatform = 'reels' | 'tiktok' | 'shorts';

/** Drops the {who} / [see] / (say) section mark around a YAML value. */
const stripSectionMarks = (value: string): string =>
  value.replace(/^[[{(]([\s\S]*)[\]})]$/, '$1').trim();

class StageStore {
  private lastSyncedTopicId: string | null = null;
  private booted = false;
  draftTopic = 'Society lift maintenance fee';
  blueprintId = COMEDY_BLUEPRINTS[0].id;
  script: CompiledScript = compileScript({ topic: this.draftTopic, niche: this.blueprintId as any });
  beatIdx = 0;
  platform: SafeZonePlatform = 'reels';

  bootStorage(): void {
    if (this.booted) return;
    this.booted = true;
    void requestStoragePersistence();
    void ensureDefaultProfile().catch(() => {});
  }

  seedTopic(topicText: string): void {
    const raw = topicText.trim();
    if (!raw) return;
    const partMatches = [...raw.matchAll(/####\s+([^\n]+)\n```(?:yaml|text)?\n([\s\S]*?)```/g)];
    if (partMatches.length > 0) {
      const beatIds = ['hook', 'setup', 'escalation', 'climax', 'loop'] as const;
      const beats = partMatches.map((m, idx) => {
        const header = m[1].trim();
        const body = m[2].trim();
        const getField = (key: string) => {
          const fm = body.match(new RegExp(`^${key}:\\s*"?([^"\\n]+)"?`, 'm'));
          return fm ? stripSectionMarks(fm[1].trim()) : '';
        };
        const spoken = getField('spoken') || body.replace(/^Style:.*\n?/gm, '').replace(/^Camera:.*\n?/gm, '').trim();
        const action = getField('action');
        const camera = getField('camera');
        const transition = getField('transition') || 'hard-cut';
        const winMatch = header.match(/\((\d+(?:\.\d+)?)s-(\d+(?:\.\d+)?)s\)/);
        const dur = winMatch ? Math.max(1, Number(winMatch[2]) - Number(winMatch[1])) : 5;
        const wc = spoken ? spoken.split(/\s+/).length : 0;
        return {
          id: beatIds[Math.min(idx, beatIds.length - 1)],
          label: header,
          transition,
          spokenText: spoken,
          visualCue: [camera, action].filter(Boolean).join(' — ') || '9:16 vertical frame',
          targetSec: dur,
          actualSec: Number((wc / 2.3).toFixed(1)),
          wordCount: wc,
        };
      });
      const povMatch = raw.match(/pov_overlay:\s*"?POV:\s*([^"\n]+)"?/i);
      const topicMatch = raw.match(/topic:\s*"?([^"\n]+)"?/i);
      const cleanTopic = (povMatch?.[1] || topicMatch?.[1] || 'Chat Script').trim();
      const totalWords = beats.reduce((s, b) => s + b.wordCount, 0);
      const totalSec = Number(beats.reduce((s, b) => s + b.targetSec, 0).toFixed(1));
      this.draftTopic = cleanTopic;
      this.beatIdx = 0;
      this.script = {
        id: `chat_${Date.now()}`,
        niche: 'tech',
        topic: cleanTopic,
        title: `${cleanTopic} (${beats.length} Parts)`,
        beats,
        totalWords,
        totalSec,
        targetDurationSec: totalSec,
        wordBudget: Math.round(totalSec * 2.3),
        totalDurationSec: totalSec,
        wordCount: totalWords,
        rehearsalText: beats.map((b) => b.spokenText).join(' '),
      };
      return;
    }

    const sceneMatches = [...raw.matchAll(/-\s+part:\s*"?([^"\n]+)"?\n([\s\S]*?)(?=\n\s*-\s+part:|\nsfx:|\n```|$)/g)];
    if (sceneMatches.length > 0) {
      const beatIds = ['hook', 'setup', 'escalation', 'climax', 'loop'] as const;
      const beats = sceneMatches.map((m, idx) => {
        const header = m[1].trim();
        const body = m[2];
        const getField = (key: string) => {
          const fm = body.match(new RegExp(`^\\s*${key}:\\s*"?([^"\\n]+)"?`, 'm'));
          return fm ? stripSectionMarks(fm[1].trim()) : '';
        };
        const spoken = getField('spoken');
        const action = getField('action');
        const camera = getField('camera');
        const transition = getField('transition') || 'hard-cut';
        const winMatch = header.match(/\((\d+(?:\.\d+)?)s-(\d+(?:\.\d+)?)s\)/);
        const dur = winMatch ? Math.max(1, Number(winMatch[2]) - Number(winMatch[1])) : 5;
        const wc = spoken ? spoken.split(/\s+/).length : 0;
        return {
          id: beatIds[Math.min(idx, beatIds.length - 1)],
          label: header,
          transition,
          spokenText: spoken,
          visualCue: [camera, action].filter(Boolean).join(' — ') || '9:16 vertical frame',
          targetSec: dur,
          actualSec: Number((wc / 2.3).toFixed(1)),
          wordCount: wc,
        };
      });
      const povMatch = raw.match(/pov_overlay:\s*"?POV:\s*([^"\n]+)"?/i);
      const topicMatch = raw.match(/topic:\s*"?([^"\n]+)"?/i);
      const cleanTopic = (povMatch?.[1] || topicMatch?.[1] || 'Chat Script').trim();
      const totalWords = beats.reduce((s, b) => s + b.wordCount, 0);
      const totalSec = Number(beats.reduce((s, b) => s + b.targetSec, 0).toFixed(1));
      this.draftTopic = cleanTopic;
      this.beatIdx = 0;
      this.script = {
        id: `chat_scene_${Date.now()}`,
        niche: 'tech',
        topic: cleanTopic,
        title: `${cleanTopic} (${beats.length} Scenes)`,
        beats,
        totalWords,
        totalSec,
        targetDurationSec: totalSec,
        wordBudget: Math.round(totalSec * 2.3),
        totalDurationSec: totalSec,
        wordCount: totalWords,
        rehearsalText: beats.map((b) => b.spokenText).join(' '),
      };
      return;
    }

    this.draftTopic = raw;
    this.beatIdx = 0;
    this.script = compileScript({ topic: this.draftTopic, niche: this.blueprintId as any });
  }

  syncActiveTopic(activeTopic?: ScoredTopic): void {
    if (activeTopic && activeTopic.id !== this.lastSyncedTopicId) {
      this.lastSyncedTopicId = activeTopic.id;
      this.seedTopic(activeTopic.title);
    }
  }

  loadSaved(rec: ScriptRecord): void {
    this.draftTopic = rec.topic;
    this.blueprintId = rec.blueprintId ?? rec.niche;
    this.beatIdx = 0;
    this.script = compileScript({ topic: rec.topic, niche: rec.niche });
  }

  async persistCurrent(): Promise<void> {
    const profileId = getActiveProfileId();
    const now = Date.now();
    await saveScript({
      ...this.script,
      profileId,
      durationSec: this.script.totalDurationSec ?? this.script.totalSec,
      wordCount: this.script.wordCount ?? this.script.totalWords,
      createdAt: now,
      updatedAt: now,
    });
    publishSync('script_saved', this.script.id);
  }
}

export const stageStore = new StageStore();
