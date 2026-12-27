"""Builds submission/final_assignment.md and a polished submission/final_assignment.pdf via ReportLab."""

from __future__ import annotations

import re
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    HRFlowable,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parent.parent
SUBMISSION_DIR = ROOT / "submission"
FINAL_MD = SUBMISSION_DIR / "final_assignment.md"
FINAL_PDF = SUBMISSION_DIR / "final_assignment.pdf"

# Color palette — crisp navy/slate corporate engineering theme
NAVY = colors.HexColor("#0F2942")
TEAL = colors.HexColor("#0E7490")
SLATE = colors.HexColor("#334155")
MUTED = colors.HexColor("#64748B")
BG_CODE = colors.HexColor("#F1F5F9")
BORDER = colors.HexColor("#CBD5E1")
WARN_BG = colors.HexColor("#FEF3C7")
WARN_BORDER = colors.HexColor("#D97706")


def _read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def build_final_markdown() -> str:
    q3_prompt = _read("q3_shadow_dom/documentation/accessibility_system_prompt.md")
    q3_prompt = re.sub(r"^#\s+", "### ", q3_prompt, count=1)
    sec_b = _read("section_b/answers_q4_q20.md")
    beh = _read("section_b/behavioral_answers.md")
    q21 = _read("section_b/q21_article.md")
    q21 = re.sub(r"^#\s+", "### ", q21, count=1)
    q22 = _read("section_b/q22_portfolio.md")
    q23 = _read("section_b/q23_video_script.md")

    # Strip duplicate top H1s where embedding cleanly
    content = f"""# Frugal Testing / BuildNexTech — Assignment 5
## AI-Native Software Engineer Intern (Development, Testing & GenAI)

**Candidate Name:** Rongali Megha Shyam  
**College:** Gandhi Institute of Technology and Management (GITAM), Visakhapatnam  
**Degree:** B.Tech in Computer Science and Engineering (Expected 2027, CGPA: 7.34)  
**Roll Number:** `[ACTION REQUIRED: Insert Roll Number]`  
**Submission Filename Required:** `<Name_of_Candidate>_<CollegeName>_<Roll_Number>.pdf`  
**Email / Phone:** meghashyamrongali@gmail.com | +91-8309238769  
**LinkedIn:** https://www.linkedin.com/in/meghashyamrongali  
**GitHub:** https://github.com/rongalimeghashyam-cloud  

---

## Table of Contents

1. Section 0: Pre-Evaluation Disclosures & Alignment (Mandatory)
2. Section A: Practical Anti-AI Engineering & Automation (Q1, Q2, Q3)
3. Section B: Core Competencies, AI Reasoning & Scenarios (Q4–Q20)
4. Behavioral & Fit Evaluation (Situations A–D)
5. Q21: Professional Technical Article (Topic B)
6. Q22: Profile, Technical Portfolio & Social Engagement Evidence
7. Q23: Video Evaluation Presentation (Video CV)
8. Final Submission Compliance Checklist

---

## Section 0: Pre-Evaluation Disclosures & Alignment

> **Mandatory Gate:** Per PDF page 3, the assignment will not be evaluated unless all 6 questions below are explicitly answered. Items 1–4 require personal confirmation before final submission.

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

**Implementation Highlights (15 points):**
- Custom HTML5 Canvas streaming testbed (`q1_canvas_automation/frontend/`) driven by a live Python `websockets` server (`ws://127.0.0.1:8765`).
- Playwright WebSocket interception via `page.route_web_socket()` (explicitly noting that HTTP `page.route()` does not intercept established WebSocket frames) injecting a dynamically scaling Fibonacci delay model (`1000 ms × fib(n)`, capped at `8000 ms`).
- Pure `requestAnimationFrame` RGBA pixel-state monitor (`pixel_monitor.js`) detecting gray loading (`rgb(110,114,122)`) to active emerald (`rgb(16,185,129)`) transitions with **zero** fixed sleeps, visibility polls, or bounding-box state checks.
- DPR, viewport-scale, canvas-offset, and drift-aware coordinate calculation engine (`coords.py`).
- Race-chain execution (`Hover → Drag 15px X-axis → Click`) guarded by a stale-frame circuit breaker (`breaker.py`).
- Structured frontend Error Boundary rejecting scientific-notation (`"1e+7"`) and fractional (`"99.1234"`, `42.75`) state payloads without corrupting integer UI state.

### Q2. Cryptographic Replay Testing, Stateful Nonces & Hash-Chain API Chaining
**Google Drive Folder Link:** `[Insert your specific Q2 Drive link here — set to "Anyone with the link can view"]`

**Folder Contents:** Complete raw source code scripts for Q2 (`drive_packages/Q2_Cryptographic_API/`) and a single, sequentially combined workflow video showing all 3 mandatory checkpoints.

**Implementation Highlights (4 points):**
- Local FastAPI mock payment gateway (`q2_crypto_replay/`) with zero hardcoded transaction IDs, timestamps, nonces, or signatures.
- `POST /api/v1/transactions` returns dynamic `X-Transaction-Id`, `X-Challenge-Nonce`, `X-Server-Timestamp` (localized microsecond ISO-8601), `X-Salt-Sequence`, and initial SHA-256 `X-Chain-Hash`.
- Dynamic **HMAC-SHA512** signing (`X-Frugal-Mac`) over canonical payload `{{METHOD}}\\n{{PATH}}\\n{{TX_ID}}\\n{{NONCE}}\\n{{TIMESTAMP_US}}\\n{{SALT_SEQ}}\\n{{SHA256(RAW_BODY)}}`.
- Stateful thread-safe nonce manager rejects identical replays within 150 ms using **HTTP 409 Conflict**; tampered payloads, timestamps, nonces, and signatures rejected (`401`/`403`).
- Critical alert logger (`HIGH_RISK_DATA_MUTATION_VULNERABILITY`) verified against a deliberately unprotected test route.

### Q3. Sealed Closed-Boundary Shadow DOM Pathfinding & Accessibility Tree Refactoring
**Google Drive Folder Link:** `[Insert your specific Q3 Drive link here — set to "Anyone with the link can view"]`

**Folder Contents:** Complete engineering artifacts/scripts for Q3 (`drive_packages/Q3_Shadow_DOM/`) and a single, sequentially combined workflow video showing all 3 mandatory checkpoints.

**Implementation Highlights (1 point):**
- Exact Assignment 5 nested hierarchy (`enterprise-portal` open → `payment-terminal` **closed** with reload-regenerated obfuscated class → `security-sandbox` open → `button.trigger-finalize`).
- Honest engineering treatment: `element.shadowRoot` returns `null` for `mode: "closed"` roots; legitimate alternatives implemented include CDP `Accessibility.getFullAXTree` role/live-region inspection, keyboard navigation (`Tab` → `Enter`), and opt-in creation-time `attachShadow` instrumentation (`?enableTestHook=1`).

{q3_prompt}

---

{sec_b}

---

{beh}

---

## Q21. Professional Technical Article Task (Topic B)

{q21}

---

{q22}

---

{q23}

---

## Final Submission Compliance Checklist

- [ ] Section 0 items 1–4 personally confirmed (bond, stipend/CTC, Hyderabad relocation).
- [ ] Section 0 items 5–6 reviewed in your own voice.
- [ ] Q1, Q2, and Q3 Drive folders uploaded separately with **"Anyone with the link can view"**.
- [ ] All 3 workflow videos recorded sequentially (Output Window + Source Code + GenAI Prompt History) and added to their respective Drive folders.
- [ ] Three live Drive URLs pasted into Section A above.
- [ ] Roll number inserted and final PDF renamed to `<Name_of_Candidate>_<CollegeName>_<Roll_Number>.pdf`.
- [ ] Q22 hosted Resume PDF link, LeetCode/HackerRank (if applicable), and verified public project URLs updated.
- [ ] Q22 genuine social engagement screenshots captured for all 9 channels and attached.
- [ ] Q23 2–3 minute Video CV recorded, uploaded to Google Drive (public view), and live URL pasted.
- [ ] All links tested in an incognito browser tab prior to final delivery to the placement cell officer.
"""
    SUBMISSION_DIR.mkdir(parents=True, exist_ok=True)
    FINAL_MD.write_text(content, encoding="utf-8")
    return content


def _inline_md(text: str) -> str:
    """Safely converts simple Markdown bold/italic/code/URLs into ReportLab XML markup."""
    escaped = escape(text)
    # Inline code
    escaped = re.sub(r"`([^`]+)`", r'<font face="Courier" color="#0F2942">\1</font>', escaped)
    # Bold
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", escaped)
    # Italic (single *)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", escaped)
    # Linkify bare URLs cleanly
    escaped = re.sub(
        r"(https?://[^\s<)]+)",
        r'<a href="\1" color="#0E7490"><u>\1</u></a>',
        escaped,
    )
    return escaped


def _add_page_furniture(canvas, doc) -> None:
    canvas.saveState()
    w, h = A4
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.5)
    canvas.line(1.8 * cm, h - 1.3 * cm, w - 1.8 * cm, h - 1.3 * cm)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(1.8 * cm, h - 1.15 * cm, "Frugal Testing / BuildNexTech — Assignment 5 (AI-Native Software Engineer Intern)")
    canvas.drawRightString(w - 1.8 * cm, 1.0 * cm, f"Page {doc.page}")
    canvas.drawString(1.8 * cm, 1.0 * cm, "Rongali Megha Shyam | GITAM Visakhapatnam")
    canvas.restoreState()


def render_pdf(md_text: str, out_pdf: Path) -> None:
    styles = getSampleStyleSheet()
    s_title = ParagraphStyle(
        "DocTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=25,
        textColor=NAVY,
        alignment=0,
        spaceAfter=8,
    )
    s_sub = ParagraphStyle(
        "DocSub",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=12.5,
        leading=17,
        textColor=TEAL,
        spaceAfter=14,
    )
    s_h1 = ParagraphStyle(
        "H1",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=18,
        textColor=NAVY,
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True,
    )
    s_h2 = ParagraphStyle(
        "H2",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=11.5,
        leading=15,
        textColor=TEAL,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True,
    )
    s_h3 = ParagraphStyle(
        "H3",
        parent=styles["Heading3"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=13.5,
        textColor=SLATE,
        spaceBefore=7,
        spaceAfter=3,
        keepWithNext=True,
    )
    # Compact typography slightly so Section A fits on 1 crisp page with zero orphan lines
    s_body = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=11.8,
        textColor=colors.HexColor("#1E293B"),
        spaceAfter=3.2,
    )
    s_bullet = ParagraphStyle(
        "Bullet",
        parent=s_body,
        leftIndent=14,
        firstLineIndent=-8,
        spaceAfter=2.5,
    )
    s_quote = ParagraphStyle(
        "Quote",
        parent=s_body,
        leftIndent=10,
        rightIndent=8,
        backColor=WARN_BG,
        borderColor=WARN_BORDER,
        borderWidth=0.6,
        borderPadding=5,
        spaceBefore=4,
        spaceAfter=6,
    )
    s_code = ParagraphStyle(
        "Code",
        parent=styles["Code"],
        fontName="Courier",
        fontSize=6.9,
        leading=9.2,
        textColor=NAVY,
        backColor=BG_CODE,
        borderColor=BORDER,
        borderWidth=0.5,
        borderPadding=6,
        leftIndent=4,
        rightIndent=4,
        spaceBefore=4,
        spaceAfter=6,
    )
    s_cell = ParagraphStyle("TblCell", parent=s_body, fontSize=7.4, leading=9.8, spaceAfter=0)
    s_cell_hdr = ParagraphStyle("TblHdr", parent=s_cell, fontName="Helvetica-Bold", textColor=colors.white)

    story = []
    lines = md_text.splitlines()
    i = 0
    first_h1 = True

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            story.append(Spacer(1, 3))
            i += 1
            continue

        # Fenced code block
        if stripped.startswith("```"):
            i += 1
            code_lines = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                # Wrap very long lines for clean PDF fitting
                raw_ln = lines[i]
                while len(raw_ln) > 96:
                    code_lines.append(raw_ln[:96])
                    raw_ln = "  " + raw_ln[96:]
                code_lines.append(raw_ln)
                i += 1
            i += 1  # skip closing ```
            story.append(Preformatted("\n".join(code_lines), s_code))
            continue

        # Horizontal rule
        if stripped == "---":
            story.append(Spacer(1, 4))
            story.append(HRFlowable(width="100%", thickness=0.6, color=BORDER))
            story.append(Spacer(1, 4))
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
                style_use = s_cell_hdr if r_idx == 0 else s_cell
                rows_data.append([Paragraph(_inline_md(c), style_use) for c in cells])
            if rows_data:
                col_count = max(len(r) for r in rows_data)
                total_w = A4[0] - 3.6 * cm
                col_widths = [total_w / col_count] * col_count
                t = Table(rows_data, colWidths=col_widths, repeatRows=1)
                t.setStyle(
                    TableStyle(
                        [
                            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                            ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
                            ("VALIGN", (0, 0), (-1, -1), "TOP"),
                            ("TOPPADDING", (0, 0), (-1, -1), 3.5),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
                            ("LEFTPADDING", (0, 0), (-1, -1), 4),
                            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                        ]
                    )
                )
                story.append(Spacer(1, 3))
                story.append(t)
                story.append(Spacer(1, 5))
            continue

        # Headings inside Markdown -> render # Q22 / # Q23 cleanly without double blank breaks
        if stripped.startswith("# "):
            txt = stripped[2:].strip()
            if first_h1:
                story.append(Spacer(1, 0.4 * cm))
                story.append(Paragraph(_inline_md(txt), s_title))
                first_h1 = False
            else:
                story.append(PageBreak())
                story.append(Paragraph(_inline_md(txt), s_h1))
            i += 1
            continue
        if stripped.startswith("## "):
            txt = stripped[3:].strip()
            if txt.startswith("AI-Native Software Engineer Intern"):
                story.append(Paragraph(_inline_md(txt), s_sub))
            else:
                if txt.startswith(("Section 0", "Section A", "Section B", "Q21.", "Q22 ", "Q23 ")):
                    story.append(PageBreak())
                story.append(Paragraph(_inline_md(txt), s_h1))
            i += 1
            continue
        if stripped.startswith("### "):
            story.append(Paragraph(_inline_md(stripped[4:].strip()), s_h2))
            i += 1
            continue
        if stripped.startswith("#### "):
            story.append(Paragraph(_inline_md(stripped[5:].strip()), s_h3))
            i += 1
            continue

        # Blockquote / Alert
        if stripped.startswith("> "):
            story.append(Paragraph(_inline_md(stripped[2:].strip()), s_quote))
            i += 1
            continue

        # Bullets & checkboxes
        if re.match(r"^[-*]\s+", stripped):
            txt = re.sub(r"^[-*]\s+", "", stripped)
            txt = txt.replace("[ ] ", "☐ ").replace("[x] ", "☑ ")
            story.append(Paragraph(f"• {_inline_md(txt)}", s_bullet))
            i += 1
            continue
        if re.match(r"^\d+\.\s+", stripped):
            story.append(Paragraph(_inline_md(stripped), s_bullet))
            i += 1
            continue

        # Standard paragraph
        story.append(Paragraph(_inline_md(stripped), s_body))
        i += 1

    doc = SimpleDocTemplate(
        str(out_pdf),
        pagesize=A4,
        leftMargin=1.8 * cm,
        rightMargin=1.8 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.6 * cm,
        title="Frugal Testing Assignment 5 — Rongali Megha Shyam",
        author="Rongali Megha Shyam",
    )
    doc.build(story, onFirstPage=_add_page_furniture, onLaterPages=_add_page_furniture)


def main() -> None:
    md_text = build_final_markdown()
    render_pdf(md_text, FINAL_PDF)
    print(f"Generated {FINAL_MD} ({len(md_text)} chars)")
    print(f"Generated {FINAL_PDF} ({FINAL_PDF.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
