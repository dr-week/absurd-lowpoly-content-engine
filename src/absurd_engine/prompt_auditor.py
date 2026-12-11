"""Prompt Continuity & Quality Auditor (ported from Prompting-Buddha)."""

from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, Field


class PromptAuditIssue(BaseModel):
    id: str
    severity: Literal["critical", "warning", "info"]
    title: str
    explanation: str
    recommendation: str


class PromptAuditRequest(BaseModel):
    prompt: str
    platform: str = "generic"


class PromptAuditResponse(BaseModel):
    passed: bool
    issue_count: int
    issues: list[PromptAuditIssue] = Field(default_factory=list)


def audit_prompt_text(prompt: str, platform: str = "generic") -> list[PromptAuditIssue]:
    """Audit a compiled video/storyboard prompt for continuity and instruction conflicts."""
    issues: list[PromptAuditIssue] = []
    trimmed = prompt.strip()
    if not trimmed:
        return [
            PromptAuditIssue(
                id="empty_prompt",
                severity="critical",
                title="Prompt is empty",
                explanation="There is no prompt to audit.",
                recommendation="Paste or compile a prompt first.",
            )
        ]

    internal_markers = re.findall(
        r"\b(?:viral_score|research_grounding|logical_angle|hook_strategy|cubic-bezier|1080x1920)\b",
        trimmed,
        re.IGNORECASE,
    )
    if internal_markers:
        issues.append(
            PromptAuditIssue(
                id="internal_marker_leak",
                severity="warning",
                title="Internal prompt marker",
                explanation="Prompt contains internal scoring, research, layout, or implementation metadata.",
                recommendation="Remove internal markers from user-facing generation instructions.",
            )
        )

    if re.search(
        r"\b(change|changes|changing|transform|transforms|switch|switches)\b.{0,40}\b(clothes|clothing|outfit|uniform|wardrobe)\b",
        trimmed,
        re.IGNORECASE,
    ):
        issues.append(
            PromptAuditIssue(
                id="wardrobe_transition",
                severity="critical",
                title="Wardrobe transition inside one generation",
                explanation="A single generation is being asked to preserve identity while changing clothing.",
                recommendation="Split the wardrobe states across an explicit editorial cut.",
            )
        )

    if platform != "google_flow" and re.search(r"GOOGLE FLOW SETTING|FLOW INGREDIENTS:", trimmed, re.IGNORECASE):
        issues.append(
            PromptAuditIssue(
                id="platform_mismatch",
                severity="warning",
                title="Target syntax mismatch",
                explanation=f"The prompt contains Google Flow-specific syntax while the selected target is {platform}.",
                recommendation="Recompile with the selected target profile.",
            )
        )

    lines = [line.strip() for line in trimmed.splitlines() if len(line.strip()) > 20]
    normalized = [re.sub(r"[^a-z0-9]+", " ", line.lower()).strip() for line in lines]
    if len(set(normalized)) != len(normalized):
        issues.append(
            PromptAuditIssue(
                id="duplicate_instruction",
                severity="warning",
                title="Repeated instruction",
                explanation="The same long instruction appears more than once and can compete for model attention.",
                recommendation="Keep one copy of each instruction.",
            )
        )

    if re.search(r"\b(the man|the woman|the boy|the girl|the character)\b", trimmed, re.IGNORECASE) and not re.search(
        r"@CHAR_[A-Z0-9]+|character_[ab]", trimmed
    ):
        issues.append(
            PromptAuditIssue(
                id="generic_identity",
                severity="warning",
                title="Weak character anchor",
                explanation="A generic character label is used without a stable character token.",
                recommendation="Use the character's proper name and stable asset tag.",
            )
        )

    return issues
