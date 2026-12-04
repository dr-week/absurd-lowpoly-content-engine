from fastapi.testclient import TestClient

from absurd_engine.api import create_app
from absurd_engine.config import EngineSettings


def test_stealth_sales_endpoints_enforce_zero_slashes_and_short_bubbles(tmp_path):
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "test.db"))
    client = TestClient(app)

    pb = client.get("/stealth-sales/playbook")
    assert pb.status_code == 200
    assert len(pb.json()["logical_fallacies_8"]) == 8
    assert len(pb.json()["trendjacking_4_node_pipeline"]) == 4

    res = client.post(
        "/stealth-sales/reply",
        json={"incoming_message": "What are your rates?", "prospect_name": "Rohan"},
    )
    assert res.status_code == 200
    data = res.json()
    assert len(data["bubbles"]) == 2
    assert all("/" not in b and "\\" not in b for b in data["bubbles"])
    assert all(wc <= 22 for wc in data["word_counts"])

    konkani = client.post(
        "/stealth-sales/reply",
        json={"incoming_message": "Hi", "language": "konkani_english"},
    )
    assert konkani.status_code == 200
    assert "Kite krta?" in konkani.json()["bubbles"][0]

    rizz = client.post(
        "/stealth-sales/reply",
        json={"incoming_message": "left on seen", "language": "social_rizz"},
    )
    assert rizz.status_code == 200
    assert rizz.json()["mechanism"] == "frame_pullback"

    diag = client.post(
        "/stealth-sales/social-diagnose",
        json={"situation": "left on seen after a joke opener", "platform": "Instagram"},
    )
    assert diag.status_code == 200
    assert len(diag.json()["options"]) == 3
    assert "execution_rule" in diag.json()
