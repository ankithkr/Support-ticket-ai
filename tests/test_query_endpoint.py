from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_query_endpoint_requires_question():
    response = client.post("/query", json={})

    assert response.status_code == 422


def test_query_endpoint_rejects_short_question():
    response = client.post("/query", json={"question": "hi"})

    assert response.status_code == 422