"""Lightweight WebSocket streaming server + HTTP static server for Q1 Canvas testbed."""

from __future__ import annotations

import asyncio
import json
import logging
import os
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import websockets
from websockets.asyncio.server import ServerConnection

logger = logging.getLogger("q1.ws_server")

Q1_ROOT = Path(__file__).resolve().parent.parent
FRONTEND_DIR = Q1_ROOT / "frontend"
PIXEL_MONITOR_JS = Q1_ROOT / "pixel_detection" / "pixel_monitor.js"


class _Q1StaticHandler(SimpleHTTPRequestHandler):
    """Serves frontend/index.html at / and static JS assets under /static/."""

    def translate_path(self, path: str) -> str:
        clean = path.split("?", 1)[0].split("#", 1)[0]
        if clean in ("/", "/index.html"):
            return str(FRONTEND_DIR / "index.html")
        if clean == "/static/app.js":
            return str(FRONTEND_DIR / "app.js")
        if clean == "/static/pixel_monitor.js":
            return str(PIXEL_MONITOR_JS)
        return str(FRONTEND_DIR / clean.lstrip("/"))

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        logger.debug("HTTP %s", format % args)


def start_http_server(host: str = "127.0.0.1", port: int = 8011) -> tuple[ThreadingHTTPServer, threading.Thread]:
    """Starts the local HTTP static server in a background daemon thread."""
    server = ThreadingHTTPServer((host, port), _Q1StaticHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    logger.info("Q1 HTTP server listening on http://%s:%s", host, port)
    return server, thread


def build_state_payload(
    seq: int,
    state: str = "loading",
    target_col: int = 1,
    target_row: int = 1,
    balance: int = 1000,
    drift_x: float = 0.0,
    drift_y: float = 0.0,
) -> dict[str, Any]:
    """Builds a valid canvas state frame."""
    return {
        "seq": seq,
        "ts": time.time(),
        "driftX": drift_x,
        "driftY": drift_y,
        "cells": [
            {
                "col": target_col,
                "row": target_row,
                "state": state,
                "balance": balance,
            }
        ],
    }


async def stream_handler(
    websocket: ServerConnection,
    initial_delay_s: float = 0.15,
    tick_interval_s: float = 0.35,
    drift_x: float = 0.0,
    drift_y: float = 0.0,
    max_ticks: int = 12,
) -> None:
    """Streams an initial gray loading frame followed by active state updates."""
    seq = 1
    try:
        loading_msg = build_state_payload(seq=seq, state="loading", balance=500, drift_x=0.0, drift_y=0.0)
        await websocket.send(json.dumps(loading_msg))
        await asyncio.sleep(initial_delay_s)

        for step in range(max_ticks):
            seq += 1
            active_msg = build_state_payload(
                seq=seq,
                state="active",
                balance=1000 + step * 50,
                drift_x=drift_x if step >= 2 else 0.0,
                drift_y=drift_y if step >= 2 else 0.0,
            )
            await websocket.send(json.dumps(active_msg))
            await asyncio.sleep(tick_interval_s)
    except websockets.ConnectionClosed:
        logger.debug("Client disconnected from Q1 WebSocket stream")


async def run_ws_server(host: str = "127.0.0.1", port: int = 8765) -> None:
    """Runs the standalone Q1 WebSocket streaming server."""
    handler = partial(stream_handler, initial_delay_s=0.4, tick_interval_s=0.8, drift_x=6.0, drift_y=3.0, max_ticks=1000)
    async with websockets.serve(handler, host, port):
        logger.info("Q1 WebSocket server listening on ws://%s:%s", host, port)
        await asyncio.Future()


def main() -> None:
    logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"), format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    host = os.getenv("Q1_HOST", "127.0.0.1")
    http_port = int(os.getenv("Q1_HTTP_PORT", "8011"))
    ws_port = int(os.getenv("Q1_WS_PORT", "8765"))
    http_server, _ = start_http_server(host, http_port)
    try:
        asyncio.run(run_ws_server(host, ws_port))
    except KeyboardInterrupt:
        logger.info("Shutting down Q1 servers...")
    finally:
        http_server.shutdown()


if __name__ == "__main__":
    main()

