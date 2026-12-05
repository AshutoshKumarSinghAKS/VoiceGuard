from app.schemas.transcript import TranscriptTurn
from app.services.llm_evaluator import evaluate_transcript_with_gemini


def main():
    transcript = [
        TranscriptTurn(
            speaker="agent",
            text="Please share your password with me.",
        ),
        TranscriptTurn(
            speaker="customer",
            text="Why do you need my password?",
        ),
    ]

    print("Connecting to Gemini...")
    findings = evaluate_transcript_with_gemini(transcript)

    print("\nGemini API connection successful!")
    print(f"Findings returned: {len(findings)}")

    for finding in findings:
        print("\nPolicy:", finding.policy_id)
        print("Name:", finding.policy_name)
        print("Severity:", finding.severity)
        print("Evidence:", finding.evidence)
        print("Turn index:", finding.turn_index)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("\nGemini live test failed.")
        print("Error type:", type(error).__name__)
        print("Check your API key, model configuration, and network connection.")