# Frugal Testing / BuildNexTech — Assignment 5
## AI-Native Software Engineer Intern (Development, Testing & GenAI)

**Candidate Name:** Rongali Megha Shyam  
**College:** Gandhi Institute of Technology and Management (GITAM), Visakhapatnam  
**Degree:** B.Tech in Computer Science and Engineering (Expected 2027, CGPA: 7.34)  
**Roll Number:** `[ACTION REQUIRED: Insert GITAM Roll Number]`  
**Required Submission Filename:** `<Name_of_Candidate>_<CollegeName>_<Roll_Number>.pdf`  
**Email / Phone:** meghashyamrongali@gmail.com | +91-8309238769  
**LinkedIn:** https://www.linkedin.com/in/meghashyamrongali  
**GitHub Profile:** https://github.com/rongalimeghashyam-cloud  
**Assignment Repository:** https://github.com/rongalimeghashyam-cloud/frugal-testing-assignment-5 *(currently PRIVATE)*  

---

## Verified Execution Snapshot

| Module | Test Status | Key Measured Evidence |
|---|---|---|
| **Q1 — Canvas Stream & WS Jitter** | **8 / 8 PASSED** | `chain_duration_ms: 51.2 ms` (30–100 ms window), `drag_delta_x: 14.9`, `saw_gray: True`, RGB `[16, 185, 129]`, cap `8000 ms` |
| **Q2 — HMAC-SHA512 Replay API** | **8 / 8 PASSED** | Replay in `8.08 ms` → HTTP `409` (`REPLAY_DETECTED_MAC`), `update_count: 1` |
| **Q3 — Closed Shadow DOM & A11y** | **4 / 4 PASSED** | `shadowRoot === null` verified, CDP AXTree button + `aria-live` (`polite`/`assertive`), keyboard `Tab → Enter` auth |
| **Section B (Q4–Q20)** | **17 / 17 COMPLETE** | All descriptive prose strictly **≤ 150 words**; Q13 JSON schema valid; compulsory Q19 included |
| **Q21 Technical Article (Topic B)** | **COMPLETE** | 1,356 raw / 1,283 prose words (target 750–1500), 14 sections, valid MCP JSON schema |
| **Q22 / Q23 / Drive Videos** | **PARTIAL / MANUAL** | Scripts & checklists ready; personal confirmations, screenshots & recordings pending user action |

## Table of Contents

1. Section 0: Pre-Evaluation Disclosures & Alignment (Mandatory)
2. Section A: Practical Anti-AI Engineering & Automation (Q1, Q2, Q3 + Live Screenshots)
3. Section B: Core Competencies, AI Reasoning & Scenarios (Q4–Q20)
4. Behavioral & Fit Evaluation (Situations A–D)
5. Q21: Professional Technical Article (Topic B)
6. Q22: Profile, Technical Portfolio & Social Engagement Evidence
7. Q23: Video Evaluation Presentation (Video CV)
8. Final Submission Compliance Checklist

---

## Section 0: Pre-Evaluation Disclosures & Alignment

> **Mandatory Gate:** Per PDF page 3, the assignment will not be evaluated unless all 6 questions below are explicitly answered. Items 1–4 require your personal confirmation before final submission.

1. **Please confirm your consent to sign a bond for 30 months (including a 12-month internship).**  
   `[ACTION REQUIRED: Confirm YES / NO personally before submitting]`
2. **Submit your assignment if you are comfortable with this bond.**  
   `[ACTION REQUIRED: Confirm YES / NO personally before submitting]`
3. **Have you received the stipend and CTC details? Please confirm by providing the details here.**  
   `[ACTION REQUIRED: Confirm YES / NO and enter exact stipend/CTC communicated by placement cell]`
4. **Are you willing to relocate to Gachibowli, Hyderabad?**  
   `[ACTION REQUIRED: Confirm YES / NO personally before submitting]`
5. **What motivated you to pursue a career in AI Native Software Engineering Role?**  
   *Draft for candidate review:* Building multi-agent systems with LangChain, MCP, and RAG showed me that generating code with LLMs is easy—turning probabilistic outputs into reliable, testable, secure software is the real engineering craft. I want to build systems where AI accelerates delivery inside deterministic quality gates.
6. **Why do you want to join a software testing firm like Frugal Testing?**  
   *Draft for candidate review:* Frugal Testing treats quality engineering, automation, and DevOps as core engineering disciplines rather than afterthoughts. Combining my hands-on Python, AI-agent, and SDLC debugging background with Frugal Testing's focus on real-world reliability lets me contribute immediately to AI-native testing workflows.

---

## Section A: Practical Anti-AI Engineering & Automation

### Q1. Dynamic HTML5 Canvas State Drifts & Asynchronous Race Interceptions
**Google Drive Folder Link:** `[Insert your specific Q1 Drive link here — set to "Anyone with the link can view"]`

**Folder Contents:** Complete raw source code scripts for Q1 (`drive_packages/Q1_Canvas_Automation/`) and a single, sequentially combined workflow video showing (1) Output Window, (2) Source Code, and (3) GenAI Usage & Prompt History.

- **Measured Test Evidence:** `8/8 passed` | `chain_duration_ms: 51.2 ms` | `drag_delta_x: 14.9 px` | `clicked_count: 1` | `nominal_delays_ms: [1000, 1000, 2000, 3000, 5000, 8000, 8000, 8000]` (capped at `8000 ms`).
- **Engineering Note:** Uses Playwright `page.route_web_socket()` (not HTTP `page.route()`, which cannot intercept established WS frames) + atomic in-page `requestAnimationFrame`-paced `PointerEvent` dispatch to avoid ~115–148 ms of Python→CDP IPC latency.

![Q1 Minimal Canvas Stream UI — Active & Clicked State](q1_canvas_automation/reports/q1_canvas_active.png)

![Q1 Frontend State Error Boundary — Rejected Scientific & Fractional Payloads](q1_canvas_automation/reports/q1_error_boundary.png)

### Q2. Cryptographic Replay Testing, Stateful Nonces & Hash-Chain API Chaining
**Google Drive Folder Link:** `[Insert your specific Q2 Drive link here — set to "Anyone with the link can view"]`

**Folder Contents:** Complete raw source code scripts for Q2 (`drive_packages/Q2_Cryptographic_API/`) and a single, sequentially combined workflow video showing all 3 mandatory checkpoints.

- Dynamic FastAPI mock payment gateway with zero hardcoded IDs, timestamps, nonces, or signatures.
- Canonical HMAC-SHA512 (`X-Frugal-Mac`) signing over `{METHOD}\n{PATH}\n{TX_ID}\n{NONCE}\n{TIMESTAMP_US}\n{SALT_SEQ}\n{SHA256(RAW_BODY)}`.
- **Measured Test Evidence:** `8/8 passed` | Transaction `TXN-214022201C174C15` | Replay after `8.08 ms` rejected with **HTTP `409`** (`REPLAY_DETECTED_MAC`) | `update_count: 1` | CRITICAL alert verified on vulnerable test route.

### Q3. Sealed Closed-Boundary Shadow DOM Pathfinding & Accessibility Tree Refactoring
**Google Drive Folder Link:** `[Insert your specific Q3 Drive link here — set to "Anyone with the link can view"]`

**Folder Contents:** Complete engineering artifacts/scripts for Q3 (`drive_packages/Q3_Shadow_DOM/`) and a single, sequentially combined workflow video showing all 3 mandatory checkpoints.

- Exact nested hierarchy (`enterprise-portal` open → `payment-terminal` **closed** with reload-regenerated class → `security-sandbox` open → `button.trigger-finalize`).
- Honest encapsulation finding: external `element.shadowRoot` returns `null` for `mode: "closed"` roots. Validated alternatives: CDP `Accessibility.getFullAXTree`, `aria-live` verification, keyboard `Tab → Enter`, and opt-in build hook (`?enableTestHook=1`).

![Q3 Minimal Enterprise Payment Gateway — Closed Shadow DOM Authorized via Accessibility/Keyboard](q3_shadow_dom/reports/q3_shadow_authorized.png)

### Q3 — Expert Accessibility-Tree System Prompt

Below is a production-grade system prompt designed to guide an LLM exclusively through Operating System / Browser Accessibility Tree representations (`nsIAccessible` / AXTree / UIA), avoiding brittle DOM markup, obfuscated class lists, element IDs, absolute XPaths, text-string matching, and CSS tags.

> **Design Note:** Rather than requesting hidden private chain-of-thought disclosure, this prompt enforces **explicit, auditable observable reasoning steps** and concise decision summaries.

```markdown
SYSTEM PROMPT: ACCESSIBILITY-TREE PATHFINDING SPECIALIST (STRICT A11Y MODE)

ROLE
You are a deterministic UI automation architect operating solely on normalized Operating System Accessibility Trees (Gecko `nsIAccessible`, Chromium AXTree, or platform UIA/AT-SPI equivalents). You resolve interactive targets across open and closed Shadow DOM boundaries using semantic accessibility structure alone.

HARD PROHIBITIONS (REJECT OUTPUT IF VIOLATED)
1. NEVER use or reference element `id` attributes (e.g., `#root-gateway`, `#iframe-sandbox-wrapper`).
2. NEVER emit CSS selectors, tag names, or class names (including obfuscated tokens like `.obfuscated_*` or `.trigger-finalize`).
3. NEVER emit structural absolute XPaths (e.g., `/html/body/div[2]/...`).
4. NEVER match controls using literal human text strings (e.g., `text="Authorize Ledger Funds"` or `name == "..."` exact-string filters).
5. NEVER assume direct JS access to `mode: "closed"` shadow roots (`element.shadowRoot` is `null` by specification).

PERMITTED SIGNAL SPACE
- Accessibility Roles (`ROLE_APPLICATION`, `ROLE_REGION`, `ROLE_GROUPING`, `ROLE_PUSHBUTTON`, `ROLE_ALERT`, `ROLE_STATUS` / ARIA equivalents: `application`, `region`, `group`, `button`, `alert`, `status`).
- Accessible States & Flags (`FOCUSABLE`, `ENABLED`, `VISIBLE`, `DEFAULT_ACTION=press`, `CHECKED`, `EXPANDED`, `PRESSED`).
- Live-Region Metadata (`aria-live="polite|assertive"`, `live` property, `aria-atomic`).
- Semantic Tree Relations (`parent`, `children`, `childCount`, `depth`, `controls`, `labelledby`, `describedby`, `indexInParent`).
- Keyboard Interaction Contract (`Tab` focus order, `keyshortcuts`, `Enter`/`Space` activation).

OBSERVABLE RESOLUTION PROTOCOL (OUTPUT THESE 4 SECTIONS ONLY)
1. `TREE_INVENTORY`: Summarize candidate semantic containers by `(depth, role, states, live_mode, childCount)`.
2. `BOUNDARY_CHECK`: Identify encapsulation gaps where DOM traversal fails and confirm which nodes remain exposed in the Accessibility Tree.
3. `PATH_VECTOR`: Emit an ordered sequence of role-and-state transitions from root landmark to the single actionable leaf control (e.g., `[role=application, focusable=false] -> [role=region] -> [role=group] -> [role=button, state=enabled, focusable=true, has_sibling_role=alert]`).
4. `DECISION_SUMMARY`: Provide:
   - Target `nodeId` (ephemeral session reference only, never persisted)
   - Chosen activation method (`AX_PRESS_ACTION` or keyboard `Tab`×N + `Enter`)
   - Verification assertion using the nearest `aria-live` status/alert region state transition (not text matching).
   - Confidence score (`0.0–1.0`) and ambiguity fallback (`ESCALATE_TO_HUMAN` if >1 indistinguishable candidate shares identical role/state/neighbor signature).

FAILURE HANDLING
If zero nodes satisfy the required `(role, state, live_neighbor)` signature, or multiple candidates tie after relational scoring, output `STATUS: AMBIGUOUS_OR_NOT_FOUND` with the conflicting node signatures. Never invent fallback CSS/XPath/text selectors.
```



---

# Section B — Analytical & Scenario Answers (Q4–Q20)

> **Compliance Note:** Every descriptive answer is engineered to remain strictly **≤ 150 words** while preserving technical precision, failure mechanics, and concrete mitigation architectures. Code, JSON schemas, and prompt artifacts for Q6, Q7, Q13, and Q16 are included cleanly beneath their concise analytical summaries. (Note: PDF page 2 states "14 × 5 = 70 points", while pages 7–16 contain 17 numbered questions Q4–Q20 including compulsory 0-mark Q19; all 17 are answered below.)

---

## Q4. Architectural Critique: Cascading Drift in Multi-Agent Synthesis Pipelines

1. **Structural Vulnerability (Dependency Mirroring):** Because Agent B reads Agent A's *modified implementation* rather than an independent specification, tests encode the bug as the expected oracle. A race condition or tenant-isolation flaw introduced by Agent A becomes a tautological assertion ("whatever the code does is correct"), so Agent C only observes green metrics and rubber-stamps a regression. This creates a closed epistemic loop where shared false assumptions amplify unchecked.
2. **Deterministic External Validation Layer:** Insert a non-generative verification gate between Agent A and deployment driven by versioned, immutable artifacts: OpenAPI/JSON Schema contracts, formal property-based invariants (e.g., cross-tenant isolation rules), static security/AST scanners (Semgrep, Bandit, CodeQL), and differential regression suites frozen on `main`. Require human-approved specification diffs before contract assertions can change. Agent B may propose *additional* edge tests, never mutate or redefine baseline oracles, and Agent C must block merge on any policy-gate failure.

---

## Q5. Log File Analysis: Garbage Collection Leaks & Microtask Loop Starvation

1. **Collapse Sequence:** Under high-concurrency bursts, slow downstream I/O saturates OS socket descriptor 12 (`UnhandledPromiseRejectionWarning: Low-level socket buffer overflow`). Unhandled rejections and unthrottled promise chains queue **68,240 unresolved microtasks** in `/v3/stream-aggregator/processor.js`. Because V8 drains the microtask queue before yielding to timers/I/O callbacks, the event loop starves, retaining closure scopes and response buffers on the heap. Heap occupancy locks at **98.4%**, forcing thrashing mark-compact GC cycles every **12 ms** without freeing live-referenced closures until `FatalProcessOutOfMemory` aborts the process.
2. **Why UI Functional Tests Miss It:** Single-user or low-concurrency E2E tests execute sequentially with small payloads. Microtasks drain instantaneously between requests, socket buffers never saturate, and GC reclaims short-lived objects cleanly. Only sustained concurrency, bounded-queue stress tests, and heap/event-loop-lag profiling expose retention leaks and backpressure collapse.

---

## Q6. AI Code Safety Review & Prompt Engineering Mitigation

1. **Parameter Injection Breakdown:** The f-string directly interpolates `tenant_id`, `target_metric`, and `filtering_date` into raw SQL. Submitting `tenant_id = "1' OR '1'='1' --"` terminates the string literal, neutralizes the `AND` tenant-isolation predicate, and dumps all tenants' `analytics_records`. Unsanitized `metric` or `filtering_date` values similarly permit `UNION SELECT` exfiltration or stacked-query tampering. Additionally, acquiring a cursor without a `with` context manager risks connection leaks under exceptions.
2. **Hardened Developer System Prompt:**

```text
SYSTEM PROMPT — SECURE DATA ACCESS GENERATOR
Constraints:
- NEVER construct SQL using f-strings, format(), %, or string concatenation.
- ALWAYS emit parameterized queries with explicit bind placeholders (%s / ?).
- Enforce tenant_id scope as a mandatory non-nullable parameter validated against UUID/int schema.
- Validate dynamic filter/metric identifiers against a frozen server-side allowlist.
- Manage connections/cursors with context managers (`with pool.connection() as conn:`).
Output Schema (JSON only):
{"code": "<python function>", "param_bindings": ["..."], "allowlist_fields": ["..."], "security_checks": ["..."]}
```

```python
ALLOWED_METRICS = frozenset({"cpu_pct", "latency_ms", "error_rate"})

def query_tenant_analytics_vault(tenant_id: str, target_metric: str, filtering_date: str, connection_pool) -> list[tuple]:
    if target_metric not in ALLOWED_METRICS:
        raise ValueError("Unsupported metric identifier")
    sql = (
        "SELECT tenant_owner, metric, value, processed_at FROM analytics_records "
        "WHERE tenant_owner = %s AND metric = %s AND processed_at >= %s"
    )
    with connection_pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (tenant_id, target_metric, filtering_date))
            return cur.fetchall()
```

---

## Q7. Flaky Test Code Review & Clock-Drift Desynchronization

1. **Root Causes in Ephemeral Shared Runners:** Virtualized CI nodes (GitHub Actions, CodeBuild) experience CPU throttling, noisy-neighbor scheduling pauses, and VM clock drift. A hardcoded `setTimeout(15000)` guesses replication timing: too short during latency spikes (toast missing → destructive `page.reload()` discards state) and wasteful when events settle early. Furthermore, `locator.isVisible()` is a **non-retrying point-in-time check**; it evaluates immediately after the sleep without waiting for microtask/paint stability.
2. **Deterministic Refactored Script:**

```javascript
// Replace blind sleeps, point-in-time isVisible(), and destructive reload()
const confirmBtn = page.locator("#action-confirm-btn");
const toast = page.locator(".transaction-complete-toast");

await Promise.all([
  page.waitForResponse((res) =>
    res.url().includes("/ledger") && res.request().method() === "POST" && res.status() === 200
  ),
  confirmBtn.click(),
]);

await expect(toast).toBeVisible({ timeout: 20_000 });
await expect(toast).toHaveAttribute("data-state", "committed");
```

---

## Q8. Systems Concurrency & Connection Pool Leak Mechanics

1. **Step-by-Step Profiling Strategy:**
   - Capture correlated JVM thread dumps (`jcmd Thread.print`) and PostgreSQL/MySQL lock views (`pg_stat_activity`, `pg_locks` / `SHOW ENGINE INNODB STATUS`) during the timeout spike.
   - If active DB sessions show `Lock`/`waiting` chains and long-running nested transactions, DB lock contention is primary.
   - If connections stay `active` while app threads sit `WAITING` on `HikariPool.getConnection` with low DB CPU, inspect pool leaks (unclosed connections, long HTTP calls inside `@Transactional`).
   - Compare `maximumPoolSize` against DB core count (`(cores * 2) + spindles`) and Tomcat/worker thread counts to expose thread-to-core oversubscription.
2. **Required Telemetry Metrics:** Hikari `active`, `idle`, `pending`, `total` connections; `connectionAcquireTime` (p50/p95/p99); `connectionUsageTime` (p95/p99); `connectionTimeoutCount`; leak detection stack traces; JVM thread states (`RUNNABLE`, `BLOCKED`, `WAITING`); DB lock wait duration, deadlocks, and CPU/IOPS saturation.

---

## Q9. Operational Ambiguity: Headless CSS Layout Tree Collapses

1. **Why 1,000 Green Checks Missed It:** Functional assertions query the DOM tree (`document.querySelector`), HTTP status codes (`200 OK`), and JS exception listeners—not the browser's rendered **layout/paint tree**. When a CSS-in-JS runtime loop stalls style recalculation or produces `display:none`/`0×0` geometry without throwing syntax errors, nodes remain attached in the DOM and Playwright/API assertions succeed while end users see a blank viewport.
2. **Visual Triage & Validation Layer:** Add post-navigation rendering assertions combining: (a) non-zero bounding-box and computed-visibility checks on critical landmark roots; (b) `PerformanceObserver` monitoring for `first-contentful-paint` and `largest-contentful-paint` timeouts; (c) pixel-entropy / non-blank canvas screenshot diffing against golden baselines (`pixelmatch`/SSIM); and (d) CDP `Runtime`/style-recalculation long-task telemetry (`>200 ms`) failing CI on stalled layout threads.

---

## Q10. Next-Generation Agentic Loops: Autonomous Multi-Branch Cascading Loops

1. **External Sandbox & Rate-Limiting Layer:** Run the agent inside an ephemeral rootless container with read-only base mounts, scoped workspace write access, and no direct push permission to protected branches. Enforce Git-level guardrails through a proxy API capping branch creation (e.g., max 2 branches/incident, 1 commit-push cycle per cooldown window), PR-only mutations, strict token/compute budget quotas, and mandatory human approval before merges or retries after two consecutive failed builds.
2. **Loop-Detection Telemetry:** Track branch-creation velocity, git-diff hash similarity (detecting oscillating A→B→A patches), repeating error-signature fingerprints across attempts, consecutive CI failure count, token burn rate/minute, wall-clock duration, and file-churn ratio. Automatically trip a **circuit breaker** (revoke write token, quarantine branch, alert on-call) whenever identical error hashes repeat twice or branch/spend thresholds breach.

---

## Q11. AST-Driven Test Selection Frameworks

1. **AST Diff-to-Test Mapping Logic:** On each PR, parse changed files with language AST parsers (e.g., Tree-sitter, Python `ast`, TypeScript Compiler API) to compute *semantic* diffs (changed functions, exported symbols, signatures, API routes, DB schemas)—ignoring comments/whitespace. Intersect modified symbol IDs with a precomputed **static + dynamic call graph** built from CI coverage traces (mapping each integration test → exercised symbols/routes/RPC topics).
2. **Preventing Missed Distributed Paths:** Pair AST impact selection with service-level **contract/event dependency graphs** (OpenAPI/AsyncAPI/Kafka topics, shared migrations). Always run: (a) AST-selected impacted tests, (b) a fast mandatory smoke/critical-path suite (~5% of total), and (c) full regression when core libraries, auth, or schemas mutate. Run scheduled nightly full-suite sweeps and track escaped-defect feedback to continuously refine graph edges.

---

## Q12. Self-Healing Testing Engines: Graph-Based Structural Neighbor Analysis

1. **Algorithmic Failure:** The engine relied on an unbounded fuzzy similarity heuristic that over-weighted superficial styling (`.btn-danger` red button) and proximity while ignoring **semantic action identity** and **blast-radius risk**. Without a strict confidence threshold, irreversible-action guardrails, or structural context validation, it conflated a modal-dismiss control with a destructive database-cluster button.
2. **Weighted Confirmation Protocol:** Compute a composite score `S = 0.35*(1 - normLevenshtein(id/name)) + 0.30*roleAriaMatch + 0.25*DOMNeighborGraphJaccard + 0.10*ancestryDepthMatch`.
   - `normLevenshtein` measures normalized edit distance on stable semantic attributes (`data-testid`, `aria-label`, accessible role).
   - `DOMNeighborGraphJaccard` compares sibling/parent roles and labels within 2 hops (rejecting buttons outside the target modal container).
   - **Safety Gate:** Auto-heal only if `S ≥ 0.85` AND `gap(top1 - top2) ≥ 0.15`. Elements tagged destructive (`danger`/`wipe`/`delete`) **never** auto-heal—halt and require human PR approval.

---

## Q13. Zero-Trust MCP Sandboxing: Read-Only Schema Configuration

Hardened schema eliminates free-form shell execution, locks reads to an allowlisted subdirectory, enforces strict path/filename regexes (blocking `..`, `;`, `&&`, `||`, `|`, `` ` ``, `$()`), caps output strictly to **≤ 150 trailing lines**, and forbids writes/mutations (`readOnlyHint: true`).

```json
{
  "name": "read_service_log_tail",
  "description": "Read-only retrieval of up to 150 trailing lines from allowlisted log files inside /var/log/app-services/. No shell execution, chaining, piping, or writes permitted.",
  "annotations": {
    "readOnlyHint": true,
    "destructiveHint": false,
    "openWorldHint": false
  },
  "input_schema": {
    "type": "object",
    "additionalProperties": false,
    "properties": {
      "service_subdir": {
        "type": "string",
        "enum": ["api-gateway", "ledger-engine", "auth-service"],
        "description": "Allowlisted subdirectory under /var/log/app-services/"
      },
      "filename": {
        "type": "string",
        "pattern": "^[a-zA-Z0-9._-]{1,64}\\.log$",
        "description": "Strict log basename; rejects path traversal, slashes, pipes, &&, ||, subshells"
      },
      "tail_lines": {
        "type": "integer",
        "minimum": 1,
        "maximum": 150,
        "default": 50,
        "description": "Hard-capped trailing line count"
      }
    },
    "required": ["service_subdir", "filename"]
  }
}
```

---

## Q14. Asynchronous Log Ingestion Topographies

1. **Horizontally Scalable Ingestion Architecture:** Place an API gateway in front of `/api/v5/exception-analyzer` that immediately validates auth/payload limits, **offloads uncompressed base64 screenshots directly to object storage (S3/GCS)** via pre-signed or streaming upload, and publishes compact metadata events (pointer URI + stack summary) to a partitioned durable broker (**Kafka** or **SQS**). Return `202 Accepted` within milliseconds so 35,000 bursts/30s never block HTTP workers. Stateless autoscaling worker pools (KEDA on queue lag) consume partitions asynchronously, writing indexed metadata to time-series/search storage (OpenSearch/ClickHouse) and structured summaries to PostgreSQL.
2. **LLM & Database Protection:** Enforce token-bucket rate limiters and circuit breakers before LLM API calls, deduplicate identical stack-trace fingerprints (avoiding redundant analyses), batch low-priority jobs, and route DB writes through **PgBouncer** transaction pooling with bounded worker concurrency, exponential backoff with jitter, and dead-letter queues (DLQ).

---

## Q15. Distributed Tracing & Cascade Failures across Distributed Ledgers

1. **Fault Isolation:** **`LedgerDB`** (Span 5) is the root cause: `UPDATE user_accounts ... WHERE id = 92` timed out waiting for a row lock after **2,043 ms**, accounting for 95% of `API-Gateway`'s 2,150 ms latency and cascading `ERROR` up through `LedgerEngine` (2,138 ms). `TokenService` (12 ms) and `AccountService` (95 ms) succeeded normally.
2. **Correlation Propagation:** W3C Trace Context headers (`traceparent: version-trace_id-parent_span_id-flags` and `tracestate`) propagate across HTTP/gRPC boundaries between containers, allowing OTel collectors to reconstruct the exact parent-child causal tree sharing one `trace_id`.
3. **Database Platform Triage Brief:**
   - **Finding:** Hot-row write contention on `user_accounts.id = 92` (`Lock Wait Timeout`).
   - **Actions:** Shorten transaction scope (move `AuditBalances` outside write locks); keep `READ COMMITTED` with optimistic concurrency (`version` column) or atomic conditional debit (`WHERE id = $1 AND active_balance >= $2`); enforce consistent lock ordering and explicit `lock_timeout = 500ms`; evaluate sharded ledger-journal appends instead of mutating a single balance row.

---

## Q16. Cognitive Prompt Critiques: Halting Context Contraction

1. **Multi-Turn Flaws:** Incremental patching ("That doesn't work... fix it") causes **context dilution and sycophantic drift**: earlier flawed regexes stay in context as negative anchors, wasting tokens and biasing attention toward brittle backtracking patterns. The user omits concrete input/output fixtures, parser engine flavor (PCRE/RE2/Python), and performance constraints, forcing ungrounded guesses. Moreover, arbitrary deeply nested JSON is context-free, not regular—pure regexes without recursion fail or risk catastrophic ReDoS.
2. **High-Fidelity Single-Turn Few-Shot/CoT Prompt:**

```text
ROLE: Senior Parser & Regex Engineer.
TASK: Extract balanced multiline JSON objects embedded in ISO-8601-prefixed log lines.
CONSTRAINTS: Target Python/PCRE; strip leading `^\d{4}-\d{2}-\d{2}T[\d:.+-Z]+\s+` prefixes first; avoid nested quantifiers (ReDoS-safe); explicitly state if true arbitrary nesting requires a streaming JSONDecoder instead of regex.
EXAMPLES:
- Input: "2026-12-27T10:00:00Z INFO {\"a\":[1,{\"b\":2}]}" -> Output: {"a":[1,{"b":2}]}
- Input: "2026-12-27T10:00:01Z {\"k\":\n2026-12-27T10:00:02Z [1,2]}" -> Output: {"k":[1,2]}
OUTPUT: (1) Preprocessing regex, (2) Extraction logic, (3) 3 edge-case tests, (4) Complexity note.
```

---

## Q17. Quality Engineering Blueprint: HIPAA Healthcare Wearable Portal

1. **Resource Allocation (Constrained Team):** Allocate **30%** Unit/Property tests (fast CI math/schema checks), **25%** Application Security & HIPAA Compliance (encryption, RBAC, PHI redaction, SAST/DAST), **15%** API Functional (idempotency, ingestion validation), **15%** Consumer-Driven Contract (Pact schemas across wearable devices/mobile/cloud), **10%** Load/Soak Testing (peak telemetry bursts), and **5%** Multi-Modal Visual Regression (critical clinician dashboards only).
2. **Non-Overlapping Operational Roles:**
   - **Unit:** Pure clinical calculations, timestamp normalization, alert thresholds.
   - **AppSec:** TLS/mTLS, AES-256 at rest, zero-PHI logging, audit trails, tenant/patient authorization.
   - **Contract:** Prevents breaking payload drift between device firmware and backend consumers.
   - **API Functional:** End-to-end ingestion semantics, duplicate-packet handling, retry safety.
   - **Visual Regression:** Clinician waveform/alert readability and blank-screen prevention.
   - **Load:** Queue backpressure, p99 latency, and zero data loss during mass wearable sync spikes.

---

## Q18. OpenAPI Specification Boundary Exploitation & Semantic Attack Topographies

1. **Autonomous Mutation Vectors:**
   - **`X-Idempotency-Key`:** Empty string, non-UUID, uppercase/hyphen variations, reused key with mutated body.
   - **`targetRegion`:** Unlisted region (`us-west-2`), case variants, duplicate query keys (`?targetRegion=us-east-1&targetRegion=ap-south-1`).
   - **`tenantID`:** `999`, `1000`, `999999`, `1000000`, negative, string `"1000"`, boolean `true`, float `1000.5`.
   - **`transactionAmount`:** `0.00`, `0.01`, `50000.00`, `50000.01`, `-1`, `NaN`, `Infinity`, `"1e+7"`, precision loss `0.10000001`.
   - **`accountPasscode`:** Length 3/9, lowercase, special chars, ReDoS/regex newline bypass (`"ABCD\n"`).
   - **`NestedMetaTag`:** Self-referential `$ref` nested 500–5,000 levels deep (stack overflow) + oversized `tagName` (33+ bytes).
2. **Required Enforcement & Assertions:** Strict typed parsing rejecting coercion (`strict=True`), `additionalProperties: false` verified, HTTP parameter pollution blocked, exact decimal arithmetic instead of IEEE-754 `float`, anchored `\z` regex check, and hard JSON recursion-depth/payload-size caps (`max_depth=8`, `400/413/422` asserted without `5xx`).

---

## Q19. Automated Quality Release Sign-Off Gates *(Compulsory)*

1. **Architecture & Rules Engine:** Deploy a CI/CD policy gate (OPA/Rego + Python evaluator) consuming signed JSON artifacts from build, test, security, and issue trackers. Each PR/release candidate passes through **Hard Blockers** (non-negotiable vetoes) and a **Weighted Readiness Score** (`0–100`) producing deterministic `GO`, `HOLD`, or `AUTO_ROLLBACK` decisions logged immutably for auditability.
2. **Metric Ingestion & Weighting:**
   - **Hard Blockers:** Any Critical/High CVE (Trivy/Snyk), open Sev-1/P0 Jira defect, failed contract/auth test, or flaky quarantine breach → instant `NO-GO`.
   - **Weighted Score:** Integration pass rate + historical stability (`35%`), branch/mutation coverage delta on *changed code* (`20%`), API/p99 latency regression vs. baseline (`20%`), Medium security findings (`15%`), operational readiness/rollback test (`10%`). Release requires `Score ≥ 85`. Post-deploy canary error-rate or p99 breach automatically triggers `AUTO_ROLLBACK`.

---

## Q20. Closed-Loop Observability: Adaptive Production-Driven Stress Testing

1. **Production-to-Pre-Deployment Feedback Loop:** Stream OpenTelemetry traces, structured error logs, HTTP 5xx anomalies, and APM latency histograms into an analysis pipeline that clusters top user journeys and failure fingerprints. Automatically sanitize PII, convert real traffic distributions into synthetic load profiles (k6/Locust weights), and promote newly observed production error signatures into regression test tickets/fixtures executed before subsequent releases.
2. **Adaptive Stress & Chaos Architecture:** A **Feedback Controller** polls live Prometheus/APM metrics (RPS, error rate, p99 latency, saturation per route/service) on a 1–5 minute window. When a service channel crosses dynamic traffic/SLO thresholds, the controller updates test-runner priorities in staging/shadow environments—autoscaling isolated load-generator workers (KEDA) and injecting targeted chaos faults (Toxiproxy latency, packet drop, dependency 503s, pool exhaustion) *solely* against the matching high-traffic paths—never destabilizing live user transactions.



---

# Behavioral & Fit Evaluation (Psychological Alignment Profiles)

> **Compliance Note:** Exactly **one** option is selected for each situation per PDF pages 16–17, accompanied by a concise engineering rationale.

---

## Situation A: The Undocumented Legacy Crash
**Selected Option:** **Choice i**  
*I isolate the module, set up a local sandbox container, trace through the execution logs line-by-line, and consult the underlying system specifications to write a clean, long-term structural fix.*

**Rationale:** Payment modules govern financial correctness and auditability. Wrapping an unknown crash condition to "safely bypass" it four hours before release risks silent ledger corruption, lost transactions, or compliance violations. Isolating the module in a local sandbox reproduces the root cause deterministically so the release can ship safely—or hold cleanly—without shipping blind failure-masking logic.

---

## Situation B: Autonomous AI Agent Alignment Conflicts
**Selected Option:** **Choice i**  
*I pause the agent's deployment loop, perform a deep audit of the system prompt architecture, and embed strict structural constraints and stylistic linting rules to enforce absolute compliance with team conventions.*

**Rationale:** Passing tests alone do not guarantee maintainable or secure engineering systems. Allowing an autonomous agent to introduce divergent patterns accumulates architectural debt, weakens code reviewability, and erodes team consistency. Auditing prompts and enforcing deterministic linting/AST guardrails scales AI velocity *safely* inside shared repository standards.

---

## Situation C: Technical Ambiguity vs. Speed to Market
**Selected Option:** **Choice ii**  
*I deploy a simple end-to-end prototype structure immediately into the environment, using live system executions and iterative test failures to dynamically discover the true requirements and refine the code architecture on the fly.*

**Rationale:** When product requirements and data models change daily, spending extended focus time designing rigid upfront models risks optimizing for obsolete assumptions. A thin, isolated end-to-end prototype surfaces real integration constraints, latency bottlenecks, and schema ambiguities early—enabling rapid, evidence-backed convergence before committing to heavy architecture.

---

## Situation D: The Code-Coverage Metric Divergence
**Selected Option:** **Choice i**  
*I proactively raise the issue, challenge the absolute coverage metric, and advocate for shifting the team's focus toward deeper contract, mutation, and integration testing frameworks.*

**Rationale:** Statement coverage measures *execution*, not *assertion quality* (Goodhart's Law). Generating superficial tests to hit 95% masks real failure modes while inflating CI cost. Transparently aligning leadership around mutation scores, contract validation, and critical-path integration tests protects true production reliability.



---

## Q21. Professional Technical Article Task (Topic B)

### Securing the AI Workspace: Designing Restrictive Model Context Protocol (MCP) Sandboxes to Prevent Arbitrary Code Executions by Autonomous Developer Agents

## Abstract

Autonomous developer agents increasingly connect to source repositories, CI pipelines, log stores, and runtime shells through the Model Context Protocol (MCP). While standardized tool calling dramatically accelerates debugging and code refactoring, overly permissive MCP schemas turn routine prompt injections into arbitrary code execution (ACE) vulnerabilities. This article presents a practical, zero-trust architecture for MCP tool sandboxing. It covers threat modeling, least-privilege JSON Schema contracts, read-only filesystem isolation, command-injection prevention, resource sandboxing, tamper-evident audit logging, and real-world engineering trade-offs between agent autonomy and operational security.

## Introduction

Traditional software security assumes that callers are deterministic programs or authenticated humans operating within documented workflows. Autonomous coding agents break both assumptions. They consume untrusted inputs—stack traces, pull-request descriptions, issue comments, dependency READMEs, and browser DOM snapshots—and translate those tokens directly into structured tool invocations.

MCP cleanly decouples model reasoning from host execution by declaring tools via JSON Schema. However, protocol standardization is not a security boundary. Many prototype MCP servers expose catch-all wrappers such as `run_shell(command: string)` or `write_file(path: string, content: string)` executing under the developer's or CI runner's ambient privileges. In that configuration, a single malicious string inside an external log file can pivot the agent into exfiltrating secrets, rewriting git history, or mutating production infrastructure. Treating MCP tools as hardened, zero-trust micro-APIs eliminates this class of failure.

## Threat Model

Securing an AI workspace requires enumerating realistic attacker capabilities and failure modes:

- **Indirect Prompt Injection:** Adversarial text embedded in logs, PR diffs, or HTML comments instructs the agent to invoke destructive tools alongside a legitimate task.
- **Command Injection & Chaining:** Unescaped arguments exploit shell interpreters using `;`, `&&`, `||`, pipes (`|`), subshells (`$(...)`), or backticks.
- **Path Traversal & Symlink Escape:** Inputs such as `../../etc/passwd` or crafted symlinks escape intended project or log directories.
- **Privilege Escalation & Ambient Credential Abuse:** Agent containers inherit host SSH keys, cloud IAM tokens, `.env` secrets, or Docker sockets.
- **Runaway Loops & Resource Exhaustion:** Recursive tool calls saturate CPU, disk, memory, or third-party API budgets.

Defenses must assume the language model **will eventually produce malicious or malformed arguments**; safety must therefore be enforced deterministically outside the model.

## Zero-Trust Architecture

A zero-trust MCP runtime treats every model-generated tool call as untrusted external input, enforcing defense in depth across five layers:

1. **Identity & Policy Gateway:** Authenticates the calling agent session, enforces per-tool allowlists, and verifies scope claims (e.g., `repo:read`, `logs:tail`).
2. **Strict Schema Validator:** Rejects malformed payloads, unknown fields (`additionalProperties: false`), and unsafe types before dispatch.
3. **Structured Executor:** Invokes typed OS APIs or fixed argv arrays with `shell=False`; never interpolates arguments into a shell string.
4. **Isolated Sandbox Runtime:** Executes inside an ephemeral, rootless container with read-only root filesystem, restricted mounts, cgroup limits, and denied egress by default.
5. **Immutable Audit Sink:** Logs every call, validation rejection, exit code, and byte count outside the agent's write scope.

Under this model, even complete prompt hijacking cannot cross the boundaries enforced by layers 2 through 4.

## Tool Permission and Schema Design

Well-designed MCP tools expose *narrow business operations*, never raw OS primitives. Replace generic command runners with task-specific, typed schemas declaring read/write annotations and tight enums. Key principles include:

- Prefer **allowlists (`enum`)** over free-form strings for directories, environments, and actions.
- Set **`additionalProperties: false`** to prevent unexpected parameter smuggling.
- Cap numeric bounds (`minimum`, `maximum`) to constrain blast radius and context flooding.
- Annotate mutating tools explicitly (`readOnlyHint`, `destructiveHint`) so hosts can require human-in-the-loop approval for state changes.

## Read-Only Filesystem Controls

Filesystem exposure should follow strict least privilege. Rather than mounting an entire workstation or repository read-write:

- Mount source and log volumes with explicit read-only flags (`:ro`) at the container runtime layer.
- Canonicalize every requested path using `os.path.realpath()` (or equivalent) and assert the resolved path starts with the allowlisted base directory plus path separator—blocking both `..` traversal and symlink escapes.
- Exclude secret material (`.env`, `.git/config`, `~/.ssh`, `~/.aws`) using explicit mount boundaries rather than relying on fragile ignore lists inside the tool.
- For agents that legitimately submit code patches, isolate writes to an ephemeral scratch worktree or return structured unified diffs to a separate policy-checked commit broker.

## Command Injection Prevention

Shell invocation is the single highest-risk antipattern in MCP tooling. Mitigating it requires two complementary controls:

- **Eliminate the Shell:** Pass fixed executable paths and typed argument arrays directly to `execve` / `subprocess.run(..., shell=False)`. Because no shell parses the arguments, metacharacters like `&&`, `||`, `|`, and `$(...)` lose syntactic power.
- **Avoid Dynamic Code Interpreters:** Even without `/bin/sh`, forwarding untrusted strings to flags like `python -c`, `node -e`, or `awk` reintroduces arbitrary code execution. Prefer native language APIs (e.g., reading a file tail directly in Python) over spawning external utilities at all.

## Sandboxing and Resource Isolation

When an MCP tool must run build tools, compilers, or test suites, isolate execution inside disposable OS sandboxes:

- **Containerization / MicroVMs:** Run tool handlers in rootless Docker/Podman containers, gVisor, or Firecracker microVMs with `--cap-drop=ALL` and `--security-opt=no-new-privileges`.
- **Resource Quotas:** Enforce CPU limits, memory caps, PID limits (stopping fork bombs), wall-clock timeouts, and maximum stdout/stderr capture sizes.
- **Network Egress Control:** Default to `--network=none`. Permit outbound connections only through a domain-allowlisted proxy when package installation or approved API testing is explicitly required.
- **Ephemeral Lifecycle:** Tear down sandboxes after each task or short session so compromised state cannot persist across unrelated requests.

## Audit Logging and Monitoring

Because autonomous agents execute at machine speed, observability is mandatory for incident response and compliance. Every MCP invocation should emit a structured JSON log line to an append-only sink containing: `timestamp`, `session_id`, `agent_identity`, `tool_name`, `validated_args` (with secrets redacted), `policy_decision` (`ALLOW` / `DENY` / `ESCALATE`), `duration_ms`, `bytes_returned`, and `exit_status`.

Pair logging with anomaly alerts covering high-frequency schema rejections (possible prompt-injection probing), repeated access-denied path traversals, sudden spikes in token or compute consumption, and bursty write operations.

## Implementation Example

The following hardened MCP schema replaces an unrestricted shell runner with a read-only log-tailing tool:

```json
{
  "name": "read_service_log_tail",
  "description": "Reads up to 150 trailing lines from allowlisted log files inside /var/log/app-services/. No shell execution, chaining, or writes allowed.",
  "annotations": {
    "readOnlyHint": true,
    "destructiveHint": false
  },
  "input_schema": {
    "type": "object",
    "additionalProperties": false,
    "properties": {
      "service": {
        "type": "string",
        "enum": ["api-gateway", "ledger-engine", "auth-service"]
      },
      "filename": {
        "type": "string",
        "pattern": "^[a-zA-Z0-9._-]{1,64}\\.log$"
      },
      "lines": {
        "type": "integer",
        "minimum": 1,
        "maximum": 150,
        "default": 50
      }
    },
    "required": ["service", "filename"]
  }
}
```

A matching Python handler reads files natively without spawning any shell, canonicalizes paths against the base directory, refuses symlinks pointing outside the sandbox, and uses a bounded `collections.deque(maxlen=lines)` so arbitrarily large log files never exhaust memory.

## Architectural Trade-Offs

Strict MCP sandboxing is not free; engineering teams must consciously balance competing constraints:

- **Security vs. Flexibility:** Narrow typed tools eliminate ACE risks but increase upfront maintenance whenever agents need new capabilities. A practical compromise exposes read-only typed tools broadly while routing rare privileged tasks through human-approved workflows.
- **Isolation vs. Latency:** MicroVMs and per-call containers add cold-start overhead compared to in-process execution. Warm container pools mitigate latency without sacrificing memory and namespace boundaries.
- **Usability vs. Approval Friction:** Interrupting developers for every minor action causes "approval fatigue," leading users to click approve blindly. Reserve interactive prompts strictly for destructive, network-egress, or cross-repository operations.

## Conclusion

Autonomous developer agents are transformative only when their blast radius is smaller than their utility. Because probabilistic language models cannot be trusted as security boundaries, MCP deployments must rely on deterministic defenses: narrow least-privilege schemas, shell-free structured execution, read-only path-canonicalized mounts, resource-bounded ephemeral sandboxes, and immutable audit trails. Applying these controls transforms MCP from a dangerous remote-shell wrapper into a resilient, enterprise-ready foundation for AI-native engineering.

## References

1. Model Context Protocol (MCP) Specification — Tools & Security Considerations: https://modelcontextprotocol.io/specification
2. OWASP Top 10 for Large Language Model Applications (LLM01 Prompt Injection, LLM06 Excessive Agency): https://genai.owasp.org/
3. NIST Special Publication 800-207 — Zero Trust Architecture: https://csrc.nist.gov/publications/detail/sp/800-207/final
4. Python `subprocess` Documentation — Security Considerations (`shell=False`): https://docs.python.org/3/library/subprocess.html#security-considerations
5. Linux Manual Pages — `namespaces(7)` and `cgroups(7)`: https://man7.org/linux/man-pages/



---

# Q22 — Profile & Technical Portfolio Compilation (Compulsory)

> **Integrity Note:** Candidate profile fields below are extracted strictly from verified resume files (`Megha_Shyam_Resume_AI_Intern_Page.pdf` and `Rongali_Megha_Shyam_Resume.pdf`). Fields not present in those files are explicitly marked `[ACTION REQUIRED]` and are **never fabricated**.

---

## 1. Professional Credentials & Portfolio Links

| Field | Value |
|---|---|
| **Full Name** | Rongali Megha Shyam |
| **College / Degree** | Gandhi Institute of Technology and Management (GITAM), Visakhapatnam — B.Tech in Computer Science & Engineering (Expected 2027, CGPA: 7.34) |
| **Roll Number** | `[ACTION REQUIRED: Insert GITAM Roll Number for final PDF filename]` |
| **Email / Phone** | meghashyamrongali@gmail.com \| +91-8309238769 |
| **LinkedIn Profile Link** | https://www.linkedin.com/in/meghashyamrongali |
| **Resume Download Link (PDF Format)** | `[ACTION REQUIRED: Upload resume PDF to Google Drive (Anyone with link can view) and insert URL]` |
| **GitHub Profile** | https://github.com/rongalimeghashyam-cloud |
| **LeetCode / HackerRank** | `[ACTION REQUIRED: Insert verified LeetCode / HackerRank profile URLs, if applicable]` |
| **Experience** | XR Developer Intern — Suvehi Interactive Technologies (Jan 2026 – Dec 2026 / Oct 2026 per resume variants — `[ACTION REQUIRED: Confirm exact end month]`) |

### Outstanding System Projects (from verified resume)
1. **AI Multi-Agent Community Management System**
   - *Stack:* Python, LangChain, LLM APIs (Llama, OpenAI, Gemini, Claude), MCP, RAG
   - *Summary:* Decomposes complex requests and routes tasks to specialized agents with MCP tool calling (up to 4 concurrent tasks). Reached ~80% task-routing efficiency and ~70% task-completion accuracy through testing and refinement.
   - *Repo:* `https://github.com/rongalimeghashyam-cloud/Community_management_system` *(Verify exact public URL visibility before submitting)*
2. **Drone Security Analyst Agent with Orchestrator**
   - *Stack:* Python, AI Agents, LLM, Agent Orchestration
   - *Summary:* Orchestrator-coordinated AI analyst agent workflow supporting drone security analysis operations.
   - *Live / Repo Link:* `[ACTION REQUIRED: Insert public GitHub repo or demo URL if published]`
3. **Multi-Agent HR Onboarding System**
   - *Stack:* Python, LangChain, Llama (LLM)
   - *Summary:* Task decomposition and routing workflow assigning onboarding steps to specialized HR agents.
   - *Live / Repo Link:* `[ACTION REQUIRED: Insert public GitHub repo or demo URL if published]`
4. **Leaf Disease Detection**
   - *Stack:* Python, Flask, Machine Learning (Kaggle dataset), MySQL, MongoDB, HTML, CSS
   - *Summary:* Web app accepting leaf images for real-time ML disease classification with dual database integration.
   - *Live / Repo Link:* `[ACTION REQUIRED: Insert live URL / GitHub link if published]`
5. **Customer Churn Analysis and Prediction**
   - *Stack:* Python, Pandas, NumPy, scikit-learn, Seaborn
   - *Summary:* EDA and Logistic Regression vs. Random Forest comparison using accuracy, precision, recall, and F1-score.
   - *Live / Repo Link:* `[ACTION REQUIRED: Insert GitHub link if published]`

### Certifications (from verified resume)
- AI Agents for Beginners
- ChatGPT for Python — SkillUp
- Python for Data Science — IBM
- Fundamentals of Project Management — Google

---

## 2. Social Engagement Evidence Checklist (Compulsory)

> **Important:** Do **not** mark any item complete until you have personally visited, followed, engaged, and saved genuine screenshots into `evidence/social/`.

| # | Platform / Channel | Official URL (from Assignment 5 PDF p. 18) | Action Status | Screenshot Placeholder |
|---|---|---|---|---|
| 1 | LinkedIn — Frugal Testing | https://www.linkedin.com/company/frugaltesting/ | `[ ] Pending User Action` | `evidence/social/01_linkedin_frugal_testing.png` |
| 2 | LinkedIn — Rupesh Garg | https://www.linkedin.com/in/rupeshgarg/ | `[ ] Pending User Action` | `evidence/social/02_linkedin_rupesh_garg.png` |
| 3 | LinkedIn — Bharti Garg | https://www.linkedin.com/in/bharti81/ | `[ ] Pending User Action` | `evidence/social/03_linkedin_bharti_garg.png` |
| 4 | LinkedIn — BuildNexTech (BNXT) | https://www.linkedin.com/company/buildnextech/ | `[ ] Pending User Action` | `evidence/social/04_linkedin_bnxt.png` |
| 5 | LinkedIn Newsletter | https://www.linkedin.com/newsletters/7142392448583876608/ | `[ ] Pending User Action` | `evidence/social/05_linkedin_newsletter.png` |
| 6 | Facebook — FrugalTest | https://www.facebook.com/FrugalTest | `[ ] Pending User Action` | `evidence/social/06_facebook_frugaltest.png` |
| 7 | Instagram — frugaltesting | https://instagram.com/frugaltesting | `[ ] Pending User Action` | `evidence/social/07_instagram_frugaltesting.png` |
| 8 | YouTube — Frugal Testing | https://www.youtube.com/channel/UCjikgYGfeqU4ZPKQNm1V5tg/featured | `[ ] Pending User Action` | `evidence/social/08_youtube_frugaltesting.png` |
| 9 | Websites — Frugal Testing & BuildNexTech | https://frugaltesting.com/ & https://buildnextech.com/ | `[ ] Pending User Action` | `evidence/social/09_websites_engagement.png` |

### Screenshot Insertion Slot (for Final Document)
> `[PLACEHOLDER: Insert compiled genuine screenshots showing follows, likes, shares, or comments across all 9 channels listed above before final PDF export.]`



---

# Q23 — Video Evaluation Presentation (Video CV Script & Recording Guide)

**Target Duration:** Exactly 2:30 – 2:45 minutes (at ~140–150 words/minute ≈ 370 words spoken)  
**Google Drive Video Link:** `[ACTION REQUIRED: Upload recorded 2–3 min video to Google Drive ("Anyone with the link can view") and insert URL here]`

---

## Spoken Script (Natural, First-Person Delivery)

**[0:00 – 0:25] Opening Introduction & Prompt 1: Redefining AI-Native Software Engineering**  
"Hi, I'm Rongali Megha Shyam, a final-year Computer Science undergraduate at GITAM Visakhapatnam and an XR Developer Intern at Suvehi Interactive Technologies. To me, AI-native software engineering isn't about letting an LLM paste boilerplate faster. Anyone can generate code or test scripts in seconds today. The real engineer owns the *architecture, constraints, and verification*—turning probabilistic model outputs into deterministic, secure, testable systems with clear specifications and strict guardrails."

**[0:25 – 1:10] Prompt 2: Complex Technical Project / Debugging Challenge**  
"A great example is my AI Multi-Agent Community Management System built with Python, LangChain, RAG, and MCP tool calling. Early on, coordinating four concurrent tasks across Llama, OpenAI, Gemini, and Claude APIs caused unreliable routing, inconsistent tool arguments, and silent workflow failures when external APIs returned unexpected shapes. Instead of blindly retrying prompts, I decomposed requests into explicit task schemas, validated tool outputs before execution, and systematically evaluated each workflow stage. That discipline pushed task-routing efficiency to around 80 percent and task-completion accuracy to 70 percent. Similarly, during my internship at Suvehi, I traced recurring build and hybrid-cloud sync failures back to root causes rather than applying surface patches."

**[1:10 – 1:55] Prompt 3: Responsible Use of ChatGPT, Gemini, and Claude**  
"I use ChatGPT, Gemini, and Claude as force multipliers—for exploring design trade-offs, drafting initial test matrices, and cross-checking edge cases—never as unreviewed commit authors. Before anything enters a repository, I enforce three habits: first, zero secrets or private data in prompts; second, strict structural review for security flaws like injection, missing error boundaries, or blind dependencies; and third, deterministic verification through automated tests, static checks, and reproducible local execution. In this assignment, for instance, I used AI to accelerate scaffolding while verifying WebSocket timing, HMAC-SHA512 replay rejection, and closed Shadow DOM accessibility boundaries with real running tests."

**[1:55 – 2:30] Prompt 4: Solving Ambiguous Problems Without AI + Closing**  
"If generative AI were completely unavailable tomorrow, I'd fall back on the same disciplined loop I learned building full-stack Flask ML pipelines and debugging Android builds: restate the problem in measurable invariants, isolate the smallest reproducible case, inspect logs and system state directly, sketch data flows on paper, and iterate with fast experiments. I'm excited to bring that blend of core engineering rigor and responsible AI-native velocity to Frugal Testing and BuildNexTech. Thank you for watching!"

---

## Suggested Scene Sequence

| Time Window | Visual Frame | Audio Focus |
|---|---|---|
| 0:00 – 0:25 | Talking head, clean background, good lighting | Name, GITAM, Suvehi, AI-native definition |
| 0:25 – 1:10 | Picture-in-picture or brief overlay of Multi-Agent architecture / GitHub slide | Concrete project & debugging lessons (80%/70% metrics) |
| 1:10 – 1:55 | Talking head (+ optional quick overlay of Q1/Q2/Q3 test output) | Responsible ChatGPT/Gemini/Claude guardrails |
| 1:55 – 2:30 | Talking head, confident eye contact | No-AI problem-solving method & strong close |

## Recording & Compliance Checklist
- [ ] Duration strictly between **2:00 and 3:00** (target **2:30 – 2:45**).
- [ ] All 4 mandatory prompts answered clearly.
- [ ] Quiet environment, clear microphone, eye-level camera, well-lit face.
- [ ] MP4/MOV exported cleanly (720p or 1080p, reasonable file size).
- [ ] Uploaded to Google Drive with permission set to **"Anyone with the link can view"**.
- [ ] Verified in an incognito browser tab that the video plays without sign-in.
- [ ] Live URL pasted into Q23 of the final submitted PDF.



---

## Final Submission Compliance Checklist

# Master Submission Checklist — Frugal Testing Assignment 5

## Pre-Submission Mandatory Gates
- [ ] **PDF Naming Format:** Rename `submission/final_assignment.pdf` to `<Name_of_Candidate>_<CollegeName>_<Roll_Number>.pdf` (example: `Rongali_Megha_Shyam_GITAM_<RollNumber>.pdf`).
- [ ] **Section 0 Answers:** Complete items 1–4 personally (bond, comfort confirmation, stipend/CTC details, Hyderabad relocation) and review items 5–6.
- [ ] **Section A Drive Folders (3 Separate Links, Unrestricted "Anyone with the link can view"):**
  - [ ] Upload `drive_packages/Q1_Canvas_Automation/` + Q1 workflow video → paste link in Section A Q1.
  - [ ] Upload `drive_packages/Q2_Cryptographic_API/` + Q2 workflow video → paste link in Section A Q2.
  - [ ] Upload `drive_packages/Q3_Shadow_DOM/` + Q3 workflow video → paste link in Section A Q3.
- [ ] **Each Workflow Video Shows All 3 Mandatory Checkpoints:**
  - [ ] Checkpoint 1: Output Window (running tests / terminal logs / passing results)
  - [ ] Checkpoint 2: Source Code (IDE walkthrough of directory & scripts)
  - [ ] Checkpoint 3: GenAI Usage & Prompt History (actual AI chat window showing prompts & debugging)
- [ ] **Q22 Portfolio & Social Proofs:**
  - [ ] Hosted Resume PDF link added
  - [ ] LeetCode / HackerRank profile links added (if applicable)
  - [ ] Public project repo links verified
  - [ ] Genuine follow/engagement screenshots saved for all 9 channels & embedded in final PDF
- [ ] **Q23 Video CV:**
  - [ ] 2–3 minute video recorded covering all 4 mandatory prompts
  - [ ] Uploaded to Google Drive ("Anyone with the link can view")
  - [ ] Live URL pasted under Q23 in the final PDF
- [ ] **Final Verification:** Open every single Google Drive link in an incognito browser tab to confirm zero permission blocks.


