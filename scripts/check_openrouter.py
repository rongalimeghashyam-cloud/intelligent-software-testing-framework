"""Checks OpenRouter API configuration loaded from .env safely (never prints full keys)."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import httpx
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent


def _mask_key(key: str) -> str:
    if len(key) <= 10:
        return "*" * len(key)
    return f"{key[:7]}...{key[-4:]}"


def check_openrouter(live: bool = False) -> int:
    env_path = ROOT / ".env"
    if env_path.exists():
        load_dotenv(env_path, override=False)
        print(f"[ENV] Loaded: {env_path}")
    else:
        print(f"[ENV] Missing .env at {env_path} (copy from .env.example)")
        return 1

    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1").rstrip("/")
    model = os.getenv("OPENROUTER_DEFAULT_MODEL", "openai/gpt-4o-mini").strip()

    print(f"[CFG] OPENROUTER_BASE_URL      = {base_url}")
    print(f"[CFG] OPENROUTER_DEFAULT_MODEL = {model}")

    if not api_key:
        print("[KEY] OPENROUTER_API_KEY       = NOT SET (empty)")
        print("      Add your key to .env when ready. Core Q1-Q3 tests remain fully functional offline.")
        return 0 if not live else 2

    print(f"[KEY] OPENROUTER_API_KEY       = SET ({_mask_key(api_key)}, len={len(api_key)})")
    if not api_key.startswith("sk-or-"):
        print("[WARN] Key does not start with standard OpenRouter prefix 'sk-or-'. Double-check value.")

    if not live:
        print("[OK] Local .env check passed. Re-run with --live to verify OpenRouter API connectivity.")
        return 0

    headers = {
        "Authorization": f"Bearer {api_key}",
        "HTTP-Referer": os.getenv("OPENROUTER_SITE_URL", "http://127.0.0.1:8011"),
        "X-Title": os.getenv("OPENROUTER_APP_NAME", "Frugal-Testing-Assignment-5"),
    }
    try:
        with httpx.Client(timeout=10.0) as client:
            resp = client.get(f"{base_url}/auth/key", headers=headers)
        if resp.status_code == 200:
            data = resp.json().get("data", {})
            label = data.get("label", "unnamed")
            usage = data.get("usage", "n/a")
            limit = data.get("limit", "unlimited")
            print(f"[OK] OpenRouter key verified (label={label}, usage={usage}, limit={limit})")
            return 0
        print(f"[FAIL] OpenRouter returned HTTP {resp.status_code}: {resp.text[:200]}")
        return 3
    except httpx.HTTPError as exc:
        print(f"[FAIL] Network error contacting OpenRouter: {exc}")
        return 4


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate OpenRouter .env configuration safely.")
    parser.add_argument("--live", action="store_true", help="Perform live HTTP verification against OpenRouter.")
    args = parser.parse_args()
    sys.exit(check_openrouter(live=args.live))


if __name__ == "__main__":
    main()

