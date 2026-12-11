from fastapi.testclient import TestClient

from voice_rag.main import app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_ingest_and_ask() -> None:
    ingest = client.post(
        "/api/ingest",
        json={"text": "The launch date is October 14. The project uses Python and Docker.", "title": "FAQ"},
    )
    assert ingest.status_code == 200
    assert ingest.json()["chunks_added"] == 1

    answer = client.post(
        "/api/ask",
        json={"question": "Which technologies does the project use?", "history": []},
    )
    assert answer.status_code == 200
    assert "Python" in answer.json()["answer"]
    assert answer.json()["sources"]
