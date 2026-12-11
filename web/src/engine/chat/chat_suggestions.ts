export interface DropupSuggestion {
  label: string;
  insertText: string;
  badge: 'topic' | 'next' | 'slash' | 'google' | 'meme';
}

export const SUBJECT_POOL = [
  'an office printer rejects an intern’s one-page resignation and prints 47 pages',
  'a street dog follows an IT engineer into stand-up and barks at the quarterly slides',
  'a bank cashier counts coins at closing while one coin rolls toward freedom',
  'a gym beginner shakes a protein bottle and accidentally foams the trainer’s clipboard',
  'a wedding DJ plays the groom’s alarm ringtone for the first dance',
  'two neighbours negotiate one parking spot with increasingly official paperwork',
  'a bike courier reaches the wrong address and is greeted like a returning hero',
  'a Mumbai commuter guards a tiffin while the train takes one dramatic turn',
  'a dad tries to fix the Wi-Fi by giving the router a motivational speech',
  'a landlord inspects one tiny paint mark like a forensic detective',
  'a hostel Maggi queue forms a committee to decide who owns the last fork',
  'a client says “one last thing” as the video call clock hits midnight',
  'a café barista writes “decaf” on the wrong cup before the Monday meeting',
  'an elevator closes just as a neighbour starts a very long greeting',
  'a museum guide whispers while a motion sensor keeps applauding',
  'a grocery self-checkout accuses a shopper of having one extra banana',
  'a dog walker’s tiny dog refuses to cross a puddle the size of a coin',
  'a new employee brings a lunchbox and finds the office fridge has assigned shelves',
  'a barber turns “just a trim” into a negotiation with a ruler',
  'a phone autocorrects a short apology into a full resignation email',
  'a quiet library printer announces every page like a game-show winner',
  'a delivery rider waits while a customer sends increasingly precise balcony directions',
  'a school photo day starts when one person blinks and the whole class resets',
  'a café customer says “surprise me” then tries to negotiate with the surprise',
];
let _memRecent: string[] = [];
const STYLE_POOL = ['2D anime characters in a real place', '3D anime characters in a real place'];
const DURATION_POOL = [10];
const PART_POOL = [2, 3, 4];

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
      'car viral ad 10s divided in 2 parts anime + real world',
      'car showroom test drive twist 10s cinematic',
      'VoltX EV scooter midnight range test 10s in 3 parts',
      'car midnight drift reel 10s deadpan',
    ],
  },
  {
    keys: ['coffee', 'chai', 'tea', 'brew', 'maggi', 'food', 'samosa', 'zomato', 'swiggy'],
    suggestions: [
      'cold brew coffee viral ad 10s divided in 3 parts anime + real world',
      'chai stall 10s deadpan twist',
      'zomato 1am delivery 10s split in 3 parts',
      '3am hostel maggi horror comedy 10s 2-part',
    ],
  },
  {
    keys: ['goa', 'job', 'fest', 'college', 'event', 'hiring', 'pune'],
    suggestions: [
      'job fair in Goa 10s divided in 2 parts anime + real world',
      'college fest promo in Pune 10s in 3 parts anime style',
      'CareerSnap AI resume builder viral ad 10s cinematic',
    ],
  },
  {
    keys: ['gym', 'protein', 'workout', 'fitness', 'crunch'],
    suggestions: [
      'gym trainer protein scam 10s split in 4 parts',
      'CrunchLab protein bar viral ad 10s anime + real world',
      'gym leg day meme reel 10s in Hinglish',
    ],
  },
  {
    keys: ['dad', 'mom', 'wifi', 'landlord', 'wedding', 'dj', 'breakup', 'hinglish', 'mumbai', 'monsoon'],
    suggestions: [
      'indian dad wifi router 10s in Hinglish',
      'landlord deducting painting charges 10s split in 2 parts',
      'wedding DJ playing sad songs at 1am 10s',
      'Mumbai local train rush 10s in Hinglish',
      'monsoon pothole BMC 10s cinematic',
      'breakup text 10s in Hinglish split in 2 parts',
    ],
  },
  {
    keys: ['ai', 'saas', 'app', 'brand', 'skin', 'serum', 'upi', 'fintech', 'sneaker', 'startup'],
    suggestions: [
      'GlowDrop Vitamin-C Serum viral ad 10s in 2 parts anime + real world',
      'SwiftPay zero-fee UPI app 10s in Hinglish',
      'why startups fail 10s split in 3 parts',
      'Friday 5pm client call 10s deadpan reel',
    ],
  },
];

function rotatePick<T>(arr: T[], seed: number, offset: number): T {
  return arr[Math.abs(seed + offset) % arr.length];
}

// Draw without replacement from the remaining pool so the same topic
// cannot repeat within a session. On first call we shuffle; thereafter we
// pick from the remaining entries and reshuffle when the pool empties.
// Calls with a string argument maintain backward compatibility with the old
// `pickRandomTopic(exclude?: string)` signature.
export function pickRandomTopic(exclude?: string | string[]): string {
  const recent = new Set(readRecentRandomTopics());
  // Normalise the exclude argument: if it is a string, treat it as the old
  // single-topic exclude; if it is an array, treat each element as a topic to skip.
  const excluded = new Set(
    (typeof exclude === 'string' ? [exclude] : (exclude ?? [])).flatMap((s) => { const low = s.toLowerCase(); const hits = SUBJECT_POOL.map((x) => x.toLowerCase()).filter((x) => low.includes(x)); return hits.length ? hits : [low]; }),
  );
  const available = SUBJECT_POOL.filter(
    (s) => !recent.has(s.toLowerCase()) && !excluded.has(s.toLowerCase()),
  );
  if (available.length === 0) {
    rememberRandomTopic('');
    const recent2 = new Set(readRecentRandomTopics());
    const available2 = SUBJECT_POOL.filter(
      (s) => !recent2.has(s.toLowerCase()),
    );
    if (available2.length === 0) {
      return `Write a funny 10-second script about: ${SUBJECT_POOL[Math.floor(Math.random() * SUBJECT_POOL.length)]}. One setup, one clear visual gag, one punchline. Maximum 23 spoken words; visuals stay silent. Style: 2D anime characters in a real place.`;
    }
    const subject = available2[Math.floor(Math.random() * available2.length)];
    rememberRandomTopic(subject);
    return `Write a funny 10-second script about: ${subject}. One setup, one clear visual gag, one punchline. Maximum 23 spoken words; visuals stay silent. Style: 2D anime characters in a real place.
`;
  }
  const subject = available[Math.floor(Math.random() * available.length)];
  rememberRandomTopic(subject);
  return `Write a funny 10-second script about: ${subject}. One setup, one clear visual gag, one punchline. Maximum 23 spoken words; visuals stay silent. Style: 2D anime characters in a real place.
`;
}

function readRecentRandomTopics(): string[] {
  try { return JSON.parse(globalThis.sessionStorage?.getItem('absurd_recent_dice_topics') ?? '[]') as string[]; } catch { return [..._memRecent]; }
}

function rememberRandomTopic(topic: string): void {
  _memRecent = [..._memRecent, topic.toLowerCase()].slice(-(SUBJECT_POOL.length - 1));
  try { globalThis.sessionStorage?.setItem('absurd_recent_dice_topics', JSON.stringify([...readRecentRandomTopics(), topic.toLowerCase()].slice(-(SUBJECT_POOL.length - 1)))); } catch { /* optional storage */ }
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
  const hasDuration = /\b\d{1,3}[\s-]*(?:s|sec|secs|second|seconds)\b/i.test(trimmed);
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
