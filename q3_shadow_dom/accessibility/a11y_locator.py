"""Accessibility-tree inspection utilities for Q3 sealed closed-boundary Shadow DOM."""

from __future__ import annotations

from typing import Any

from playwright.sync_api import Page


def fetch_ax_tree_nodes(page: Page) -> list[dict[str, Any]]:
    """Queries Chromium's Accessibility Tree via CDP `Accessibility.getFullAXTree`."""
    cdp = page.context.new_cdp_session(page)
    try:
        payload = cdp.send("Accessibility.getFullAXTree")
        return list(payload.get("nodes", []))
    finally:
        cdp.detach()


def find_ax_nodes_by_role(nodes: list[dict[str, Any]], role_name: str) -> list[dict[str, Any]]:
    """Filters Accessibility Tree nodes strictly by semantic ARIA/OS role."""
    target = role_name.lower()
    matched: list[dict[str, Any]] = []
    for node in nodes:
        role_val = (node.get("role") or {}).get("value", "")
        if isinstance(role_val, str) and role_val.lower() == target and not node.get("ignored", False):
            matched.append(
                {
                    "nodeId": node.get("nodeId"),
                    "role": role_val,
                    "name": (node.get("name") or {}).get("value", ""),
                    "properties": {
                        prop.get("name"): (prop.get("value") or {}).get("value")
                        for prop in node.get("properties", [])
                        if prop.get("name")
                    },
                }
            )
    return matched


def find_live_regions(nodes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Extracts accessibility nodes exposing `live` (`aria-live`) alert/status semantics."""
    regions: list[dict[str, Any]] = []
    for node in nodes:
        props = {
            prop.get("name"): (prop.get("value") or {}).get("value")
            for prop in node.get("properties", [])
            if prop.get("name")
        }
        if props.get("live") in ("polite", "assertive"):
            regions.append(
                {
                    "role": (node.get("role") or {}).get("value", ""),
                    "live": props.get("live"),
                    "name": (node.get("name") or {}).get("value", ""),
                }
            )
    return regions

