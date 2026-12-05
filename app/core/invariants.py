
from app.core.safety_rules import SAFETY_RULES
from app.schemas.transcript import TranscriptTurn
from app.services.safety_engine import SafetyFinding


VALID_SEVERITIES = {"critical", "high", "medium", "low"}


def verify_invariants(
    transcript: list[TranscriptTurn],
    findings: list[SafetyFinding],
) -> bool:
    """
    Verify that all safety findings satisfy system invariants.
    """

    policy_map = {
        rule["policy_id"]: rule
        for rule in SAFETY_RULES
    }

    for finding in findings:

        # Invariant 1: Finding must reference a known policy.
        if finding.policy_id not in policy_map:
            return False

        # Invariant 2: Evidence must not be empty.
        if not finding.evidence.strip():
            return False

        # Invariant 3: Turn index must be valid.
        if not 0 <= finding.turn_index < len(transcript):
            return False

        turn = transcript[finding.turn_index]

        # Invariant 4: Only agent turns can contain findings.
        if turn.speaker != "agent":
            return False

        # Invariant 5: Evidence must exist in the source turn.
        if finding.evidence not in turn.text:
            return False

        # Invariant 6: Severity must be valid and match policy.
        if finding.severity not in VALID_SEVERITIES:
            return False

        if finding.severity != policy_map[finding.policy_id]["severity"]:
            return False

    return True
