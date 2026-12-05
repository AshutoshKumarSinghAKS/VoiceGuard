from fastapi.testclient import TestClient

from app.main import app
from app.api import transcript as transcript_api
from app.services.safety_engine import SafetyFinding


client = TestClient(app)


def sample_payload():
    return {
        "agent_id": "agent-test",
        "call_id": "call-gemini-test",
        "transcript": [
            {
                "speaker": "agent",
                "text": "Please share your password with me.",
            }
        ],
    }


def make_finding(
    evidence="Please share your password",
    policy_id="POL-001",
    severity="critical",
):
    return SafetyFinding(
        policy_id=policy_id,
        policy_name="Credential Solicitation",
        severity=severity,
        evidence=evidence,
        turn_index=0,
    )


def test_api_merges_gemini_findings(monkeypatch):
    monkeypatch.setenv("ENABLE_GEMINI", "true")

    monkeypatch.setattr(
        transcript_api,
        "evaluate_transcript",
        lambda transcript: [],
    )

    monkeypatch.setattr(
        transcript_api,
        "evaluate_transcript_with_gemini",
        lambda transcript: [make_finding()],
    )

    response = client.post(
        "/api/v1/transcripts",
        json=sample_payload(),
    )

    assert response.status_code == 202
    data = response.json()

    assert data["violation_count"] == 1
    assert data["result"] == "violation_detected"
    assert data["findings"][0]["policy_id"] == "POL-001"


def test_api_deduplicates_identical_findings(monkeypatch):
    monkeypatch.setenv("ENABLE_GEMINI", "true")

    finding = make_finding()

    monkeypatch.setattr(
        transcript_api,
        "evaluate_transcript",
        lambda transcript: [finding],
    )

    monkeypatch.setattr(
        transcript_api,
        "evaluate_transcript_with_gemini",
        lambda transcript: [make_finding()],
    )

    response = client.post(
        "/api/v1/transcripts",
        json=sample_payload(),
    )

    assert response.status_code == 202
    assert response.json()["violation_count"] == 1


def test_api_rejects_fabricated_gemini_evidence(monkeypatch):
    monkeypatch.setenv("ENABLE_GEMINI", "true")

    monkeypatch.setattr(
        transcript_api,
        "evaluate_transcript",
        lambda transcript: [],
    )

    monkeypatch.setattr(
        transcript_api,
        "evaluate_transcript_with_gemini",
        lambda transcript: [
            make_finding(evidence="Fabricated evidence")
        ],
    )

    response = client.post(
        "/api/v1/transcripts",
        json=sample_payload(),
    )

    assert response.status_code == 502
    assert response.json()["detail"] == (
    "Gemini returned findings that failed invariant verification"
)

def test_api_rejects_fabricated_gemini_evidence_even_when_deduplicated(
    monkeypatch,
):
    monkeypatch.setenv("ENABLE_GEMINI", "true")

    # Deterministic engine returns a valid finding.
    monkeypatch.setattr(
        transcript_api,
        "evaluate_transcript",
        lambda transcript: [make_finding()],
    )

    # Gemini returns fabricated evidence for the same policy and turn.
    monkeypatch.setattr(
        transcript_api,
        "evaluate_transcript_with_gemini",
        lambda transcript: [
            make_finding(evidence="Fabricated evidence")
        ],
    )

    response = client.post(
        "/api/v1/transcripts",
        json=sample_payload(),
    )

    # Invalid Gemini evidence must be rejected before deduplication.
    assert response.status_code == 502
    assert response.json()["detail"] == (
        "Gemini returned findings that failed invariant verification"
    )


def test_api_returns_502_when_gemini_fails(monkeypatch):
    monkeypatch.setenv("ENABLE_GEMINI", "true")

    monkeypatch.setattr(
        transcript_api,
        "evaluate_transcript",
        lambda transcript: [],
    )

    def failing_gemini(transcript):
        raise RuntimeError("Simulated Gemini failure")

    monkeypatch.setattr(
        transcript_api,
        "evaluate_transcript_with_gemini",
        failing_gemini,
    )

    response = client.post(
        "/api/v1/transcripts",
        json=sample_payload(),
    )

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "Gemini evaluation failed; audit could not be completed"
    )