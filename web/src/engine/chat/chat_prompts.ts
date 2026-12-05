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
  const wantsSplit = /\b(split|divide|\d+\s*parts?|in\s*parts?|separate\s*parts?)\b/i.test(lower);
  const countMatch = safePrompt.match(/\b(\d+)\s*parts?\b/i);
  const splitCount = countMatch ? Math.max(2, Math.min(6, parseInt(countMatch[1], 10))) : 4;
  const cleanKw = (timeMatch ? subject.replace(timeMatch[0], '') : subject)
    .replace(/^(need\s+a\s+script\s+for|script\s+for|make\s+a\s+script\s+for|video\s+on)\s+/i, '')
    .replace(/\b(?:split|divide)\b/gi, '')
    .replace(/\b(?:into|in)?\s*\d*\s*parts?\b/gi, '')
    .replace(/\s+/g, ' ')
    .trim() || 'everyday chaos';
  const targetWords = Math.max(8, Math.round(sec * 2.3));
  const perPart = Math.max(6, Math.round(targetWords / 4));
  const partTitles = ['Part 1', 'Part 2', 'Part 3', 'Part 4'];
  const charAPool = [
    '2D anime founder in navy hoodie, round glasses, iced coffee',
    '2D anime ops lead in crisp white shirt, lanyard, cracked phone',
    '1998 PS1 low-poly shopkeeper in mustard vest, tiny clipboard',
    '2D anime intern in oversized denim jacket, dual-screen tablet',
  ];
  const charBPool = [
    '3D pufferfish mascot inflating nervously with a tiny red stamp',
    '2D anime Shiba Inu clerk in a paper visor holding a whistle',
    '3D shoebill stork in a tiny tie staring deadpan at a blinking monitor',
    '3D capybara auditor calmly balancing a wobbling tower of sticky notes',
    '3D mantis shrimp wearing tiny boxing gloves beside a checkout button',
  ];
  const motionPool = ['Mixed Media / Collage', 'Kinetic Typography', '3D Motion Graphics', 'UI/UX Motion'];
  const mechanicPool = [
    { name: 'PS1 Draw-Distance Fog', cue: 'grey 1998 fog swallows the desk two feet away' },
    { name: 'Bureaucracy Overrides Physics', cue: 'a wooden rubber stamp literally warps the floor' },
    { name: 'Abrupt Scale Glitch', cue: 'the mascot shrinks to 1.5ft while the clipboard stays huge' },
    { name: 'T-Pose Floor Clipping', cue: 'the character freezes in T-pose and sinks into the tile' },
  ];
  const seed = [...cleanKw].reduce((acc, ch) => acc + ch.charCodeAt(0), sec) + Math.floor(Math.random() * 100);
  const charA = charAPool[seed % charAPool.length];
  const charB = charBPool[(seed + 2) % charBPool.length];
  const motion = motionPool[seed % motionPool.length];
  const mechanic = mechanicPool[seed % mechanicPool.length];

  const isMarketing = /\b(social media|content|marketing|reel|plan|ad|roas|growth|brand|funnel|hook|views|followers)\b/i.test(cleanKw);
  const isFood = /\b(chai|tea|coffee|maggi|food|samosa|pizza|biryani|cafe|stall|hotel)\b/i.test(cleanKw);
  const isFitness = /\b(gym|workout|protein|trainer|diet|leg day|fitness)\b/i.test(cleanKw);
  const isMoney = /\b(invoice|client|landlord|deposit|salary|rent|tax|gst|upi|budget|startup)\b/i.test(cleanKw);

  const domainBeats = isMarketing
    ? [
        'Posting daily with zero hook is just paying rent to the algorithm.',
        'Everyone obsessed over colors while the first three seconds had zero curiosity.',
        'One broken link in bio quietly leaked forty warm buyers before noon.',
        'Fix the opening line and the deadpan payoff—watch saves double tonight.',
      ]
    : isFood
      ? [
          `He promised ${cleanKw} in two minutes—my watch says twenty.`,
          'The kettle is whistling like an air-raid siren while nobody moves.',
          'Three customers are staring at an empty cup like it owes them rent.',
          'He hands over a paper napkin and whispers, still steeping.',
        ]
      : isFitness
        ? [
            `Trainer said light warm-up for ${cleanKw}—now my soul left my knees.`,
            'He added two plates while smiling like a bank loan officer.',
            'I am gripping a protein shaker like it is an oxygen tank.',
            'Turns out leg day was just walking back to the auto stand.',
          ]
        : isMoney
          ? [
              `Client loved ${cleanKw} on Monday, then vanished by invoice Friday.`,
              'Suddenly everyone is in a week-long meeting with zero signature.',
              'The revised quote now has seventeen fonts and zero due date.',
              'One polite follow-up with a hard cutoff got the transfer in ten minutes.',
            ]
          : [
              `We ignored ${cleanKw} all week—now the whole floor is on fire.`,
              `One tiny unverified tweak turned ${cleanKw} into a three-hour circus.`,
              'Everyone is nodding at the screen while the warning light blinks red.',
              `Five seconds of prep on ${cleanKw} would have saved the entire launch.`,
            ];

  const lines = partTitles.map((title, idx) => {
    const start = ((sec / 4) * idx).toFixed(1);
    const end = ((sec / 4) * (idx + 1)).toFixed(1);
    const spoken = perPart > 18
      ? `${domainBeats[idx]} Nobody blinks while the warning badge snaps in.`
      : domainBeats[idx];
    return { title, window: `${start}s-${end}s`, spoken };
  });

  if (wantsSplit) {
    const merged: Array<{ title: string; window: string; spoken: string }> = [];
    if (splitCount <= lines.length) {
      for (let i = 0; i < splitCount - 1; i++) {
        merged.push({ title: `Part ${i + 1}`, window: lines[i].window, spoken: lines[i].spoken });
      }
      const tailStart = lines[splitCount - 1].window.split('-')[0];
      const tailEnd = lines[lines.length - 1].window.split('-')[1];
      merged.push({
        title: `Part ${splitCount}`,
        window: `${tailStart}-${tailEnd}`,
        spoken: lines.slice(splitCount - 1).map((l) => l.spoken).join(' '),
      });
    } else {
      lines.forEach((l, i) => merged.push({ title: `Part ${i + 1}`, window: l.window, spoken: l.spoken }));
      while (merged.length < splitCount) {
        const idx = merged.length + 1;
        merged.push({ title: `Part ${idx}`, window: `${sec}.0s-${sec}.0s`, spoken: `Final CTA: lock ${cleanKw} before launch.` });
      }
    }
    return merged
      .map((l) => `#### ${l.title} (${l.window})\n\`\`\`text\n${l.spoken}\n\`\`\``)
      .join('\n\n');
  }

  const badge = cleanKw.split(' ').slice(0, 2).join(' ').toUpperCase();
  const transitions = ['hard-cut', 'snap-zoom-in', 'whip-pan', 'deadpan-freeze'];
  const cameras = ['wide-eye-level', 'tight-45mm', 'dutch-tilt', 'static-deadpan'];
  const actions = [
    `character_a_only freezes staring at "${badge}" about to break`,
    `character_b_only slaps a crooked sticky note as ${mechanic.cue}`,
    'character_a_only grips the desk while a red warning badge snaps in',
    'character_b_only stares deadpan into the lens without blinking',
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
    `  motion_treatment: "${motion}"`,
    '  kinetic_ui: "cubic-bezier(0.16, 1, 0.3, 1), 2-5 word snap-slam badges"',
    '  frame_isolation: "strictly 1 character per frame"',
    '  negative_constraints: "ZERO numbers on screen, ZERO neon/sparks/particle clutter"',
    'viral_mechanics:',
    '  viral_score: "97%"',
    '  surprise_score: "96%"',
    '  curiosity_score: "98%"',
    `  surreal_mechanic: "${mechanic.name}"`,
    `  pov_overlay: "POV: ${cleanKw}"`,
    'characters:',
    `  character_a: "${charA}"`,
    `  character_b: "${charB}"`,
    'scenes:',
    ...lines.map(
      (l, i) =>
        `  - part: "${l.title} (${l.window})"\n    action: "${actions[i]}"\n    camera: "${cameras[i]}"\n    transition: "${transitions[i]}"\n    badge: "${i === 0 ? badge : i === 2 ? 'EXPOSED' : 'FIXED'}"\n    spoken: "${l.spoken}"`,
    ),
    'sfx: "1 crisp mechanical click, 1 kettle tension riser, deadpan room tone"',
  ].join('\n');
  return `\`\`\`yaml\n${yaml}\n\`\`\``;
}
