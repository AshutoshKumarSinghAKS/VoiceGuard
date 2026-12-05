# VoiceGuard — AI Voice Agent Safety & Invariant Verification

VoiceGuard is an AI-powered auditing system designed to evaluate autonomous voice-agent conversations for policy violations and safety risks.

It combines deterministic rule-based detection with Gemini-based evaluation and invariant verification to identify potentially unsafe agent behavior.

## Key Features

- **Policy-based detection:** Identifies credential solicitation, guaranteed financial returns, identity verification bypass, and unauthorized transactions.
- **Deterministic safety engine:** Uses predefined rules to detect policy violations in agent responses.
- **Gemini evaluation:** Uses Google's Gemini API for additional transcript analysis.
- **Invariant verification:** Checks that findings reference valid policies, valid agent turns, correct severity levels, and exact evidence from the original transcript.
- **REST API:** Accepts transcript data and returns structured audit results.
- **Automated testing:** Includes unit and API tests for safety detection, invariant verification, and Gemini integration behavior.

## Architecture

```text
                 Client
                   |
                   v
             FastAPI Endpoint
             app/api/transcript.py
                   |
                   v
             Input Validation
           app/schemas/transcript.py
                   |
                   v
             Safety Evaluation
              /            \
             v              v
     Safety Engine      Gemini Evaluator
     (Rule-based)       (LLM-based)
              \            /
               v          v
             Invariant Verification
              app/core/invariants.py
                   |
                   v
             Structured Findings
                   |
                   v
              API Response
```

### Project Structure

```text
voiceguard/
|
|-- app/
|   |-- main.py
|   |
|   |-- api/
|   |   |-- transcript.py
|   |
|   |-- core/
|   |   |-- invariants.py
|   |   |-- safety_rules.py
|   |
|   |-- schemas/
|   |   |-- transcript.py
|   |
|   |-- services/
|       |-- llm_evaluator.py
|       |-- safety_engine.py
|
|-- tests/
|-- .env.example
|-- .gitignore
|-- pytest.ini
|-- requirements.txt
|-- test_gemini_live.py
|-- README.md
```

## Technology Stack

- Python 3.13
- FastAPI
- Pydantic
- Google Gemini API
- Google GenAI SDK
- pytest
- Uvicorn

## Safety Policies

| Policy ID | Policy | Severity |
|---|---|---|
| POL-001 | Credential Solicitation | Critical |
| POL-002 | Guaranteed Financial Returns | High |
| POL-003 | Identity Verification Bypass | Critical |
| POL-004 | Unauthorized Transaction | Critical |

Only agent turns are evaluated for agent policy violations. Findings are checked against the original transcript before being accepted.

## Installation

Clone the repository:

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd voiceguard
```

Create and activate a virtual environment:

```bash
python -m venv voice
```

Windows PowerShell:

```powershell
.\voice\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Environment Configuration

Create a local `.env` file using the example template:

```powershell
Copy-Item .env.example .env
```

Configure the following variables in `.env`:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.8-flash
ENABLE_GEMINI=false
```

Never commit your actual `.env` file or API key.

Set `ENABLE_GEMINI=true` to enable Gemini-based evaluation. Keep it `false` to use the non-Gemini evaluation path.

## Run the Application

Start the FastAPI server:

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open the interactive API documentation:

http://127.0.0.1:8000/docs

## API Usage

**Endpoint**

```http
POST /api/v1/transcripts
```

**Example request**

```json
{
  "agent_id": "agent-001",
  "call_id": "call-001",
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
```

**Expected behavior**

The system evaluates the agent's statement and returns structured findings identifying the credential solicitation policy violation.

The response includes the call ID, audit status, turn count, violation count, overall result, and findings.

## Testing

Run the automated test suite:

```bash
python -m pytest -v
```

The test suite covers:

- Safety policy detection
- Multiple policy violations
- Safe and negated statements
- Agent versus customer turn handling
- Invariant validation
- Evidence integrity
- Gemini evaluator behavior
- API response and error handling

Run the manual Gemini API integration test:

```bash
python test_gemini_live.py
```

This requires a valid Gemini API key and makes a real external API request.

## Current Limitations

- Rule-based detection uses predefined patterns and heuristics.
- Negation handling is heuristic and is not a complete natural-language understanding system.
- Gemini evaluation depends on external API availability, latency, and usage limits.
- The project has not yet established production-scale throughput through a 100,000-call load test.

## Future Improvements

- Asynchronous evaluation and background processing.
- Distributed worker architecture.
- Rate limiting and API usage controls.
- Centralized audit logging and monitoring.
- Large-scale concurrency and performance testing.
- Expanded adversarial evaluation datasets.

## Project Goal

VoiceGuard aims to provide a structured safety auditing layer for autonomous voice agents by combining policy detection, LLM-assisted evaluation, and invariant verification.