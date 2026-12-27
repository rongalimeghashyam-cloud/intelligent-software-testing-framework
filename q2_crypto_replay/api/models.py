"""Pydantic schemas for Q2 mock payment gateway."""

from __future__ import annotations

from pydantic import BaseModel, Field


class TransactionCreateRequest(BaseModel):
    account_id: str = Field(..., min_length=3, max_length=64)
    amount_cents: int = Field(..., gt=0, le=100_000_000)
    currency: str = Field(default="INR", pattern="^[A-Z]{3}$")


class TransactionCreateResponse(BaseModel):
    transaction_id: str
    challenge_nonce: str
    server_timestamp: str
    salt_sequence: str
    status: str
    chain_hash: str


class TransactionUpdateRequest(BaseModel):
    amount_cents: int = Field(..., gt=0, le=100_000_000)
    currency: str = Field(..., pattern="^[A-Z]{3}$")
    memo: str = Field(default="", max_length=200)


class TransactionUpdateResponse(BaseModel):
    transaction_id: str
    status: str
    amount_cents: int
    currency: str
    memo: str
    updated_at: str
    previous_chain_hash: str
    chain_hash: str

