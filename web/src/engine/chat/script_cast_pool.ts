import { cryptoRng } from '../randomizer';

/** One named person. `look` always starts with the gender word, so a video model cannot blur it. */
export interface CastEntry {
  name: string;
  region: string;
  age: number;
  look: string;
}

export interface ScriptCast {
  leadName: string;
  leadLook: string;
  npcName: string;
  npcLook: string;
}

const m = (name: string, region: string, age: number, look: string): CastEntry => ({ name, region, age, look });

export const LEAD_MEN: readonly CastEntry[] = [
  m('Arjun', 'India', 29, 'thin man, 29, Indian, mustard kurta, steel tiffin, chews his pen when nervous'),
  m('Daniel', 'UK', 33, 'tall man, 33, British, white shirt with rolled sleeves, cracked phone, taps the table twice'),
  m('Kenji', 'Japan', 24, 'boyish man, 24, Japanese, oversized denim jacket, wired earphones, repeats his last word'),
  m('Marcus', 'USA', 36, 'broad man, 36, Black American, grey hoodie, gym bottle, talks with his hands'),
  m('Tunde', 'Nigeria', 31, 'lean man, 31, Nigerian, green print shirt, faded cap, laughs before his own joke'),
  m('Rafael', 'Brazil', 27, 'man, 27, Brazilian, yellow football jersey, old keys, says "so" before each point'),
  m('Lukas', 'Germany', 38, 'tall man, 38, German, navy work jacket, folded map, checks his watch twice'),
  m('Jae-won', 'Korea', 26, 'man, 26, Korean, black bomber jacket, phone tripod, never blinks'),
  m('Ahmed', 'Egypt', 35, 'man, 35, Egyptian, sand shirt, tea glass, drums his fingers when waiting'),
  m('Diego', 'Mexico', 30, 'man, 30, Mexican, grey shirt, paper folder, mouths the words he reads'),
];

export const LEAD_WOMEN: readonly CastEntry[] = [
  m('Priya', 'India', 34, 'short woman, 34, Indian, teal cotton saree, jhola bag, says "matlab" before each point'),
  m('Emma', 'UK', 27, 'woman, 27, British, grey hoodie and gold hoops, neon water bottle, talks with her hands'),
  m('Yuki', 'Japan', 25, 'small woman, 25, Japanese, white blouse, tablet stylus, covers her mouth when shocked'),
  m('Grace', 'USA', 32, 'woman, 32, Black American, blue blazer, lanyard, counts on her fingers'),
  m('Amara', 'Nigeria', 29, 'woman, 29, Nigerian, yellow headwrap, cloth bag, claps once per point'),
  m('Sofia', 'Brazil', 31, 'woman, 31, Brazilian, red blouse, bright phone case, raises one eyebrow'),
  m('Hannah', 'Canada', 28, 'tall woman, 28, Canadian, green flannel shirt, paper cup, tucks hair behind her ear'),
  m('Min-seo', 'Korea', 24, 'woman, 24, Korean, beige cardigan, small notebook, says "okay" then pauses'),
  m('Layla', 'UAE', 37, 'woman, 37, Emirati, cream abaya, leather folder, speaks very slowly'),
  m('Camila', 'Mexico', 26, 'woman, 26, Mexican, denim jacket, takeaway bag, points with her chin'),
];

export const NPC_MEN: readonly CastEntry[] = [
  m('Vikram', 'India', 52, 'round man, 52, Indian, safari shirt and thick moustache, red rubber stamp, speaks slowly'),
  m('Oliver', 'UK', 61, 'old man, 61, British, brown cardigan, steel torch, clicks his tongue'),
  m('Hiroshi', 'Japan', 48, 'lean man, 48, Japanese, grey suit, laminated list, reads names out loud'),
  m('Samuel', 'USA', 45, 'tall man, 45, Black American, khaki uniform, whistle, taps the badge twice'),
  m('Chidi', 'Nigeria', 40, 'broad man, 40, Nigerian, orange vest, hand trolley, grunts instead of words'),
  m('Pedro', 'Brazil', 57, 'man, 57, Brazilian, straw hat, paper ledger, wipes his forehead'),
  m('Franz', 'Germany', 66, 'old man, 66, German, tweed jacket, brass ruler, clears his throat'),
  m('Sung-ho', 'Korea', 43, 'man, 43, Korean, shop apron, box cutter, bows after each answer'),
  m('Omar', 'Morocco', 50, 'man, 50, Moroccan, brown djellaba, prayer beads, nods slowly'),
  m('Bruno', 'Italy', 55, 'round man, 55, Italian, striped shirt, espresso cup, shrugs with both hands'),
];

export const NPC_WOMEN: readonly CastEntry[] = [
  m('Meera', 'India', 68, 'old woman, 68, Indian, printed saree and wool shawl, steel torch, clicks her tongue'),
  m('Charlotte', 'UK', 45, 'woman, 45, British, starched blouse and red bindi-sized brooch, paper ledger, never blinks'),
  m('Aiko', 'Japan', 22, 'young woman, 22, Japanese, shop apron, weighing scale, quotes rules'),
  m('Blessing', 'Nigeria', 39, 'woman, 39, Nigerian, bold print dress, calculator, laughs at her own rules'),
  m('Valeria', 'Brazil', 33, 'woman, 33, Brazilian, white lab coat, clipboard, snaps her fingers once'),
  m('Ingrid', 'Sweden', 59, 'tall woman, 59, Swedish, wool coat, reading glasses, says "hmm" before speaking'),
  m('Ji-woo', 'Korea', 47, 'woman, 47, Korean, grey cardigan, phone wallet, tilts her head when doubtful'),
  m('Fatima', 'Morocco', 62, 'woman, 62, Moroccan, long coat, wicker basket, mutters a count'),
  m('Rosa', 'Italy', 70, 'old woman, 70, Italian, black dress, wooden spoon, points it like a pen'),
  m('Nora', 'Canada', 30, 'woman, 30, Canadian, beanie and puffer vest, delivery scanner, stamps her feet'),
];

const RECENT_KEY = 'absurd_cast_recent_v1';
const RECENT_MAX = 12;

function readRecent(): string[] {
  try {
    const raw = globalThis.localStorage?.getItem(RECENT_KEY);
    return raw ? (JSON.parse(raw) as string[]).slice(-RECENT_MAX) : [];
  } catch {
    return [];
  }
}

function remember(names: string[]): void {
  try {
    const next = [...readRecent().filter((n) => !names.includes(n)), ...names].slice(-RECENT_MAX);
    globalThis.localStorage?.setItem(RECENT_KEY, JSON.stringify(next));
  } catch {
    // storage is optional; repeats only matter when it works
  }
}

/** Young topic words need a young lead, so an intern never looks 60. */
const YOUNG_RE = /\b(intern|student|teen|college|kid|young|new\s+joiner|apprentice)\b/i;
const OLD_RE = /\b(uncle|aunty|grand|landlord|professor|boss|manager|principal|senior|retired)\b/i;

const ageBand = (topic: string): 'young' | 'mid' | 'old' =>
  YOUNG_RE.test(topic) ? 'young' : OLD_RE.test(topic) ? 'old' : 'mid';

const fitsAge = (entry: CastEntry, band: 'young' | 'mid' | 'old'): boolean =>
  band === 'young' ? entry.age <= 30 : band === 'old' ? entry.age >= 40 : entry.age >= 26 && entry.age <= 45;

const pickOne = <T>(list: readonly T[], rng: number): T => list[Math.floor(rng * list.length) % list.length];

/**
 * Picks a lead and a side character from the world pool.
 * It skips the names used in the last few scripts, so the cast does not repeat.
 */
export function pickWorldCast(topic = '', seed = cryptoRng()): ScriptCast {
  const rng = Math.abs(seed) * 1_000_003;
  const leadBand = ageBand(topic);
  const npcBand = leadBand === 'young' ? 'mid' : 'old';
  const recent = readRecent();

  const fresh = <T extends CastEntry>(list: readonly T[], band: 'young' | 'mid' | 'old') => {
    const byAge = list.filter((e) => fitsAge(e, band));
    const byAgePool = byAge.length ? byAge : list;
    const unseen = byAgePool.filter((e) => !recent.includes(e.name));
    return unseen.length ? unseen : byAgePool;
  };

  const leadPool = fresh(Math.floor(rng) % 2 === 0 ? LEAD_MEN : LEAD_WOMEN, leadBand);
  const npcPool = fresh(Math.floor(rng / 2) % 2 === 0 ? NPC_MEN : NPC_WOMEN, npcBand);
  const lead = pickOne(leadPool, rng);
  const npc = pickOne(npcPool, rng / 3);
  remember([lead.name, npc.name]);
  return { leadName: lead.name, leadLook: lead.look, npcName: npc.name, npcLook: npc.look };
}
