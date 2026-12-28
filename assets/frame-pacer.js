(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.KDFramePacer = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  function create(targetFps) {
    const fps = targetFps === undefined ? 120 : Number(targetFps);
    if (!Number.isFinite(fps) || fps <= 0 || fps > 1000) {
      throw new RangeError("targetFps must be greater than 0 and at most 1000");
    }
    const interval = 1000 / fps;
    let previous = null;
    let accumulated = 0;

    return {
      shouldRender(timestamp) {
        if (!Number.isFinite(timestamp)) return false;
        if (previous === null) {
          previous = timestamp;
          return true;
        }
        const delta = Math.max(0, Math.min(timestamp - previous, 1000));
        previous = timestamp;
        if (delta >= interval) {
          accumulated = 0;
          return true;
        }
        accumulated += delta;
        if (accumulated + 1e-6 < interval) return false;
        accumulated = Math.max(0, accumulated - interval);
        return true;
      },
      reset() {
        previous = null;
        accumulated = 0;
      }
    };
  }

  return { create };
});
