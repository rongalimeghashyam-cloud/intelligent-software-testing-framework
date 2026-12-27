"""Builds ALL polished PDF documents for Frugal Testing Assignment 5 submission.

Generates:
  1. submission/final_assignment.pdf (primary unified submission PDF, with embedded UI screenshots + GitHub link)
  2. submission/pdfs/Q1_Canvas_Automation_Report.pdf
  3. submission/pdfs/Q2_Cryptographic_API_Report.pdf
  4. submission/pdfs/Q3_Shadow_DOM_Report.pdf
  5. submission/pdfs/Q21_Technical_Article_MCP_Sandboxing.pdf
  6. submission/pdfs/Q22_Q23_Portfolio_and_Video_CV_Guide.pdf
  7. submission/pdfs/FINAL_READINESS_AND_TEST_REPORT.pdf
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (
    HRFlowable,
    Image,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parent.parent
SUB_DIR = ROOT / "submission"
PDF_DIR = SUB_DIR / "pdfs"

NAVY = colors.HexColor("#0F2942")
TEAL = colors.HexColor("#0E7490")
SLATE = colors.HexColor("#334155")
MUTED = colors.HexColor("#64748B")
BG_CODE = colors.HexColor("#F1F5F9")
BORDER = colors.HexColor("#CBD5E1")
WARN_BG = colors.HexColor("#FEF3C7")
WARN_BORDER = colors.HexColor("#D97706")
OK_GREEN = colors.HexColor("#047857")
OK_BG = colors.HexColor("#ECFDF5")

GITHUB_REPO = "https://github.com/rongalimeghashyam-cloud/frugal-testing-assignment-5"
CONTENT_W = A4[0] - 3.6 * cm


def _read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def _inline_md(text: str) -> str:
    escaped = escape(text)
    escaped = re.sub(r"`([^`]+)`", r'<font face="Courier" color="#0F2942">\1</font>', escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", escaped)
    # Markdown links [text](url)
    escaped = re.sub(
        r"\[([^\]]+)\]\((https?://[^)]+)\)",
        r'<a href="\2" color="#0E7490"><u>\1</u></a>',
        escaped,
    )
    # Bare URLs not already inside href="..."
    escaped = re.sub(
        r'(?<!href=")(https?://[^\s<)]+)',
        r'<a href="\1" color="#0E7490"><u>\1</u></a>',
        escaped,
    )
    return escaped


def _styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("T", parent=base["Title"], fontName="Helvetica-Bold", fontSize=19, leading=24, textColor=NAVY, alignment=0, spaceAfter=6),
        "sub": ParagraphStyle("Sub", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=11.5, leading=15.5, textColor=TEAL, spaceAfter=10),
        "h1": ParagraphStyle("H1", parent=base["Heading1"], fontName="Helvetica-Bold", fontSize=13.5, leading=17.5, textColor=NAVY, spaceBefore=12, spaceAfter=5, keepWithNext=True),
        "h2": ParagraphStyle("H2", parent=base["Heading2"], fontName="Helvetica-Bold", fontSize=11, leading=14.5, textColor=TEAL, spaceBefore=9, spaceAfter=3.5, keepWithNext=True),
        "h3": ParagraphStyle("H3", parent=base["Heading3"], fontName="Helvetica-Bold", fontSize=9.6, leading=12.8, textColor=SLATE, spaceBefore=6, spaceAfter=2.5, keepWithNext=True),
        "body": ParagraphStyle("B", parent=base["Normal"], fontName="Helvetica", fontSize=8.5, leading=11.9, textColor=colors.HexColor("#1E293B"), spaceAfter=3.2),
        "bullet": ParagraphStyle("Bul", parent=base["Normal"], fontName="Helvetica", fontSize=8.4, leading=11.7, textColor=colors.HexColor("#1E293B"), leftIndent=13, firstLineIndent=-8, spaceAfter=2.3),
        "quote": ParagraphStyle("Q", parent=base["Normal"], fontName="Helvetica", fontSize=8.2, leading=11.4, textColor=colors.HexColor("#78350F"), leftIndent=8, rightIndent=8, backColor=WARN_BG, borderColor=WARN_BORDER, borderWidth=0.6, borderPadding=5, spaceBefore=4, spaceAfter=6),
        "code": ParagraphStyle("C", parent=base["Code"], fontName="Courier", fontSize=6.8, leading=9.0, textColor=NAVY, backColor=BG_CODE, borderColor=BORDER, borderWidth=0.5, borderPadding=5, leftIndent=3, rightIndent=3, spaceBefore=4, spaceAfter=6),
        "caption": ParagraphStyle("Cap", parent=base["Normal"], fontName="Helvetica-Oblique", fontSize=7.6, leading=10, textColor=MUTED, alignment=1, spaceBefore=2, spaceAfter=8),
        "cell": ParagraphStyle("Cell", parent=base["Normal"], fontName="Helvetica", fontSize=7.3, leading=9.7, textColor=colors.HexColor("#1E293B"), spaceAfter=0),
        "cell_hdr": ParagraphStyle("CellH", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=7.3, leading=9.7, textColor=colors.white, spaceAfter=0),
    }


def _scaled_image(img_path: Path, max_w: float = CONTENT_W, max_h: float = 9.2 * cm) -> Image | None:
    if not img_path.exists():
        return None
    ir = ImageReader(str(img_path))
    iw, ih = ir.getSize()
    scale = min(max_w / iw, max_h / ih)
    img = Image(str(img_path), width=iw * scale, height=ih * scale)
    img.hAlign = "CENTER"
    return img


def _make_furniture(header_label: str):
    def _draw(canvas, doc) -> None:
        canvas.saveState()
        w, h = A4
        canvas.setStrokeColor(BORDER)
        canvas.setLineWidth(0.5)
        canvas.line(1.8 * cm, h - 1.3 * cm, w - 1.8 * cm, h - 1.3 * cm)
        canvas.setFont("Helvetica", 7.3)
        canvas.setFillColor(MUTED)
        canvas.drawString(1.8 * cm, h - 1.12 * cm, header_label)
        canvas.drawString(1.8 * cm, 1.0 * cm, "Rongali Megha Shyam  |  GITAM Visakhapatnam")
        canvas.drawRightString(w - 1.8 * cm, 1.0 * cm, f"Page {doc.page}")
        canvas.restoreState()

    return _draw


def _md_to_flowables(md_text: str, s: dict[str, ParagraphStyle], page_break_on_h2_prefixes: tuple[str, ...] = ()) -> list:
    story: list = []
    lines = md_text.splitlines()
    i = 0
    first_h1 = True

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            story.append(Spacer(1, 2.5))
            i += 1
            continue

        # Embedded image directive: ![caption](rel_or_abs_path)
        m_img = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if m_img:
            cap, raw_p = m_img.group(1), m_img.group(2)
            p = Path(raw_p) if Path(raw_p).is_absolute() else ROOT / raw_p
            img = _scaled_image(p)
            if img is not None:
                story.append(Spacer(1, 4))
                story.append(img)
                if cap:
                    story.append(Paragraph(escape(cap), s["caption"]))
            i += 1
            continue

        # Fenced code block
        if stripped.startswith("```"):
            i += 1
            code_lines = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                raw_ln = lines[i]
                while len(raw_ln) > 96:
                    code_lines.append(raw_ln[:96])
                    raw_ln = "  " + raw_ln[96:]
                code_lines.append(raw_ln)
                i += 1
            i += 1
            story.append(Preformatted("\n".join(code_lines), s["code"]))
            continue

        if stripped == "---":
            story.append(Spacer(1, 3))
            story.append(HRFlowable(width="100%", thickness=0.6, color=BORDER))
            story.append(Spacer(1, 3))
            i += 1
            continue

        # Markdown table
        if stripped.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|"):
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            rows_data = []
            for r_idx, tl in enumerate(tbl_lines):
                if re.match(r"^\|[\s:|\-]+\|$", tl):
                    continue
                cells = [c.strip() for c in tl.strip("|").split("|")]
                st = s["cell_hdr"] if r_idx == 0 else s["cell"]
                rows_data.append([Paragraph(_inline_md(c), st) for c in cells])
            if rows_data:
                col_count = max(len(r) for r in rows_data)
                t = Table(rows_data, colWidths=[CONTENT_W / col_count] * col_count, repeatRows=1)
                t.setStyle(
                    TableStyle(
                        [
                            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                            ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
                            ("VALIGN", (0, 0), (-1, -1), "TOP"),
                            ("TOPPADDING", (0, 0), (-1, -1), 3.2),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2),
                            ("LEFTPADDING", (0, 0), (-1, -1), 4),
                            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                        ]
                    )
                )
                story.append(Spacer(1, 3))
                story.append(t)
                story.append(Spacer(1, 5))
            continue

        if stripped.startswith("# "):
            txt = stripped[2:].strip()
            if first_h1:
                story.append(Spacer(1, 0.25 * cm))
                story.append(Paragraph(_inline_md(txt), s["title"]))
                first_h1 = False
            else:
                story.append(PageBreak())
                story.append(Paragraph(_inline_md(txt), s["h1"]))
            i += 1
            continue

        if stripped.startswith("## "):
            txt = stripped[3:].strip()
            if txt.startswith("AI-Native Software Engineer Intern"):
                story.append(Paragraph(_inline_md(txt), s["sub"]))
            else:
                if page_break_on_h2_prefixes and txt.startswith(page_break_on_h2_prefixes):
                    story.append(PageBreak())
                story.append(Paragraph(_inline_md(txt), s["h1"]))
            i += 1
            continue

        if stripped.startswith("### "):
            story.append(Paragraph(_inline_md(stripped[4:].strip()), s["h2"]))
            i += 1
            continue

        if stripped.startswith("#### "):
            story.append(Paragraph(_inline_md(stripped[5:].strip()), s["h3"]))
            i += 1
            continue

        if stripped.startswith("> "):
            story.append(Paragraph(_inline_md(stripped[2:].strip()), s["quote"]))
            i += 1
            continue

        if re.match(r"^[-*]\s+", stripped):
            txt = re.sub(r"^[-*]\s+", "", stripped)
            txt = txt.replace("[ ] ", "☐ ").replace("[x] ", "☑ ")
            story.append(Paragraph(f"• {_inline_md(txt)}", s["bullet"]))
            i += 1
            continue

        if re.match(r"^\d+\.\s+", stripped):
            story.append(Paragraph(_inline_md(stripped), s["bullet"]))
            i += 1
            continue

        story.append(Paragraph(_inline_md(stripped), s["body"]))
        i += 1

    return story


def _build_pdf(
    out_path: Path,
    title: str,
    header_label: str,
    md_text: str,
    page_break_on_h2_prefixes: tuple[str, ...] = (),
) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    s = _styles()
    story = _md_to_flowables(md_text, s, page_break_on_h2_prefixes=page_break_on_h2_prefixes)
    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=A4,
        leftMargin=1.8 * cm,
        rightMargin=1.8 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.55 * cm,
        title=title,
        author="Rongali Megha Shyam",
    )
    furniture = _make_furniture(header_label)
    doc.build(story, onFirstPage=furniture, onLaterPages=furniture)
    print(f"[PDF] {out_path.relative_to(ROOT)} ({out_path.stat().st_size:,} bytes)")


def build_all() -> None:
    q1_ev = json.loads((ROOT / "q1_canvas_automation/reports/q1_race_evidence.json").read_text(encoding="utf-8"))
    q2_ev = json.loads((ROOT / "q2_crypto_replay/reports/q2_replay_evidence.json").read_text(encoding="utf-8"))
    q3_ev = json.loads((ROOT / "q3_shadow_dom/reports/q3_a11y_evidence.json").read_text(encoding="utf-8"))

    q1_readme = _read("q1_canvas_automation/README.md")
    q2_readme = _read("q2_crypto_replay/README.md")
    q3_readme = _read("q3_shadow_dom/README.md")
    q3_prompt = re.sub(r"^#\s+", "### ", _read("q3_shadow_dom/documentation/accessibility_system_prompt.md"), count=1)
    sec_b = _read("section_b/answers_q4_q20.md")
    beh = _read("section_b/behavioral_answers.md")
    q21 = _read("section_b/q21_article.md")
    q21_sub = re.sub(r"^#\s+", "### ", q21, count=1)
    q22 = _read("section_b/q22_portfolio.md")
    q23 = _read("section_b/q23_video_script.md")
    readiness = _read("FINAL_READINESS_REPORT.md")
    trace = _read("docs/requirement_traceability.md")
    arch = _read("docs/architecture.md")
    checklist = _read("submission/submission_checklist.md")

    # ------------------------------------------------------------------
    # 1. Primary Unified Assignment PDF (with embedded UI screenshots!)
    # ------------------------------------------------------------------
    primary_md = f"""# Frugal Testing / BuildNexTech — Assignment 5
## AI-Native Software Engineer Intern (Development, Testing & GenAI)

**Candidate Name:** Rongali Megha Shyam  
**College:** Gandhi Institute of Technology and Management (GITAM), Visakhapatnam  
**Degree:** B.Tech in Computer Science and Engineering (Expected 2027, CGPA: 7.34)  
**Roll Number:** `[ACTION REQUIRED: Insert GITAM Roll Number]`  
**Required Submission Filename:** `<Name_of_Candidate>_<CollegeName>_<Roll_Number>.pdf`  
**Email / Phone:** meghashyamrongali@gmail.com | +91-8309238769  
**LinkedIn:** https://www.linkedin.com/in/meghashyamrongali  
**GitHub Profile:** https://github.com/rongalimeghashyam-cloud  
**Assignment Repository:** {GITHUB_REPO} *(currently PRIVATE)*  

---

## Verified Execution Snapshot

| Module | Test Status | Key Measured Evidence |
|---|---|---|
| **Q1 — Canvas Stream & WS Jitter** | **8 / 8 PASSED** | `chain_duration_ms: {q1_ev['chain_duration_ms']} ms` (30–100 ms window), `drag_delta_x: {q1_ev['drag_delta_x']}`, `saw_gray: {q1_ev['saw_gray']}`, RGB `{q1_ev['pixel_rgb']}`, cap `8000 ms` |
| **Q2 — HMAC-SHA512 Replay API** | **8 / 8 PASSED** | Replay in `{q2_ev['replay_interval_ms']} ms` → HTTP `{q2_ev['replay_status']}` (`{q2_ev['replay_error_code']}`), `update_count: {q2_ev['update_count']}` |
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

- **Measured Test Evidence:** `8/8 passed` | `chain_duration_ms: {q1_ev['chain_duration_ms']} ms` | `drag_delta_x: {q1_ev['drag_delta_x']} px` | `clicked_count: {q1_ev['clicked_count']}` | `nominal_delays_ms: {q1_ev['nominal_delays_ms']}` (capped at `8000 ms`).
- **Engineering Note:** Uses Playwright `page.route_web_socket()` (not HTTP `page.route()`, which cannot intercept established WS frames) + atomic in-page `requestAnimationFrame`-paced `PointerEvent` dispatch to avoid ~115–148 ms of Python→CDP IPC latency.

![Q1 Minimal Canvas Stream UI — Active & Clicked State](q1_canvas_automation/reports/q1_canvas_active.png)

![Q1 Frontend State Error Boundary — Rejected Scientific & Fractional Payloads](q1_canvas_automation/reports/q1_error_boundary.png)

### Q2. Cryptographic Replay Testing, Stateful Nonces & Hash-Chain API Chaining
**Google Drive Folder Link:** `[Insert your specific Q2 Drive link here — set to "Anyone with the link can view"]`

**Folder Contents:** Complete raw source code scripts for Q2 (`drive_packages/Q2_Cryptographic_API/`) and a single, sequentially combined workflow video showing all 3 mandatory checkpoints.

- Dynamic FastAPI mock payment gateway with zero hardcoded IDs, timestamps, nonces, or signatures.
- Canonical HMAC-SHA512 (`X-Frugal-Mac`) signing over `{{METHOD}}\\n{{PATH}}\\n{{TX_ID}}\\n{{NONCE}}\\n{{TIMESTAMP_US}}\\n{{SALT_SEQ}}\\n{{SHA256(RAW_BODY)}}`.
- **Measured Test Evidence:** `8/8 passed` | Transaction `{q2_ev['transaction_id']}` | Replay after `{q2_ev['replay_interval_ms']} ms` rejected with **HTTP `{q2_ev['replay_status']}`** (`{q2_ev['replay_error_code']}`) | `update_count: {q2_ev['update_count']}` | CRITICAL alert verified on vulnerable test route.

### Q3. Sealed Closed-Boundary Shadow DOM Pathfinding & Accessibility Tree Refactoring
**Google Drive Folder Link:** `[Insert your specific Q3 Drive link here — set to "Anyone with the link can view"]`

**Folder Contents:** Complete engineering artifacts/scripts for Q3 (`drive_packages/Q3_Shadow_DOM/`) and a single, sequentially combined workflow video showing all 3 mandatory checkpoints.

- Exact nested hierarchy (`enterprise-portal` open → `payment-terminal` **closed** with reload-regenerated class → `security-sandbox` open → `button.trigger-finalize`).
- Honest encapsulation finding: external `element.shadowRoot` returns `null` for `mode: "closed"` roots. Validated alternatives: CDP `Accessibility.getFullAXTree`, `aria-live` verification, keyboard `Tab → Enter`, and opt-in build hook (`?enableTestHook=1`).

![Q3 Minimal Enterprise Payment Gateway — Closed Shadow DOM Authorized via Accessibility/Keyboard](q3_shadow_dom/reports/q3_shadow_authorized.png)

{q3_prompt}

---

{sec_b}

---

{beh}

---

## Q21. Professional Technical Article Task (Topic B)

{q21_sub}

---

{q22}

---

{q23}

---

## Final Submission Compliance Checklist

{checklist}
"""
    (SUB_DIR / "final_assignment.md").write_text(primary_md, encoding="utf-8")
    _build_pdf(
        SUB_DIR / "final_assignment.pdf",
        "Frugal Testing Assignment 5 — Rongali Megha Shyam",
        "Frugal Testing / BuildNexTech — Assignment 5 (AI-Native Software Engineer Intern)",
        primary_md,
        page_break_on_h2_prefixes=("Section 0", "Section A", "Section B", "Q21.", "Q22 ", "Q23 ", "Final Submission"),
    )

    # ------------------------------------------------------------------
    # 2. Q1 Standalone Technical & Evidence Report PDF
    # ------------------------------------------------------------------
    q1_pdf_md = f"""# Q1 — Dynamic HTML5 Canvas Automation Report
## State Drifts, WebSocket Fibonacci Jitter & Race Interceptions

**Module:** `q1_canvas_automation/`  |  **Automated Status:** `8 / 8 PASSED`  |  **Marks:** 15 Points  
**Local Demo URL:** http://127.0.0.1:8011/  |  **WebSocket:** `ws://127.0.0.1:8765`

---

{q1_readme}

---

## Verified Execution Evidence (`q1_race_evidence.json`)

```json
{json.dumps(q1_ev, indent=2)}
```

## Test Case Summary (8 / 8 Passed)

| Test | Type | Result |
|---|---|---|
| `test_fibonacci_sequence_values` | Unit | PASSED |
| `test_delay_curve_capped_at_8000ms` | Unit | PASSED |
| `test_invalid_step_raises` | Unit | PASSED |
| `test_dpr_and_viewport_scaling` | Unit | PASSED |
| `test_recalibrates_and_recovers_on_stale_frame` | Unit | PASSED |
| `test_trips_open_after_max_failures` | Unit | PASSED |
| `test_canvas_pixel_transition_and_race_chain` | Playwright E2E | PASSED |
| `test_corrupted_state_rejected_by_error_boundary` | Security E2E | PASSED |

## Captured UI Screenshots

![Q1 Active State — DPR 2, Rounded Cell Transition, Hover Ring & 15px Drag](q1_canvas_automation/reports/q1_canvas_active.png)

![Q1 Error Boundary — Corrupted Scientific ("1e+7") & Fractional Balances Rejected](q1_canvas_automation/reports/q1_error_boundary.png)
"""
    _build_pdf(
        PDF_DIR / "Q1_Canvas_Automation_Report.pdf",
        "Q1 Canvas Automation Report — Frugal Testing Assignment 5",
        "Section A / Q1 — Dynamic HTML5 Canvas & WebSocket Jitter Report",
        q1_pdf_md,
    )

    # ------------------------------------------------------------------
    # 3. Q2 Standalone Technical & Security Report PDF
    # ------------------------------------------------------------------
    q2_pdf_md = f"""# Q2 — Cryptographic Replay API Report
## HMAC-SHA512 Signing, Stateful Nonces & Hash-Chain Transactions

**Module:** `q2_crypto_replay/`  |  **Automated Status:** `8 / 8 PASSED`  |  **Marks:** 4 Points  
**Swagger UI:** http://127.0.0.1:8012/docs  |  **Health:** http://127.0.0.1:8012/api/v1/health

---

{q2_readme}

---

## Verified Replay Evidence (`q2_replay_evidence.json`)

```json
{json.dumps(q2_ev, indent=2)}
```

## Test Case Summary (8 / 8 Passed)

| Test | Security Property Verified | Result |
|---|---|---|
| `test_dynamic_chain_and_valid_hmac_put` | Dynamic POST→PUT chaining & SHA-256 hash chain link | PASSED |
| `test_replay_attack_within_150ms_rejected_409` | Identical replay within 150 ms rejected with `409 Conflict` | PASSED |
| `test_tampered_payload_rejected_401` | Body mutation invalidates `X-Frugal-Mac` (`401`) | PASSED |
| `test_tampered_timestamp_rejected_401` | Expired/shifted microsecond timestamp rejected (`401`) | PASSED |
| `test_tampered_nonce_and_signature_rejected_401` | Forged nonce and zeroed signature rejected (`401`) | PASSED |
| `test_cross_transaction_nonce_rejected` | Nonce reuse across transactions rejected (`403`) | PASSED |
| `test_missing_headers_rejected_401` | Missing security headers rejected (`401`) | PASSED |
| `test_high_risk_alert_triggered_if_replay_accepted` | Fires `CRITICAL HIGH_RISK_DATA_MUTATION_VULNERABILITY` on `200 OK` replay | PASSED |

## Security Architecture Notes
- Never hardcodes transaction IDs, nonces, timestamps, or signatures.
- Constant-time HMAC comparison via `hmac.compare_digest()` prevents timing side channels.
- Thread-safe `NonceManager` guards issuance, TTL eviction, and atomic consume checks under `threading.Lock()`.
"""
    _build_pdf(
        PDF_DIR / "Q2_Cryptographic_API_Report.pdf",
        "Q2 Cryptographic Replay Report — Frugal Testing Assignment 5",
        "Section A / Q2 — Cryptographic Replay Testing & HMAC-SHA512 Report",
        q2_pdf_md,
    )

    # ------------------------------------------------------------------
    # 4. Q3 Standalone Accessibility & Shadow DOM Report PDF
    # ------------------------------------------------------------------
    q3_pdf_md = f"""# Q3 — Closed-Boundary Shadow DOM Report
## Accessibility Tree Pathfinding & Prompt Engineering

**Module:** `q3_shadow_dom/`  |  **Automated Status:** `4 / 4 PASSED`  |  **Marks:** 1 Point  
**Local Demo:** http://127.0.0.1:8013/  |  **Test Hook Mode:** http://127.0.0.1:8013/?enableTestHook=1

---

{q3_readme}

---

## Verified Accessibility Evidence (`q3_a11y_evidence.json`)

```json
{json.dumps(q3_ev, indent=2)}
```

## Test Case Summary (4 / 4 Passed)

| Test | Verification | Result |
|---|---|---|
| `test_obfuscated_classes_regenerate_on_reload` | Host class string mutates on every reload | PASSED |
| `test_closed_shadow_root_blocks_external_js_honestly` | Reports `CLOSED_BOUNDARY_BLOCKED` when `shadowRoot === null` | PASSED |
| `test_accessibility_tree_and_keyboard_pierce_closed_shadow` | CDP AXTree + `aria-live` + `Tab → Enter` auth | PASSED |
| `test_authorized_creation_time_test_hook_works` | Opt-in build-time registry (`?enableTestHook=1`) | PASSED |

## Captured UI Screenshot

![Q3 Minimal Enterprise Payment Gateway — Authorized via Accessibility/Keyboard Path](q3_shadow_dom/reports/q3_shadow_authorized.png)

---

{q3_prompt}
"""
    _build_pdf(
        PDF_DIR / "Q3_Shadow_DOM_Report.pdf",
        "Q3 Shadow DOM & A11y Report — Frugal Testing Assignment 5",
        "Section A / Q3 — Closed-Boundary Shadow DOM & Accessibility Report",
        q3_pdf_md,
    )

    # ------------------------------------------------------------------
    # 5. Q21 Standalone Technical Article PDF
    # ------------------------------------------------------------------
    _build_pdf(
        PDF_DIR / "Q21_Technical_Article_MCP_Sandboxing.pdf",
        "Q21 Technical Article — Securing the AI Workspace (MCP Sandboxes)",
        "Q21 Technical Article — Topic B (MCP Sandboxing)",
        q21,
    )

    # ------------------------------------------------------------------
    # 6. Q22 & Q23 Portfolio, Social Checklist & Video Guides PDF
    # ------------------------------------------------------------------
    q22_q23_md = f"""{q22}

---

{q23}

---

## Section A — Mandatory 3-Checkpoint Workflow Video Checklists

Each Google Drive folder (`Q1_Canvas_Automation/`, `Q2_Cryptographic_API/`, `Q3_Shadow_DOM/`) requires **one** sequentially combined MP4 showing:
1. **The Output Window:** Running `pytest` tests and live local app outputs.
2. **The Source Code:** IDE walkthrough of directory structure and implementation files.
3. **GenAI Usage & Prompt History:** Actual AI chat history showing prompts, debugging, and iterative refinement.
"""
    _build_pdf(
        PDF_DIR / "Q22_Q23_Portfolio_and_Video_CV_Guide.pdf",
        "Q22 & Q23 Portfolio, Social Checklist & Video CV Guide",
        "Q22 Portfolio & Q23 Video CV Submission Pack",
        q22_q23_md,
    )

    # ------------------------------------------------------------------
    # 7. Executive Readiness, Architecture & Traceability PDF
    # ------------------------------------------------------------------
    exec_md = f"""{readiness}

---

{arch}

---

{trace}
"""
    _build_pdf(
        PDF_DIR / "FINAL_READINESS_AND_TEST_REPORT.pdf",
        "Final Readiness, Architecture & Traceability Report",
        "Frugal Testing Assignment 5 — Readiness & Traceability",
        exec_md,
        page_break_on_h2_prefixes=("## 2. Full Requirement",),
    )


if __name__ == "__main__":
    build_all()
