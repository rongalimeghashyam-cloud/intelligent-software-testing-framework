/**
 * Q3 Resilient Shadow DOM Pathfinding Strategy
 *
 * IMPORTANT SECURITY & PLATFORM FACT:
 *   A genuinely `mode: "closed"` Shadow Root CANNOT be traversed through standard
 *   external DOM JavaScript APIs (`element.shadowRoot` always returns `null`).
 *
 * Legitimate strategies implemented/documented here:
 *   1. Semantic recursive traversal for OPEN Shadow Roots (ignores obfuscated classes).
 *   2. Honest boundary detection reporting `closedRootDetected: true` when `shadowRoot === null`.
 *   3. Optional authorized build-time instrumentation lookup (`window.__qaShadowRegistry`).
 *   4. Primary recommended path for sealed closed roots: OS/Browser Accessibility Tree
 *      (CDP `Accessibility.getFullAXTree`, Playwright role locators, keyboard navigation).
 */

export function findOpenShadowHost(root, tagName) {
  const targetTag = tagName.toLowerCase();
  const stack = [root];
  const visited = new Set();

  while (stack.length > 0) {
    const node = stack.pop();
    if (!node || visited.has(node)) continue;
    visited.add(node);

    if (node.nodeType === Node.ELEMENT_NODE && node.tagName.toLowerCase() === targetTag) {
      return node;
    }

    if (node.shadowRoot) {
      stack.push(node.shadowRoot);
    }

    const children = node.children || [];
    for (let i = children.length - 1; i >= 0; i--) {
      stack.push(children[i]);
    }
  }
  return null;
}

export function locateAuthorizeButton({ allowAuthorizedHook = false } = {}) {
  const portal = document.querySelector("enterprise-portal");
  if (!portal || !portal.shadowRoot) {
    return { status: "NOT_FOUND", reason: "enterprise-portal open root missing" };
  }

  // Never match obfuscated class names; rely on semantic custom element tag.
  const terminal = findOpenShadowHost(portal.shadowRoot, "payment-terminal");
  if (!terminal) {
    return { status: "NOT_FOUND", reason: "payment-terminal host missing" };
  }

  // Standard external JS API check on closed Shadow Root
  if (terminal.shadowRoot === null) {
    if (allowAuthorizedHook && window.__qaShadowRegistry && window.__qaShadowRegistry.has(terminal)) {
      const hookRoot = window.__qaShadowRegistry.get(terminal);
      const sandbox = findOpenShadowHost(hookRoot, "security-sandbox");
      const btn = sandbox && sandbox.shadowRoot
        ? sandbox.shadowRoot.querySelector('button[data-qa-state="unlocked-token"]')
        : null;
      return {
        status: btn ? "FOUND_VIA_AUTHORIZED_HOOK" : "NOT_FOUND",
        closedBoundaryObserved: true,
        obfuscatedClassIgnored: terminal.className,
        buttonText: btn ? btn.textContent : null,
      };
    }
    return {
      status: "CLOSED_BOUNDARY_BLOCKED",
      closedBoundaryObserved: true,
      obfuscatedClassIgnored: terminal.className,
      recommendedFallback: "ACCESSIBILITY_TREE_OR_KEYBOARD",
    };
  }

  const sandbox = findOpenShadowHost(terminal.shadowRoot, "security-sandbox");
  const btn = sandbox && sandbox.shadowRoot
    ? sandbox.shadowRoot.querySelector('button[data-qa-state="unlocked-token"]')
    : null;
  return { status: btn ? "FOUND_OPEN" : "NOT_FOUND", buttonText: btn ? btn.textContent : null };
}

/*
PSEUDOCODE — Resilient Semantic Shadow Pathfinding:

FUNCTION findTarget(root, semanticPredicate, hooks):
  queue <- [root]
  WHILE queue NOT EMPTY:
    node <- queue.pop()
    IF semanticPredicate(node):
      RETURN FOUND(node)
    IF node.shadowRoot EXISTS:
      queue.push(node.shadowRoot)              // open Shadow Root
    ELSE IF isCustomElement(node):
      IF hooks.authorizedRegistry.has(node):   // creation-time build hook only
        queue.push(hooks.authorizedRegistry.get(node))
      ELSE:
        RECORD closedBoundary(node)            // escalate to A11y Tree / CDP / Keyboard
    queue.pushAll(node.children)
  RETURN FALLBACK_TO_ACCESSIBILITY_TREE(role="button", ariaState="assertive/polite")
*/

