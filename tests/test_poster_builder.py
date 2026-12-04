from fastapi.testclient import TestClient

from absurd_engine.api import create_app
from absurd_engine.config import EngineSettings


def test_poster_endpoint_enforces_icon_only_contact_and_flat_design(tmp_path):
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "test.db"))
    client = TestClient(app)

    res = client.post(
        "/posters/generate",
        json={
            "title": "SHIVARTH",
            "subtitle": "OUR BELOVED SON IS TURNING ONE!",
            "hosts": "UPENDRA NAIK & SHRUTI NAIK",
            "date_line": "SUNDAY, 17TH JANUARY 2027",
            "time_line": "7:00 PM ONWARDS",
            "venue_line": "PRINCE OPEN AIR AND INDOOR BANQUET HALL, PAJIMOL, SANGUEM GOA",
            "phone_number": "883 037 6237",
            "icon_only_contact": True,
        },
    )
    assert res.status_code == 200
    prompt = res.json()["prompt"]
    assert "SHIVARTH" in prompt
    assert "883 037 6237" in prompt
    assert "No mockup framing" in prompt


def test_poster_storyboard_returns_4_frames(tmp_path):
    app = create_app(EngineSettings(llm_provider="mock", db_path=tmp_path / "test.db"))
    client = TestClient(app)

    res = client.post(
        "/posters/storyboard",
        json={
            "couple_names": "Manoj weds Aishwarya",
            "monogram_letters": "M A",
            "venue_line": "Shreesthal Hall, Tisk, Savordem, Goa",
            "contact_line": "7887477853 | 9923805160",
        },
    )
    assert res.status_code == 200
    frames = res.json()["frames"]
    assert len(frames) == 4
    assert "Manoj weds Aishwarya" in frames[0]["prompt"]
    assert "no plus sign" in frames[0]["prompt"]
