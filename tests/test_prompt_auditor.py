from fastapi.testclient import TestClient

from absurd_engine.api import create_app
from absurd_engine.config import EngineSettings


def test_audit_prompt_endpoint_flags_wardrobe_and_generic_identity(tmp_path):
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "test.db"))
    client = TestClient(app)

    res = client.post(
        "/audit/prompt",
        json={
            "prompt": "The woman changes clothes mid-shot in the studio.",
            "platform": "generic",
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["passed"] is False
    ids = {i["id"] for i in data["issues"]}
    assert "wardrobe_transition" in ids
    assert "generic_identity" in ids


def test_audit_prompt_flags_internal_marker_leaks(tmp_path):
    client = TestClient(create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "leaks.db")))
    response = client.post("/audit/prompt", json={"prompt": "viral_score: 97; research_grounding: hidden"})
    assert response.status_code == 200
    assert "internal_marker_leak" in {issue["id"] for issue in response.json()["issues"]}
