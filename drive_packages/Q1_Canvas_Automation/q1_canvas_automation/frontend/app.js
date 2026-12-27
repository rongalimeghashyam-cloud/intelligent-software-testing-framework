/**
 * Q1 Dynamic HTML5 Canvas Streaming Application
 * Includes:
 *   - DPR-aware logical-to-backing coordinate rendering
 *   - Live WebSocket state updates (loading gray -> active chromatic states)
 *   - Strict Frontend State Error Boundary rejecting fractional & scientific-notation values
 *   - Pointer gesture tracking (Hover -> Drag 15px X-axis -> Click)
 */
(function () {
  "use strict";

  const LOGICAL_WIDTH = 720;
  const LOGICAL_HEIGHT = 420;
  const GRID_COLS = 4;
  const GRID_ROWS = 3;
  const GRID_MARGIN_X = 40;
  const GRID_MARGIN_Y = 36;
  const CELL_GAP = 16;
  const CELL_W = (LOGICAL_WIDTH - GRID_MARGIN_X * 2 - CELL_GAP * (GRID_COLS - 1)) / GRID_COLS;
  const CELL_H = (LOGICAL_HEIGHT - GRID_MARGIN_Y * 2 - CELL_GAP * (GRID_ROWS - 1)) / GRID_ROWS;

  // Color constants (minimal gallery-grade palette; pixel_monitor thresholds preserved)
  const COLOR_BG = "#0a0f18";
  const COLOR_GRAY_LOADING = "#6e727a"; // rgb(110, 114, 122)
  const COLOR_ACTIVE_EMERALD = "#10b981"; // rgb(16, 185, 129)
  const COLOR_ACTIVE_AMBER = "#f59e0b"; // rgb(245, 158, 11)
  const COLOR_CLICKED_BLUE = "#3b82f6"; // rgb(59, 130, 246)
  const COLOR_TEXT = "#f8fafc";

  const SCIENTIFIC_NOTATION_RE = /^[+-]?\d+(\.\d+)?[eE][+-]?\d+$/;
  const FRACTIONAL_STRING_RE = /^[+-]?\d+\.\d+$/;
  const INTEGER_STRING_RE = /^[+-]?\d+$/;

  const canvas = document.getElementById("stream-canvas");
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  const wsStatusEl = document.getElementById("ws-status");
  const errorBoundaryEl = document.getElementById("error-boundary");
  const errorDetailEl = document.getElementById("error-boundary-detail");
  const logEl = document.getElementById("event-log");

  const dpr = window.devicePixelRatio || 1;
  canvas.width = Math.round(LOGICAL_WIDTH * dpr);
  canvas.height = Math.round(LOGICAL_HEIGHT * dpr);
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

  const cells = [];
  for (let r = 0; r < GRID_ROWS; r++) {
    for (let c = 0; c < GRID_COLS; c++) {
      cells.push({
        col: c,
        row: r,
        state: "loading",
        balance: 0,
        clicked: false,
        hovered: false,
        label: `NODE-${r * GRID_COLS + c + 1}`,
      });
    }
  }

  const appState = {
    seq: 0,
    driftX: 0,
    driftY: 0,
    lastFrameTs: 0,
    lastValidBalance: 0,
    rejectedCount: 0,
    activeTarget: { col: 1, row: 1 },
    clickedCount: 0,
    pointerDown: false,
    dragStartX: 0,
    dragDeltaX: 0,
    lastCompletedDragX: 0,
    lastAction: "NONE",
    actionHistory: [],
    transitionTimestamps: [],
    corruptStateApplied: false,
  };

  window.__q1ErrorBoundary = {
    hasError: false,
    errors: [],
    clear() {
      this.hasError = false;
      this.errors = [];
      errorBoundaryEl.classList.remove("visible");
      errorDetailEl.textContent = "";
    },
  };

  window.__q1Telemetry = appState;
  window.__q1Geometry = {
    logicalWidth: LOGICAL_WIDTH,
    logicalHeight: LOGICAL_HEIGHT,
    gridCols: GRID_COLS,
    gridRows: GRID_ROWS,
    marginX: GRID_MARGIN_X,
    marginY: GRID_MARGIN_Y,
    cellGap: CELL_GAP,
    cellW: CELL_W,
    cellH: CELL_H,
    getCellRect(col, row) {
      return {
        x: GRID_MARGIN_X + col * (CELL_W + CELL_GAP) + appState.driftX,
        y: GRID_MARGIN_Y + row * (CELL_H + CELL_GAP) + appState.driftY,
        w: CELL_W,
        h: CELL_H,
      };
    },
  };

  function appendLog(msg) {
    const line = document.createElement("div");
    const ts = new Date().toISOString().split("T")[1].slice(0, 12);
    line.textContent = `[${ts}] ${msg}`;
    logEl.prepend(line);
    while (logEl.children.length > 40) {
      logEl.removeChild(logEl.lastChild);
    }
  }

  function recordBoundaryError(code, field, value, reason, seq) {
    const entry = {
      code,
      field,
      value: typeof value === "object" ? JSON.stringify(value) : String(value),
      reason,
      seq: seq ?? appState.seq,
      timestamp: performance.now(),
    };
    appState.rejectedCount += 1;
    window.__q1ErrorBoundary.hasError = true;
    window.__q1ErrorBoundary.errors.push(entry);

    errorBoundaryEl.classList.add("visible");
    errorDetailEl.textContent = JSON.stringify(entry, null, 2);
    document.getElementById("m-rejected").textContent = String(appState.rejectedCount);
    appendLog(`ERROR_BOUNDARY ${code} on ${field}=${entry.value}`);
  }

  /**
   * Strict state schema validator (prevents silent corruption from fractional
   * balances, scientific notation strings, NaN/Infinity, or invalid coordinates).
   */
  function validateStatePayload(msg) {
    if (!msg || typeof msg !== "object" || Array.isArray(msg)) {
      return { ok: false, code: "INVALID_ENVELOPE", field: "payload", value: msg, reason: "Expected JSON object" };
    }
    if (typeof msg.seq !== "number" || !Number.isInteger(msg.seq) || msg.seq < 0) {
      return { ok: false, code: "INVALID_SEQ", field: "seq", value: msg.seq, reason: "seq must be non-negative integer" };
    }
    if (msg.driftX !== undefined) {
      if (typeof msg.driftX !== "number" || !Number.isFinite(msg.driftX) || Math.abs(msg.driftX) > 40) {
        return { ok: false, code: "INVALID_DRIFT", field: "driftX", value: msg.driftX, reason: "driftX must be finite number in [-40, 40]" };
      }
    }
    if (msg.driftY !== undefined) {
      if (typeof msg.driftY !== "number" || !Number.isFinite(msg.driftY) || Math.abs(msg.driftY) > 40) {
        return { ok: false, code: "INVALID_DRIFT", field: "driftY", value: msg.driftY, reason: "driftY must be finite number in [-40, 40]" };
      }
    }
    if (!Array.isArray(msg.cells)) {
      return { ok: false, code: "INVALID_CELLS", field: "cells", value: msg.cells, reason: "cells must be an array" };
    }

    for (const c of msg.cells) {
      if (!Number.isInteger(c.col) || c.col < 0 || c.col >= GRID_COLS) {
        return { ok: false, code: "INVALID_COL", field: "cell.col", value: c.col, reason: "Column index out of bounds" };
      }
      if (!Number.isInteger(c.row) || c.row < 0 || c.row >= GRID_ROWS) {
        return { ok: false, code: "INVALID_ROW", field: "cell.row", value: c.row, reason: "Row index out of bounds" };
      }
      if (!["loading", "active", "warning"].includes(c.state)) {
        return { ok: false, code: "INVALID_STATE", field: "cell.state", value: c.state, reason: "Unsupported cell state" };
      }

      const bal = c.balance;
      if (typeof bal === "string") {
        if (SCIENTIFIC_NOTATION_RE.test(bal.trim())) {
          return {
            ok: false,
            code: "CORRUPTED_SCIENTIFIC_NOTATION",
            field: "cell.balance",
            value: bal,
            reason: "Scientific-notation balance strings are strictly rejected",
          };
        }
        if (FRACTIONAL_STRING_RE.test(bal.trim())) {
          return {
            ok: false,
            code: "CORRUPTED_FRACTIONAL_BALANCE",
            field: "cell.balance",
            value: bal,
            reason: "Fractional string balance is disallowed; integer cents required",
          };
        }
        if (!INTEGER_STRING_RE.test(bal.trim())) {
          return {
            ok: false,
            code: "CORRUPTED_BALANCE_TYPE",
            field: "cell.balance",
            value: bal,
            reason: "Balance must be an exact integer",
          };
        }
      } else if (typeof bal === "number") {
        if (!Number.isFinite(bal)) {
          return { ok: false, code: "NON_FINITE_BALANCE", field: "cell.balance", value: bal, reason: "NaN/Infinity rejected" };
        }
        if (!Number.isInteger(bal)) {
          return {
            ok: false,
            code: "CORRUPTED_FRACTIONAL_BALANCE",
            field: "cell.balance",
            value: bal,
            reason: "Floating-point fractional balance rejected; integer cents required",
          };
        }
      } else {
        return {
          ok: false,
          code: "CORRUPTED_BALANCE_TYPE",
          field: "cell.balance",
          value: bal,
          reason: "Balance must be an integer number",
        };
      }

      const numericBal = Number(bal);
      if (numericBal < 0 || numericBal > 1_000_000_000) {
        return {
          ok: false,
          code: "BALANCE_OUT_OF_RANGE",
          field: "cell.balance",
          value: bal,
          reason: "Balance exceeds permitted integer boundary",
        };
      }
    }

    return { ok: true };
  }

  function drawRoundedRect(x, y, w, h, radius) {
    ctx.beginPath();
    ctx.moveTo(x + radius, y);
    ctx.arcTo(x + w, y, x + w, y + h, radius);
    ctx.arcTo(x + w, y + h, x, y + h, radius);
    ctx.arcTo(x, y + h, x, y, radius);
    ctx.arcTo(x, y, x + w, y, radius);
    ctx.closePath();
  }

  function draw() {
    ctx.save();
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = COLOR_BG;
    ctx.fillRect(0, 0, LOGICAL_WIDTH, LOGICAL_HEIGHT);

    // Subtle hairline inner frame
    ctx.strokeStyle = "rgba(148, 163, 184, 0.08)";
    ctx.lineWidth = 1;
    drawRoundedRect(14, 14, LOGICAL_WIDTH - 28, LOGICAL_HEIGHT - 28, 12);
    ctx.stroke();

    for (const cell of cells) {
      const rect = window.__q1Geometry.getCellRect(cell.col, cell.row);
      const isLoading = !cell.clicked && cell.state === "loading";
      const fill = cell.clicked
        ? COLOR_CLICKED_BLUE
        : cell.state === "active"
          ? COLOR_ACTIVE_EMERALD
          : cell.state === "warning"
            ? COLOR_ACTIVE_AMBER
            : COLOR_GRAY_LOADING;

      // Soft ambient glow on active / clicked cells only (center pixel stays exact pure RGB)
      if (!isLoading) {
        ctx.shadowColor = fill;
        ctx.shadowBlur = 18;
      } else {
        ctx.shadowBlur = 0;
      }

      drawRoundedRect(rect.x, rect.y, rect.w, rect.h, 10);
      ctx.fillStyle = fill;
      ctx.fill();
      ctx.shadowBlur = 0;

      // Crisp subtle border (bright white ring on hover)
      drawRoundedRect(rect.x + 0.5, rect.y + 0.5, rect.w - 1, rect.h - 1, 10);
      if (cell.hovered) {
        ctx.strokeStyle = "rgba(248, 250, 252, 0.92)";
        ctx.lineWidth = 2;
      } else {
        ctx.strokeStyle = isLoading ? "rgba(255, 255, 255, 0.08)" : "rgba(255, 255, 255, 0.22)";
        ctx.lineWidth = 1;
      }
      ctx.stroke();

      // Minimal typography anchored cleanly away from center sample pixel
      ctx.fillStyle = isLoading ? "rgba(248, 250, 252, 0.72)" : "rgba(255, 255, 255, 0.92)";
      ctx.font = "600 10px ui-monospace, Consolas, monospace";
      ctx.fillText(cell.label, rect.x + 12, rect.y + 20);
      ctx.fillStyle = isLoading ? "rgba(226, 232, 240, 0.55)" : "rgba(255, 255, 255, 0.85)";
      ctx.font = "500 10px ui-monospace, Consolas, monospace";
      ctx.fillText(`${cell.balance}`, rect.x + 12, rect.y + rect.h - 11);
    }

    ctx.restore();
    appState.lastFrameTs = performance.now();
  }

  function hitTest(clientX, clientY) {
    const bounds = canvas.getBoundingClientRect();
    const scaleX = LOGICAL_WIDTH / bounds.width;
    const scaleY = LOGICAL_HEIGHT / bounds.height;
    const lx = (clientX - bounds.left) * scaleX;
    const ly = (clientY - bounds.top) * scaleY;
    for (const cell of cells) {
      const r = window.__q1Geometry.getCellRect(cell.col, cell.row);
      if (lx >= r.x && lx <= r.x + r.w && ly >= r.y && ly <= r.y + r.h) {
        return { cell, lx, ly };
      }
    }
    return null;
  }

  canvas.addEventListener("pointermove", (ev) => {
    for (const c of cells) c.hovered = false;
    const hit = hitTest(ev.clientX, ev.clientY);
    if (hit) hit.cell.hovered = true;
    if (appState.pointerDown) {
      appState.dragDeltaX = Math.round((ev.clientX - appState.dragStartX) * 10) / 10;
      document.getElementById("m-drag").textContent = String(appState.dragDeltaX);
    }
    appState.lastAction = "HOVER";
    appState.actionHistory.push({ type: "move", x: ev.clientX, y: ev.clientY, ts: performance.now() });
    document.getElementById("m-action").textContent = appState.lastAction;
  });

  canvas.addEventListener("pointerdown", (ev) => {
    appState.pointerDown = true;
    appState.dragStartX = ev.clientX;
    appState.dragDeltaX = 0;
    appState.lastAction = "DRAG_START";
    appState.actionHistory.push({ type: "down", x: ev.clientX, y: ev.clientY, ts: performance.now() });
  });

  canvas.addEventListener("pointerup", (ev) => {
    if (appState.pointerDown) {
      appState.dragDeltaX = Math.round((ev.clientX - appState.dragStartX) * 10) / 10;
      if (Math.abs(appState.dragDeltaX) >= 1) {
        appState.lastCompletedDragX = appState.dragDeltaX;
      }
      appState.pointerDown = false;
      appState.actionHistory.push({
        type: "up",
        x: ev.clientX,
        y: ev.clientY,
        dragDeltaX: appState.dragDeltaX,
        ts: performance.now(),
      });
      document.getElementById("m-drag").textContent = String(appState.lastCompletedDragX || appState.dragDeltaX);
    }
  });

  canvas.addEventListener("click", (ev) => {
    const hit = hitTest(ev.clientX, ev.clientY);
    if (hit) {
      hit.cell.clicked = true;
      appState.clickedCount += 1;
      appState.lastAction = `CLICK(${hit.cell.col},${hit.cell.row})`;
      appState.actionHistory.push({
        type: "click",
        col: hit.cell.col,
        row: hit.cell.row,
        x: ev.clientX,
        y: ev.clientY,
        ts: performance.now(),
      });
      document.getElementById("m-action").textContent = appState.lastAction;
      appendLog(`CLICK cell (${hit.cell.col},${hit.cell.row}) dragDX=${appState.dragDeltaX}px`);
    }
  });

  function renderLoop() {
    draw();
    requestAnimationFrame(renderLoop);
  }

  function applyMessage(raw) {
    let parsed;
    try {
      parsed = typeof raw === "string" ? JSON.parse(raw) : raw;
    } catch (err) {
      recordBoundaryError("JSON_PARSE_ERROR", "raw", raw, err.message, appState.seq);
      return;
    }

    const validation = validateStatePayload(parsed);
    if (!validation.ok) {
      recordBoundaryError(validation.code, validation.field, validation.value, validation.reason, parsed.seq);
      return;
    }

    appState.seq = parsed.seq;
    appState.driftX = parsed.driftX || 0;
    appState.driftY = parsed.driftY || 0;

    for (const update of parsed.cells) {
      const target = cells.find((c) => c.col === update.col && c.row === update.row);
      if (!target) continue;
      const prevState = target.state;
      target.state = update.state;
      target.balance = Number(update.balance);
      if (prevState === "loading" && update.state === "active") {
        appState.transitionTimestamps.push({
          col: update.col,
          row: update.row,
          seq: parsed.seq,
          ts: performance.now(),
        });
        appendLog(`STATE_TRANSITION (${update.col},${update.row}) loading -> active bal=${target.balance}`);
      }
      if (update.col === appState.activeTarget.col && update.row === appState.activeTarget.row) {
        appState.lastValidBalance = target.balance;
      }
    }

    document.getElementById("m-seq").textContent = String(appState.seq);
    document.getElementById("m-drift").textContent = `${appState.driftX}, ${appState.driftY}`;
    document.getElementById("m-balance").textContent = String(appState.lastValidBalance);
  }

  function connectWebSocket() {
    const params = new URLSearchParams(window.location.search);
    const wsUrl = params.get("wsUrl") || "ws://127.0.0.1:8765";
    const ws = new WebSocket(wsUrl);
    window.__q1Socket = ws;

    ws.addEventListener("open", () => {
      wsStatusEl.textContent = "CONNECTED";
      wsStatusEl.classList.add("connected");
      wsStatusEl.classList.remove("error");
      appendLog(`WebSocket connected: ${wsUrl}`);
    });

    ws.addEventListener("message", (ev) => {
      applyMessage(ev.data);
    });

    ws.addEventListener("error", () => {
      wsStatusEl.textContent = "WS ERROR";
      wsStatusEl.classList.add("error");
      appendLog("WebSocket error encountered");
    });

    ws.addEventListener("close", () => {
      wsStatusEl.textContent = "CLOSED";
      wsStatusEl.classList.remove("connected");
      appendLog("WebSocket closed");
    });
  }

  document.getElementById("btn-trigger-corrupt").addEventListener("click", () => {
    applyMessage({
      seq: appState.seq + 1,
      driftX: 0,
      driftY: 0,
      cells: [{ col: 1, row: 1, state: "active", balance: "1e+7" }],
    });
  });

  document.getElementById("btn-clear-errors").addEventListener("click", () => {
    window.__q1ErrorBoundary.clear();
  });

  document.getElementById("m-dpr").textContent = String(dpr);
  requestAnimationFrame(renderLoop);
  connectWebSocket();
})();
