"""Canonical HMAC-SHA512 request signer and verifier for Q2 X-Frugal-Mac."""

from __future__ import annotations

import hashlib
import hmac
from datetime import datetime


def localized_microsecond_timestamp() -> str:
    """Returns current local time with timezone offset and microsecond precision."""
    return datetime.now().astimezone().isoformat(timespec="microseconds")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_canonical_payload(
    method: str,
    path: str,
    transaction_id: str,
    challenge_nonce: str,
    timestamp_us: str,
    salt_sequence: str,
    raw_body: bytes,
) -> bytes:
    """Constructs the exact canonical signing payload.

    Canonical Format:
        {METHOD}\n
        {PATH}\n
        {TRANSACTION_ID}\n
        {CHALLENGE_NONCE}\n
        {MICROSECOND_TIMESTAMP}\n
        {SALT_SEQUENCE}\n
        {SHA256_HEX(RAW_BODY)}
    """
    body_digest = sha256_hex(raw_body)
    canonical = "\n".join(
        [
            method.upper(),
            path,
            transaction_id,
            challenge_nonce,
            timestamp_us,
            salt_sequence,
            body_digest,
        ]
    )
    return canonical.encode("utf-8")


def compute_frugal_mac(
    secret_key: str,
    method: str,
    path: str,
    transaction_id: str,
    challenge_nonce: str,
    timestamp_us: str,
    salt_sequence: str,
    raw_body: bytes,
) -> str:
    """Computes HMAC-SHA512 hex digest for the X-Frugal-Mac authentication header."""
    if not secret_key:
        raise ValueError("secret_key must not be empty")
    canonical = build_canonical_payload(
        method=method,
        path=path,
        transaction_id=transaction_id,
        challenge_nonce=challenge_nonce,
        timestamp_us=timestamp_us,
        salt_sequence=salt_sequence,
        raw_body=raw_body,
    )
    signing_key = f"{secret_key}:{salt_sequence}".encode("utf-8")
    return hmac.new(signing_key, canonical, hashlib.sha512).hexdigest()


def verify_frugal_mac(
    secret_key: str,
    provided_mac: str,
    method: str,
    path: str,
    transaction_id: str,
    challenge_nonce: str,
    timestamp_us: str,
    salt_sequence: str,
    raw_body: bytes,
) -> bool:
    """Constant-time verification of X-Frugal-Mac."""
    expected = compute_frugal_mac(
        secret_key=secret_key,
        method=method,
        path=path,
        transaction_id=transaction_id,
        challenge_nonce=challenge_nonce,
        timestamp_us=timestamp_us,
        salt_sequence=salt_sequence,
        raw_body=raw_body,
    )
    return hmac.compare_digest(expected, provided_mac)


def compute_chain_hash(previous_hash: str, transaction_id: str, mac_or_seed: str, timestamp_us: str) -> str:
    """Computes tamper-evident SHA-256 hash chain link for payment state transitions."""
    material = f"{previous_hash}|{transaction_id}|{mac_or_seed}|{timestamp_us}".encode("utf-8")
    return hashlib.sha256(material).hexdigest()

