import { call, inform, el, bind } from "./client.js";
import { selection } from "./selection.js";
let running = false;
bind("pulse", async () => {
  if (running) return;
  const input = selection();
  if (!input.terms.length) throw new Error("请先选词");
  running = true;
  el("pulse").disabled = true;
  el("stop").disabled = false;
  const samples = [],
    buckets = new Map();
  let failed = 0;
  try {
    while (running && samples.length + failed < 60) {
      const start = performance.now();
      try {
        const res = await call("search", input);
        samples.push(performance.now() - start);
        const key =
          Object.entries(res.versions)
            .map(([k, v]) => `${k} · ${v}`)
            .join("，") + ` 命中 ${res.count}`;
        buckets.set(key, (buckets.get(key) || 0) + 1);
      } catch (e) {
        failed++;
        inform(e.message, true);
        running = false;
      }
      const sorted = samples.slice().sort((a, b) => a - b);
      const tail = sorted.length
        ? sorted[Math.ceil(0.95 * sorted.length) - 1].toFixed(1) + " 毫秒"
        : "无";
      el("pulseResult").textContent =
        `成功 ${samples.length} 次，失败 ${failed} 次，第 95 百分位耗时 ${tail}。` +
        [...buckets].map(([k, n]) => `${k}（${n} 次）`).join("，");
      await new Promise((done) => setTimeout(done, 150));
    }
  } finally {
    running = false;
    el("pulse").disabled = false;
    el("stop").disabled = true;
  }
});
bind("stop", () => {
  running = false;
});
