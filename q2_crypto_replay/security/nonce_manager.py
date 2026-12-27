"""Stateful server-side nonce issuance and replay-protection manager."""

from __future__ import annotations

import secrets
import threading
import time
from dataclasses import dataclass
from datetime import datetime


@dataclass
class IssuedNonce:
    nonce: str
    transaction_id: str
    issued_at_iso: str
    issued_monotonic: float
    salt_sequence: str
    consumed: bool = False
    consumed_at_monotonic: float | None = None
    consumed_mac: str | None = None


class NonceValidationResult:
    def __init__(self, ok: bool, status_code: int = 200, code: str = "OK", detail: str = "") -> None:
        self.ok = ok
        self.status_code = status_code
        self.code = code
        self.detail = detail


class NonceManager:
    """Thread-safe nonce and replay-detection store with TTL expiry."""

    def __init__(self, ttl_seconds: float = 60.0, max_timestamp_drift_seconds: float = 30.0) -> None:
        self.ttl_seconds = ttl_seconds
        self.max_timestamp_drift_seconds = max_timestamp_drift_seconds
        self._lock = threading.Lock()
        self._nonces: dict[str, IssuedNonce] = {}
        self._seen_macs: dict[str, float] = {}

    def _evict_expired_unlocked(self, now_mono: float) -> None:
        expired_nonces = [k for k, v in self._nonces.items() if now_mono - v.issued_monotonic > self.ttl_seconds]
        for k in expired_nonces:
            del self._nonces[k]
        expired_macs = [k for k, ts in self._seen_macs.items() if now_mono - ts > self.ttl_seconds]
        for k in expired_macs:
            del self._seen_macs[k]

    def issue(self, transaction_id: str, salt_sequence: str, timestamp_iso: str) -> IssuedNonce:
        nonce = secrets.token_urlsafe(32)
        record = IssuedNonce(
            nonce=nonce,
            transaction_id=transaction_id,
            issued_at_iso=timestamp_iso,
            issued_monotonic=time.monotonic(),
            salt_sequence=salt_sequence,
        )
        with self._lock:
            self._evict_expired_unlocked(record.issued_monotonic)
            self._nonces[nonce] = record
        return record

    def validate_and_consume(
        self,
        transaction_id: str,
        nonce: str,
        timestamp_iso: str,
        mac: str,
    ) -> NonceValidationResult:
        now_mono = time.monotonic()
        # Validate timestamp format and clock drift first
        try:
            parsed_ts = datetime.fromisoformat(timestamp_iso)
            if parsed_ts.tzinfo is None:
                return NonceValidationResult(False, 422, "TIMESTAMP_TZ_MISSING", "Timestamp must include timezone offset")
            drift_s = abs((datetime.now().astimezone() - parsed_ts).total_seconds())
            if drift_s > self.max_timestamp_drift_seconds:
                return NonceValidationResult(
                    False,
                    401,
                    "TIMESTAMP_EXPIRED",
                    f"Timestamp drift {drift_s:.2f}s exceeds limit {self.max_timestamp_drift_seconds:.2f}s",
                )
        except ValueError:
            return NonceValidationResult(False, 422, "INVALID_TIMESTAMP", "Timestamp must be ISO-8601 microsecond format")

        with self._lock:
            self._evict_expired_unlocked(now_mono)

            if mac in self._seen_macs:
                return NonceValidationResult(
                    False,
                    409,
                    "REPLAY_DETECTED_MAC",
                    "Duplicate X-Frugal-Mac signature detected within replay protection window",
                )

            record = self._nonces.get(nonce)
            if record is None:
                return NonceValidationResult(False, 401, "UNKNOWN_OR_EXPIRED_NONCE", "Challenge nonce unknown or expired")

            if record.transaction_id != transaction_id:
                return NonceValidationResult(
                    False,
                    403,
                    "NONCE_TRANSACTION_MISMATCH",
                    "Challenge nonce does not belong to target transaction_id",
                )

            if record.consumed:
                elapsed_ms = (now_mono - (record.consumed_at_monotonic or now_mono)) * 1000.0
                return NonceValidationResult(
                    False,
                    409,
                    "REPLAY_DETECTED",
                    f"Challenge nonce already consumed {elapsed_ms:.1f}ms ago",
                )

            record.consumed = True
            record.consumed_at_monotonic = now_mono
            record.consumed_mac = mac
            self._seen_macs[mac] = now_mono
            return NonceValidationResult(True, 200, "OK", "Nonce validated and consumed")

    def reset(self) -> None:
        with self._lock:
            self._nonces.clear()
            self._seen_macs.clear()

