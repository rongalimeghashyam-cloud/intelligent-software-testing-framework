# Q3 — Sealed Closed-Boundary Shadow DOM Pathfinding & Accessibility Tree Refactoring

## Overview
Demonstrates the exact Assignment 5 nested Shadow DOM hierarchy:
```html
<enterprise-portal id="root-gateway">
  #shadow-root (open)
    <payment-terminal class="obfuscated_vXX_xxxx">
      #shadow-root (closed)
        <security-sandbox id="iframe-sandbox-wrapper">
          #shadow-root (open)
            <button class="trigger-finalize" data-qa-state="unlocked-token">Authorize Ledger Funds</button>
        </security-sandbox>
    </payment-terminal>
</enterprise-portal>
```

## Honest Engineering Note on `mode: "closed"` Shadow Roots
A genuinely closed Shadow Root **cannot** be traversed through standard external DOM JavaScript APIs (`element.shadowRoot` always returns `null`). Rather than falsely claiming traversal works, this project demonstrates:
1. **Resilient Open-Root Traversal** (`automation/shadow_pathfinder.js`) using semantic tag traversal without relying on obfuscated regenerating class names.
2. **Boundary Detection** reporting `CLOSED_BOUNDARY_BLOCKED` honestly when encountering `shadowRoot === null`.
3. **Accessibility Tree Pathfinding** (`accessibility/a11y_locator.py`) via CDP `Accessibility.getFullAXTree` + `aria-live` status verification.
4. **Keyboard Interaction** (`Tab` → `Enter`) piercing the interactive focus tree cleanly.
5. **Authorized Creation-Time Instrumentation Hook** (`?enableTestHook=1`) showing how test builds explicitly expose a WeakMap registry at `attachShadow` time.
6. **Expert Accessibility-Tree System Prompt** (`documentation/accessibility_system_prompt.md`) forbidding element IDs, CSS selectors, absolute XPaths, and literal text matching.

## Run Automated Tests
```powershell
pytest q3_shadow_dom/tests -m q3 --html=q3_shadow_dom/reports/q3_report.html --self-contained-html --junitxml=q3_shadow_dom/reports/q3_junit.xml
```

