"""API routes for Q2 mock payment gateway (strict + deliberately vulnerable replay-test route)."""

from __future__ import annotations

import os
import secrets
import threading
import uuid
from typing import Any

from fastapi import APIRouter, Header, HTTPException, Request, Response

from q2_crypto_replay.api.models import (
    TransactionCreateRequest,
    TransactionCreateResponse,
    TransactionUpdateRequest,
    TransactionUpdateResponse,
)
from q2_crypto_replay.security.hmac_signer import (
    compute_chain_hash,
    localized_microsecond_timestamp,
    verify_frugal_mac,
)
from q2_crypto_replay.security.nonce_manager import NonceManager

GENESIS_HASH = "0" * 64


class GatewayState:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.transactions: dict[str, dict[str, Any]] = {}
        self.last_chain_hash: str = GENESIS_HASH
        self.nonce_manager = NonceManager(
            ttl_seconds=float(os.getenv("Q2_NONCE_TTL_SECONDS", "60")),
            max_timestamp_drift_seconds=float(os.getenv("Q2_TIMESTAMP_DRIFT_SECONDS", "30")),
        )
        self.secret_key = os.getenv("Q2_HMAC_SECRET", "frugal-local-gateway-hmac-key-v1")
        self.salt_sequence = os.getenv("Q2_HMAC_SALT", "frugal-dev-salt-sequence-v1")

    def reset(self) -> None:
        with self.lock:
            self.transactions.clear()
            self.last_chain_hash = GENESIS_HASH
            self.nonce_manager.reset()


state = GatewayState()
router = APIRouter(prefix="/api/v1", tags=["transactions"])


@router.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "q2-crypto-replay-gateway"}


@router.post("/transactions", response_model=TransactionCreateResponse, status_code=201)
def create_transaction(payload: TransactionCreateRequest, response: Response) -> TransactionCreateResponse:
    tx_id = f"TXN-{uuid.uuid4().hex[:16].upper()}"
    server_ts = localized_microsecond_timestamp()
    salt_seq = f"{state.salt_sequence}:{secrets.token_hex(4)}"
    nonce_record = state.nonce_manager.issue(
        transaction_id=tx_id,
        salt_sequence=salt_seq,
        timestamp_iso=server_ts,
    )

    with state.lock:
        prev_hash = state.last_chain_hash
        chain_hash = compute_chain_hash(prev_hash, tx_id, nonce_record.nonce, server_ts)
        state.last_chain_hash = chain_hash
        state.transactions[tx_id] = {
            "transaction_id": tx_id,
            "account_id": payload.account_id,
            "amount_cents": payload.amount_cents,
            "currency": payload.currency,
            "memo": "",
            "status": "PENDING_AUTH",
            "salt_sequence": salt_seq,
            "chain_hash": chain_hash,
            "previous_chain_hash": prev_hash,
            "updated_at": server_ts,
            "update_count": 0,
        }

    # Dynamic parameters returned in response headers AND body
    response.headers["X-Transaction-Id"] = tx_id
    response.headers["X-Challenge-Nonce"] = nonce_record.nonce
    response.headers["X-Server-Timestamp"] = server_ts
    response.headers["X-Salt-Sequence"] = salt_seq
    response.headers["X-Chain-Hash"] = chain_hash

    return TransactionCreateResponse(
        transaction_id=tx_id,
        challenge_nonce=nonce_record.nonce,
        server_timestamp=server_ts,
        salt_sequence=salt_seq,
        status="PENDING_AUTH",
        chain_hash=chain_hash,
    )


@router.put("/transactions/{tx_id}", response_model=TransactionUpdateResponse)
async def update_transaction(
    tx_id: str,
    request: Request,
    x_frugal_mac: str | None = Header(default=None, alias="X-Frugal-Mac"),
    x_challenge_nonce: str | None = Header(default=None, alias="X-Challenge-Nonce"),
    x_server_timestamp: str | None = Header(default=None, alias="X-Server-Timestamp"),
    x_salt_sequence: str | None = Header(default=None, alias="X-Salt-Sequence"),
) -> TransactionUpdateResponse:
    if not all([x_frugal_mac, x_challenge_nonce, x_server_timestamp, x_salt_sequence]):
        raise HTTPException(
            status_code=401,
            detail={"code": "MISSING_SECURITY_HEADERS", "message": "Required HMAC/nonce headers missing"},
        )

    assert x_frugal_mac is not None
    assert x_challenge_nonce is not None
    assert x_server_timestamp is not None
    assert x_salt_sequence is not None

    with state.lock:
        tx = state.transactions.get(tx_id)
        if tx is None:
            raise HTTPException(status_code=404, detail={"code": "TX_NOT_FOUND", "message": f"Unknown transaction {tx_id}"})
        expected_salt = tx["salt_sequence"]

    if x_salt_sequence != expected_salt:
        raise HTTPException(
            status_code=401,
            detail={"code": "SALT_SEQUENCE_MISMATCH", "message": "Salt sequence does not match transaction issuance"},
        )

    raw_body = await request.body()
    # 1. Verify HMAC-SHA512 over raw payload BEFORE checking/consuming nonce
    mac_valid = verify_frugal_mac(
        secret_key=state.secret_key,
        provided_mac=x_frugal_mac,
        method="PUT",
        path=request.url.path,
        transaction_id=tx_id,
        challenge_nonce=x_challenge_nonce,
        timestamp_us=x_server_timestamp,
        salt_sequence=x_salt_sequence,
        raw_body=raw_body,
    )
    if not mac_valid:
        raise HTTPException(
            status_code=401,
            detail={"code": "INVALID_HMAC_SIGNATURE", "message": "X-Frugal-Mac verification failed"},
        )

    # 2. Validate timestamp & consume stateful nonce (rejects replays with 409 Conflict)
    nonce_result = state.nonce_manager.validate_and_consume(
        transaction_id=tx_id,
        nonce=x_challenge_nonce,
        timestamp_iso=x_server_timestamp,
        mac=x_frugal_mac,
    )
    if not nonce_result.ok:
        raise HTTPException(
            status_code=nonce_result.status_code,
            detail={"code": nonce_result.code, "message": nonce_result.detail},
        )

    # 3. Validate JSON body schema
    try:
        update_req = TransactionUpdateRequest.model_validate_json(raw_body)
    except Exception as exc:
        raise HTTPException(status_code=422, detail={"code": "INVALID_PAYLOAD", "message": str(exc)}) from exc

    updated_ts = localized_microsecond_timestamp()
    with state.lock:
        prev_hash = tx["chain_hash"]
        new_chain_hash = compute_chain_hash(prev_hash, tx_id, x_frugal_mac, updated_ts)
        tx["amount_cents"] = update_req.amount_cents
        tx["currency"] = update_req.currency
        tx["memo"] = update_req.memo
        tx["status"] = "AUTHORIZED"
        tx["previous_chain_hash"] = prev_hash
        tx["chain_hash"] = new_chain_hash
        tx["updated_at"] = updated_ts
        tx["update_count"] += 1
        state.last_chain_hash = new_chain_hash

    return TransactionUpdateResponse(
        transaction_id=tx_id,
        status="AUTHORIZED",
        amount_cents=update_req.amount_cents,
        currency=update_req.currency,
        memo=update_req.memo,
        updated_at=updated_ts,
        previous_chain_hash=prev_hash,
        chain_hash=new_chain_hash,
    )


@router.get("/transactions/{tx_id}")
def get_transaction(tx_id: str) -> dict[str, Any]:
    with state.lock:
        tx = state.transactions.get(tx_id)
        if tx is None:
            raise HTTPException(status_code=404, detail={"code": "TX_NOT_FOUND", "message": f"Unknown transaction {tx_id}"})
        return dict(tx)


@router.put("/vulnerable/transactions/{tx_id}")
async def vulnerable_update_no_replay_guard(tx_id: str, request: Request) -> dict[str, Any]:
    """Deliberately unprotected endpoint ONLY for verifying our high-risk alert detector in tests."""
    raw_body = await request.body()
    update_req = TransactionUpdateRequest.model_validate_json(raw_body)
    return {"transaction_id": tx_id, "status": "MUTATED_WITHOUT_REPLAY_GUARD", "amount_cents": update_req.amount_cents}

