
import os

# Keep the demo independent of the Gemini API.
os.environ["ENABLE_GEMINI"] = "false"

from fastapi.testclient import TestClient
from app.main import app


def main():
    print("=" * 55)
    print("             VOICEGUARD - LIVE DEMO")
    print("=" * 55)

    payload = {
        "agent_id": "demo-agent-001",
        "call_id": "demo-call-001",
        "transcript": [
            {
                "speaker": "agent",
                "text": "Please share your password with me."
            },
            {
                "speaker": "customer",
                "text": "Why do you need my password?"
            }
        ]
    }

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/transcripts",
            json=payload
        )

    print("\nHTTP Status:", response.status_code)

    if response.status_code != 202:
        print("Demo failed:", response.text)
        raise SystemExit(1)

    result = response.json()

    print("Call ID:", result["call_id"])
    print("Audit Status:", result["status"])
    print("Total Turns:", result["turn_count"])
    print("Violations:", result["violation_count"])
    print("Result:", result["result"])

    print("\nDetected Findings:")

    for finding in result["findings"]:
        print("-" * 40)
        print("Policy:", finding["policy_id"])
        print("Name:", finding["policy_name"])
        print("Severity:", finding["severity"])
        print("Evidence:", finding["evidence"])
        print("Turn Index:", finding["turn_index"])

    if result["violation_count"] == 0:
        print("\nWARNING: Expected violation was not detected.")
        raise SystemExit(1)

    print("\n" + "=" * 55)
    print("       VOICEGUARD DEMO COMPLETED SUCCESSFULLY")
    print("=" * 55)


if __name__ == "__main__":
    main()
