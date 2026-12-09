export type DurationTier = 'micro_punch' | 'short_reel' | 'deep_story';

export interface DurationCategory {
  tier: DurationTier;
  label: string;
  idealBeats: number;
  targetWords: number;
}

export function categorizeDuration(durationSec: number): DurationCategory {
  const sec = Math.max(4, Math.round(durationSec));
  if (sec <= 10) {
    return { tier: 'micro_punch', label: 'Micro Punch (<=10s)', idealBeats: 4, targetWords: Math.round(sec * 2.3) };
  }
  if (sec <= 25) {
    return { tier: 'short_reel', label: 'Short Reel (11-25s)', idealBeats: 4, targetWords: Math.round(sec * 2.3) };
  }
  return { tier: 'deep_story', label: 'Deep Story (26s+)', idealBeats: 6, targetWords: Math.round(sec * 2.3) };
}

export function categorizeTopic(topic: string, intent = ''): string {
  const low = `${topic} ${intent}`.toLowerCase();
  if (/\b(coffee|tea|chai|pasta|maggi|noodles|pizza|menu|meal|food|air fryer)\b/.test(low)) return 'food_and_drink';
  if (/\b(wi-?fi|phone|battery|earbuds|charging|checkout|app|tech)\b/.test(low)) return 'tech_and_gear';
  if (/\b(rent|deposit|grocery|cart|email|interview|cab|split|office|marketing|ad)\b/.test(low)) return 'money_and_work';
  if (/\b(flight|airport|impression|chat|workout|shoe|gym|travel)\b/.test(low)) return 'travel_and_social';
  return 'daily_habits';
}
