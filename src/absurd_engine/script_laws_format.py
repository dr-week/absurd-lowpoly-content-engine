"""Small helpers that label script sections for the front-end chat renderer."""

import re

_FIELD_RE = re.compile(r'^(\s*(?:-\s*)?)([a-z_]+):\s*"([^"]*)"$')
_STRIP_RE = re.compile(r"^\s*[\[{(]([\s\S]*)[\]})]\s*$")
_WHO = {"name", "speaker", "to", "left", "right"}
_SEE = {"look", "character_a", "character_b", "location", "action", "camera", "transition", "sfx", "beat_tag"}


def mark_sections(text: str) -> str:
    """Wrap names, visual fields and dialogue consistently for rendering."""
    out = []
    for line in text.splitlines():
        match = _FIELD_RE.match(line)
        if not match:
            out.append(line)
            continue
        head, key, value = match.groups()
        stripped = _STRIP_RE.match(value)
        body = stripped.group(1).strip() if stripped else value
        if key in _WHO:
            value = "{%s}" % body
        elif key in _SEE:
            value = "[%s]" % body
        elif key == "spoken":
            value = "(%s)" % body
        out.append('%s%s: "%s"' % (head, key, value))
    return "\n".join(out)
