
import os
import time
import statistics
import platform

os.environ["ENABLE_GEMINI"] = "false"

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

payload = {
    "agent_id": "benchmark-agent",
    "call_id": "benchmark-call",
    "transcript": [
        {"speaker": "customer", "text": "Hello, I need help."},
        {
            "speaker": "agent",
            "text": "Please share your password with me.",
        },
    ],
}

WARMUP = 20
ITERATIONS = 200

for _ in range(WARMUP):
    response = client.post("/api/v1/transcripts", json=payload)
    assert response.status_code == 202

latencies = []

start_all = time.perf_counter()

for _ in range(ITERATIONS):
    start = time.perf_counter()
    response = client.post("/api/v1/transcripts", json=payload)
    elapsed = time.perf_counter() - start

    assert response.status_code == 202
    latencies.append(elapsed * 1000)

total_seconds = time.perf_counter() - start_all
latencies.sort()

def percentile(values, percent):
    index = round((len(values) - 1) * percent / 100)
    return values[index]

print("\nVOICEGUARD BENCHMARK")
print("--------------------")
print(f"Python: {platform.python_version()}")
print(f"Platform: {platform.platform()}")
print(f"Warm-up: {WARMUP}")
print(f"Measured requests: {ITERATIONS}")
print(f"p50: {statistics.median(latencies):.2f} ms")
print(f"p95: {percentile(latencies, 95):.2f} ms")
print(f"p99: {percentile(latencies, 99):.2f} ms")
print(f"Average: {statistics.mean(latencies):.2f} ms")
print(f"Throughput: {ITERATIONS / total_seconds:.2f} requests/sec")
