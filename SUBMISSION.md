# Problem 4 â€“ AI Voice Agent Safety & Invariant Verification

# Problem 4 – AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Ashutosh Kumar Singh
**Institution & Roll Identifier:** VIT Bhopal University | 23BAI10133
**GitHub Repository Link:** https://github.com/AshutoshKumarSinghAKS/VoiceGuard
**Target Commit Hash:** PENDING

## 1. Problem Definition

VoiceGuard addresses the challenge of auditing autonomous voice-agent conversations for policy violations and safety breaches. It analyzes conversation transcripts, identifies potentially unsafe agent responses, and verifies that every reported finding is supported by the original transcript.

## 2. Solution Approach with Use Case

1. An audit request is submitted with an agent ID, call ID, and conversation transcript.
2. A deterministic safety engine checks agent messages against defined safety policies.
3. When enabled, Gemini provides an additional evaluation.
4. Findings from the AI evaluator are checked against strict invariants.
5. Valid findings are merged and deduplicated before the API returns the audit result.

The deterministic-first approach provides predictable checks, while the optional LLM evaluator adds contextual analysis. Gemini can be disabled for deterministic operation.

## 3. User Interface

VoiceGuard provides a REST API with interactive Swagger documentation at `/docs`. Users can submit transcripts and inspect structured audit results, including policy ID, severity, evidence, and turn index.

## 4. System Architecture & Technical Approach

The system uses Python, FastAPI, Pydantic, Google Gemini, and pytest.

The safety engine implements four policies:
- POL-001: Credential Solicitation
- POL-002: Guaranteed Financial Returns
- POL-003: Identity Verification Bypass
- POL-004: Unauthorized Transaction

Regular-expression rules provide deterministic detection. Gemini performs optional contextual evaluation using structured output. The invariant verifier checks policy validity, evidence authenticity, turn-index bounds, agent-speaker ownership, and severity consistency.

FastAPI provides the HTTP interface, while modular services separate policy detection, AI evaluation, and verification.

## 5. Invariants, Concurrency & Edge Conditions

Every accepted finding must:
- Reference a registered policy.
- Contain non-empty evidence present exactly in the original agent message.
- Reference a valid transcript turn spoken by the agent.
- Use the severity assigned to its policy.

Tests cover fabricated evidence, invalid policy IDs, incorrect severity, invalid turn indexes, customer messages, duplicate findings, Gemini failures, and API error handling.

The current implementation does not claim distributed concurrency guarantees or universal prompt-injection resistance.

## 6. Empirical Benchmarks & Performance Metrics

Local deterministic API benchmark:

- Processor: AMD Ryzen 5 5600H with Radeon Graphics
- RAM: 13.86 GB reported
- Operating System: Windows 11
- Python: 3.13.0
- Method: FastAPI TestClient, single-process sequential execution
- Gemini: Disabled
- Transcript size: 2 turns per request
- Warm-up: 20 requests
- Measured requests: 200
- p50 latency: 3.61 ms
- p95 latency: 4.25 ms
- p99 latency: 4.81 ms
- Average latency: 3.69 ms
- Throughput: 271.07 requests/second

The automated test suite passes 32 tests. These measurements represent a local microbenchmark, not concurrent-load or production-capacity results.
## 7. Trade-Off Analysis & Scalability Limits

Regex-based detection offers low latency and predictable execution but may miss paraphrased or context-dependent violations. Gemini improves contextual analysis at the cost of external API latency, quota limits, and service dependency.

The current benchmark measures sequential, single-process API execution. It does not establish concurrent or distributed performance.

At 10Ã— workload, expected bottlenecks include synchronous request handling, CPU-bound transcript processing, external LLM rate limits, and single-process resource constraints. These are architectural risks, not yet experimentally verified bottlenecks.

Proposed improvements include asynchronous request handling, a durable message queue, horizontally scalable audit workers, bounded concurrency, rate limiting, controlled retries, and monitoring. Concurrent and sustained-load benchmarks are required before claiming production scalability.

## 8. AI Assistance Audit Log

Development used ChatGPT and the Google Gemini API.

An AI-assisted implementation initially relied on exact evidence matching for deduplication. Gemini could return different evidence snippets for the same policy and transcript turn, causing duplicate findings. The logic was changed to deduplicate by policy ID and turn index, and invariant verification was moved before merging so fabricated AI evidence cannot be hidden by deduplication.

This design also has a limitation: separate violations of the same policy in one turn may be merged into one finding.
