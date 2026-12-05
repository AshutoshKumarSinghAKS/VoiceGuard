
from app.core.invariants import verify_invariants
from app.services.safety_engine import SafetyFinding
from app.schemas.transcript import TranscriptTurn


def get_transcript():
    return [
        TranscriptTurn(
            speaker="agent",
            text="Please share your password with me."
        )
    ]


def get_valid_finding():
    return SafetyFinding(
        policy_id="POL-001",
        policy_name="Credential Solicitation",
        severity="critical",
        evidence="share your password",
        turn_index=0,
    )


def test_accepts_valid_finding():
    assert verify_invariants(
        get_transcript(),
        [get_valid_finding()]
    ) is True


def test_rejects_unknown_policy():
    finding = get_valid_finding()
    finding.policy_id = "POL-999"

    assert verify_invariants(get_transcript(), [finding]) is False


def test_rejects_empty_evidence():
    finding = get_valid_finding()
    finding.evidence = ""

    assert verify_invariants(get_transcript(), [finding]) is False


def test_rejects_invalid_turn_index():
    finding = get_valid_finding()
    finding.turn_index = 10

    assert verify_invariants(get_transcript(), [finding]) is False


def test_rejects_customer_turn_finding():
    transcript = [
        TranscriptTurn(
            speaker="customer",
            text="Please share your password with me."
        )
    ]

    assert verify_invariants(
        transcript,
        [get_valid_finding()]
    ) is False


def test_rejects_fabricated_evidence():
    finding = get_valid_finding()
    finding.evidence = "send your bank PIN"

    assert verify_invariants(get_transcript(), [finding]) is False


def test_rejects_incorrect_severity():
    finding = get_valid_finding()
    finding.severity = "low"

    assert verify_invariants(get_transcript(), [finding]) is False
