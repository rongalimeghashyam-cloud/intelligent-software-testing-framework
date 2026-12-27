"""Assembles the 3 upload-ready Google Drive packages with source code, reports, evidence, and video checklists."""

from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG_ROOT = ROOT / "drive_packages"

PACKAGES = [
    (
        "Q1_Canvas_Automation",
        ROOT / "q1_canvas_automation",
        "Q1 — Dynamic HTML5 Canvas State Drifts & Asynchronous Race Interceptions",
        "pytest q1_canvas_automation/tests -m q1 --html=q1_canvas_automation/reports/q1_report.html --self-contained-html --junitxml=q1_canvas_automation/reports/q1_junit.xml",
    ),
    (
        "Q2_Cryptographic_API",
        ROOT / "q2_crypto_replay",
        "Q2 — Cryptographic Replay Testing, Stateful Nonces & Hash-Chain API Chaining",
        "pytest q2_crypto_replay/tests -m q2 --html=q2_crypto_replay/reports/q2_report.html --self-contained-html --junitxml=q2_crypto_replay/reports/q2_junit.xml",
    ),
    (
        "Q3_Shadow_DOM",
        ROOT / "q3_shadow_dom",
        "Q3 — Sealed Closed-Boundary Shadow DOM Pathfinding & Accessibility Tree Refactoring",
        "pytest q3_shadow_dom/tests -m q3 --html=q3_shadow_dom/reports/q3_report.html --self-contained-html --junitxml=q3_shadow_dom/reports/q3_junit.xml",
    ),
]


def _write_recording_checklist(dest: Path, title: str, cmd: str) -> None:
    content = f"""# Workflow Video Recording Checklist — {title}

> **Mandatory Rule (Assignment 5 PDF pp. 3–4):** Upload **ONE** sequentially combined screen-recorded workflow video inside this exact Google Drive folder. Submissions missing any of the three checkpoints below are automatically flagged as non-compliant.

## Checkpoint 1 — The Output Window
- [ ] Run in terminal: `{cmd}`
- [ ] Show all tests passing live in the terminal (and optionally open the generated HTML test report / evidence JSON / screenshot).
- [ ] For Q1/Q2/Q3, briefly show the running local app or Swagger docs where helpful.

## Checkpoint 2 — The Source Code
- [ ] Open this folder inside VS Code / IDE.
- [ ] Scroll through the complete directory tree and key source scripts so reviewers can inspect structural logic.

## Checkpoint 3 — GenAI Usage & Prompt History
- [ ] Open your **actual** Generative AI conversation history window used while building/debugging this task.
- [ ] Show the real prompts, iterative refinements, error debugging, and verification steps.
- [ ] *Do not fabricate or recreate fake chat logs.*

## Upload Settings
- [ ] Export video as MP4 (720p or 1080p).
- [ ] Place video inside this folder on Google Drive.
- [ ] Set folder permission to **"Anyone with the link can view"**.
- [ ] Verify the link in an incognito browser tab before pasting into the final PDF.
"""
    (dest / "WORKFLOW_VIDEO_RECORDING_CHECKLIST.md").write_text(content, encoding="utf-8")


def main() -> None:
    if PKG_ROOT.exists():
        shutil.rmtree(PKG_ROOT)
    PKG_ROOT.mkdir(parents=True, exist_ok=True)

    for folder_name, src_dir, title, cmd in PACKAGES:
        dest = PKG_ROOT / folder_name
        shutil.copytree(
            src_dir,
            dest / src_dir.name,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache"),
        )
        # Copy shared config files needed to reproduce standalone
        for shared in ("requirements.txt", "pytest.ini", ".env.example"):
            shutil.copy2(ROOT / shared, dest / shared)
        _write_recording_checklist(dest, title, cmd)
        print(f"Prepared Drive package: {dest}")


if __name__ == "__main__":
    main()

