export interface DropupSuggestion {
  label: string;
  insertText: string;
  badge: 'topic' | 'next' | 'slash' | 'google' | 'meme';
}

const SUBJECT_POOL = [
  'KalaBrew Cold Brew Coffee',
  'GlowDrop Vitamin-C Serum',
  'VoltX Urban EV Scooter',
  'CareerSnap AI Resume Builder',
  'CrunchLab Protein Bar',
  'Goa Tech Job Fair',
  'Pune Indie College Fest',
  'zomato 1am delivery',
  'indian dad wifi router',
  'monsoon pothole BMC',
  'wedding DJ playing sad songs at 1am',
  'landlord deducting painting charges',
  'street dog adopting an IT engineer in Bangalore',
  '3am hostel maggi',
  'Friday 5pm client call',
  'breakup text',
];

const ANGLE_POOL = [
  'viral ad',
  'curious reel',
  'horror comedy script',
  'deadpan twist',
  'before-and-after demo',
  'POV comedy',
];

const DURATION_POOL = [10, 12, 15, 20, 24, 30];
const PART_POOL = [2, 3, 4];
const STYLE_POOL = [
  'anime + real world',
  'cinematic',
  'in Hinglish',
  '1998 PS1 low-poly',
  'deadpan',
];

const SLASH_SUGGESTIONS: DropupSuggestion[] = [
  { label: '/hinglish — Rewrite in Hinglish', insertText: '/hinglish', badge: 'slash' },
  { label: '/twist — Punch up with sharper twist', insertText: '/twist', badge: 'slash' },
  { label: '/3-hooks — Generate 3 viral hooks', insertText: '/3-hooks', badge: 'slash' },
  { label: '/5-beat — Expand to 5 retention beats', insertText: '/5-beat', badge: 'slash' },
  { label: '/anime-reel — 10s anime-meets-reality reel', insertText: '/anime-reel', badge: 'slash' },
];

const NICHE_AUTOCOMPLETE: Array<{ keys: string[]; suggestions: string[] }> = [
  {
    keys: ['car', 'ev', 'bike', 'suv', 'auto', 'scooter', 'volt'],
    suggestions: [
      'car viral ad 20s divided in 2 parts anime + real world',
      'car showroom test drive twist 15s cinematic',
      'VoltX EV scooter midnight range test 20s in 3 parts',
      'car midnight drift reel 12s deadpan',
    ],
  },
  {
    keys: ['coffee', 'chai', 'tea', 'brew', 'maggi', 'food', 'samosa', 'zomato', 'swiggy'],
    suggestions: [
      'cold brew coffee viral ad 20s divided in 3 parts anime + real world',
      'chai stall 15s deadpan twist',
      'zomato 1am delivery 18s split in 3 parts',
      '3am hostel maggi horror comedy 20s 2-part',
    ],
  },
  {
    keys: ['goa', 'job', 'fest', 'college', 'event', 'hiring', 'pune'],
    suggestions: [
      'job fair in Goa 20s divided in 2 parts anime + real world',
      'college fest promo in Pune 24s in 3 parts anime style',
      'CareerSnap AI resume builder viral ad 15s cinematic',
    ],
  },
  {
    keys: ['gym', 'protein', 'workout', 'fitness', 'crunch'],
    suggestions: [
      'gym trainer protein scam 16s split in 4 parts',
      'CrunchLab protein bar viral ad 15s anime + real world',
      'gym leg day meme reel 10s in Hinglish',
    ],
  },
  {
    keys: ['dad', 'mom', 'wifi', 'landlord', 'wedding', 'dj', 'breakup', 'hinglish', 'mumbai', 'monsoon'],
    suggestions: [
      'indian dad wifi router 15s in Hinglish',
      'landlord deducting painting charges 20s split in 2 parts',
      'wedding DJ playing sad songs at 1am 18s',
      'Mumbai local train rush 12s in Hinglish',
      'monsoon pothole BMC 15s cinematic',
      'breakup text 15s in Hinglish split in 2 parts',
    ],
  },
  {
    keys: ['ai', 'saas', 'app', 'brand', 'skin', 'serum', 'upi', 'fintech', 'sneaker', 'startup'],
    suggestions: [
      'GlowDrop Vitamin-C Serum viral ad 20s in 2 parts anime + real world',
      'SwiftPay zero-fee UPI app 15s in Hinglish',
      'why startups fail 30s split in 3 parts',
      'Friday 5pm client call 10s deadpan reel',
    ],
  },
];

function rotatePick<T>(arr: T[], seed: number, offset: number): T {
  return arr[Math.abs(seed + offset) % arr.length];
}

export function pickRandomTopic(exclude?: string): string {
  for (let attempt = 0; attempt < 6; attempt++) {
    const subject = SUBJECT_POOL[Math.floor(Math.random() * SUBJECT_POOL.length)];
    const angle = ANGLE_POOL[Math.floor(Math.random() * ANGLE_POOL.length)];
    const dur = DURATION_POOL[Math.floor(Math.random() * DURATION_POOL.length)];
    const parts = PART_POOL[Math.floor(Math.random() * PART_POOL.length)];
    const style = STYLE_POOL[Math.floor(Math.random() * STYLE_POOL.length)];
    const useSplit = Math.random() > 0.35;
    const candidate = useSplit
      ? `${subject} ${angle} ${dur}s split in ${parts} parts ${style}`
      : `${subject} ${angle} ${dur}s ${style}`;
    if (!exclude || candidate.toLowerCase() !== exclude.trim().toLowerCase()) {
      return candidate;
    }
  }
  return `${SUBJECT_POOL[0]} ${ANGLE_POOL[0]} 20s split in 2 parts anime + real world`;
}

export function getDropupSuggestions(draft: string, variationSeed = 0): DropupSuggestion[] {
  const raw = draft.trimStart();
  if (!raw) return [];

  if (raw.startsWith('/')) {
    const q = raw.toLowerCase();
    return SLASH_SUGGESTIONS.filter((s) => s.insertText.startsWith(q)).slice(0, 5);
  }

  const trimmed = raw.trim();
  const lower = trimmed.toLowerCase();
  const out: DropupSuggestion[] = [];
  const seen = new Set<string>();
  const push = (item: DropupSuggestion) => {
    const key = item.insertText.toLowerCase();
    if (!seen.has(key) && key !== lower) {
      seen.add(key);
      out.push(item);
    }
  };

  // 1. Niche-aware Google-style phrase completions matching any token in draft
  const tokens = lower.split(/\s+/).filter((t) => t.length >= 2);
  for (const niche of NICHE_AUTOCOMPLETE) {
    if (niche.keys.some((k) => tokens.some((t) => k.startsWith(t) || t.includes(k)))) {
      const len = niche.suggestions.length;
      for (let i = 0; i < len; i++) {
        const s = rotatePick(niche.suggestions, variationSeed, i);
        if (s.toLowerCase().startsWith(lower) || tokens.some((t) => s.toLowerCase().includes(t))) {
          push({ label: s, insertText: s, badge: 'topic' });
        }
      }
    }
  }

  // 2. Structured next-word slot predictions based on what is missing in draft
  const hasDuration = /\b\d{1,3}\s*(?:s|sec|secs|second|seconds)\b/i.test(trimmed);
  const hasParts = /\b(?:split|divide|divided|\d+[\s-]*parts?|(?:two|three|four|five|six)[\s-]*parts?)\b/i.test(trimmed);
  const hasStyle = /\b(anime|real[\s-]*world|cinematic|hinglish|hindi|deadpan|low-?poly)\b/i.test(trimmed);

  if (!hasDuration) {
    const d1 = rotatePick(DURATION_POOL, variationSeed, 0);
    const d2 = rotatePick(DURATION_POOL, variationSeed, 2);
    const p1 = rotatePick(PART_POOL, variationSeed, 1);
    const st = rotatePick(STYLE_POOL, variationSeed, 0);
    push({ label: `${trimmed} ${d1}s ${st}`, insertText: `${trimmed} ${d1}s ${st}`, badge: 'next' });
    push({
      label: `${trimmed} ${d2}s split in ${p1} parts`,
      insertText: `${trimmed} ${d2}s split in ${p1} parts`,
      badge: 'next',
    });
  } else if (!hasParts) {
    const p1 = rotatePick(PART_POOL, variationSeed, 0);
    const p2 = rotatePick(PART_POOL, variationSeed, 1);
    push({ label: `${trimmed} split in ${p1} parts`, insertText: `${trimmed} split in ${p1} parts`, badge: 'next' });
    push({ label: `${trimmed} divided in ${p2} parts`, insertText: `${trimmed} divided in ${p2} parts`, badge: 'next' });
  }

  if (!hasStyle) {
    const s1 = rotatePick(STYLE_POOL, variationSeed, 0);
    const s2 = rotatePick(STYLE_POOL, variationSeed, 1);
    push({ label: `${trimmed} ${s1}`, insertText: `${trimmed} ${s1}`, badge: 'next' });
    push({ label: `${trimmed} ${s2}`, insertText: `${trimmed} ${s2}`, badge: 'next' });
  }

  return out.slice(0, 5);
}

export async function fetchBackendSuggestions(
  baseUrl: string,
  draft: string,
  signal?: AbortSignal,
): Promise<DropupSuggestion[]> {
  const base = baseUrl.trim().replace(/\/+$/, '');
  const q = draft.trim();
  if (!base || q.length < 2 || q.startsWith('/')) return [];
  try {
    const res = await fetch(`${base}/chat/suggest?q=${encodeURIComponent(q)}&limit=4`, { signal });
    if (!res.ok) return [];
    const data = (await res.json()) as { suggestions?: DropupSuggestion[] };
    return Array.isArray(data.suggestions) ? data.suggestions : [];
  } catch {
    return [];
  }
}
