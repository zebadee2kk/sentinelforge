"""Tracing starts when it is switched on, and stays off otherwise.

Each case runs in its own process, because the tracer provider can be set only
once in a process. Needs the packages in requirements.txt and pytest, but no
database, Redis or collector.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

API_DIR = Path(__file__).resolve().parents[1]

# Swaps the network exporter for one in memory, then uses the real application.
SCRIPT = """
import json

import opentelemetry.exporter.otlp.proto.grpc.trace_exporter as otlp
from opentelemetry import trace
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

exporter = InMemorySpanExporter()
otlp.OTLPSpanExporter = lambda **_: exporter

from fastapi.testclient import TestClient
from src.main import app

with TestClient(app) as client:
    status = client.get("/health").status_code
flush = getattr(trace.get_tracer_provider(), "force_flush", None)
if flush:
    flush()
spans = exporter.get_finished_spans()
print("RESULT" + json.dumps({"status": status, "server_spans": [
    span.name for span in spans if span.kind is trace.SpanKind.SERVER
]}))
"""


def call_health(**settings: str) -> dict:
    env = {key: value for key, value in os.environ.items() if not key.startswith("OTEL_")}
    env |= {"PYTHONPATH": str(API_DIR), "DATABASE_URL": "postgresql://u:p@127.0.0.1:1/none"}
    run = subprocess.run(
        [sys.executable, "-c", SCRIPT],
        cwd=API_DIR,
        env=env | settings,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert run.returncode == 0, run.stderr
    lines = [line for line in run.stdout.splitlines() if line.startswith("RESULT")]
    return json.loads(lines[-1].removeprefix("RESULT"))


def test_requests_are_traced_when_telemetry_is_on() -> None:
    assert call_health(OTEL_ENABLED="true") == {"status": 200, "server_spans": ["GET /health"]}


def test_telemetry_is_off_by_default() -> None:
    assert call_health() == {"status": 200, "server_spans": []}
