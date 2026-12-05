import type { ScoredTopic } from '../../types.ts';
import { compileScript } from '../script/script_compiler.ts';

export const CHAT_STARTERS = [
  { title: '5-Beat Hinglish Reel', sub: 'Deadpan society lift audit script', prompt: 'Write a 5-beat Hinglish comedy script about a mandatory Aadhaar scan inside the society lift.' },
  { title: 'Parody World News', sub: 'Elone Maask vs Bengaluru traffic', prompt: 'Pitch 3 absurd breaking-news premises where Elone Maask tries solving Bengaluru traffic.' },
  { title: 'Punch Up My Premise', sub: 'Sharper escalation & deadpan button', prompt: 'Punch up a comedy bit about parents treating an air fryer like nuclear machinery.' },
  { title: '3 Viral Cold-Open Hooks', sub: 'High-retention first 3 seconds', prompt: 'Give me 3 viral hook variants about corporate 9 AM standup meetings.' },
];

export const CHAT_SLASH_CHIPS = [
  { label: 'Anime Reel <10s', prefix: 'Anime Reel YAML (<10s, <80 lines) for: ' },
  { label: '5-Beat Script', prefix: 'Write a 20s 5-Beat script on: ' },
  { label: 'Hinglish Pass', prefix: 'Convert into deadpan Hinglish with cues: ' },
  { label: 'Punch Up Twist', prefix: 'Heighten the escalation and twist for: ' },
  { label: '3 Hooks', prefix: 'Give me 3 cold-open hooks for: ' },
];

export function buildChatSystemPrompt(activeTopic?: ScoredTopic): string {
  const ctx = activeTopic
    ? `Active Studio Topic: "${activeTopic.title}" — ${activeTopic.pitch} (Angle: ${activeTopic.angle}).`
    : 'No active studio topic selected yet.';
  return [
    'You are the Head Comedy Writer inside Absurd Studio (1998 PS1 low-poly deadpan Indian & global parody shorts, plus <10s 9:16 anime-meets-reality YAML reels).',
    'Write sharp, deadpan, visual-first comedy pitches, 20-second 5-Beat Reels scripts, <10s <80-line YAML reel prompts, Hinglish dialogue passes, and A/B viral hooks.',
    'When asked for a script from a keyword or duration, always split it into 4 clearly titled code blocks: #### Part 1 — Hook, #### Part 2 — Setup, #### Part 3 — Escalation, and #### Part 4 — Payoff, each followed by a ```text code block sized to ~2.3 words per second.',
    'Use phonetic parody names when referencing figures (Elone Maask, Doland Trumpe, Moodi-G, Zuckerburge, Ambaani, Giga-Chaad, Salmaan Bhoi, Koohli).',
    'STRICT RULES: Zero emojis. Keep responses concise and structured.',
    ctx,
  ].join(' ');
}

export function buildOfflineCowriterReply(prompt: string, activeTopic?: ScoredTopic): string {
  const lower = prompt.toLowerCase();
  const subject =
    prompt
      .replace(/^(write|make|give me|create|punch up|convert|rewrite|pitch|anime reel yaml[^:]*:)\s*/i, '')
      .replace(/5-beat\s*(script|reel)?\s*(on|for|about)?/i, '')
      .trim() ||
    activeTopic?.title ||
    'Society lift maintenance audit';

  if (lower.includes('anime reel') || lower.includes('yaml')) {
    const cleanSubject = subject.replace(/\d+/g, '').trim() || 'late night snack heist';
    return [
      'reel_concept:',
      '  duration: "<10s"',
      '  aspect_ratio: "9:16"',
      '  motion_treatment: "Kinetic Typography"',
      '  delivery_mode: "narration_hook -> character_self_talk -> character_dialogue_punchline"',
      `  constant_pov_line: "POV: ${cleanSubject.slice(0, 44)}"`,
      'character_consistency:',
      '  rule: "strictly 1 character per frame; keep hair, outfit, and proportions identical"',
      '  character_a: "hot relatable 2D anime guy, rolled-sleeve charcoal overshirt, messy dark hair"',
      '  character_b: "2D anime capybara ops clerk, tiny visor, clipboard, metal pointer"',
      'scenes:',
      '  - time: "0.0-3.0s"',
      '    script_mode: "narration_hook"',
      `    spoken_line: "POV: ${cleanSubject.slice(0, 40)}."`,
      '    active_character: "character_a_only"',
      '    keyword_ui: null',
      '  - time: "3.0-6.2s"',
      '    script_mode: "character_self_talk"',
      '    spoken_line: "Wait—why is everything teetering right now?"',
      '    active_character: "character_b_only"',
      '    keyword_ui: { keyword: "CHAOS", animation: "fast snap-slam" }',
      '  - time: "6.2-9.5s"',
      '    script_mode: "character_dialogue_punchline"',
      '    spoken_line: "Still pretending this was the plan."',
      '    active_character: "character_a_only"',
      '    keyword_ui: { keyword: "DEADPAN", animation: "fast kinetic pop-in" }',
    ].join('\n');
  }

  if (lower.includes('hook')) {
    return [
      `3 Deadpan Hook Variants — ${subject}`,
      `1. [DEADPAN] Nobody reads the notice board until "${subject}" becomes a felony. [PAUSE:0.5s]`,
      `2. [CAMERA:tight] At 6:42 AM, Uncleji declared martial law over ${subject}.`,
      `3. [WHISPER] Three engineers tried fixing ${subject}—two are now selling laminated forms.`,
    ].join('\n\n');
  }

  if (lower.includes('hinglish')) {
    return [
      `Hinglish Deadpan Pass — ${subject}`,
      `[01 Hook] [DEADPAN] Bhai sahab, ${subject} ka matter ab seedha Supreme Society Committee mein gaya hai. [PAUSE:0.6s]`,
      `[02 Setup] Subah 7 baje guard ne register khola aur mera naam red pen se underline kar diya.`,
      `[03 Escalation] [CAMERA:zoom-in] Secretary uncle ne laminated chart nikala [PAUSE:0.5s] aur bola posture ka GST alag lagega.`,
      `[04 Twist] [WHISPER] Pata chala yeh rule pichhle Tuesday se mere hi Wi-Fi router pe chal raha tha. [BEAT]`,
      `[05 Payoff] [DEADPAN] Filhaal maine fine elaichi mein bhar diya hai. [PAUSE:0.8s]`,
    ].join('\n\n');
  }

  const timeMatch = prompt.match(/\b(\d{1,3})\s*(?:s|sec|secs|second|seconds)\b/i);
  if (timeMatch && !lower.includes('anime reel') && !lower.includes('yaml')) {
    const sec = Math.max(4, Math.min(180, parseInt(timeMatch[1], 10)));
    const cleanKw = subject.replace(timeMatch[0], '').trim() || 'everyday chaos';
    const targetWords = Math.max(8, Math.round(sec * 2.3));
    const perPart = Math.max(4, Math.round(targetWords / 4));
    const partTitles = ['Part 1 — Hook', 'Part 2 — Setup', 'Part 3 — Escalation', 'Part 4 — Payoff'];
    const baseLines = [
      `Wait—why does ${cleanKw} always turn into an emergency right when it matters?`,
      `At first ${cleanKw} looks simple, until someone adds one absurd rule nobody approved.`,
      `Now the whole room stares at ${cleanKw} while the deadline clock keeps ticking down.`,
      `Turns out the fix for ${cleanKw} was sitting on the desk the entire time.`,
    ];
    const extras = [
      'Everyone nods like this is totally normal.',
      'Nobody wants to check the actual numbers.',
      'The backup plan is literally a sticky note.',
      'One tiny click would have saved the whole week.',
    ];
    const blocks = partTitles.map((title, idx) => {
      const start = ((sec / 4) * idx).toFixed(1);
      const end = ((sec / 4) * (idx + 1)).toFixed(1);
      const combined = perPart > 18 ? `${baseLines[idx]} ${extras[idx]}` : baseLines[idx];
      const words = combined.split(' ');
      const line = words.slice(0, Math.max(4, perPart)).join(' ').replace(/[.,;:]+$/, '') + (idx === 0 ? '?' : '.');
      return `#### ${title} (${start}s–${end}s)\n\`\`\`text\n${line}\n\`\`\``;
    });
    return blocks.join('\n\n');
  }

  const compiled = compileScript({
    topic: subject.slice(0, 80),
    niche: lower.includes('chaos') || lower.includes('roast') ? 'tech' : 'history',
  });
  return `${compiled.title} (${compiled.totalDurationSec}s · ${compiled.wordCount}w)\n\n${compiled.rehearsalText}`;
}
