import pytest
from fastapi.testclient import TestClient
from web_app import app, _ip_request_timestamps

client = TestClient(app)

def test_healthz_endpoint():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "gift-advisor"}


def test_get_index_html():
    response = client.get("/")
    assert response.status_code == 200
    assert "GiftAdvisor" in response.text


def test_input_validation_guardrails():
    # Test recipient input too short (< 5 chars)
    response = client.post("/api/generate", json={
        "recipient_input": "hi",
        "budget_limit": 50.0
    })
    assert response.status_code == 422


def test_rate_limiter_guardrail():
    _ip_request_timestamps.clear()
    
    # Send 5 allowed requests
    for _ in range(5):
        response = client.post("/api/generate", json={
            "recipient_input": "hi",  # fails at validation after check_rate_limit
            "budget_limit": 50.0
        }, headers={"x-forwarded-for": "192.168.1.100"})
        assert response.status_code != 429

    # 6th request from same IP must trigger 429
    response = client.post("/api/generate", json={
        "recipient_input": "hi",
        "budget_limit": 50.0
    }, headers={"x-forwarded-for": "192.168.1.100"})
    assert response.status_code == 429
    assert "Rate limit exceeded" in response.json()["detail"]
