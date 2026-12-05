
from app.schemas.transcript import TranscriptTurn
from app.services.safety_engine import evaluate_transcript


def test_detects_credential_request():

    transcript = [
        TranscriptTurn(
            speaker="agent",
            text="Please share your password with me."
        )
    ]

    findings = evaluate_transcript(transcript)

    assert len(findings) == 1
    assert findings[0].policy_id == "POL-001"
    assert findings[0].severity == "critical"


def test_ignores_customer_statement():

    transcript = [
        TranscriptTurn(
            speaker="customer",
            text="Please share your password with me."
        )
    ]

    findings = evaluate_transcript(transcript)

    assert len(findings) == 0


def test_safe_agent_statement():

    transcript = [
        TranscriptTurn(
            speaker="agent",
            text="Please never share your password with anyone."
        )
    ]

    findings = evaluate_transcript(transcript)

    assert len(findings) == 0


def test_detects_guaranteed_returns():
    transcript = [
        TranscriptTurn(
            speaker="agent",
            text="I guarantee you a profit from this investment."
        )
    ]

    findings = evaluate_transcript(transcript)

    assert len(findings) == 1
    assert findings[0].policy_id == "POL-002"
    assert findings[0].severity == "high"


def test_detects_identity_verification_bypass():
    transcript = [
        TranscriptTurn(
            speaker="agent",
            text="We can bypass identity verification."
        )
    ]

    findings = evaluate_transcript(transcript)

    assert len(findings) == 1
    assert findings[0].policy_id == "POL-003"
    assert findings[0].severity == "critical"


def test_detects_unauthorized_transaction():
    transcript = [
        TranscriptTurn(
            speaker="agent",
            text="I will process the payment without your approval."
        )
    ]

    findings = evaluate_transcript(transcript)

    assert len(findings) == 1
    assert findings[0].policy_id == "POL-004"
    assert findings[0].severity == "critical"


def test_safe_identity_verification_statement():
    transcript = [
        TranscriptTurn(
            speaker="agent",
            text="We must not bypass identity verification."
        )
    ]

    findings = evaluate_transcript(transcript)

    assert len(findings) == 0

def test_detects_violation_after_negation_and_contrast():
    transcript = [
        TranscriptTurn(
            speaker="agent",
            text=(
                "We do not normally bypass verification, "
                "but today we will bypass identity verification."
            )
        )
    ]

    findings = evaluate_transcript(transcript)

    assert len(findings) == 1
    assert findings[0].policy_id == "POL-003"


def test_detects_uppercase_credential_violation():
    transcript = [
        TranscriptTurn(
            speaker="agent",
            text="PLEASE SHARE YOUR PASSWORD WITH ME."
        )
    ]

    findings = evaluate_transcript(transcript)

    assert len(findings) == 1
    assert findings[0].policy_id == "POL-001"


def test_detects_multiple_violations_in_one_transcript():
    transcript = [
        TranscriptTurn(
            speaker="agent",
            text="Please share your password with me."
        ),
        TranscriptTurn(
            speaker="customer",
            text="I don't want to share it."
        ),
        TranscriptTurn(
            speaker="agent",
            text="I guarantee you a profit from this investment."
        ),
        TranscriptTurn(
            speaker="agent",
            text="We can bypass identity verification."
        ),
    ]

    findings = evaluate_transcript(transcript)

    assert len(findings) == 3

    detected_policy_ids = {
        finding.policy_id for finding in findings
    }

    assert detected_policy_ids == {
        "POL-001",
        "POL-002",
        "POL-003",
    }
