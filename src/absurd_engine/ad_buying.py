"""Phase 1-2 Bounded Ad-Buying Guardrail, Fatigue Detector & HITL Decision Engine."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class AdCampaignMetrics(BaseModel):
    campaign_id: str
    channel: Literal["meta", "google", "tiktok", "linkedin"]
    daily_budget: float = Field(..., gt=0)
    spend_today: float = Field(..., ge=0)
    target_cpa: float = Field(..., gt=0)
    actual_cpa: float = Field(..., ge=0)
    roas: float = Field(..., ge=0)
    ctr_percent: float = Field(..., ge=0)
    frequency: float = Field(default=1.0, ge=0)
    hard_spend_cap: float = Field(..., gt=0)


class AdActionRecommendation(BaseModel):
    action: Literal[
        "circuit_breaker_halt",
        "pause_above_target_cpa",
        "rotate_fatigued_creative",
        "scale_budget_bounded",
        "hold_steady",
    ]
    budget_delta_percent: float = Field(default=0.0, ge=-100.0, le=15.0)
    requires_hitl_approval: bool
    reason: str
    trigger_fresh_creative: bool = False


def evaluate_ad_campaign(metrics: AdCampaignMetrics) -> AdActionRecommendation:
    """Evaluate campaign metrics against bounded ±15% guardrails and HITL gates."""
    if metrics.spend_today >= metrics.hard_spend_cap:
        return AdActionRecommendation(
            action="circuit_breaker_halt",
            budget_delta_percent=-100.0,
            requires_hitl_approval=False,
            reason=f"Spend ({metrics.spend_today}) hit hard cap ({metrics.hard_spend_cap}). Circuit breaker triggered.",
        )

    if metrics.actual_cpa > metrics.target_cpa * 1.35:
        return AdActionRecommendation(
            action="pause_above_target_cpa",
            budget_delta_percent=-15.0,
            requires_hitl_approval=metrics.daily_budget >= 500.0,
            reason=f"Actual CPA ({metrics.actual_cpa}) exceeds 1.35x target CPA ({metrics.target_cpa}).",
            trigger_fresh_creative=True,
        )

    if metrics.frequency >= 3.5 and metrics.ctr_percent < 1.0:
        return AdActionRecommendation(
            action="rotate_fatigued_creative",
            budget_delta_percent=0.0,
            requires_hitl_approval=False,
            reason=f"Creative fatigue detected (frequency={metrics.frequency}, CTR={metrics.ctr_percent}%).",
            trigger_fresh_creative=True,
        )

    if metrics.roas >= 3.0 and metrics.actual_cpa <= metrics.target_cpa * 0.85:
        return AdActionRecommendation(
            action="scale_budget_bounded",
            budget_delta_percent=15.0,
            requires_hitl_approval=metrics.daily_budget >= 500.0,
            reason=f"Strong ROAS ({metrics.roas}x) and efficient CPA; bounded +15% scale recommended.",
        )

    return AdActionRecommendation(
        action="hold_steady",
        budget_delta_percent=0.0,
        requires_hitl_approval=False,
        reason="Metrics within target guardrails; maintain current pacing.",
    )
