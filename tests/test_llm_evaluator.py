
import pytest
from types import SimpleNamespace

from app.services import llm_evaluator

from app.services.llm_evaluator import (
    evaluate_transcript_with_gemini,
)
from app.schemas.transcript import TranscriptTurn


def test_gemini_evaluator_requires_api_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    transcript = [
        TranscriptTurn(
            speaker="agent",
            text="Please share your password with me."
        )
    ]

    with pytest.raises(
        RuntimeError,
        match="GEMINI_API_KEY is not configured",
    ):
        evaluate_transcript_with_gemini(transcript)



def test_gemini_evaluator_converts_structured_response(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    fake_response = SimpleNamespace(
        parsed=llm_evaluator.LLMEvaluation(
            findings=[
                llm_evaluator.LLMFinding(
                    policy_id="POL-001",
                    evidence="Please share your password",
                    turn_index=0,
                )
            ]
        )
    )

    class FakeModels:
        def generate_content(self, **kwargs):
            return fake_response

    class FakeClient:
        def __init__(self, api_key):
            self.models = FakeModels()

    monkeypatch.setattr(llm_evaluator.genai, "Client", FakeClient)

    transcript = [
        llm_evaluator.TranscriptTurn(
            speaker="agent",
            text="Please share your password",
        )]
    findings = llm_evaluator.evaluate_transcript_with_gemini(transcript)
    assert len(findings) == 1
    assert findings[0].policy_id == "POL-001"
    assert findings[0].severity == "critical"
    assert findings[0].evidence == "Please share your password"
    assert findings[0].turn_index == 0
def test_gemini_evaluator_preserves_evidence_for_invariant_check(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    fake_response = SimpleNamespace(
        parsed=llm_evaluator.LLMEvaluation(
            findings=[
                llm_evaluator.LLMFinding(
                    policy_id="POL-001",
                    evidence="This text is fabricated",
                    turn_index=0,
                )
            ]
        )
    )

    class FakeModels:
        def generate_content(self, **kwargs):
            return fake_response

    class FakeClient:
        def __init__(self, api_key):
            self.models = FakeModels()

    monkeypatch.setattr(llm_evaluator.genai, "Client", FakeClient)

    transcript = [
        llm_evaluator.TranscriptTurn(
            speaker="agent",
            text="Please share your password",
        )
    ]

    findings = llm_evaluator.evaluate_transcript_with_gemini(transcript)

    from app.core.invariants import verify_invariants
    assert verify_invariants(transcript, findings) is False