from unittest.mock import Mock

from fastapi.testclient import TestClient

import knowly.api.routes.query as query_routes
from knowly.main import app


def test_query_returns_generated_answer(monkeypatch):
    generate_mock = Mock(
        return_value=Mock(
            answer="The leave policy allows 20 days.",
            sources=[
                {
                    "source": "Source 1",
                    "document_id": "doc-123",
                    "content": "Employees are allowed 20 days of leave.",
                    "distance": 0.15,
                }
            ],
            has_context=True,
        )
    )
    monkeypatch.setattr(query_routes, "generate_answer", generate_mock)

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/query",
            json={"question": "How many leave days are allowed?"},
        )

    assert response.status_code == 200
    assert response.json()["answer"] == "The leave policy allows 20 days."
    assert response.json()["has_context"] is True
    assert len(response.json()["sources"]) == 1

    generate_mock.assert_called_once_with(question="How many leave days are allowed?")


def test_query_returns_answer_without_context(monkeypatch):
    generate_mock = Mock(
        return_value=Mock(
            answer="I couldn't find sufficient information.",
            sources=[],
            has_context=False,
        )
    )
    monkeypatch.setattr(query_routes, "generate_answer", generate_mock)

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/query",
            json={"question": "What is the office dress code?"},
        )

    assert response.status_code == 200
    assert response.json()["has_context"] is False
    assert response.json()["sources"] == []


def test_query_rejects_empty_question():
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/query",
            json={"question": ""},
        )

    assert response.status_code == 422
