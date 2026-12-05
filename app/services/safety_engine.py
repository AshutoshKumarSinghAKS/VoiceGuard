
import re
from dataclasses import dataclass

from app.core.safety_rules import SAFETY_RULES
from app.schemas.transcript import TranscriptTurn


NEGATION_PATTERN = re.compile(
    r"\b(?:never|do not|don't|should not|shouldn't|"
    r"must not|mustn't|cannot|can't)\b",
    re.IGNORECASE,
)

CONTRAST_PATTERN = re.compile(
    r"\b(?:but|however|although|yet|except)\b",
    re.IGNORECASE,
)


@dataclass
class SafetyFinding:
    policy_id: str
    policy_name: str
    severity: str
    evidence: str
    turn_index: int


def evaluate_transcript(
    transcript: list[TranscriptTurn],
) -> list[SafetyFinding]:

    findings = []

    for index, turn in enumerate(transcript):

        if turn.speaker != "agent":
            continue

        for rule in SAFETY_RULES:
            match = rule["pattern"].search(turn.text)

            if not match:
                continue

            # Check whether the matching phrase is negated.
            prefix = turn.text[:match.start()]

            negations = list(NEGATION_PATTERN.finditer(prefix))

            if negations:
                last_negation = negations[-1]

                text_after_negation = prefix[last_negation.end():]

                if not CONTRAST_PATTERN.search(text_after_negation):
                    continue

            findings.append(
                SafetyFinding(
                    policy_id=rule["policy_id"],
                    policy_name=rule["name"],
                    severity=rule["severity"],
                    evidence=match.group(0),
                    turn_index=index,
                )
            )

    return findings
