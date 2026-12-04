"""Module: Flat Front-Facing 9:16 Luxury Invitation & Poster Prompt Builder."""

from __future__ import annotations

from absurd_engine.llm.base import BaseLLMProvider
from absurd_engine.llm.mock import MockLLMProvider
from absurd_engine.schemas import (
    PosterRequest,
    PosterResult,
    PosterStoryboardFrame,
    PosterStoryboardRequest,
    PosterStoryboardResult,
)

POSTER_SYSTEM_PROMPT = """You are a luxury digital invitation and print-poster prompt architect.
Output a flat, front-facing, full-bleed 9:16 image-generation prompt with exact section blocks:
1. PAGE BORDERS & TOP ARCH
2. BACKGROUND & SCENERY
3. UPPER-CENTER TYPOGRAPHY & BANNERS
4. HERO SUBJECT & FOREGROUND PROPS
5. EVENT DETAILS STACK (Date, Time, Venue, plus icon-only Phone Pill if provided)
6. BOTTOM FOOTER PLAQUE
7. STRICT CONSTRAINTS (exact text only, no mockup framing, no hands, no tilt, no RSVP/Call text if icon_only_contact=True)."""


def generate_poster_storyboard(
    provider: BaseLLMProvider,
    req: PosterStoryboardRequest,
) -> PosterStoryboardResult:
    """Generate a 4-frame 9:16 wedding/event story carousel with varied curved banners."""
    if isinstance(provider, MockLLMProvider):
        common = (
            f"9:16 vertical story card (1080x1920), {req.style_preset}, "
            "no flower garlands, no clay diyas, hanging palace lanterns, shallow depth of field."
        )
        frames = [
            PosterStoryboardFrame(
                frame_number=1,
                title="Sacred Invocation & Couple Reveal",
                prompt=(
                    f"{common} Lower-center small low-detail artistic Indian couple with blank featureless faces. "
                    f'Top curved wave banner with minimalist Ganpati icon and single-line text: "{req.invocation}". '
                    f'Center rounded cartouche banner with intertwined "{req.monogram_letters}" monogram (no plus sign) '
                    f'and single-line text: "{req.couple_names}".'
                ),
            ),
            PosterStoryboardFrame(
                frame_number=2,
                title="Blessings from Parents & Family Hosts",
                prompt=(
                    f"{common} Soft-focus lotus lake and brass pillar lamps. "
                    f'Upper lotus-curved pod with curved header "Blessings from Parents" and single lines: {", ".join(req.parents_lines) or "Parents"}. '
                    f'Lower wave-curved banner with curved header "Hosted with Love" and aligned single lines: {", ".join(req.hosts_lines) or "Family Hosts"}.'
                ),
            ),
            PosterStoryboardFrame(
                frame_number=3,
                title="Celebrations Schedule",
                prompt=(
                    f"{common} Three distinct seamlessly blended curved banners stacked cleanly: "
                    f'Top scalloped pill with sun icon: "{req.haldi_line}". '
                    f'Center rounded cartouche with rings icon: "{req.wedding_line}". '
                    f'Bottom wave pod with celebration icon: "{req.reception_line}".'
                ),
            ),
            PosterStoryboardFrame(
                frame_number=4,
                title="Royal Venue & Contact",
                prompt=(
                    f"{common} Top small intertwined \"{req.monogram_letters}\" monogram (no plus sign). "
                    f'Center curved cartouche with map pin icon: "{req.venue_line}". '
                    f'Lower curved pill with phone icon: "{req.contact_line}".'
                ),
            ),
        ]
        return PosterStoryboardResult(frames=frames)

    return provider.generate_structured(
        system_prompt=(
            "Create a 4-frame 9:16 story carousel prompt set. Use varied curved banners (wave ribbons, "
            "lotus-petal pods, scalloped pills, rounded cartouches), no flower garlands, no clay diyas, "
            "no plus sign in monogram, single-line aligned names, and icon-led schedule/venue/contact pills."
        ),
        user_prompt=req.model_dump_json(),
        schema=PosterStoryboardResult,
        temperature=0.75,
    )


def generate_poster_prompt(provider: BaseLLMProvider, req: PosterRequest) -> PosterResult:
    """Generate a structured 9:16 flat front-facing poster/invitation prompt."""
    if isinstance(provider, MockLLMProvider):
        contact_block = ""
        if req.phone_number:
            rule = ' (No "RSVP", "Call", or "Contact" text—icon and number only.)' if req.icon_only_contact else ""
            contact_block = (
                f'  4. Compact Bottom Pill Badge (Contact): Gold telephone handset icon on the left '
                f'followed by clean cream-gold serif numbers: "{req.phone_number}"{rule}\n'
            )
        prompt = (
            f"A flat, front-facing, full-bleed 9:16 ultra-HD {req.theme} digital design, "
            f"rendered with crisp photorealistic textures and smooth noise-free gradients.\n\n"
            f"PAGE BORDERS & TOP ARCH:\n"
            f"- Thin double-lined metallic gold baroque page border around all four outer edges.\n\n"
            f"UPPER-CENTER TYPOGRAPHY & BANNERS:\n"
            f'- Hero Title in bold 3D extruded metallic gold serif lettering: "{req.title}"\n'
            + (f'- Subtitle: "{req.subtitle}"\n' if req.subtitle else "")
            + (f'- Hosts Ribbon Banner: "{req.hosts}"\n' if req.hosts else "")
            + "\nEVENT DETAILS STACK (LOWER-RIGHT):\n"
            + (f'  1. Date Shield: "{req.date_line}"\n' if req.date_line else "")
            + (f'  2. Time Ribbon: "{req.time_line}"\n' if req.time_line else "")
            + (f'  3. Venue Shield: "{req.venue_line}"\n' if req.venue_line else "")
            + contact_block
            + "\nSTRICT CONSTRAINTS:\n"
            + "- Render only the exact text and numbers specified above with zero spelling errors.\n"
            + ('- Do not add "RSVP", "Contact", or extra label text.\n' if req.icon_only_contact else "")
            + "- No mockup framing, no hands, no tables, no tilt—strictly a flat, front-facing digital design."
        )
        return PosterResult(prompt=prompt)

    user_prompt = (
        f"Build a complete flat front-facing 9:16 poster prompt:\n"
        f"Title: {req.title}\nSubtitle: {req.subtitle}\nHosts: {req.hosts}\n"
        f"Date: {req.date_line}\nTime: {req.time_line}\nVenue: {req.venue_line}\n"
        f"Phone: {req.phone_number or 'None'} (icon_only_contact={req.icon_only_contact})\n"
        f"Theme: {req.theme}"
    )
    return provider.generate_structured(
        system_prompt=POSTER_SYSTEM_PROMPT,
        user_prompt=user_prompt,
        schema=PosterResult,
        temperature=0.7,
    )
