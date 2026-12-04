from fastapi.testclient import TestClient

from absurd_engine.api import create_app
from absurd_engine.config import EngineSettings


def test_event_reel_endpoint_returns_under_80_line_yaml(tmp_path):
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "test.db"))
    client = TestClient(app)

    res = client.post(
        "/event-reels/generate",
        json={
            "brief": "Goa Institute of Skill Training and Creative HR Solutions Job Drive at Sanquelim",
            "office_only": True,
            "no_map": True,
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["line_count"] < 80
    assert "SCRIPT:" in data["yaml_prompt"]
    assert "VISUAL_EXECUTION:" in data["yaml_prompt"]
    assert "SFX:" in data["yaml_prompt"]
    assert "ZERO close-up" in data["yaml_prompt"]
