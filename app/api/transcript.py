
import os

from fastapi import APIRouter, HTTPException, status

from app.core.invariants import verify_invariants
from app.schemas.transcript import (
    TranscriptRequest,
    TranscriptResponse,
    FindingResponse,
)
from app.services.safety_engine import evaluate_transcript
from app.services.llm_evaluator import evaluate_transcript_with_gemini


router = APIRouter(
    prefix="/api/v1/transcripts",
    tags=["Transcripts"],
)


@router.post(
    "",
    response_model=TranscriptResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def ingest_transcript(
    request: TranscriptRequest,
) -> TranscriptResponse:

    # Always run deterministic safety rules first.
    findings = evaluate_transcript(request.transcript)

    # Gemini is optional and controlled by an environment variable.
    if os.getenv("ENABLE_GEMINI", "false").lower() == "true":
        try:
            gemini_findings = evaluate_transcript_with_gemini(
                request.transcript
            )

            # Validate Gemini findings before merging or deduplication.
            if not verify_invariants(request.transcript, gemini_findings):
                raise HTTPException(
                    status_code=502,
                    detail="Gemini returned findings that failed invariant verification",
                )

        except HTTPException:
            raise

        except Exception as exc:
            raise HTTPException(
                status_code=502,
                detail="Gemini evaluation failed; audit could not be completed",
            ) from exc

        # Combine findings and avoid duplicates.
        existing = {
            (f.policy_id, f.turn_index)
            for f in findings
        }

        for finding in gemini_findings:
            key = (finding.policy_id, finding.turn_index)

            if key not in existing:
                findings.append(finding)
                existing.add(key)

    # Independently verify every finding before returning it.
    if not verify_invariants(request.transcript, findings):
        raise HTTPException(
            status_code=500,
            detail="Safety audit invariant verification failed",
        )

    # Convert findings into API response objects.
    finding_responses = [
        FindingResponse(
            policy_id=f.policy_id,
            policy_name=f.policy_name,
            severity=f.severity,
            evidence=f.evidence,
            turn_index=f.turn_index,
        )
        for f in findings
    ]

    violation_count = len(finding_responses)

    # Return the final audit result.
    return TranscriptResponse(
        message="Transcript audited successfully",
        call_id=request.call_id,
        status="audited",
        turn_count=len(request.transcript),
        violation_count=violation_count,
        result=(
            "violation_detected"
            if violation_count > 0
            else "no_violation_detected"
        ),
        findings=finding_responses,
    )