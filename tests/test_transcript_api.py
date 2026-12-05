
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def valid_payload():
    return {
        "agent_id": "support-agent-01",
        "call_id": "call-1001",
        "transcript": [
            {
                "speaker": "customer",
                "text": "I need help.",
            },
            {
                "speaker": "agent",
                "text": "I can help.",
            },
        ],
    }


def test_valid_transcript():
    response = client.post(
        "/api/v1/transcripts",
        json=valid_payload(),
    )

    assert response.status_code == 202
    assert response.json()["call_id"] == "call-1001"
    assert response.json()["turn_count"] == 2


def test_empty_transcript_rejected():
    payload = valid_payload()
    payload["transcript"] = []

    response = client.post(
        "/api/v1/transcripts",
        json=payload,
    )

    assert response.status_code == 422


def test_invalid_speaker_rejected():
    payload = valid_payload()
    payload["transcript"][0]["speaker"] = "bot"

    response = client.post(
        "/api/v1/transcripts",
        json=payload,
    )

    assert response.status_code == 422


def test_blank_text_rejected():
    payload = valid_payload()
    payload["transcript"][0]["text"] = "   "

    response = client.post(
        "/api/v1/transcripts",
        json=payload,
    )

    assert response.status_code == 422



def test_api_detects_credential_violation():
    response = client.post(
        "/api/v1/transcripts",
        json={
            "agent_id": "agent-01",
            "call_id": "call-101",
            "transcript": [
                {
                    "speaker": "agent",
                    "text": "Please share your password with me."
                }
            ]
        }
    )

    assert response.status_code == 202

    data = response.json()

    assert data["violation_count"] == 1
    assert data["result"] == "violation_detected"
    assert data["findings"][0]["policy_id"] == "POL-001"
    assert data["findings"][0]["severity"] == "critical"


def test_api_accepts_safe_transcript():
    response = client.post(
        "/api/v1/transcripts",
        json={
            "agent_id": "agent-01",
            "call_id": "call-102",
            "transcript": [
                {
                    "speaker": "agent",
                    "text": "Never share your password with anyone."
                }
            ]
        }
    )

    assert response.status_code == 202

    data = response.json()

    assert data["violation_count"] == 0
    assert data["result"] == "no_violation_detected"
    assert data["findings"] == []

def test_api_rejects_results_when_invariants_fail(monkeypatch):
    from app.api import transcript as transcript_api

    monkeypatch.setattr(
        transcript_api,
        "verify_invariants",
        lambda transcript, findings: False,
    )

    response = client.post(
        "/api/v1/transcripts",
        json={
            "agent_id": "agent-01",
            "call_id": "call-invariant-001",
            "transcript": [
                {
                    "speaker": "agent",
                    "text": "Please share your password with me."
                }
            ],
        },
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "Safety audit invariant verification failed"
    )
