"""High-risk security alert logging for replay acceptance failures."""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

security_logger = logging.getLogger("q2.security.alerts")


def emit_replay_vulnerability_alert(
    transaction_id: str,
    status_code: int,
    elapsed_ms: float,
    nonce: str,
    mac_prefix: str,
) -> dict[str, Any]:
    """Logs a high-risk vulnerability alert when a duplicate replay is erroneously accepted."""
    alert = {
        "severity": "CRITICAL",
        "event": "HIGH_RISK_DATA_MUTATION_VULNERABILITY",
        "transaction_id": transaction_id,
        "unexpected_http_status": status_code,
        "replay_interval_ms": round(elapsed_ms, 2),
        "nonce_prefix": nonce[:10],
        "mac_prefix": mac_prefix[:16],
        "timestamp": datetime.now().astimezone().isoformat(timespec="microseconds"),
    }
    security_logger.critical("HIGH-RISK REPLAY ACCEPTED: %s", alert)
    return alert


def assert_replay_rejected(
    status_code: int,
    transaction_id: str,
    elapsed_ms: float,
    nonce: str,
    mac: str,
    expected_codes: tuple[int, ...] = (409, 422),
) -> dict[str, Any] | None:
    """Verifies replay rejection and emits a CRITICAL alert if backend returned 200/201."""
    if status_code in (200, 201):
        alert = emit_replay_vulnerability_alert(
            transaction_id=transaction_id,
            status_code=status_code,
            elapsed_ms=elapsed_ms,
            nonce=nonce,
            mac_prefix=mac,
        )
        raise AssertionError(
            f"HIGH_RISK_DATA_MUTATION_VULNERABILITY: Replay accepted with HTTP {status_code} "
            f"after {elapsed_ms:.1f}ms for tx={transaction_id} (alert={alert})"
        )
    if status_code not in expected_codes:
        raise AssertionError(f"Expected replay rejection status in {expected_codes}, got {status_code}")
    return None

