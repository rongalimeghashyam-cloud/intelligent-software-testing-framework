# Requirement Traceability Matrix — Frugal Testing Assignment 5

**Authoritative Specification:** `Assignment 5 - AI-Native Software Engineer Intern (Development, Testing & GenAI).pdf` (19 pages, Copyright 2026)  
**Target Role:** AI-Native Software Engineer Intern (BuildNexTech / Frugal Testing)  
**Timeline:** 32 Hours (per PDF page 2)  
**Submission Format:** Single unified PDF named `<Name_of_Candidate>_<CollegeName>_<Roll_Number>.pdf` + 3 unrestricted Google Drive folders (Q1, Q2, Q3) + Video CV Drive link.

---

## 1. Scoring & Compliance Overview

| Section | Items | Marks | Mandatory? | Notes |
|---|---|---|---|---|
| Section 0 | Pre-Evaluation Disclosures (6 questions) | Gate | YES | Assignment not evaluated without answers |
| Section A — Q1 | Dynamic HTML5 Canvas & Race Interceptions | 15 | YES | Custom WS testbed + Drive folder + workflow video |
| Section A — Q2 | Cryptographic Replay & Hash-Chain API | 4 | YES | Local mock gateway + Drive folder + workflow video |
| Section A — Q3 | Shadow DOM Pathfinding & A11y Prompt | 1 | YES | Strategy/code + CoT prompt + Drive folder + workflow video |
| Section B — Q4–Q18, Q20 | Scenario & Analytical Questions (16 questions; PDF header states 14×5=70 — see Ambiguity Log) | 5 each | YES | Recommended ≤ 150 words per descriptive answer |
| Section B — Q19 | Automated Quality Release Sign-Off Gates | 0 | YES (Compulsory) | Explicitly marked compulsory on PDF p. 15 |
| Behavioral A–D | Psychological Alignment Profiles | Fit | YES | Select exactly one option per situation |
| Q21 | Professional Technical Article | 5 | YES | 750–1500 words, Markdown, Topic B selected |
| Q22 | Profile, Portfolio & Social Engagement | Compulsory | YES | Verified links + social proof screenshots |
| Q23 | Video Evaluation Presentation (Video CV) | 5 | YES | 2–3 minutes, 4 core prompts, Google Drive URL |

---

## 2. Full Requirement Traceability Matrix (Q0–Q23)

| ID | Category | Requirement Summary (from PDF) | Deliverable / Code Path | Verification Evidence | Final PDF Location |
|---|---|---|---|---|---|
| S0.1–S0.6 | Disclosure | Bond consent (30 mo incl. 12 mo intern), stipend/CTC confirmation, Hyderabad relocation, AI-native motivation, why Frugal Testing | `submission/final_assignment.md` | Candidate review placeholders flagged for items 1–4 | Section 0 |
| Q1.1 | Practical (UI) | Live HTML5 Canvas streaming testbed using `ws://` | `q1_canvas_automation/frontend/`, `websocket_server/` | Running server + screenshot/browser log | Section A — Q1 |
| Q1.2 | Practical (UI) | WebSocket message interception + Fibonacci jitter `1000 * fib(n)` capped at `8000 ms` | `q1_canvas_automation/interception/ws_interceptor.py` | Unit + Playwright interception tests | Section A — Q1 |
| Q1.3 | Practical (UI) | `requestAnimationFrame` pixel-state monitor (gray -> active); NO static sleeps, visibility polls, or bbox state checks | `q1_canvas_automation/pixel_detection/pixel_monitor.js` | Code inspection + pytest verification | Section A — Q1 |
| Q1.4 | Practical (UI) | Coordinate calculation engine (DPR, viewport scaling, canvas offsets) | `q1_canvas_automation/coordinate_engine/coords.py` | Unit tests across DPR/scale factors | Section A — Q1 |
| Q1.5 | Practical (UI) | Chained actions: Hover -> Drag 15px X -> Click within 30–100 ms of transition | `q1_canvas_automation/tests/test_canvas_automation.py` | Measured delta latency in logs/JUnit | Section A — Q1 |
| Q1.6 | Practical (UI) | Stale-frame detection, offset recalibration, circuit-breaker macro | `q1_canvas_automation/circuit_breaker/breaker.py` | Unit & fault-injection tests | Section A — Q1 |
| Q1.7 | Practical (UI) | Inject corrupted state (fractional float, scientific notation `1e+7`); assert structured frontend error boundary | `frontend/app.js`, `tests/test_canvas_automation.py` | Error boundary assertion tests | Section A — Q1 |
| Q1.8 | Evidence | Logs, reports, architecture docs, README, Drive folder + 3-checkpoint video guide | `q1_canvas_automation/reports/`, `drive_packages/Q1_Canvas_Automation/` | HTML/XML reports + recording checklist | Section A — Q1 Link |
| Q2.1 | Practical (API) | Local FastAPI mock payment gateway: POST creates transaction ID in response header, challenge nonce, server timestamp | `q2_crypto_replay/app/main.py`, `api/routes.py` | Positive flow pytest | Section A — Q2 |
| Q2.2 | Practical (API) | Dynamic HMAC-SHA512 `X-Frugal-Mac` from canonical raw body + microsecond timestamp + salt sequence | `q2_crypto_replay/security/hmac_signer.py` | Signer unit tests + PUT test | Section A — Q2 |
| Q2.3 | Practical (API) | Replay identical PUT request within 150 ms window | `q2_crypto_replay/tests/test_crypto_replay.py` | Measured replay interval < 150 ms | Section A — Q2 |
| Q2.4 | Practical (API) | Server-side stateful nonce/replay store rejects duplicate with HTTP 409 Conflict | `q2_crypto_replay/security/nonce_manager.py` | Replay rejection test | Section A — Q2 |
| Q2.5 | Practical (API) | Reject altered payload, timestamp, nonce, signature; log high-risk alert if duplicate ever accepted | `q2_crypto_replay/security/alerts.py`, `tests/` | Negative security tests + alert trigger test | Section A — Q2 |
| Q2.6 | Evidence | API docs, request/response examples, README, Drive folder + 3-checkpoint video guide | `q2_crypto_replay/reports/`, `drive_packages/Q2_Cryptographic_API/` | HTML/XML reports + recording checklist | Section A — Q2 Link |
| Q3.1 | Practical (DOM) | Exact nested open/closed Shadow DOM target demo with reload-obfuscated class names | `q3_shadow_dom/frontend/index.html` | Playwright render & reload mutation tests | Section A — Q3 |
| Q3.2 | Practical (DOM) | Resilient traversal strategy, JS implementation & pseudocode; honest closed-root limitation + legitimate alternatives | `q3_shadow_dom/automation/`, `documentation/` | Automated tests covering open, a11y, hook | Section A — Q3 |
| Q3.3 | Practical (A11y) | Accessibility Tree roles/states, keyboard interaction, `aria-live` verification | `q3_shadow_dom/accessibility/`, `tests/` | Playwright A11y & keyboard tests | Section A — Q3 |
| Q3.4 | Prompt Eng. | Expert accessibility-tree system prompt (`nsIAccessible`, roles, `aria-live`; forbids IDs, abs XPaths, text matching, CSS tags) | `q3_shadow_dom/documentation/accessibility_system_prompt.md` | Embedded & reviewed against constraints | Section A — Q3 |
| Q3.5 | Evidence | Tests, reports, README, Drive folder + 3-checkpoint video guide | `q3_shadow_dom/reports/`, `drive_packages/Q3_Shadow_DOM/` | HTML/XML reports + recording checklist | Section A — Q3 Link |
| Q4 | Analytical | Cascading drift in multi-agent synthesis (Agent A/B/C) & deterministic non-gen validation | `section_b/answers_q4_q20.md` | Word count ≤ 150 verified | Section B — Q4 |
| Q5 | Analytical | Node.js crash dump (68,240 closures, 98.4% heap, fd 12) sequence & why UI tests miss it | `section_b/answers_q4_q20.md` | Word count ≤ 150 verified | Section B — Q5 |
| Q6 | Analytical/Code | SQLi in `query_tenant_analytics_vault` + hardened developer system prompt | `section_b/answers_q4_q20.md` | Word count ≤ 150 verified | Section B — Q6 |
| Q7 | Analytical/Code | Flaky Playwright test (15s sleep, `isVisible`, `reload`) + deterministic refactor | `section_b/answers_q4_q20.md` | Word count ≤ 150 verified | Section B — Q7 |
| Q8 | Analytical | HikariPool-1 timeout (200 runners, 30s) profiling strategy & telemetry metrics | `section_b/answers_q4_q20.md` | Word count ≤ 150 verified | Section B — Q8 |
| Q9 | Analytical | Headless CSS-in-JS layout tree collapse + visual triage layer | `section_b/answers_q4_q20.md` | Word count ≤ 150 verified | Section B — Q9 |
| Q10 | Analytical | Autonomous agent infinite loop (85 branches/15m) sandboxing & telemetry | `section_b/answers_q4_q20.md` | Word count ≤ 150 verified | Section B — Q10 |
| Q11 | Analytical | AST-driven test selection (150 PRs/day, 4,000 tests) & path coverage | `section_b/answers_q4_q20.md` | Word count ≤ 150 verified | Section B — Q11 |
| Q12 | Analytical | Self-healing false-positive (`.btn-danger`), Levenshtein + DOM neighbor graph | `section_b/answers_q4_q20.md` | Word count ≤ 150 verified | Section B — Q12 |
| Q13 | Analytical/Schema | Zero-trust read-only MCP log viewer JSON schema (trailing 150 lines, subdir lock) | `section_b/answers_q4_q20.md` | Valid JSON schema, word count checked | Section B — Q13 |
| Q14 | Analytical | Async log ingestion (35k verbose payloads/30s) + LLM/DB backpressure | `section_b/answers_q4_q20.md` | Word count ≤ 150 verified | Section B — Q14 |
| Q15 | Analytical | OTel 5-span trace isolation (`LedgerDB` lock wait 2043ms `id=92`) + correlation + DB brief | `section_b/answers_q4_q20.md` | Word count ≤ 150 verified | Section B — Q15 |
| Q16 | Analytical/Prompt | Regex context-contraction critique + single Few-Shot/CoT prompt | `section_b/answers_q4_q20.md` | Word count ≤ 150 verified | Section B — Q16 |
| Q17 | Analytical | HIPAA healthcare wearable QE blueprint & 6-tier resource split | `section_b/answers_q4_q20.md` | Word count ≤ 150 verified | Section B — Q17 |
| Q18 | Analytical | OpenAPI 3.0.3 boundary/fuzz vectors & anti-coercion/recursion assertions | `section_b/answers_q4_q20.md` | Word count ≤ 150 verified | Section B — Q18 |
| Q19 | Analytical (0 pts, Compulsory) | Automated AI-Native Quality Release Sign-Off Gate & metric weighting | `section_b/answers_q4_q20.md` | Word count ≤ 150 verified | Section B — Q19 |
| Q20 | Analytical | Closed-loop observability & adaptive production-driven chaos/stress testing | `section_b/answers_q4_q20.md` | Word count ≤ 150 verified | Section B — Q20 |
| Beh A–D | Behavioral | One choice each for Situations A, B, C, D | `section_b/behavioral_answers.md` | Exact single choice + concise rationale | Behavioral Section |
| Q21 | Article (5 pts) | Topic B: Securing the AI Workspace (MCP Sandboxes), 750–1500 words, 14 sections | `section_b/q21_article.md` | Programmatic word count check (750–1500) | Q21 |
| Q22 | Portfolio (Compulsory) | Verified credentials, project links, 9-channel social engagement proof checklist | `section_b/q22_portfolio.md`, `evidence/social/` | Resume cross-checked; placeholders marked | Q22 |
| Q23 | Video CV (5 pts) | 2–3 min script covering all 4 mandatory prompts + scene plan + Drive placeholder | `section_b/q23_video_script.md`, `submission/video_cv_script.md` | Timing estimate 2:30–2:50 (340–400 words) | Q23 |

---

## 3. Ambiguity Log & Engineering Assumptions

1. **Section B count discrepancy (PDF p. 2 vs. pp. 7–16):** Page 2 states "Evaluated across Questions 4 through 20 (14 Scenario/Analytical Questions + Q21 Markdown Article)", while the PDF actually contains 17 questions numbered Q4–Q20 (including compulsory 0-mark Q19). **Assumption:** Answer *every* question Q4–Q20 completely without omission.
2. **Word count limit for Q6, Q7, Q13, Q16:** Page 2 says "recommended... not more than 150 words" for descriptive answers. For questions requiring code/JSON/prompt artifacts (Q6, Q7, Q13, Q16), keep prose strictly ≤ 150 words and present compact, valid code/JSON/prompt blocks cleanly.
3. **Q1 WebSocket interception vs. Playwright API:** `page.route()` only intercepts HTTP(S) requests, **not** established WebSocket frames. Playwright 1.48+ provides `page.route_web_socket()` for WebSocket frame interception. We use **both** `page.route_web_socket()` on the client automation boundary AND a deterministic server-side/proxy jitter controller so behavior is fully reproducible and explicitly documented.
4. **Q1 Fibonacci step sequence:** PDF specifies `1000 ms × Fibonacci step, capped at 8000 ms`. We use 1-indexed Fibonacci `1, 1, 2, 3, 5, 8, ...` -> `1000, 1000, 2000, 3000, 5000, 8000, 8000 ms` (configurable via `Q1_FIB_BASE_MS` and `Q1_FIB_CAP_MS`).
5. **Q2 "localized microsecond timestamp" & canonical payload:** PDF specifies HMAC-SHA512 over raw transaction body, localized microsecond timestamp, and salt sequence. We define an explicit canonical format: `{method}\n{path}\n{transaction_id}\n{nonce}\n{timestamp_us}\n{salt_sequence}\n{raw_body_sha256}` (documented in `q2_crypto_replay/README.md`) with ISO-8601 microsecond timestamp carrying local timezone offset (e.g., `2026-12-27T10:20:00.123456+05:30`). Note: both raw body integrity and exact byte determinism are preserved.
6. **Q3 Closed Shadow Root traversal:** Standard DOM JS (`element.shadowRoot`) returns `null` for `mode: 'closed'`. We **never** fake traversal; instead we implement (a) legitimate open-root traversal, (b) CDP / Playwright Accessibility-Tree pathfinding, (c) explicit test-hook/instrumentation demonstration at element creation time, and (d) keyboard navigation.
7. **Q22 Social proof screenshots & file format note:** PDF p. 3 requires a single unified **PDF**, while p. 18 casually says "final Word document" for screenshots. **Assumption:** Embed screenshot placeholders inside the unified PDF (and keep a Markdown source easily exportable if a `.docx` copy is ever requested).
8. **Candidate personal fields unavailable in resumes:** Roll number, LeetCode/HackerRank URLs, hosted Resume PDF download URL, Google Drive folder links, Video CV link, Section 0 bond/stipend/relocation confirmations, and social-engagement proof screenshots are **never fabricated**—they are explicitly marked `[ACTION REQUIRED: ...]`.

