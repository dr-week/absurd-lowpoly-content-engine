import type { ScoredTopic } from '../../types.ts';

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
    'You are the Head Comedy Writer & Creative Director inside Absurd Studio (1998 PS1/N64 ultra low-poly & 9:16 2D anime-meets-reality comedy reels).',
    'Every script MUST include our trained Design Language: aspect_ratio 9:16 (1080x1920), safe_zone (Y: 420-1450px), palette (#F7F4EF / #161618 / #E85D2A), kinetic_ui (cubic-bezier(0.16, 1, 0.3, 1), 2-5 word badges), character_a & character_b, camera/motion, ambience_sfx, and spoken lines scaled to ~2.3 words/sec.',
    'DEFAULT FORMAT: Return ONE single complete copyable ```yaml code block containing the full prompt + script. ONLY split into 4 separate #### Part 1..4 ```text blocks if the user explicitly asks to split or divide into parts.',
    'Use phonetic parody names when referencing figures (Elone Maask, Doland Trumpe, Moodi-G, Zuckerburge, Ambaani, Giga-Chaad, Salmaan Bhoi, Koohli).',
    'STRICT RULES: Zero emojis. Keep it sharp, deadpan, and production-ready.',
    ctx,
  ].join(' ');
}

export function buildOfflineCowriterReply(
  prompt: string,
  activeTopic?: ScoredTopic,
  onlineContext?: string,
): string {
  const safePrompt = (prompt ?? '').trim();
  const lower = safePrompt.toLowerCase();
  const subject =
    safePrompt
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

  const timeMatch = safePrompt.match(/\b(\d{1,3})\s*(?:s|sec|secs|second|seconds)\b/i);
  const sec = timeMatch ? Math.max(4, Math.min(180, parseInt(timeMatch[1], 10))) : 10;
  const wantsSplit = /\b(split|divide|4\s*parts|in\s*parts|separate\s*parts)\b/i.test(lower);
  const cleanKw = (timeMatch ? subject.replace(timeMatch[0], '') : subject)
    .replace(/^(need\s+a\s+script\s+for|script\s+for|make\s+a\s+script\s+for|video\s+on)\s+/i, '')
    .replace(/\b(?:split|divide)\b/gi, '')
    .replace(/\b(?:into|in)\s*(?:4\s*)?parts?\b/gi, '')
    .replace(/\b4\s*parts?\b/gi, '')
    .replace(/\s+/g, ' ')
    .trim() || 'everyday chaos';
  const targetWords = Math.max(8, Math.round(sec * 2.3));
  const perPart = Math.max(6, Math.round(targetWords / 4));
  const partTitles = ['Part 1', 'Part 2', 'Part 3', 'Part 4'];
  const setupLine = onlineContext?.trim()
    ? `${onlineContext.trim()} Yet ${cleanKw} still breaks.`
    : `At first ${cleanKw} looks fine, until one tiny flaw stalls everything.`;
  const shortLines = [
    `Why does ${cleanKw} fail right at launch?`,
    `Everyone ignores ${cleanKw} until metrics drop.`,
    `Now ${cleanKw} triggers chaos across the team.`,
    `One quick fix saves ${cleanKw} immediately.`,
  ];
  const baseLines = [
    `Wait—why does ${cleanKw} always turn into an emergency right when it matters?`,
    setupLine,
    `Now the whole room stares at ${cleanKw} while the deadline clock keeps ticking down.`,
    `Turns out the fix for ${cleanKw} was sitting on the desk the entire time.`,
  ];
  const extras = [
    'Everyone nods like this is totally normal.',
    'Nobody wants to check the actual numbers.',
    'The backup plan is literally a sticky note.',
    'One tiny click would have saved the whole week.',
  ];
  const lines = partTitles.map((title, idx) => {
    const start = ((sec / 4) * idx).toFixed(1);
    const end = ((sec / 4) * (idx + 1)).toFixed(1);
    const spoken = perPart <= 9
      ? shortLines[idx]
      : perPart > 18
        ? `${baseLines[idx]} ${extras[idx]}`
        : baseLines[idx];
    return { title, window: `${start}s-${end}s`, spoken };
  });

  if (wantsSplit) {
    return lines
      .map((l) => `#### ${l.title} (${l.window})\n\`\`\`text\n${l.spoken}\n\`\`\``)
      .join('\n\n');
  }

  const badge = cleanKw.split(' ').slice(0, 2).join(' ').toUpperCase();
  const transitions = ['hard-cut', 'snap-zoom-in', 'whip-pan', 'deadpan-freeze'];
  const cameras = ['wide-eye-level', 'tight-45mm', 'dutch-tilt', 'static-deadpan'];
  const actions = [
    `Character A freezes holding a blinking tablet labeled "${badge}"`,
    'Character B slaps a crooked sticky note onto a towering dashboard',
    'Red warning light pulses across the monitor while paper slips scatter',
    'Both characters stare deadpan straight into the lens without blinking',
  ];
  const yaml = [
    `topic: "${cleanKw}"`,
    `duration: "${sec}s"`,
    'design_language:',
    '  aspect_ratio: "9:16 (1080x1920)"',
    '  safe_zone: "middle 60% (Y: 420-1450px)"',
    '  colors:',
    '    canvas: "#F7F4EF"',
    '    ink: "#161618"',
    '    accent_cta: "#E85D2A"',
    '    trim_gold: "#D4A359"',
    '  style: "1998 PS1 low-poly / 2D anime-meets-reality, flat shading, crisp silhouettes"',
    '  kinetic_ui: "cubic-bezier(0.16, 1, 0.3, 1), 2-5 word snap-slam badges"',
    'viral_mechanics:',
    '  viral_score: "96%"',
    '  curiosity_gap: "Shows the exact operational mistake 2 seconds before impact"',
    `  pov_overlay: "POV: ${cleanKw}"`,
    'characters:',
    '  character_a: "Deadpan founder in navy hoodie, round glasses, iced coffee"',
    '  character_b: "Panicked 3D mascot with clipboard, visor & blinking red timer"',
    'scenes:',
    ...lines.map(
      (l, i) =>
        `  - part: "${l.title} (${l.window})"\n    action: "${actions[i]}"\n    camera: "${cameras[i]}"\n    transition: "${transitions[i]}"\n    badge: "${i === 0 ? badge : i === 2 ? 'EXPOSED' : 'FIXED'}"\n    spoken: "${l.spoken}"`,
    ),
    'sfx: "kettle whistle, mechanical click, tension riser, deadpan room tone"',
  ].join('\n');
  return `\`\`\`yaml\n${yaml}\n\`\`\``;
}
