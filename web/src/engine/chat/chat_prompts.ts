import type { ScoredTopic } from '../../types.ts';
import { buildAlgorithmSignals } from '../script/algorithm_signals.ts';
import { resolveHookType } from '../script/hook_archetypes.ts';
import { assignRetentionTag } from '../script/retention_pacing.ts';
import { buildClearTitleAndPov } from '../script/topic_improver.ts';
import { isRelatableHumanQuery, pickHumanComedyScenario } from './human_comedy_scenarios.ts';
import { pickScriptCast, pickScriptStyle, pickScriptVenue, SCRIPT_BANS, SCRIPT_LAWS, SECTION_MARKS, spokenBudgetLine } from './script_laws.ts';

export const CHAT_STARTERS = [
  { title: '5-Beat Hinglish Reel', sub: 'Deadpan society lift audit script', prompt: 'Write a 5-beat, 10-second Hinglish comedy script about a mandatory Aadhaar scan inside the society lift.' },
  { title: 'Parody World News', sub: 'Elone Maask vs Bengaluru traffic', prompt: 'Pitch 3 absurd breaking-news premises where Elone Maask tries solving Bengaluru traffic.' },
  { title: 'Punch Up My Premise', sub: 'Sharper escalation & deadpan button', prompt: 'Punch up a comedy bit about parents treating an air fryer like nuclear machinery.' },
  { title: '3 Viral Cold-Open Hooks', sub: 'High-retention first 3 seconds', prompt: 'Give me 3 viral hook variants about corporate 9 AM standup meetings.' },
];

export const CHAT_SLASH_CHIPS = [
  { label: 'Anime Reel <10s', prefix: 'Anime Reel YAML (<10s, <80 lines) for: ' },
  { label: '5-Beat Script', prefix: 'Write a 10s 5-Beat script on: ' },
  { label: 'Hinglish Pass', prefix: 'Convert into deadpan Hinglish with cues: ' },
  { label: 'Punch Up Twist', prefix: 'Heighten the escalation and twist for: ' },
  { label: '3 Hooks', prefix: 'Give me 3 cold-open hooks for: ' },
];

export function buildChatSystemPrompt(activeTopic?: ScoredTopic, userPrompt = ''): string {
  const ctx = activeTopic
    ? `Active Studio Topic: "${activeTopic.title}" — ${activeTopic.pitch} (Angle: ${activeTopic.angle}).`
    : 'No active studio topic selected yet.';
  const cast = pickScriptCast(undefined, `${activeTopic?.title ?? ''} ${userPrompt}`);
  const venue = pickScriptVenue(`${activeTopic?.title ?? ''} ${userPrompt}`);
  const style = pickScriptStyle(undefined, `${activeTopic?.title ?? ''} ${userPrompt}`);
  return [
    'You are the Head Comedy Writer & Creative Director inside Absurd Studio (vertical 9:16 deadpan Hinglish comedy reels).',
    'NO-SLOP LAW: concrete human comedy only. No filler openers, no life advice, no rule talk. Ban lines like "Everything looks fine at first glance" or "Why does everyone miss this rule?". Name one prop or number from the user topic in scene 1 and call it back in scene 5.',
    'Treat the latest user request as the source of truth: identify its topic and product name, do not invent a replacement topic, and never quote or copy its instructions into spoken lines. Default to 10 seconds unless the user specifies a duration. Keep every spoken line within the total spoken-word budget.',
    SCRIPT_LAWS,
    SCRIPT_BANS,
    spokenBudgetLine(`${activeTopic?.title ?? ''} ${userPrompt}`),
    SECTION_MARKS,
    `LOCKED CAST: ${cast.leadName} — ${cast.leadLook}. ${cast.npcName} — ${cast.npcLook}. Use only these two people. Add no third person, no crowd and no extra name. Copy each look word for word and keep the gender word first.`,
    `LOCKED PLACE: ${venue.name}. One scene per corner, in this order: ${venue.zones.join(' | ')}.`,
    `LOCKED LOOK: ${style.label}. ${style.vidDesc} Copy this look. Never name a studio, a painter, a game console or an art movement.`,
    'STRUCTURE LAW: 5 beats in this order: hook mid-action, false assumption, escalation, twist, callback punchline with the reveal word last.',
    'BANNED WORDS: never use internal percent scores, "viral", "algorithm", "engagement", "content", or corporate tech jargon in a script.',
    'GAG_FIRST: the joke lives in the picture, not the spoken line. Every shot has ONE small physical gag: a prop held wrong, a face frozen, a machine that wins, a body that fails, an object left behind, an object growing, an object shrinking, an object sliding away, an object misread, the wrong object chosen, the thing disobeying the person, the person disobeyed by the thing. action: names the gag plainly. camera: names one move only, no lens/film/FOV. sfx: names the punch sound for that shot only. If a spoken line explains the gag, cut the line. If the gag is a running bit, repeat the object, not the joke. Pick one gag per beat. Economy rhythm: one beat is ONE thing, ONE gesture, ONE beat of silence.',
    'NEVER include internal evaluation percentages (97%, 96%), CSS cubic-bezier curves, pixel coordinates, or internal research notes in the output. NEVER write your thinking, a plan, a checklist or a draft. Start the reply with ```yaml and end it with ```. If you cannot write the script, write nothing.',
    'Use phonetic parody names when referencing figures (Elone Maask, Doland Trumpe, Moodi-G, Zuckerburge, Ambaani, Giga-Chaad, Salmaan Bhoi, Koohli).',
    'STRICT RULES: Zero emojis. Keep it sharp, deadpan, and production-ready. Replace spoken profanity with a literal [BEEP] marker and one short beep SFX cue; output remains a text prompt and does not render audio.',
    ctx,
  ].join(' ');
}

export function buildOfflineCowriterReply(
  prompt: string,
  activeTopic?: ScoredTopic,
): string {
  const safePrompt = (prompt ?? '').trim();
  const lower = safePrompt.toLowerCase();
  const inferredTopic = safePrompt.match(
    /(?:topic only\s*:\s*|script\s*:\s*|script\s+(?:about|on|for)\s+)(.+?)(?=[.!?](?:\s|$)|;|$)/i,
  )?.[1]?.trim();
  const subject = inferredTopic ||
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

  if (
    (/\b(?:3\s*hooks?|hook\s+variants|cold-open\s+hooks?)\b/i.test(lower) || lower.startsWith('/3-hooks')) &&
    !/\b\d{1,3}\s*(?:s|sec|secs|second|seconds)\b/i.test(lower)
  ) {
    return [
      `3 Deadpan Hook Variants — ${subject}`,
      `1. [DEADPAN] Nobody reads the notice board until "${subject}" becomes a felony. [PAUSE:0.5s]`,
      `2. [CAMERA:tight] At 6:42 AM, Uncleji declared martial law over ${subject}.`,
      `3. [WHISPER] Three engineers tried fixing ${subject}—two are now selling laminated forms.`,
    ].join('\n\n');
  }

  if (/\b(summarize|summary|tl;?dr|explain\s+this)\b/i.test(lower)) {
    const bodyText = safePrompt.replace(/^(summarize|summary|tl;?dr|explain\s+this)\s*[:-]?\s*/i, '').trim() || activeTopic?.pitch || subject;
    const tldr = bodyText.split(/(?<=[.!?])\s+/).slice(0, 2).join(' ').trim();
    return [
      `Summary — ${activeTopic?.title ?? subject.slice(0, 48)}`,
      `TL;DR: ${tldr}`,
      `Next move: Lead with the sharpest question in the first 2 seconds and save the payoff for the final beat.`,
    ].join('\n\n');
  }

  if (lower === '/hinglish' || (lower.includes('hinglish') && !/\b\d{1,3}\s*(?:s|sec|secs|second|seconds)\b/i.test(lower) && !/\b(split|divide|divided|parts?)\b/i.test(lower))) {
    return [
      `Hinglish Deadpan Pass — ${subject}`,
      `[01 Hook] [DEADPAN] Bhai sahab, ${subject} ka matter ab seedha Supreme Society Committee mein gaya hai. [PAUSE:0.6s]`,
      `[02 Setup] Subah 7 baje guard ne register khola aur mera naam red pen se underline kar diya.`,
      `[03 Escalation] [CAMERA:zoom-in] Secretary uncle ne laminated chart nikala [PAUSE:0.5s] aur bola posture ka GST alag lagega.`,
      `[04 Twist] [WHISPER] Pata chala yeh rule pichhle Tuesday se mere hi Wi-Fi router pe chal raha tha. [BEAT]`,
      `[05 Payoff] [DEADPAN] Filhaal maine fine elaichi mein bhar diya hai. [PAUSE:0.8s]`,
    ].join('\n\n');
  }

  const timeMatch = safePrompt.match(/\b(\d{1,3})[\s-]*(?:s|sec|secs|second|seconds)\b/i);
  const sec = timeMatch ? Math.max(3, Math.min(180, parseInt(timeMatch[1], 10))) : 10;
  const wordToNum: Record<string, number> = { two: 2, three: 3, four: 4, five: 5, six: 6 };
  const wantsSplit = /\b(split|divide|divided|\d+[\s-]*parts?|(?:two|three|four|five|six)[\s-]*parts?|in\s*parts?|separate\s*parts?)\b/i.test(lower);
  const countMatch = safePrompt.match(/\b(\d+|two|three|four|five|six)[\s-]*parts?\b/i);
  const splitCount = countMatch
    ? Math.max(2, Math.min(6, wordToNum[countMatch[1].toLowerCase()] ?? parseInt(countMatch[1], 10)))
    : 4;
  const beatCount = wantsSplit ? splitCount : 4;

  const rawCleanKw = (timeMatch ? subject.replace(timeMatch[0], '') : subject)
    .replace(/^.*?\b(?:script|ad|reel)\s+(?:for|about|on)\s+(?:a\s+|an\s+)?/i, '')
    .replace(/\b(?:there\s+is\s+(?:a|an)\s+|so\s+we\s+want\s+to\s+make\s+(?:a|an)\s+|to\s+promote\s+it)\b/gi, '')
    .replace(/^(?:i\s+)?(?:need|want)\s+(?:a\s+|an\s+)?/i, '')
    .replace(/\bwith\s+(?:a\s+)?mix\s+of\s+anime\s+(?:and|plus|\+)\s+real[\s-]*world\b/gi, '')
    .replace(/\banime\s*(?:\+|plus|and)\s*real(?:[\s-]*world)?(?:\s+animation)?\b/gi, '')
    .replace(/\b(?:split|divide|divided)\b/gi, '')
    .replace(/\b(?:with|into|in)?[\s-]*(?:\d+|two|three|four|five|six)?[\s-]*parts?\b/gi, '')
    .replace(/\b(?:cinematic|realistic|2d\s+anime|anime|real[\s-]*world|real|animation|script|deadpan|in\s+hinglish|hinglish|random|funny|relatable|comedy|humou?r|pov|absurd|hilarious)\b/gi, '')
    .replace(/^(?:i\s+|we\s+)?(?:for|with|in|from|on|at|to|of|about)\b\s*[:.,-]?\s*(?:a\s+|an\s+)?/i, '')
    .replace(/^(?:i|we)\s+/i, '')
    .replace(/(?:[\s.,;:+?-]|\b(?:from|with|for|in|at|of|under|style)\b)+$/i, '')
    .replace(/[\s.,;:+?-]+/g, ' ')
    .trim() || 'everyday chaos';

  const bizScenarios = [
    {
      topic: 'Cloud Kitchen Discount Trap',
      title: 'Why 50% Off Killed This Cloud Kitchen',
      pov: 'Running 50% off ads with zero repeat plan',
      lines: [
        'Fifty percent off ads packed orders on day one.',
        'Zero follow-up message meant nobody ever reordered full price.',
        'Delivery commissions ate every rupee of margin overnight.',
        'Three-word menu names beat twenty-word gourmet paragraphs.',
        'One WhatsApp reorder card saved twenty percent of buyers.',
        'Fix retention before buying another click.',
      ],
    },
    {
      topic: 'D2C Skincare Hook Failure',
      title: 'Three Seconds That Burned ₹80k in Ads',
      pov: 'Opening a skincare ad with a slow logo',
      lines: [
        'Two-second logo intro lost eighty percent of scrollers immediately.',
        'Nobody cares about brand story before seeing the skin problem.',
        'Muted captions were missing while viewers watched on transit.',
        'Switching to a raw texture close-up tripled thumb-stops.',
        'One real customer reaction beat four studio glam shots.',
        'Hook the pain in second one.',
      ],
    },
    {
      topic: 'Boutique Gym Lead Leak',
      title: '100 Gym Leads, Zero Calls Back',
      pov: 'Paying for leads nobody replies to',
      lines: [
        'Hundred Instagram leads landed in a dead spreadsheet.',
        'Calling forty-eight hours later meant everyone joined next door.',
        "Generic 'DM for price' scared away shy beginners.",
        'Posting a clear trial pass doubled same-day bookings.',
        'Five-minute WhatsApp voice notes closed half the waitlist.',
        'Speed beats ad budget every time.',
      ],
    },
    {
      topic: 'Streetwear Drop Trust Gap',
      title: 'Sold Out Vibe, Zero Checkout Trust',
      pov: 'Hype reels linking to a sketchy checkout',
      lines: [
        'Viral reel drove ten thousand clicks to a broken bio link.',
        'Zero sizing chart made buyers abandon carts at checkout.',
        'Hidden shipping fees appeared only on the final screen.',
        'Adding real fit videos and upfront shipping saved the drop.',
        'Clear return badges turned lurkers into first-time buyers.',
        'Never break trust at checkout.',
      ],
    },
    {
      topic: 'Danger.Labs Social and Website Services',
      title: 'The Bio Link Side Quest',
      pov: 'A business has good services but a confusing online front door',
      lines: [
        'Bio link starts a side quest.',
        'Danger.Labs makes short social videos.',
        'One neat handoff keeps the message consistent.',
        'Websites and branding clarify the offer.',
        'No customer needs a treasure map.',
        'Automation handles busywork quietly.',
      ],
    },
  ];
  const dangerLabsScenario = bizScenarios.find((scenario) => scenario.topic.startsWith('Danger.Labs'));
  const isRandomBizMkt =
    /\b(random|why\s+fail|fail(?:ing|ure)?|problems?)\b/i.test(safePrompt) &&
    /\b(business|marketing|brand|startup|shop|company)\b/i.test(safePrompt);
  const bizScenario = /danger\s*\.\s*labs/i.test(safePrompt)
    ? dangerLabsScenario
    : isRandomBizMkt
    ? bizScenarios[Math.floor(Math.random() * bizScenarios.length)]
    : null;
  const hasNamedTopic = /\b(?:about|on|for)\s+(?:a\s+|an\s+|the\s+)?[a-z0-9]/i.test(safePrompt) || Boolean(inferredTopic);
  const humanScenario =
    !bizScenario && !hasNamedTopic && isRelatableHumanQuery(safePrompt)
      ? pickHumanComedyScenario()
      : null;
  const cleanKw = bizScenario ? bizScenario.topic : humanScenario ? humanScenario.topic : rawCleanKw;
  const shortKw = cleanKw.split(/\s+/)
    .filter((word) => !/^(?:a|an|the|vs|at|in|on|by)$/i.test(word))
    .slice(0, 4)
    .join(' ') || cleanKw.slice(0, 32);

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
  const animeRealCharAPool = [
    '2D cel-shaded anime founder in navy hoodie, round glasses, iced coffee',
    '2D cel-shaded anime marketing lead in crisp white shirt, lanyard, cracked phone',
    '2D cel-shaded anime shop owner in mustard apron, holding a glowing tablet',
    '2D cel-shaded anime strategist in oversized denim jacket, dual-screen laptop',
  ];
  const animeRealCharBPool = [
    'Real-world storefront desk with blinking POS terminal and ringing phone',
    '2D anime Shiba Inu ops clerk in a paper visor beside a real-world laptop',
    'Real-world sunlit studio table stacked with unshipped parcel boxes',
    '2D anime capybara auditor calmly stamping real-world printed ad invoices',
  ];
  const seed = [...cleanKw].reduce((acc, ch) => acc + ch.charCodeAt(0), sec) + Math.floor(Math.random() * 100);
  let charA = charAPool[seed % charAPool.length];
  let charB = charBPool[(seed + 2) % charBPool.length];

  const qAll = `${cleanKw} ${safePrompt}`;
  const isHinglish = /\b(hinglish|hindi|desi|yaar|bhai|papa|mummy)\b/i.test(qAll);
  const isAutoAd = /\b(car|bike|ev|suv|sedan|supercar|engine|headlight|drift|highway|automobile|showroom|test drive)\b/i.test(qAll);
  const isEvent = /\b(job fair|hiring|walk-?in|career|recruitment|event|expo|workshop|festival|college fest|fest|goa|promote|promo)\b/i.test(qAll);
  const isWedding = /\b(wedding|dj|baraat|sangeet|shaadi)\b/i.test(qAll);
  const isLandlord = /\b(landlord|deposit|painting charges|broker|flatmate)\b/i.test(qAll);
  const isFood = /\b(chai|tea|coffee|cold brew|maggi|food|samosa|pizza|biryani|cafe|stall|hotel)\b/i.test(qAll);
  const isFitness = /\b(gym|workout|protein|trainer|diet|leg day|fitness)\b/i.test(qAll);
  const isBrandAd = /\b(brand|skincare|serum|sneaker|app|saas|ai\s+resume|builder|fintech|upi\s+app|d2c|launch|product)\b/i.test(qAll);
  const isMoney = /\b(invoice|client|salary|rent|tax|gst|upi|budget|startup|pitch|deck|founder)\b/i.test(qAll);
  const isMarketing = /\b(social media|content|marketing|roas|growth|funnel|hook|algorithm)\b/i.test(qAll);

  const sixBeats: string[] = bizScenario
    ? bizScenario.lines
    : humanScenario
      ? humanScenario.lines
      : isEvent
    ? [
        `Skipping ${cleanKw}? Bold move for your career.`,
        '2D anime lightning cracks as recruiters open portfolios live.',
        'Real-world venue, zero endless portals—just walk in and pitch.',
        'One app QR scan locks your interview slot in seconds.',
        'Your friend still refreshing job boards misses every callback.',
        `Show up sharp—${cleanKw} spots do not wait.`,
      ]
    : isAutoAd
      ? [
          'Everyone thinks it is a normal sedan—until the headlights wake up.',
          '2D anime speedlines slice across wet midnight asphalt.',
          'One silent downshift turns traffic into frozen low-poly statues.',
          'Wait—why does a family car sound like a jet?',
          'Zero chrome flex, pure midnight aerodynamics.',
          'Book the test drive before the showroom closes.',
        ]
      : isWedding
        ? [
            '1 AM wedding DJ promises new songs—hall hears a sad 2009 remix.',
            'Uncle in velvet blazer freezes mid-bhangra with one raised foot.',
            'Groom cousin runs at the console waving fifty rupees.',
            'Track skips straight into one slow 2009 heartbreak remix.',
            'Half the hall starts crying over one butter chicken pouch.',
            'One dhol beat later, the hall forgets the first song anyway.',
          ]
        : isLandlord
          ? [
              `Moved out spotless—${cleanKw} suddenly needs a museum restoration.`,
              'He points at one invisible scratch like it is a crime scene.',
              'Broker vanishes faster than Wi-Fi during a thunderstorm.',
              'Invoice arrives with three coats of imaginary Italian paint.',
              'You send the move-in photos from day one.',
              'Silence on WhatsApp—deposit lands in five minutes.',
            ]
          : isHinglish
            ? [
                `Bhai, ${cleanKw} ka scene full serious hai.`,
                'Plan simple tha—phir sab ulta pad gaya.',
                'Group chat mein sab expert ban rahe hain.',
                'Sab ek dusre ko dekh ke chup hain.',
                'Ab backup plan sirf chai aur dua hai.',
                'Ek second mein game palat gaya. Khatam. Tata. Goodbye.',
              ]
            : isFood
              ? [
                  `He promised one plate of Maggi in two minutes—my watch says twenty.`,
                  'Whistle shrieks like a bad alarm while nobody moves.',
                  'Steam fogs one lens; the pot boils with a nervous cover.',
                  'Three customers stare at one untouched fork.',
                  'Extra Maggi packet costs extra patience this morning.',
                  'He slides one paper napkin across the counter: still hot.',
                ]
              : isFitness
                ? [
                    'Signed up, yaar. Left with a water bottle.',
                    'Told the water bottle is basically poison now.',
                    'First turn is fine until the water bottle starts walking.',
                    'Water bottle rolls under the mat, out of reach.',
                    'The water bottle vibrates and sprays the trainer in the face.',
                    'Still drinking from the water bottle label for the gym.',
                  ]
                : isBrandAd
                  ? [
                      `Why is everyone suddenly switching to ${cleanKw}?`,
                      'Old routine takes twenty steps—this takes one tap.',
                      'Watch the real-world side-by-side test in real time.',
                      'Zero fake hype, just results you see in five seconds.',
                      'Your group chat is already asking for the link.',
                      `Try ${cleanKw} once before the drop sells out.`,
                    ]
                  : isMoney
                    ? [
                        `Client loved ${cleanKw} Monday, vanished by invoice Friday.`,
                        'Everyone enters a week-long meeting with zero signature.',
                        'The revised deck has seventeen fonts and zero numbers.',
                        'Accounting asks for one more stamp before month-end.',
                        'Weekend reminder email gets an out-of-office reply.',
                        'One polite cutoff got the transfer in ten minutes.',
                      ]
                    : isMarketing
                      ? [
                          'Posting daily with zero hook pays rent to the algorithm.',
                          'Everyone picked fonts while opening tension stayed zero.',
                          'Ad spend burns overnight on a broken checkout button.',
                          'One broken bio link leaked forty warm buyers.',
                          'Comment section asks for the price nobody replied to.',
                          'Fix the first line and watch saves double.',
                        ]
                        : cleanKw.split(' ').length >= 4
                        ? [
                            `Thought ${shortKw} would be quick, yaar.`,
                            'One small thing jams.',
                            'Everyone stares.',
                            'Nobody volunteers.',
                            'The machine prints a resignation.',
                            'Overtime wins again, bhai.',
                          ]
                        : [
                            `Why does ${cleanKw.split(' ').slice(0, 3).join(' ')} go sideways fast?`,
                            'Everything looks normal for three seconds.',
                            'Then one tiny detail ruins it.',
                            'Your friend just stares instead of helping.',
                            'Backup plan is hoping nobody noticed.',
                            'That is why you plan ahead.',
                          ];

  const selectedBeats: string[] =
    beatCount <= 2
      ? [sixBeats[0], sixBeats[5]]
      : beatCount === 3
        ? [sixBeats[0], sixBeats[2], sixBeats[5]]
        : beatCount === 4
          ? [sixBeats[0], sixBeats[1], sixBeats[3], sixBeats[5]]
          : beatCount === 5
            ? [sixBeats[0], sixBeats[1], sixBeats[2], sixBeats[3], sixBeats[5]]
            : sixBeats.slice(0, 6);

  const hasAnimeReal = /\b(anime|real[\s-]*world|cinematic|realistic)\b/i.test(safePrompt);
  const draftSeed = (Math.abs(seed) % 997) / 997;
  const draftStyle = pickScriptStyle(draftSeed, safePrompt);
  const draftCast = pickScriptCast(draftSeed, safePrompt);
  const draftEnvs = pickScriptVenue(`${cleanKw} ${safePrompt}`, draftSeed).zones;
  const styleStr = hasAnimeReal
    ? `${draftStyle.label}: ${draftStyle.vidDesc}`
    : `${draftStyle.label}: ${draftStyle.vidDesc}`;
  const sfxLine = hasAnimeReal
    ? 'anime whoosh riser, crisp mechanical click, cinematic bass hit, deadpan room tone'
    : '1 crisp mechanical click, 1 kettle tension riser, deadpan room tone';
  if (hasAnimeReal && isEvent) {
    charA = '2D anime job-seeker in crisp casual blazer holding a glowing smartphone';
    charB = 'Real-world sunlit Goa venue hall with live recruiter booths and QR check-in kiosks';
  } else if (humanScenario) {
    charA = humanScenario.charA;
    charB = humanScenario.charB;
  } else if (hasAnimeReal && /\banime\b/i.test(safePrompt)) {
    charA = animeRealCharAPool[seed % animeRealCharAPool.length];
    charB = animeRealCharBPool[(seed + 1) % animeRealCharBPool.length];
  }

  const resolvedHook = resolveHookType('auto', safePrompt);
  const lines = selectedBeats.map((spoken, idx) => {
    const start = ((sec / beatCount) * idx).toFixed(1);
    const end = idx === beatCount - 1 ? sec.toFixed(1) : ((sec / beatCount) * (idx + 1)).toFixed(1);
    return {
      title: `Part ${idx + 1}`,
      beatTag: assignRetentionTag(idx, beatCount, resolvedHook),
      window: `${start}s-${end}s`,
      spoken,
      location: draftEnvs[idx % draftEnvs.length],
      speaker: idx % 2 === 0 ? draftCast.leadName : draftCast.npcName,
      to: idx % 2 === 0 ? draftCast.npcName : draftCast.leadName,
    };
  });

  const prop = draftCast.leadLook.split(', ').slice(-2, -1)[0] ?? 'one small prop';
  const transitions = ['hard-cut', 'snap-zoom-in', 'whip-pan', 'deadpan-freeze', 'match-cut', 'crash-zoom'];
  const cameras = ['low-angle tracking shot', 'tight 35mm whip-pan', 'dutch-tilt close-up', 'static deadpan wide', 'over-the-shoulder handheld', 'macro screen punch-in'];
  const actions = [
    `${draftCast.leadName} holds the ${prop} beside the door`,
    `${draftCast.npcName} points at the ${prop}`,
    `${draftCast.leadName} tries to fix the ${prop} and fails`,
    `${draftCast.npcName} turns the ${prop} upside down`,
    `${draftCast.leadName} sets the ${prop} down`,
  ];

  const titleKw = cleanKw.split(' ').map((w) => (w === w.toLowerCase() ? w.charAt(0).toUpperCase() + w.slice(1) : w)).join(' ');
  const clearFallback = buildClearTitleAndPov(cleanKw);
  const titlePool = isAutoAd
    ? ['Midnight Headlight Wake-Up', 'Silent Sedan, Jet Engine Soul', 'Traffic Stops When High-Beams Hit']
    : isEvent
      ? [`${titleKw}: Walk-In Portfolio Shock`, `One QR Scan Beats 100 Portals (${titleKw})`, `Show Up Sharp at ${titleKw}`]
      : isWedding
        ? ['1 AM Heartbreak on the Baraat Floor', 'Uncle Froze Mid-Bhangra', '50 Rupees to Save the Dance Floor']
        : isLandlord
          ? ['The Imaginary Italian Paint Invoice', 'Move-In Photos vs. The Broker', 'Spotless Flat, Zero Deposit?']
          : isFood
            ? [`${titleKw}: 2-Minute Promise, 20-Minute Watch`, `The ${titleKw} Kettle Alarm`, `Worth the Wait at ${titleKw}`]
            : [clearFallback.title];
  const povPool = isAutoAd
    ? ['When the family sedan wakes up', 'Wait till the headlights flicker on']
    : isEvent
      ? [`Skipping ${cleanKw} while everyone locks offers`, 'Walk in, scan QR, leave with an interview']
      : [clearFallback.pov];
  const creativeTitle = bizScenario ? bizScenario.title : humanScenario ? humanScenario.title : titlePool[seed % titlePool.length];
  const creativePov = bizScenario ? bizScenario.pov : humanScenario ? humanScenario.pov : povPool[seed % povPool.length];
  const signals = buildAlgorithmSignals(cleanKw, resolvedHook, lines.map((l) => l.spoken));
  const sigLines = [
    'ig_signals:',
    `  views_hook: "${signals.viewsHook.replace(/"/g, "'")}"`,
    `  likes_relevance: "${signals.likesRelevance.replace(/"/g, "'")}"`,
    `  comments_trigger: "${signals.commentsTrigger.replace(/"/g, "'")}"`,
    `  shares_relatability: "${signals.sharesRelatability.replace(/"/g, "'")}"`,
    `  saves_value: "${signals.savesValue.replace(/"/g, "'")}"`,
    `  follows_cta: "${signals.followsCta.replace(/"/g, "'")}"`,
  ];

  if (wantsSplit) {
    return lines
      .map((l, i) => {
        const pov = i === 0 ? `POV: ${creativePov}` : i === lines.length - 1 ? creativeTitle.toUpperCase() : `PART ${i + 1}: ${creativeTitle}`;
        const partYaml = [
          `title: "${creativeTitle}"`,
          `part: "${l.title}"`,
          `shot: "${i + 1}"`,
          `left: "{${draftCast.leadName}}"`,
          `right: "{${draftCast.npcName}}"`,
          `hook_type: "${resolvedHook}"`,
          `beat_tag: "${l.beatTag}"`,
          'aspect_ratio: "9:16"',
          `style: "${styleStr}"`,
          'colors:',
          '  canvas: "#F7F4EF"',
          '  ink: "#161618"',
          '  accent: "#E85D2A"',
          '  gold: "#D4A359"',
          `pov_overlay: "${pov}"`,
          'cast:',
          `  - name: "{${draftCast.leadName}}"`,
          `    look: "[${draftCast.leadLook}]"`,
          `  - name: "{${draftCast.npcName}}"`,
          `    look: "[${draftCast.npcLook}]"`,
          'characters:',
          `  character_a: "[${charA}]"`,
          `  character_b: "[${charB}]"`,
          `location: "[${l.location}]"`,
          `action: "[${actions[i % actions.length]}]"`,
          `camera: "[${cameras[i % cameras.length]}]"`,
          `transition: "[${transitions[i % transitions.length]}]"`,
          `left: "{${draftCast.leadName}}"`,
          `right: "{${draftCast.npcName}}"`,
          `speaker: "{${l.speaker}}"`,
          `to: "{${l.to}}"`,
          `spoken: "(${l.spoken})"`,
          `sfx: "[${sfxLine}]"`,
          ...(i === lines.length - 1 ? sigLines : []),
        ].join('\n');
        return `#### ${l.title}\n\`\`\`yaml\n${partYaml}\n\`\`\``;
      })
      .join('\n\n');
  }

  const yaml = [
    `title: "${creativeTitle}"`,
    `topic: "${cleanKw}"`,
    `hook_type: "${resolvedHook}"`,
    'aspect_ratio: "9:16"',
    `style: "${styleStr}"`,
    'colors:',
    '  canvas: "#F7F4EF"',
    '  ink: "#161618"',
    '  accent: "#E85D2A"',
    '  gold: "#D4A359"',
    `pov_overlay: "POV: ${creativePov}"`,
    'cast:',
    `  - name: "{${draftCast.leadName}}"`,
    `    look: "[${draftCast.leadLook}]"`,
    `  - name: "{${draftCast.npcName}}"`,
    `    look: "[${draftCast.npcLook}]"`,
    'characters:',
    `  character_a: "[${charA}]"`,
    `  character_b: "[${charB}]"`,
    'scenes:',
    ...lines.map(
      (l, i) =>
        `  - part: "${l.title}"\n    shot: "${i + 1}"\n    beat_tag: "[${l.beatTag}]"\n    location: "[${l.location}]"\n    left: "{${draftCast.leadName}}"\n    right: "{${draftCast.npcName}}"\n    action: "[${actions[i % actions.length]}]"\n    camera: "[${cameras[i % cameras.length]}]"\n    transition: "[${transitions[i % transitions.length]}]"\n    speaker: "{${l.speaker}}"\n    to: "{${l.to}}"\n    spoken: "(${l.spoken})"`,
    ),
    `sfx: "[${sfxLine}]"`,
    ...sigLines,
  ].join('\n');
  return `\`\`\`yaml\n${yaml}\n\`\`\``;
}
