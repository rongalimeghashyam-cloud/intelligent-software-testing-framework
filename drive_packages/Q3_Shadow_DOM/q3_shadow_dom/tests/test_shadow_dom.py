"""Q3 automated tests: reload obfuscation, closed-root boundary truth, A11y tree & keyboard interaction."""

from __future__ import annotations

import json
import threading
from collections.abc import Generator
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

from q3_shadow_dom.accessibility.a11y_locator import (
    fetch_ax_tree_nodes,
    find_ax_nodes_by_role,
    find_live_regions,
)

Q3_ROOT = Path(__file__).resolve().parent.parent
FRONTEND_DIR = Q3_ROOT / "frontend"
AUTOMATION_JS = Q3_ROOT / "automation" / "shadow_pathfinder.js"
REPORTS_DIR = Q3_ROOT / "reports"


class _Q3Handler(SimpleHTTPRequestHandler):
    def translate_path(self, path: str) -> str:
        clean = path.split("?", 1)[0].split("#", 1)[0]
        if clean in ("/", "/index.html"):
            return str(FRONTEND_DIR / "index.html")
        if clean == "/automation/shadow_pathfinder.js":
            return str(AUTOMATION_JS)
        return str(FRONTEND_DIR / clean.lstrip("/"))

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        pass


@pytest.fixture(scope="module")
def q3_url() -> Generator[str, None, None]:
    port = 18013
    server = ThreadingHTTPServer(("127.0.0.1", port), _Q3Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{port}/"
    finally:
        server.shutdown()


@pytest.mark.q3
@pytest.mark.integration
def test_obfuscated_classes_regenerate_on_reload(q3_url: str) -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(q3_url, wait_until="domcontentloaded")
        class_1 = page.evaluate("() => window.__q3ObfuscatedClass")
        page.reload(wait_until="domcontentloaded")
        class_2 = page.evaluate("() => window.__q3ObfuscatedClass")
        browser.close()

    assert class_1.startswith("obfuscated_v")
    assert class_2.startswith("obfuscated_v")
    assert class_1 != class_2


@pytest.mark.q3
@pytest.mark.integration
def test_closed_shadow_root_blocks_external_js_honestly(q3_url: str) -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(q3_url, wait_until="domcontentloaded")
        result = page.evaluate(
            """async () => {
                const mod = await import('/automation/shadow_pathfinder.js');
                return mod.locateAuthorizeButton({ allowAuthorizedHook: false });
            }"""
        )
        browser.close()

    assert result["status"] == "CLOSED_BOUNDARY_BLOCKED"
    assert result["closedBoundaryObserved"] is True
    assert result["recommendedFallback"] == "ACCESSIBILITY_TREE_OR_KEYBOARD"


@pytest.mark.q3
@pytest.mark.integration
def test_accessibility_tree_and_keyboard_pierce_closed_shadow(q3_url: str) -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(q3_url, wait_until="domcontentloaded")

        # 1. Inspect OS/Browser Accessibility Tree via CDP getFullAXTree
        nodes = fetch_ax_tree_nodes(page)
        buttons = find_ax_nodes_by_role(nodes, "button")
        live_regions = find_live_regions(nodes)

        assert len(buttons) == 1
        assert buttons[0]["role"].lower() == "button"
        assert len(live_regions) >= 1

        # 2. Interact via keyboard Tab -> Enter (pure accessibility path, zero CSS/ID/XPath)
        page.keyboard.press("Tab")
        page.keyboard.press("Enter")

        authorized_count = page.evaluate("() => window.__q3AuthorizedCount")
        status_text = page.locator('[role="status"]').text_content()
        assert authorized_count == 1
        assert "AUTHORIZED" in (status_text or "")

        page.screenshot(path=str(REPORTS_DIR / "q3_shadow_authorized.png"), full_page=True)
        browser.close()

    evidence = {
        "ax_buttons_found": buttons,
        "ax_live_regions": live_regions,
        "authorized_count": authorized_count,
        "status_region": status_text,
    }
    (REPORTS_DIR / "q3_a11y_evidence.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")


@pytest.mark.q3
@pytest.mark.integration
def test_authorized_creation_time_test_hook_works(q3_url: str) -> None:
    """Demonstrates legitimate component-creation instrumentation when explicitly opted in."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(f"{q3_url}?enableTestHook=1", wait_until="domcontentloaded")
        result = page.evaluate(
            """async () => {
                const mod = await import('/automation/shadow_pathfinder.js');
                return mod.locateAuthorizeButton({ allowAuthorizedHook: true });
            }"""
        )
        browser.close()

    assert result["status"] == "FOUND_VIA_AUTHORIZED_HOOK"
    assert result["closedBoundaryObserved"] is True
    assert result["buttonText"] == "Authorize Ledger Funds"

