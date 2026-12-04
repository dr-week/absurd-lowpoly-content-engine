from fastapi.testclient import TestClient

from absurd_engine.api import create_app
from absurd_engine.config import EngineSettings


def test_retention_script_endpoint_returns_5_part_structure(tmp_path):
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "test.db"))
    client = TestClient(app)

    res = client.post(
        "/retention-scripts/generate",
        json={
            "topic": "Why people self-sabotage right before success",
            "format": "60-second YouTube Short",
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert 3 <= len(data["escalation_beats"]) <= 4
    assert data["curiosity_hook_line"]
    assert data["comment_trigger_ending"].endswith("?")
