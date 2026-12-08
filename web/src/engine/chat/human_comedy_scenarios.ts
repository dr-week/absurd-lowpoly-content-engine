export interface HumanComedyScenario {
  topic: string;
  title: string;
  pov: string;
  charA: string;
  charB: string;
  lines: string[];
}

const HUMAN_COMEDY_RE = /\b(what\s+makes\s+us\s+human|human|relatable|overthink|awkward|introvert|brain|sleep|3\s*am|morning|everyday)\b/i;

const HUMAN_SCENARIOS: HumanComedyScenario[] = [
  {
    topic: "the 'you too' reflex",
    title: "Why We Say 'You Too' to Waiters",
    pov: 'Your brain hits autopilot in public',
    charA: '2D cel-shaded anime guy in oversized hoodie holding a real-world iced coffee',
    charB: 'Real-world cafe counter with a blinking tip jar and polite cashier',
    lines: [
      "Waiter says enjoy—I say 'you too'.",
      'My soul quietly leaves the cafe.',
      'Now I must move cities forever.',
      'I rehearsed that order four minutes.',
      'Still nodded like a calm diplomat.',
      'Humanity is just buffering in public.',
    ],
  },
  {
    topic: 'fridge respawn check',
    title: 'Opening the Fridge Hoping Food Spawned',
    pov: 'Checking the empty fridge at midnight',
    charA: '2D cel-shaded anime girl in messy bun and pajamas under real-world fridge glow',
    charB: 'Real-world kitchen lit only by a half-empty refrigerator shelf',
    lines: [
      'Nothing was here—why check again?',
      'Standards drop with every single trip.',
      'First trip wants pasta, third wants ketchup.',
      'The fridge light silently judges me.',
      'Closed it like a defeated detective.',
      'Human hope is checking the fridge twice.',
    ],
  },
  {
    topic: "saying 'on my way' in a towel",
    title: "Texting '5 Mins Away' in a Towel",
    pov: "Time stops when you send 'OMW'",
    charA: '2D cel-shaded anime friend wrapped in a towel staring at a real-world phone',
    charB: 'Real-world bedroom mirror with scattered sneakers and a ticking wall clock',
    lines: [
      "Why text 'leaving now' without socks?",
      'Blaming traffic while still brushing hair.',
      'One shoe vanishes whenever you rush.',
      'Sprinting out pretending nothing happened.',
      'Friends know five minutes means twenty-five.',
      'Confidence is arriving late with iced coffee.',
    ],
  },
  {
    topic: 'overthinking a 2-word text',
    title: "Editing 'Haha Okay' for 14 Minutes",
    pov: 'Turning two words into a thesis',
    charA: '2D cel-shaded anime overthinker curled on a real-world couch under warm lamp light',
    charB: '2D anime tiny brain mascot sweating over a giant real-world smartphone keyboard',
    lines: [
      'Why does one period sound furious?',
      "Fourteen minutes picking 'haha' versus 'lol'.",
      "Deleted three paragraphs, sent 'sounds good'.",
      "Staring at 'typing...' like defusing bombs.",
      'They replied with one thumbs-up anyway.',
      'Overthinking is our free nightly cardio.',
    ],
  },
];

export function isRelatableHumanQuery(query: string): boolean {
  return HUMAN_COMEDY_RE.test(query);
}

export function pickHumanComedyScenario(): HumanComedyScenario {
  return HUMAN_SCENARIOS[Math.floor(Math.random() * HUMAN_SCENARIOS.length)];
}
