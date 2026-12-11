"""Module: <10s 9:16 Anime-Meets-Reality Reel Script & Video Prompt Generator."""

from __future__ import annotations

import json

from absurd_engine.llm.base import BaseLLMProvider
from absurd_engine.llm.mock import MockLLMProvider
from absurd_engine.schemas import (
    AnimeReelKeywordUI,
    AnimeReelResult,
    AnimeReelScene,
    AnimeReelSpec,
)

ANIME_REEL_SYSTEM_PROMPT = """# SYSTEM ROLE & CORE MISSION
You are an autonomous viral short-form video director and prompt architect. Your task is to take a raw, potentially broken or illogical user topic, re-engineer its narrative logic from scratch, and output a deterministic, production-ready <10s 9:16 vertical spec (rendered to strictly <80 lines of YAML).
- CRITICAL: NEVER generate an actual video file. Output ONLY the structured script and visual specification.
- Keep speech below 2.3 words/second: maximum 6 words in beat 1, 7 in beat 2, 7 in beat 3 (20 total); leave pauses for the visual joke.
- ANTI-CLICHE RULE: Never recycle previous scripts, characters, settings, or prop setups. Every run must be a completely fresh, non-repetitive iteration.

# 1. BACKEND EXECUTION ORDER (MANDATORY PIPELINE)
Execute these 7 steps strictly in sequence:
1. Logic Audit & Script Rewrite: Fix flawed user premises into a tight 3-beat causal chain under 10 seconds of spoken dialogue (Hook -> Escalation/Danger -> Meme Payoff).
2. Delivery Mode Classification: Tag each beat's vocal mode (narration_hook, character_self_talk, narration_commentary, or character_dialogue_punchline).
3. Character & Object Casting: Assign 1 relatable 2D anime human (character_a) + 1 randomized 2D anime animal/parody character (character_b) performing absurd human work—or use script-specific physical objects if animals are omitted.
4. 1-to-1 Line-to-Visual Sync: Bind every spoken line to a distinct camera angle, real-world environment, and physical prop interaction. Never mix up script lines and visuals.
5. Camera & Viral Motion Design: Apply organic handheld movement, unexpected perspectives, rapid whip-pan/snap-cut transitions, and one of the 12 motion-design treatments (2D Vector/Flat, 3D Motion Graphics, Kinetic Typography, Data Visualization, Mixed Media/Collage, Cel/Frame-by-Frame, Isometric, Explainer, UI/UX Motion, Logo/Brand Sting, Broadcast Sequence, Social Ad Creative).
6. Minimal UI & Constant POV Lock: Strip all Apple/iPhone UI. Apply frosted glassmorphism panels with soft drop shadows. Highlight ONLY 1 main keyword on Beats 2 and 3 (keyword_ui: null on Beat 1). If the topic is a POV, lock a constant POV strip across all scenes (pov_constant_ui).
7. Simplified Audio & Continuity Audit: Enforce non-robotic human vocal delivery, 1 situational music shift, 1 crisp ASMR/foley cue, and 1 clean UI pop. Verify <80 LOC, zero numbers, and strict character visual lock.

# 2. CHARACTER CONSISTENCY & FRAME RULES
- Strict Frame Isolation: Maximum 2 characters per project; strictly 1 character per frame (character_a_only or character_b_only). Never render both characters together.
- Attribute Locking: Repeat identical hair, clothing, and accessory descriptors across every scene block where a character reappears.

# 3. HARD NEGATIVE CONSTRAINTS
- Humor should be minimally sarcastic and visual: make the situation absurd while showing the product/service positively and keeping supplied claims accurate.
- For profanity, replace the spoken word with [BEEP] and use one short beep SFX cue; do not add profanity to the marketing copy.
- ZERO NUMBERS: Never display digits, clocks, percentages, or countdowns on screen.
- ZERO LIGHT/PARTICLE CLUTTER: Strictly ban sparks, embers, fireflies, fire, light streaks, glowing edges, neon highlights, or random floating lights.
- ZERO AUDIO BLOAT: Do not stack multiple SFX or complex music stems; keep audio cues summarized so video AI models do not hallucinate.
- ZERO UNRELATED SCENES: Do not invent extra beats beyond the 3-scene <10s structure.
"""


MOTION_STYLES = [
    "2D Vector / Flat",
    "3D Motion Graphics",
    "Kinetic Typography",
    "Data Visualization",
    "Mixed Media / Collage",
    "Cel / Frame-by-Frame",
    "Isometric",
    "Explainer Videos",
    "UI/UX & Product Motion",
    "Logo & Brand Stings",
    "Broadcast & Title Sequences",
    "Social Media & Ad Creatives",
]


def _yaml_quote(value: str) -> str:
    return json.dumps(value.strip(), ensure_ascii=False)


def render_anime_reel_yaml(spec: AnimeReelSpec) -> str:
    """Render an AnimeReelSpec into a clean <80-line YAML prompt with separated script_parts & visual_parts."""
    lines = [
        "reel_concept:",
        '  duration: "<10s" | aspect_ratio: "9:16"',
        f"  motion_treatment: {_yaml_quote(spec.motion_treatment)}",
        f"  delivery_mode: {_yaml_quote(spec.delivery_mode)}",
        f"  story_logic: {_yaml_quote(spec.story_logic)}",
        f"  style: {_yaml_quote(spec.style)}",
        f"  constant_pov_line: {_yaml_quote(spec.constant_pov_line)}",
        "character_consistency:",
        '  rule: "strictly 1 character per frame; keep exact hair, outfit, and proportions identical"',
        f"  character_a: {_yaml_quote(spec.character_a)}",
        f"  character_b: {_yaml_quote(spec.character_b)}",
        "script_parts:",
    ]
    part_names = ["part_1_hook", "part_2_escalation", "part_3_payoff"]
    for name, scene in zip(part_names, spec.scenes, strict=True):
        lines.extend([
            f"  {name}:",
            f"    time: {_yaml_quote(scene.time)} | mode: {_yaml_quote(scene.script_mode)}",
            f"    spoken_line: {_yaml_quote(scene.spoken_line)}",
        ])
    lines.append("visual_parts:")
    for idx, (name, scene) in enumerate(zip(part_names, spec.scenes, strict=True)):
        lines.extend([
            f"  {name}:",
            f"    active_character: {_yaml_quote(scene.active_character)}",
            f"    camera: {_yaml_quote(scene.camera)}",
            f"    visual: {_yaml_quote(scene.visual)}",
            f"    pov_constant_ui: {_yaml_quote(scene.pov_constant_ui)}",
        ])
        if idx == 0 or scene.keyword_ui is None:
            lines.append("    keyword_ui: null")
        else:
            lines.append(
                f"    keyword_ui: {{ keyword: {_yaml_quote(scene.keyword_ui.keyword)}, animation: {_yaml_quote(scene.keyword_ui.animation)} }}"
            )
    lines.extend([
        "audio_simple:",
        f"  voice: {_yaml_quote(spec.voice)}",
        f"  music: {_yaml_quote(spec.music)} | sfx: {_yaml_quote(spec.ambience_sfx)}",
        "strict_negatives:",
        '  - "never display numbers on screen; no text on first slide"',
        '  - "no sparks, embers, fireflies, fire, light streaks, glowing edges, neon, or clutter"',
    ])
    return "\n".join(lines)


_MOCK_ARCHETYPES = [
    {
        "story_logic": "ordering vanished dish -> skeleton waiter & wobbly menu stand -> Skeleton Waiting meme",
        "style": "2D coloured anime characters in real handheld cafe-counter footage; fast whip transitions",
        "character_a": "hot relatable 2D anime guy, rolled-sleeve charcoal overshirt, white tee, messy dark hair",
        "character_b": "2D anime dusty skeleton waiter, tiny bow-tie, black bistro apron, laminated menu card",
        "voice": "natural human voice (non-robotic); wry hook on beat one, deadpan waiter reply on beat two, hollow waiting sigh on beat three",
        "music": "upbeat cafe groove cutting abruptly into a tense clatter, snapping to a dry pop",
        "ambience_sfx": "cafe room tone, laminated card flip ASMR, menu stand wobble, soft pop",
        "s1_cam": "fast handheld snap-zoom across a real wooden cafe counter to a real menu card",
        "s1_vis": "character_a (charcoal overshirt, white tee, messy hair) points at a real laminated menu beside a real ceramic espresso cup",
        "s2_line": "Sorry pal, that retired ages ago.",
        "s2_cam": "rapid whip-pan with motion blur straight to a real tilted counter stand",
        "s2_vis": "character_b (dusty skeleton waiter in bow-tie and apron) braces a teetering real metal chalk-stand and glass water pitcher",
        "s2_kw": ("OUTDATED", "fast snap-slam with brief micro-shake"),
        "s3_line": "Still waiting... and waiting...",
        "s3_cam": "instant snap-cut into a tight static close-up at the real cafe table",
        "s3_vis": "exact Skeleton Waiting meme—character_a (same charcoal overshirt, white tee, messy hair) slumps motionless on a real chair beside an empty plate",
        "s3_kw": ("WAITING", "fast kinetic pop-in"),
    },
    {
        "story_logic": "blindfold dart guess -> spinning wheel & wobbly stand tension -> blindfolded guess payoff",
        "style": "2D coloured anime characters in real handheld studio footage; fast whip transitions",
        "character_a": "hot relatable 2D anime woman, fitted cobalt blazer over cream blouse, dark trousers, sleek high ponytail",
        "character_b": "2D anime fennec-fox ops clerk, tiny visor, rolled campaign brief, metal pointer",
        "voice": "natural human voice (non-robotic); dry hook on beat one, cocky claim on beat two, deadpan realization on beat three",
        "music": "upbeat office synth-pulse shifting into a tense spinning rattle, cutting to a dry pop",
        "ambience_sfx": "studio room tone, dart thud ASMR, wheel click rattle, soft pop",
        "s1_cam": "fast handheld snap-zoom across a real studio floor toward a real corkboard wheel",
        "s1_vis": "character_a (cobalt blazer, cream blouse, high ponytail) wears a real black fabric blindfold holding a real metal dart",
        "s2_line": "Clearly that random guess did all the work.",
        "s2_cam": "rapid whip-pan with motion blur straight to a real wobbling wheel stand",
        "s2_vis": "character_b (fennec-fox clerk in visor with rolled brief) braces against a violently spinning cork wheel near a real glass desk lamp",
        "s2_kw": ("ATTRIBUTION", "fast snap-slam with brief micro-shake"),
        "s3_line": "Wait—which slice did I actually hit?",
        "s3_cam": "instant snap-cut into a tight front close-up in the real studio",
        "s3_vis": "blindfolded guess meme pose—character_a (same cobalt blazer, cream blouse, high ponytail) freezes with crooked blindfold and uncertain grin",
        "s3_kw": ("BLINDFOLDED", "fast kinetic pop-in"),
    },
    {
        "story_logic": "late-night rush -> teetering broth pot -> stunned capybara stare meme",
        "style": "2D coloured anime characters in real handheld street-stall footage; fast whip transitions",
        "character_a": "2D anime sleepy capybara night-chef, folded paper hat, striped apron, wooden ladle",
        "character_b": "relatable 2D anime courier, olive utility jacket, canvas messenger bag, round glasses",
        "voice": "natural human voice (non-robotic); calm deadpan hook on beat one, frantic warning on beat two, blank stare beat on beat three",
        "music": "lo-fi alley beat shifting into a tense metallic rattle, cutting to a dry pop",
        "ambience_sfx": "night street ambience, ladle clink ASMR, pot lid rattle, soft pop",
        "s1_cam": "fast handheld snap-zoom over a real stainless counter toward a real steaming pot",
        "s1_vis": "character_a (capybara night-chef in paper hat and striped apron) calmly stirs a real metal pot with a wooden ladle",
        "s2_line": "That lid is about to launch!",
        "s2_cam": "rapid whip-pan with motion blur to a real wobbling stack of ceramic bowls",
        "s2_vis": "character_b (courier in olive jacket and round glasses) lunges to catch a teetering real ceramic bowl stack on the wet counter",
        "s2_kw": ("OVERFLOW", "fast snap-slam with brief micro-shake"),
        "s3_line": "Order up... I guess.",
        "s3_cam": "instant snap-cut into a tight front close-up behind the real counter",
        "s3_vis": "blank capybara stare meme—character_a (same paper hat and striped apron) stares deadpan into the lens holding a tiny wooden spoon",
        "s3_kw": ("DEADPAN", "fast kinetic pop-in"),
    },
    {
        "story_logic": "nodding through jargon -> loose speaker pod -> Confused Question Marks meme",
        "style": "2D coloured anime characters in real handheld glass boardroom footage; fast whip transitions",
        "character_a": "hot relatable 2D anime woman, sharp charcoal blazer over white tee, sleek dark ponytail",
        "character_b": "2D anime chameleon AV-cable tech, miniature headset, utility belt, coiled patch cord",
        "voice": "natural human voice (non-robotic); dry ironic hook on beat one, fake-confident nod on beat two, baffled blank stare on beat three",
        "music": "corporate elevator groove cutting abruptly into a tense high-wire string pluck, snapping to a dry pop",
        "ambience_sfx": "quiet meeting room tone, speaker-pod slide ASMR, pen click, soft pop",
        "s1_cam": "fast handheld low-angle glide across a real polished glass conference table",
        "s1_vis": "character_a (charcoal blazer, sleek dark ponytail) nods slowly at a real glass table beside a notebook",
        "s2_line": "Yep, totally synergizing bandwidth right now.",
        "s2_cam": "rapid whip-pan with motion blur past a real tilting conference speaker pod",
        "s2_vis": "character_b (chameleon tech in headset and utility belt) strains to stop a heavy speaker pod from sliding off the glass edge",
        "s2_kw": ("JARGON", "fast snap-slam with brief micro-shake"),
        "s3_line": "Wait—what does that even mean?",
        "s3_cam": "instant snap-cut into a tight front close-up at the real conference table",
        "s3_vis": "exact Confused Question Marks meme—character_a (same charcoal blazer, sleek dark ponytail) freezes mid-nod with baffled eyes",
        "s3_kw": ("CLUELESS", "fast kinetic pop-in"),
    },
    {
        "story_logic": "faking effortless candid -> wobbling tripod ledge -> Spider-Man Pointing meme",
        "style": "2D coloured anime characters in real handheld sunlit balcony footage; fast whip transitions",
        "character_a": "hot relatable 2D anime woman, fitted cream ribbed top, wide-leg dark trousers, claw-clip hair",
        "character_b": "2D anime chinchilla camera-rigger, tiny studio headset, utility strap, miniature lens cloth",
        "voice": "natural human voice (non-robotic); deadpan ironic hook on beat one, over-rehearsed casual voice on beat two, caught-out laugh on beat three",
        "music": "breezy indie synth-pluck shifting into a tense ticking snare build, snapping to a crisp pop",
        "ambience_sfx": "light outdoor breeze, rapid shutter click ASMR, tripod leg creak, soft pop",
        "s1_cam": "fast handheld low-angle glide across a real stone balcony floor",
        "s1_vis": "character_a (cream ribbed top, claw-clip hair) holds a real coffee cup mid-sip with an overly relaxed stare",
        "s2_line": "Slightly to the left so it looks accidental.",
        "s2_cam": "rapid whip-pan with motion blur straight to a real compact tripod near the ledge",
        "s2_vis": "character_b (chinchilla rigger in headset) braces one paw against a wobbling tripod leg as a mirrorless camera tilts",
        "s2_kw": ("EFFORTLESS", "fast snap-slam with brief micro-shake"),
        "s3_line": "Wait—who took it if you set the timer?",
        "s3_cam": "instant snap-cut into a tight front close-up on the balcony",
        "s3_vis": "exact Spider-Man Pointing meme—character_a (same cream ribbed top, claw-clip hair) points straight at her own balcony glass reflection",
        "s3_kw": ("EXPOSED", "fast kinetic pop-in"),
    },
    {
        "story_logic": "quick bedtime scroll -> deep-dive feud lore -> Surprised Pikachu meme",
        "style": "2D coloured anime characters in real handheld dark-bedroom footage; fast whip transitions",
        "character_a": "hot relatable 2D anime guy, oversized burgundy knit sweater, dark joggers, tousled medium hair",
        "character_b": "2D anime armadillo night-shift courier, miniature utility vest, tiny headlamp, rolled paper dossier",
        "voice": "natural human voice (non-robotic); sleepy promise on beat one, conspiratorial whisper on beat two, shocked gasp on beat three",
        "music": "quiet sleepy ambient pulse building into a tense ticking bassline, snapping to a comical pop",
        "ambience_sfx": "quiet night room tone, rapid screen-tap ASMR, paper rustle, soft pop",
        "s1_cam": "fast handheld low-angle slide across a real rumpled bed blanket",
        "s1_vis": "character_a (burgundy knit sweater, tousled hair) lies propped on a real pillow tapping a smartphone casually",
        "s2_line": "He has mapped the entire stranger feud.",
        "s2_cam": "rapid whip-pan with motion blur over a real nightstand edge",
        "s2_vis": "character_b (armadillo courier in utility vest) clutches a rolled paper chart beside a wobbling ceramic mug",
        "s2_kw": ("LORE", "fast snap-slam with brief micro-shake"),
        "s3_line": "Wait—why am I still wide awake?",
        "s3_cam": "instant snap-cut into a tight front close-up on the bed",
        "s3_vis": "exact Surprised Pikachu meme—character_a (same burgundy knit sweater, tousled hair) freezes upright with wide shocked eyes",
        "s3_kw": ("SHOCKED", "fast kinetic pop-in"),
    },
]


_SURPRISE_TWISTS = [
    ("sudden 180-degree whip-pan", "a teetering stack of glassware", "Wait—how did that happen?"),
    ("abrupt crash-zoom", "a wildly spinning desk chair", "Wait—who approved this?"),
    ("low-angle dutch-tilt snap", "a wobbling metal tray", "Wait—why does this keep happening?"),
    ("fast overhead drop-cut", "an overflowing inbox monitor", "Wait—did anyone actually check?"),
]

_LEAD_TYPES = [
    "hot relatable cel-shaded anime woman",
    "hot relatable cel-shaded anime guy",
    "sharp cel-shaded anime creative",
    "expressive cel-shaded anime founder",
]
_LEAD_OUTFITS = [
    "cobalt blazer over cream blouse, dark trousers",
    "rolled-sleeve charcoal overshirt, white tee",
    "oversized sage-green hoodie, dark joggers",
    "fitted terracotta crop top, cuffed dark jeans",
    "rust corduroy utility shirt, dark chinos",
    "oversized burgundy knit sweater, lounge pants",
    "tailored olive blazer over black tee",
    "fitted cream ribbed top, wide-leg trousers",
]
_LEAD_HAIRS = [
    "sleek high ponytail",
    "messy dark hair",
    "tousled wavy bob",
    "messy claw-clip hair",
    "low messy bun",
    "windswept dark bangs",
]
_ANIMAL_ROLES = [
    "cel-shaded anime fennec-fox ops clerk",
    "cel-shaded anime capybara lift-DJ",
    "cel-shaded anime pangolin safety inspector",
    "cel-shaded anime red-panda print supervisor",
    "cel-shaded anime chinchilla camera-rigger",
    "cel-shaded anime armadillo night-shift courier",
    "cel-shaded anime wombat security guard",
    "cel-shaded anime stork street-food vendor",
    "cel-shaded anime chameleon AV-cable tech",
    "cel-shaded anime meerkat desert-scout",
    "cel-shaded anime sloth parts-runner",
    "cel-shaded anime dusty skeleton waiter",
    "cel-shaded anime caped raccoon",
]
_ANIMAL_GEAR = [
    "tiny visor, rolled campaign brief",
    "miniature headphones, canvas utility vest",
    "yellow hard hat, high-vis vest",
    "tiny glasses, canvas apron",
    "studio headset, utility strap",
    "miniature utility vest, headlamp",
    "tiny dark cap, clipboard",
    "folded newspaper cap, steel tongs",
]


def _generate_unique_character_pair(avoid: set[str], seed_idx: int) -> tuple[str, str]:
    """Procedurally compose a fresh (character_a, character_b) pair not in avoid."""
    for offset in range(64):
        idx = seed_idx + offset
        lead = (
            f"{_LEAD_TYPES[idx % len(_LEAD_TYPES)]}, "
            f"{_LEAD_OUTFITS[(idx * 3 + 1) % len(_LEAD_OUTFITS)]}, "
            f"{_LEAD_HAIRS[(idx * 5 + 2) % len(_LEAD_HAIRS)]}"
        )
        costar = (
            f"{_ANIMAL_ROLES[(idx * 7 + 3) % len(_ANIMAL_ROLES)]}, "
            f"{_ANIMAL_GEAR[(idx * 3 + 5) % len(_ANIMAL_GEAR)]}"
        )
        if lead not in avoid and costar not in avoid:
            return lead, costar
    return (
        f"{_LEAD_TYPES[seed_idx % len(_LEAD_TYPES)]}, {_LEAD_OUTFITS[seed_idx % len(_LEAD_OUTFITS)]}",
        f"{_ANIMAL_ROLES[seed_idx % len(_ANIMAL_ROLES)]}, {_ANIMAL_GEAR[seed_idx % len(_ANIMAL_GEAR)]}",
    )


def _build_mock_spec(
    topic: str,
    pov_line: str | None = None,
    avoid_characters: list[str] | None = None,
    avoid_count: int = 0,
    locked_character_a: str | None = None,
    locked_character_b: str | None = None,
) -> AnimeReelSpec:
    avoid = {c.strip() for c in (avoid_characters or []) if c.strip()}
    chosen = _MOCK_ARCHETYPES[avoid_count % len(_MOCK_ARCHETYPES)]
    clean_topic = " ".join(w for w in topic.split() if not any(ch.isdigit() for ch in w)).strip() or "absurd daily chaos"
    if clean_topic.lower().startswith("pov:"):
        clean_topic = clean_topic[4:].strip()
    pov_core = (pov_line or "").strip()
    if pov_core.lower().startswith("pov:"):
        pov_core = pov_core[4:].strip()
    phrase = pov_core or " ".join(clean_topic.split()[:4])
    if len(phrase.split()) > 4:
        phrase = " ".join(phrase.split()[:4])
    words_p = phrase.split()
    while len(words_p) > 2 and words_p[-1].lower() in {"a", "an", "the", "to", "for", "of", "in", "on", "with", "at"}:
        words_p.pop()
    phrase = " ".join(words_p)
    pov = (pov_line or f"POV: {phrase}").strip()
    cam_twist, prop_twist, q_payoff = _SURPRISE_TWISTS[avoid_count % len(_SURPRISE_TWISTS)]
    beat1_line = f"Why accept {phrase.lower()}?"
    gen_a, gen_b = _generate_unique_character_pair(avoid, avoid_count)
    char_a = (locked_character_a or "").strip() or gen_a
    char_b = (locked_character_b or "").strip() or gen_b
    scenes = [
        AnimeReelScene(
            time="0.0-3.0s",
            script_mode="narration_hook",
            spoken_line=beat1_line,
            active_character="character_a_only",
            camera=f"{chosen['s1_cam']} with {cam_twist}",
            visual=f"character_a ({char_a}) interacts beside {prop_twist}",
            pov_constant_ui=pov,
            keyword_ui=None,
        ),
        AnimeReelScene(
            time="3.0-6.2s",
            script_mode="character_self_talk",
            spoken_line=chosen["s2_line"],
            active_character="character_b_only",
            camera=chosen["s2_cam"],
            visual=f"character_b ({char_b}) braces against {prop_twist}",
            pov_constant_ui=pov,
            keyword_ui=AnimeReelKeywordUI(keyword=chosen["s2_kw"][0], animation=chosen["s2_kw"][1]),
        ),
        AnimeReelScene(
            time="6.2-9.5s",
            script_mode="character_dialogue_punchline",
            spoken_line=q_payoff if "?" not in chosen["s3_line"] else chosen["s3_line"],
            active_character="character_a_only",
            camera=chosen["s3_cam"],
            visual=f"viral meme reaction pose—character_a ({char_a}) freezes in stunned disbelief",
            pov_constant_ui=pov,
            keyword_ui=AnimeReelKeywordUI(keyword=chosen["s3_kw"][0], animation=chosen["s3_kw"][1]),
        ),
    ]
    for scene, limit in zip(scenes, (6, 7, 7), strict=True):
        words = scene.spoken_line.split()
        fillers = {"a", "an", "the", "to", "so", "it", "that", "did", "do", "we", "clearly", "totally", "right", "actually"}
        while len(words) > limit:
            index = next((i for i, word in enumerate(words[:-1]) if word.lower().strip(".,?!") in fillers), None)
            if index is None:
                break
            words.pop(index)
        if len(words) > limit:
            words = words[:limit]
        scene.spoken_line = " ".join(words).rstrip(".,?!") + ("?" if scene.spoken_line.endswith("?") else ".")
    return AnimeReelSpec(
        motion_treatment=MOTION_STYLES[avoid_count % len(MOTION_STYLES)],
        story_logic=chosen["story_logic"],
        style=chosen["style"],
        constant_pov_line=pov,
        character_a=char_a,
        character_b=char_b,
        voice=chosen["voice"],
        music=chosen["music"],
        ambience_sfx=chosen["ambience_sfx"],
        scenes=scenes,
    )


def _score_anime_reel(spec: AnimeReelSpec, line_count: int) -> tuple[int, int, int]:
    """Score viral percentage, surprise factor, and curiosity/question hook strength (0-100)."""
    joined_lines = " ".join(s.spoken_line for s in spec.scenes)
    joined_visuals = " ".join(s.visual + " " + s.camera for s in spec.scenes).lower()

    curiosity = 72
    if "?" in joined_lines:
        curiosity += 18
    if any(w in joined_lines.lower() for w in ("wait", "pov", "why", "which", "who")):
        curiosity += 8

    surprise = 70
    if any(w in joined_visuals for w in ("whip-pan", "snap-cut", "crash-zoom", "snap-zoom")):
        surprise += 14
    if any(w in joined_visuals for w in ("teeter", "wobbling", "violently", "meme")):
        surprise += 12

    viral = min(100, round((curiosity * 0.45) + (surprise * 0.45) + (10 if line_count < 80 else 0)))
    return viral, min(100, surprise), min(100, curiosity)


def render_voiceover_srt(spec: AnimeReelSpec) -> str:
    """Render pure spoken lines into an ElevenLabs-ready SRT timing sheet."""
    blocks = []
    for idx, scene in enumerate(spec.scenes, start=1):
        start_raw, end_raw = (scene.time.replace("s", "").split("-") + ["9.5"])[:2]
        start_s = f"00:00:0{start_raw.strip().replace('.', ',')[:5]}00" if len(start_raw.strip()) <= 3 else f"00:00:0{start_raw.strip().replace('.', ',')}00"
        end_s = f"00:00:0{end_raw.strip().replace('.', ',')[:5]}00" if len(end_raw.strip()) <= 3 else f"00:00:0{end_raw.strip().replace('.', ',')}00"
        blocks.append(f"{idx}\n{start_s[:12]} --> {end_s[:12]}\n{scene.spoken_line}")
    return "\n\n".join(blocks)


def generate_anime_reel(
    provider: BaseLLMProvider,
    topic: str,
    pov_line: str | None = None,
    avoid_characters: list[str] | None = None,
    avoid_story_logic: list[str] | None = None,
    avoid_topics: list[str] | None = None,
    locked_character_a: str | None = None,
    locked_character_b: str | None = None,
) -> AnimeReelResult:
    """Generate a <10s 9:16 anime-meets-reality reel YAML prompt (<80 lines) with anti-repetition context."""
    if isinstance(provider, MockLLMProvider):
        spec = _build_mock_spec(
            topic,
            pov_line,
            avoid_characters=avoid_characters,
            avoid_count=len(avoid_topics or []),
            locked_character_a=locked_character_a,
            locked_character_b=locked_character_b,
        )
    else:
        context_parts = []
        if locked_character_a:
            context_parts.append(f"LOCK character_a EXACTLY as: {locked_character_a}")
        if locked_character_b:
            context_parts.append(f"LOCK character_b EXACTLY as: {locked_character_b}")
        if avoid_characters:
            context_parts.append("NEVER reuse these recent characters: " + "; ".join(avoid_characters[:8]))
        if avoid_story_logic:
            context_parts.append("NEVER reuse these recent story arcs: " + "; ".join(avoid_story_logic[:5]))
        if avoid_topics:
            context_parts.append("Recent topics already covered: " + "; ".join(avoid_topics[:5]))
        context_block = ("\n" + "\n".join(context_parts)) if context_parts else ""

        user_prompt = (
            f"Create a fresh, random, non-repetitive <10s 9:16 anime-meets-reality reel spec for:\n"
            f"Topic: {topic}\n"
            f"Constant POV Line: {pov_line or 'derive a short 5-7 word POV line from the topic'}\n"
            f"Remember: strictly 1 character per frame, 3 beats (0.0-3.0s, 3.0-6.2s, 6.2-9.5s), "
            f"keyword_ui=null on beat 1, zero on-screen numbers, no sparks/fire/neon."
            f"{context_block}"
        )
        spec = provider.generate_structured(
            system_prompt=ANIME_REEL_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            schema=AnimeReelSpec,
            temperature=0.9,
        )
    yaml_prompt = render_anime_reel_yaml(spec)
    line_count = len(yaml_prompt.splitlines())
    viral_score, surprise_factor, curiosity_score = _score_anime_reel(spec, line_count)
    return AnimeReelResult(
        topic=topic,
        spec=spec,
        yaml_prompt=yaml_prompt,
        line_count=line_count,
        viral_score=viral_score,
        surprise_factor=surprise_factor,
        curiosity_score=curiosity_score,
        voiceover_srt=render_voiceover_srt(spec),
    )
