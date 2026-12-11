import { pickWorldCast, type ScriptCast } from './script_cast_pool.ts';

export { pickWorldCast };

export interface ScriptVenue { id: string; name: string; zones: string[] }
export interface ScriptStyle { id: string; label: string; vidDesc: string }

export const SCRIPT_LOOK_TEXT = 'style: "2D anime character in a real place; practical lighting, readable physical gag, dry deadpan reaction"';
export const SCRIPT_LAWS = 'Default to 10 seconds and at most 23 spoken words at 2.3 words/second. Honor an explicit duration or requested part count. Write one coherent, minimally sarcastic comedy scene: setup, cause, escalation, visual punchline. Joke targets the situation, never the customer or product. Visual action carries the joke; one prop gag per shot. Use plain, minimal camera directions; avoid lens and cinematography jargon. Return valid YAML only with cast, numbered shots, location, speaker, addressee, action, camera, SFX, and spoken line.';
export const SCRIPT_BANS = 'Do not emit reasoning, draft notes, instruction echoes, scores, timing fields, uncited claims, or fake product results. Preserve supplied product names and claims.';
export const SECTION_MARKS = 'Use YAML keys: cast, scenes, shot, location, left, right, speaker: <name>, to: <name>, action, camera, sfx, spoken. exactly 3 numbered scenes. No IG score fields. Only `spoken` is audible.';
export const LUGAN_2D_PASS_LINES = ['The joke lives in the picture, not the spoken line.', 'Every shot has one small physical gag.', 'The spoken line does not explain the gag.'];
const DURATION_NAMES: Record<string, number> = { ten: 10, fifteen: 15, twenty: 20, thirty: 30, forty: 40, sixty: 60 };

function requestedSeconds(topic: string): number {
  const match = topic.match(/\b(\d{1,3}|ten|fifteen|twenty|thirty|forty|sixty)[\s-]*(?:s|sec|secs|second|seconds)\b/i);
  return match ? Math.max(3, Math.min(180, DURATION_NAMES[match[1].toLowerCase()] ?? Number(match[1]))) : 10;
}

const venues: ScriptVenue[] = [
  { id: 'wedding', name: 'wedding lawn', zones: ['entrance arch', 'DJ booth', 'buffet queue', 'photo wall', 'empty dance floor'] },
  { id: 'bank', name: 'bank counter', zones: ['token kiosk', 'cash counter', 'forms desk', 'waiting chairs', 'exit gate'] },
  { id: 'barber', name: 'barber shop', zones: ['front chair', 'mirror station', 'wash basin', 'tool shelf', 'shop doorway'] },
  { id: 'office', name: 'small office', zones: ['reception desk', 'printer corner', 'meeting table', 'pantry', 'lift lobby'] },
  { id: 'shop', name: 'local shop', zones: ['front counter', 'shelf aisle', 'billing machine', 'stock room', 'entrance'] },
];

const styles: ScriptStyle[] = [
  { id: 'hybrid-2d-real', label: '2D anime in a real place', vidDesc: '2D cel-shaded characters against real place, practical daylight, one readable prop gag' },
  { id: 'hybrid-3d-real', label: '3D anime in a real place', vidDesc: '3D stylized characters against real place, practical daylight, one readable prop gag' },
];

const choose = <T>(items: T[], seed = Math.random()): T => items[Math.floor(Math.abs(seed % 1) * items.length) % items.length];

export function pickScriptCast(seed?: number, topic = ''): ScriptCast {
  return pickWorldCast(topic, seed ?? Math.random());
}

export function pickScriptEnvironments(count: number, seed = Math.random()): string[] {
  const offset = Math.floor(Math.abs(seed % 1) * venues.length);
  return Array.from({ length: Math.min(count, venues.length) }, (_, i) => venues[(offset + i) % venues.length].name);
}

export function pickScriptVenue(topic = '', seed = Math.random()): ScriptVenue {
  const id = /wedding|dj|power cut/i.test(topic) ? 'wedding'
    : /bank|cashier|coin/i.test(topic) ? 'bank'
      : /barber|haircut/i.test(topic) ? 'barber'
        : /office|intern|printer|meeting/i.test(topic) ? 'office' : '';
  return venues.find((venue) => venue.id === id) ?? choose(venues, seed);
}

export function pickScriptStyle(seed?: number, topic = ''): ScriptStyle {
  if (/3d\s+anime/i.test(topic)) return styles[1];
  if (/2d\s+anime|anime.{0,20}real|real.{0,20}anime/i.test(topic)) return styles[0];
  return choose(styles, seed);
}

export function spokenBudgetLine(topic = ''): string {
  const seconds = requestedSeconds(topic);
  return `Spoken budget: maximum ${Math.floor(seconds * 2.3)} words for ${seconds} seconds at 2.3 words/second; pauses and visual gags need time.`;
}

export function stripMarks(value: string): string {
  return value.trim().replace(/^[\[{(]+|[\]})]+$/g, '').trim();
}

export function cleanSpokenLine(value: string): string {
  return value.replace(/^spoken\s*:\s*/i, '')
    .replace(/(?:\[)?(?:SFX|camera|pause|whisper):?[^\]]*\]?/gi, '')
    .replace(/\b(?:fuck(?:ing)?|shit|bitch|bastard|asshole|bullshit|damn)\b/gi, '[BEEP]')
    .replace(/\b(?:unhurried pace|deadpan delivery|stage direction)\b/gi, '')
    .replace(/\s{2,}/g, ' ').trim();
}

export function cleanScriptReply(raw: string): string {
  const cleaned = raw.split('\n')
    .filter((line) => !/^\s*(?:duration|time|viral_score|research_grounding|logical_angle|hook_strategy)\s*:/i.test(line))
    .map((line) => {
      const spoken = line.match(/^(\s*(?:-\s*)?spoken\s*:\s*)(.*)$/i);
      if (spoken) {
        const marked = spoken[2].match(/^\("(.*)"\)$/);
        if (marked) return spoken[1] + `("${cleanSpokenLine(marked[1])}")`;
        const quoted = spoken[2].replace(/"(.*?)"/, (_match, value: string) => `"${cleanSpokenLine(value)}"`);
        return spoken[1] + (quoted.includes('"') ? quoted : cleanSpokenLine(quoted));
      }
      if (/^\s*(?:title|style)\s*:/i.test(line)) {
        return line.replace(/(["'])\{([^{}]+)\}\1/g, '$1$2$1').replace(/(["'])\[([^\[\]]+)\]\1/g, '$1$2$1');
      }
      if (/^\s*look\s*:/i.test(line)) return line.replace(/\bfixed\s+/gi, '').replace(/\b(?:prop|verbal tic|tic)\s*:\s*/gi, '');
      return line;
    })
    .join('\n')
    .replace(/[\u{1F300}-\u{1FAFF}\u2600-\u27BF]/gu, '')
    .trim();
  if (!/\[BEEP\]/i.test(cleaned) || /\bsfx\s*:[^\n]*\bbeep\b/i.test(cleaned)) return cleaned;
  return /^\s*sfx\s*:/im.test(cleaned)
    ? cleaned.replace(/^(\s*sfx\s*:\s*)(.*)$/im, '$1$2, one short beep')
    : `${cleaned}\nsfx: "one short beep"`;
}

export function hasHindi(text: string): boolean {
  return /[\u0900-\u097F]|\b(?:yaar|bhai|arre|matlab|haan|nahi|bas)\b/i.test(text);
}

export function ensureScriptLook(raw: string): string {
  return /(?:^|\n)\s*style\s*:/i.test(raw) ? raw : raw.replace(/```ya?ml/i, (fence) => `${fence}\n${SCRIPT_LOOK_TEXT}`);
}

export function auditScriptReply(raw: string, topic = '', request = topic): string[] {
  const text = cleanScriptReply(raw);
  const issues: string[] = [];
  if (!/```ya?ml\s*\n[\s\S]+```/i.test(text) && !/^\s*scenes\s*:/im.test(text)) issues.push('no YAML script block');
  if (/^\s*(?:duration|time)\s*:/im.test(raw)) issues.push('timing field in script (use shot numbers)');
  if (!/^\s*(?:-\s*)?shot\s*:/im.test(text)) issues.push('no shot numbers');
  if ((text.match(/^\s*speaker\s*:/gim) ?? []).length < 2) issues.push('no speaker label per scene');
  if ((text.match(/^\s*to\s*:/gim) ?? []).length < 2) issues.push('no addressee label per scene');
  if (/^\s*location:\s*["']?POV\s*:/im.test(text) || /^\s*spoken:\s*.*\b(?:Camera|SFX)\s*:/im.test(raw)) issues.push('instruction text in script');
  if (/\b(?:maximum\s+\d+\s+spoken\s+words|no robotic jargon|product must look competent|visual gag carries the joke|keep the joke clear|make sure it fits)\b/i.test(text)) issues.push('prompt instructions leaked into output');
  if (/^\s*camera\s*:[^\n]*\b(?:35mm|dutch[- ]?tilt|whip[- ]?pan|tracking shot|rack focus|FOV|bokeh)\b/im.test(text)) issues.push('cinematography jargon');
  if (/^\s*location:\s*["']?POV\s*:/im.test(text)) issues.push('POV text in scene');
  if (/\bandrogynous\b/i.test(text)) issues.push('unclear gender in cast look');
  const spoken = [...text.matchAll(/^\s*(?:-\s*)?spoken\s*:\s*(.*)$/gim)].map((match) => cleanSpokenLine(match[1]));
  if (spoken.length) {
    if (!spoken.some(hasHindi)) issues.push('no Hindi words (needs a light mix)');
    const hindiWords = (spoken.join(' ').match(/\b(?:yaar|bhai|arre|matlab|haan|nahi|bas|sahab|ka|ki|mein|ab|main|kya|karun|bolo|bahut|hai|phir|to|karein)\b/gi) ?? []).length;
    const totalWords = spoken.join(' ').split(/\s+/).filter(Boolean).length;
    if (hindiWords / Math.max(1, totalWords) > 0.2) issues.push('too much Hindi (keep it under 20%)');
    if (/\b(?:zindagi|tension|matlab|sahab)\b/i.test(spoken.join(' '))) issues.push('Urdu word in script');
    if (spoken.some((line) => line.split(/\s+/).filter(Boolean).length > 8)) issues.push('spoken line too long');
    const seconds = requestedSeconds(request);
    if (totalWords > Math.floor(seconds * 2.3)) issues.push(`${seconds}-second spoken budget exceeded`);
    if (spoken.some((line) => /\b(?:maximum\s+\d+\s+spoken\s+words|no robotic jargon|product must look competent|visual gag carries the joke|write the script|invent a random topic)\b/i.test(line))) {
      issues.push('instruction text in spoken line');
    }
  }
  if (topic) {
    const sceneText = [...text.matchAll(/^\s*(?:spoken|action|location|visual)\s*:\s*(.*)$/gim)].map((match) => match[1]).join(' ').toLowerCase();
    const searchable = sceneText || text.toLowerCase();
    const keywords = topic.toLowerCase().split(/\W+/).filter((word) => word.length > 3 && !/^(?:write|script|funny|maximum|spoken|words|seconds|about|with|keep|under|product|visual|carry|clear|topic|only|random|specific|everyday|default)$/.test(word));
    if (keywords.length && !keywords.some((word) => searchable.includes(word))) issues.push('topic missing from scenes');
  }
  if (/\b(?:ad|advert|marketing|promote|product|service|brand)\b/i.test(request) &&
      /\b(?:results?\s+in\s+\w+|doubled?|tripled?|increased?|boosted?|\d+(?:\.\d+)?\s*%|(?:₹|\$)\s*\d+|\d+\s+(?:buyers|leads|sales|customers))\b/i.test(text) &&
      !/\b(?:results?\s+in\s+\w+|doubled?|tripled?|increased?|boosted?|\d+(?:\.\d+)?\s*%|(?:₹|\$)\s*\d+|\d+\s+(?:buyers|leads|sales|customers))\b/i.test(request)) {
    issues.push('unsupported marketing claim');
  }
  if (/\b(?:bleep|beep|censor|f-word|swear|profanity)\b/i.test(request) && !/\[BEEP\]/i.test(text)) issues.push('requested beep marker missing');
  if (/^\s*title\s*:/im.test(text) && !/^\s*style\s*:/im.test(text)) issues.push('no style line');
  return issues;
}
