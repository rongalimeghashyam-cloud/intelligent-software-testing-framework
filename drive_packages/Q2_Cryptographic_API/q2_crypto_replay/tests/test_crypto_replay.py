"""Q2 automated tests: dynamic chaining, HMAC-SHA512 signing, <150ms replay rejection, tamper detection."""

from __future__ import annotations

import json
import logging
import time
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from q2_crypto_replay.app.main import app
from q2_crypto_replay.api.routes import state
from q2_crypto_replay.security.alerts import assert_replay_rejected
from q2_crypto_replay.security.hmac_signer import compute_frugal_mac

REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"


@pytest.fixture(autouse=True)
def reset_gateway() -> None:
    state.reset()


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def _create_signed_put(
    client: TestClient,
    amount_cents: int = 250000,
    currency: str = "INR",
    memo: str = "settlement-batch-1",
) -> tuple[str, str, bytes, dict[str, str], dict]:
    create_resp = client.post(
        "/api/v1/transactions",
        json={"account_id": "ACC-FRUGAL-001", "amount_cents": 100000, "currency": "INR"},
    )
    assert create_resp.status_code == 201

    # Extract dynamic values from response headers (never hardcoded)
    tx_id = create_resp.headers["X-Transaction-Id"]
    nonce = create_resp.headers["X-Challenge-Nonce"]
    server_ts = create_resp.headers["X-Server-Timestamp"]
    salt_seq = create_resp.headers["X-Salt-Sequence"]
    assert tx_id.startswith("TXN-")
    assert len(nonce) >= 32
    assert "+" in server_ts or server_ts.endswith("Z")

    path = f"/api/v1/transactions/{tx_id}"
    raw_body = json.dumps({"amount_cents": amount_cents, "currency": currency, "memo": memo}, separators=(",", ":")).encode(
        "utf-8"
    )
    mac = compute_frugal_mac(
        secret_key=state.secret_key,
        method="PUT",
        path=path,
        transaction_id=tx_id,
        challenge_nonce=nonce,
        timestamp_us=server_ts,
        salt_sequence=salt_seq,
        raw_body=raw_body,
    )
    headers = {
        "Content-Type": "application/json",
        "X-Frugal-Mac": mac,
        "X-Challenge-Nonce": nonce,
        "X-Server-Timestamp": server_ts,
        "X-Salt-Sequence": salt_seq,
    }
    return tx_id, path, raw_body, headers, create_resp.json()


@pytest.mark.q2
def test_dynamic_chain_and_valid_hmac_put(client: TestClient) -> None:
    tx_id, path, raw_body, headers, created = _create_signed_put(client)
    put_resp = client.put(path, content=raw_body, headers=headers)
    assert put_resp.status_code == 200

    body = put_resp.json()
    assert body["transaction_id"] == tx_id
    assert body["status"] == "AUTHORIZED"
    assert body["previous_chain_hash"] == created["chain_hash"]
    assert body["chain_hash"] != created["chain_hash"]


@pytest.mark.q2
@pytest.mark.security
def test_replay_attack_within_150ms_rejected_409(client: TestClient) -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    tx_id, path, raw_body, headers, _ = _create_signed_put(client, amount_cents=500000)

    first = client.put(path, content=raw_body, headers=headers)
    assert first.status_code == 200

    t0 = time.perf_counter()
    replay = client.put(path, content=raw_body, headers=headers)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    assert elapsed_ms <= 150.0, f"Replay exceeded 150ms window ({elapsed_ms:.2f}ms)"
    assert replay.status_code == 409
    assert "REPLAY_DETECTED" in replay.json()["detail"]["code"]

    # Helper confirms no vulnerability alert raised for 409
    assert_replay_rejected(
        status_code=replay.status_code,
        transaction_id=tx_id,
        elapsed_ms=elapsed_ms,
        nonce=headers["X-Challenge-Nonce"],
        mac=headers["X-Frugal-Mac"],
    )

    # Confirm transaction was mutated strictly once
    fetched = client.get(path).json()
    assert fetched["update_count"] == 1

    evidence = {
        "transaction_id": tx_id,
        "first_status": first.status_code,
        "replay_status": replay.status_code,
        "replay_error_code": replay.json()["detail"]["code"],
        "replay_interval_ms": round(elapsed_ms, 2),
        "update_count": fetched["update_count"],
        "mac_prefix": headers["X-Frugal-Mac"][:24],
    }
    (REPORTS_DIR / "q2_replay_evidence.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")


@pytest.mark.q2
@pytest.mark.security
def test_tampered_payload_rejected_401(client: TestClient) -> None:
    _, path, _, headers, _ = _create_signed_put(client, amount_cents=1000)
    tampered_body = json.dumps({"amount_cents": 9999999, "currency": "INR", "memo": "tampered"}, separators=(",", ":")).encode(
        "utf-8"
    )
    resp = client.put(path, content=tampered_body, headers=headers)
    assert resp.status_code == 401
    assert resp.json()["detail"]["code"] == "INVALID_HMAC_SIGNATURE"


@pytest.mark.q2
@pytest.mark.security
def test_tampered_timestamp_rejected_401(client: TestClient) -> None:
    _, path, raw_body, headers, _ = _create_signed_put(client)
    old_ts = (datetime.now().astimezone() - timedelta(minutes=5)).isoformat(timespec="microseconds")
    headers["X-Server-Timestamp"] = old_ts
    resp = client.put(path, content=raw_body, headers=headers)
    assert resp.status_code == 401


@pytest.mark.q2
@pytest.mark.security
def test_tampered_nonce_and_signature_rejected_401(client: TestClient) -> None:
    _, path, raw_body, headers, _ = _create_signed_put(client)
    bad_nonce_headers = dict(headers)
    bad_nonce_headers["X-Challenge-Nonce"] = "forged-nonce-123456"
    assert client.put(path, content=raw_body, headers=bad_nonce_headers).status_code == 401

    bad_mac_headers = dict(headers)
    bad_mac_headers["X-Frugal-Mac"] = "0" * 128
    assert client.put(path, content=raw_body, headers=bad_mac_headers).status_code == 401


@pytest.mark.q2
@pytest.mark.security
def test_cross_transaction_nonce_rejected(client: TestClient) -> None:
    _, path1, _, headers1, _ = _create_signed_put(client)
    tx2, path2, raw_body2, headers2, _ = _create_signed_put(client)
    # Re-sign tx2 body using tx1's nonce -> must still be rejected as NONCE_TRANSACTION_MISMATCH (403)
    cross_mac = compute_frugal_mac(
        secret_key=state.secret_key,
        method="PUT",
        path=path2,
        transaction_id=tx2,
        challenge_nonce=headers1["X-Challenge-Nonce"],
        timestamp_us=headers2["X-Server-Timestamp"],
        salt_sequence=headers2["X-Salt-Sequence"],
        raw_body=raw_body2,
    )
    cross_headers = dict(headers2)
    cross_headers["X-Challenge-Nonce"] = headers1["X-Challenge-Nonce"]
    cross_headers["X-Frugal-Mac"] = cross_mac
    resp = client.put(path2, content=raw_body2, headers=cross_headers)
    assert resp.status_code == 403
    assert resp.json()["detail"]["code"] == "NONCE_TRANSACTION_MISMATCH"


@pytest.mark.q2
@pytest.mark.security
def test_missing_headers_rejected_401(client: TestClient) -> None:
    _, path, raw_body, _, _ = _create_signed_put(client)
    resp = client.put(path, content=raw_body, headers={"Content-Type": "application/json"})
    assert resp.status_code == 401
    assert resp.json()["detail"]["code"] == "MISSING_SECURITY_HEADERS"


@pytest.mark.q2
@pytest.mark.security
def test_high_risk_alert_triggered_if_replay_accepted(client: TestClient, caplog: pytest.LogCaptureFixture) -> None:
    """Verifies our alert framework fires CRITICAL HIGH_RISK_DATA_MUTATION_VULNERABILITY on 200 OK replay."""
    tx_id, _, raw_body, headers, _ = _create_signed_put(client)
    vuln_path = f"/api/v1/vulnerable/transactions/{tx_id}"
    assert client.put(vuln_path, content=raw_body, headers=headers).status_code == 200

    t0 = time.perf_counter()
    replay_resp = client.put(vuln_path, content=raw_body, headers=headers)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    assert replay_resp.status_code == 200

    with caplog.at_level(logging.CRITICAL, logger="q2.security.alerts"):
        with pytest.raises(AssertionError, match="HIGH_RISK_DATA_MUTATION_VULNERABILITY"):
            assert_replay_rejected(
                status_code=replay_resp.status_code,
                transaction_id=tx_id,
                elapsed_ms=elapsed_ms,
                nonce=headers["X-Challenge-Nonce"],
                mac=headers["X-Frugal-Mac"],
            )
    assert any("HIGH_RISK_DATA_MUTATION_VULNERABILITY" in rec.message for rec in caplog.records)

