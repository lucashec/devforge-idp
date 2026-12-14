import importlib.util
from pathlib import Path
import unittest
from unittest.mock import Mock, patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "test_phase8_e2e.py"
SPEC = importlib.util.spec_from_file_location("phase8_e2e", SCRIPT)
phase8_e2e = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(phase8_e2e)


class Phase8TelemetryPayloadTests(unittest.TestCase):
    def test_builds_distinct_otlp_signal_payloads_for_a_test_run(self):
        metrics, logs, traces, trace_id, log_message, metric_name = (
            phase8_e2e.build_otlp_payloads("run123", timestamp_ns=1_700_000_000_000_000_000)
        )

        self.assertEqual(
            metrics["resourceMetrics"][0]["scopeMetrics"][0]["metrics"][0]["name"],
            "forge_phase8_e2e_signal_run123",
        )
        self.assertEqual(
            logs["resourceLogs"][0]["scopeLogs"][0]["logRecords"][0]["body"][
                "stringValue"
            ],
            "forge-phase8-e2e-run123",
        )
        span = traces["resourceSpans"][0]["scopeSpans"][0]["spans"][0]
        self.assertEqual(span["traceId"], trace_id)
        self.assertEqual(len(trace_id), 32)
        self.assertEqual(len(span["spanId"]), 16)
        self.assertEqual(span["name"], "forge-phase8-e2e")
        self.assertEqual(log_message, "forge-phase8-e2e-run123")
        self.assertEqual(metric_name, "forge_phase8_e2e_signal_run123")

    def test_refuses_a_non_k3d_current_context(self):
        result = Mock(returncode=0, stdout="production\n", stderr="")
        with patch.object(phase8_e2e.subprocess, "run", return_value=result):
            with self.assertRaisesRegex(
                phase8_e2e.CheckFailure, "expected 'k3d-forge'"
            ):
                phase8_e2e.verify_context()


if __name__ == "__main__":
    unittest.main()
