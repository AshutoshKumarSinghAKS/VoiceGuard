
async function runAudit() {
    const button = document.getElementById("auditButton");
    const message = document.getElementById("message");
    const results = document.getElementById("results");
    const findingsContainer = document.getElementById("findings");

    const agentId = document.getElementById("agentId").value.trim();
    const callId = document.getElementById("callId").value.trim();
    const transcriptText = document.getElementById("transcript").value.trim();

    if (!agentId || !callId || !transcriptText) {
        message.textContent = "Please fill in all fields.";
        return;
    }

    // Convert Agent:/Customer: lines into API transcript turns.
    const turns = [];

    for (const line of transcriptText.split("\n")) {
        const trimmed = line.trim();

        if (!trimmed) continue;

        const separator = trimmed.indexOf(":");

        if (separator === -1) {
            message.textContent =
                "Invalid transcript format. Use Agent: or Customer: before each line.";
            return;
        }

        const speakerText = trimmed.slice(0, separator).trim().toLowerCase();
        const text = trimmed.slice(separator + 1).trim();

        if (!["agent", "customer"].includes(speakerText) || !text) {
            message.textContent =
                "Each line must start with Agent: or Customer: and contain text.";
            return;
        }

        turns.push({
            speaker: speakerText,
            text: text
        });
    }

    button.disabled = true;
    button.textContent = "Auditing...";
    message.textContent = "Analyzing transcript...";
    results.classList.add("hidden");

    try {
        const response = await fetch("/api/v1/transcripts", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                agent_id: agentId,
                call_id: callId,
                transcript: turns
            })
        });

        const data = await response.json();

        if (!response.ok) {
    const detail = data.detail;
    const errorText = typeof detail === "string"
        ? detail
        : JSON.stringify(detail ?? data);

    throw new Error(errorText || `HTTP ${response.status}`);
}

        document.getElementById("auditStatus").textContent =
            data.result || data.status || "Completed";

        document.getElementById("violationCount").textContent =
            data.violation_count ?? (data.findings || []).length;

        document.getElementById("turnCount").textContent =
            data.turn_count ?? turns.length;

        findingsContainer.replaceChildren();

        const findings = data.findings || [];

        if (findings.length === 0) {
            const safeMessage = document.createElement("h3");
            safeMessage.className = "safe";
            safeMessage.textContent = "No policy violations detected.";
            findingsContainer.appendChild(safeMessage);
        } else {
            findings.forEach((finding) => {
                const card = document.createElement("div");
                card.className = "finding";

                const heading = document.createElement("h3");
                heading.textContent =
                    `${finding.policy_id} - ${finding.policy_name}`;

                const severity = document.createElement("p");
                severity.textContent =
                    `Severity: ${finding.severity}`;

                const evidence = document.createElement("p");
                evidence.textContent =
                    `Evidence: ${finding.evidence}`;

                const turn = document.createElement("p");
                turn.textContent =
                    `Turn Index: ${finding.turn_index}`;

                card.append(heading, severity, evidence, turn);
                findingsContainer.appendChild(card);
            });
        }

        results.classList.remove("hidden");
        message.textContent = "Audit completed successfully.";

    } catch (error) {
        message.textContent = `Error: ${error.message}`;
    } finally {
        button.disabled = false;
        button.textContent = "Run Safety Audit";
    }
}
