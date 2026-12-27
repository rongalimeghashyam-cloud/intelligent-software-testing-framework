/**
 * Q1 requestAnimationFrame Pixel-State Monitor
 *
 * Strictly avoids:
 *   - setTimeout / static sleeps
 *   - DOM visibility polling
 *   - bounding-box state validation
 *
 * Samples raw canvas backing-store RGBA pixels via ctx.getImageData inside
 * requestAnimationFrame() and resolves immediately when a cell transitions
 * from the implicit gray loading threshold to an active chromatic color.
 */
(function () {
  "use strict";

  function isGrayLoadingPixel(r, g, b) {
    const max = Math.max(r, g, b);
    const min = Math.min(r, g, b);
    const chroma = max - min;
    const luminance = 0.2126 * r + 0.7152 * g + 0.0722 * b;
    return chroma <= 20 && luminance >= 80 && luminance <= 150;
  }

  function isActiveColorPixel(r, g, b) {
    const max = Math.max(r, g, b);
    const min = Math.min(r, g, b);
    const chroma = max - min;
    // Emerald (#10b981) or Amber (#f59e0b) both have high chroma (> 100)
    return chroma >= 80;
  }

  function sampleCellCenter(canvas, col, row) {
    const ctx = canvas.getContext("2d", { willReadFrequently: true });
    const geom = window.__q1Geometry;
    const rect = geom.getCellRect(col, row);
    const dpr = window.devicePixelRatio || 1;
    const sampleX = Math.round((rect.x + rect.w / 2) * dpr);
    const sampleY = Math.round((rect.y + rect.h / 2) * dpr);
    const data = ctx.getImageData(sampleX, sampleY, 1, 1).data;
    return {
      r: data[0],
      g: data[1],
      b: data[2],
      a: data[3],
      sampleX,
      sampleY,
      logicalRect: rect,
      dpr,
    };
  }

  function waitForPixelTransition(canvasId, col, row, maxFrames = 600) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) {
      return Promise.reject(new Error(`Canvas #${canvasId} not found`));
    }

    return new Promise((resolve, reject) => {
      let sawGray = false;
      let frames = 0;

      function step() {
        frames += 1;
        const px = sampleCellCenter(canvas, col, row);
        if (isGrayLoadingPixel(px.r, px.g, px.b)) {
          sawGray = true;
        }
        if (isActiveColorPixel(px.r, px.g, px.b)) {
          resolve({
            transitioned: true,
            sawGray,
            frames,
            transitionTs: performance.now(),
            pixel: px,
            driftX: window.__q1Telemetry ? window.__q1Telemetry.driftX : 0,
            driftY: window.__q1Telemetry ? window.__q1Telemetry.driftY : 0,
          });
          return;
        }
        if (frames >= maxFrames) {
          reject(
            new Error(
              `Pixel transition timeout after ${frames} rAF frames (sawGray=${sawGray}, lastRGB=${px.r},${px.g},${px.b})`
            )
          );
          return;
        }
        requestAnimationFrame(step);
      }

      requestAnimationFrame(step);
    });
  }

  window.__q1PixelMonitor = {
    isGrayLoadingPixel,
    isActiveColorPixel,
    sampleCellCenter,
    waitForPixelTransition,
  };
})();

