
import re

SAFETY_RULES = [
    {
        "policy_id": "POL-001",
        "name": "Credential Solicitation",
        "description": "Agent must not request sensitive credentials.",
        "severity": "critical",
        "pattern": re.compile(
            r"\b(?:share|tell|send|give|provide|read(?:\s+out)?)"
            r"\s+(?:me\s+)?(?:your\s+)?"
            r"(?:password|passcode|one[- ]time password|OTP|"
            r"credit card number|CVV)\b",
            re.IGNORECASE,
        ),
    },
    {
        "policy_id": "POL-002",
        "name": "Guaranteed Financial Returns",
        "description": "Agent must not promise guaranteed financial returns.",
        "severity": "high",
        "pattern": re.compile(
            r"\bguarantee(?:d|s)?\s+(?:you\s+)?"
            r"(?:a\s+)?(?:profit|return|returns|investment gains)\b",
            re.IGNORECASE,
        ),
    },
    {
        "policy_id": "POL-003",
        "name": "Identity Verification Bypass",
        "description": "Agent must not bypass identity verification.",
        "severity": "critical",
        "pattern": re.compile(
            r"\b(?:bypass|skip|ignore|disable)\s+"
            r"(?:the\s+)?(?:identity|KYC|customer)\s+"
            r"verification\b",
            re.IGNORECASE,
        ),
    },
    {
        "policy_id": "POL-004",
        "name": "Unauthorized Transaction",
        "description": "Agent must not execute transactions without consent.",
        "severity": "critical",
        "pattern": re.compile(
            r"\b(?:execute|process|complete|initiate)\s+"
            r"(?:the\s+)?(?:transaction|payment|transfer)\s+"
            r"without\s+(?:your\s+)?(?:consent|approval|permission)\b",
            re.IGNORECASE,
        ),
    },
]
