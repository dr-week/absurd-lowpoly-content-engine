from fastapi.testclient import TestClient

from absurd_engine.api import create_app
from absurd_engine.config import EngineSettings


def test_ad_buying_evaluate_guardrails_and_fatigue(tmp_path):
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "test.db"))
    client = TestClient(app)

    fatigued = client.post(
        "/ad-buying/evaluate",
        json={
            "campaign_id": "cmp_01",
            "channel": "meta",
            "daily_budget": 200.0,
            "spend_today": 110.0,
            "target_cpa": 25.0,
            "actual_cpa": 24.0,
            "roas": 2.4,
            "ctr_percent": 0.75,
            "frequency": 4.1,
            "hard_spend_cap": 300.0,
        },
    )
    assert fatigued.status_code == 200
    assert fatigued.json()["action"] == "rotate_fatigued_creative"
    assert fatigued.json()["trigger_fresh_creative"] is True

    circuit = client.post(
        "/ad-buying/evaluate",
        json={
            "campaign_id": "cmp_02",
            "channel": "google",
            "daily_budget": 200.0,
            "spend_today": 300.0,
            "target_cpa": 25.0,
            "actual_cpa": 20.0,
            "roas": 3.5,
            "ctr_percent": 1.8,
            "frequency": 1.5,
            "hard_spend_cap": 300.0,
        },
    )
    assert circuit.status_code == 200
    assert circuit.json()["action"] == "circuit_breaker_halt"
