"""FastAPI application entrypoint for Q2 Cryptographic Replay Mock Payment Gateway."""

from __future__ import annotations

import logging
import os

import uvicorn
from fastapi import FastAPI

from q2_crypto_replay.api.routes import router

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"), format="%(asctime)s %(levelname)s %(name)s: %(message)s")

app = FastAPI(
    title="Q2 Cryptographic Replay Mock Payment Gateway",
    version="1.0.0",
    description=(
        "Local FastAPI sandbox implementing dynamic transaction chaining, cryptographic challenge nonces, "
        "HMAC-SHA512 (X-Frugal-Mac) request authentication, SHA-256 state hash chaining, and HTTP 409 replay rejection."
    ),
)
app.include_router(router)


if __name__ == "__main__":
    uvicorn.run(
        "q2_crypto_replay.app.main:app",
        host=os.getenv("Q2_HOST", "127.0.0.1"),
        port=int(os.getenv("Q2_PORT", "8012")),
        reload=False,
    )

