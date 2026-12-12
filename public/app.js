import "./events.js";
import "./traffic.js";
import "./lookup.js";
import { el, bind, call, mode, inform } from "./client.js";
import { render } from "./selection.js";
import { editor } from "./editor.js";
let state, memory;
const current = () => state.terms.find((t) => t.name === el("target").value);
function detail() {
  const t = current();
  el("detail").textContent = t
    ? `第 ${t.version} 版 · ${t.used} 个非空页 · ${t.readers} 个读请求`
    : "装词后可调驻与复核。";
  for (const button of document.querySelectorAll(".tools button"))
    button.disabled = !t;
}
async function refresh(target = el("target").value) {
  [state, memory] = await Promise.all([call("state"), call("memory")]);
  const p = state.policy;
  el("identity").textContent =
    `● 进程 ${memory.pid} · ${memory.instance.slice(0, 8)}`;
  el("mem").textContent =
    `匿名常驻 ${(memory.kib.Anonymous / 1024).toFixed(1)} MiB · 每页 ${memory.page_bytes} 字节`;
  el("capacity").textContent =
    `已占 ${state.terms.length + state.draining.length + state.building} / 16 图位`;
  el("drain").textContent = state.draining.length
    ? `仍在交付旧版　${state.draining.map((x) => x.name + " · " + x.version).join("，")}`
    : "";
  el("policy").textContent = `新词默认${mode(p.mode)}　/　第 ${p.epoch} 代`;
  el("flip").textContent = p.mode === "warm" ? "改为省驻" : "改为全驻";
  el("back").disabled = state.history.length < 2;
  el("target").replaceChildren(
    ...state.terms.map((x) => new Option(x.name, x.name)),
  );
  if (state.terms.some((x) => x.name === target)) el("target").value = target;
  detail();
  render(state.terms);
}
el("target").onchange = detail;
bind("refresh", () => refresh());
for (const id of ["flip", "back", "apply", "remove"])
  bind(id, async () => {
    const t = current(),
      { epoch, mode: old } = state.policy;
    if (id === "remove" && !confirm(`撤下 ${t.name} 的第 ${t.version} 版？`))
      return;
    const [action, body] = {
      flip: ["configure", { epoch, mode: old === "warm" ? "lean" : "warm" }],
      back: ["restore", { epoch, target: epoch - 1 }],
      apply: ["tune", { epoch, name: t?.name, expected: t?.version }],
      remove: ["remove", { name: t?.name, expected: t?.version }],
    }[id];
    const out = await call(action, body);
    await refresh();
    inform(
      id === "remove"
        ? `已撤下第 ${out.removed} 版`
        : id === "apply"
          ? `${t.name} 已按${mode(out.mode)}处理 ${out.empty_pages} 个空页`
          : `已切换到第 ${out.epoch} 代，新词使用${mode(out.mode)}档`,
    );
  });
bind("inspect", async () => {
  const name = current().name,
    x = await call("footprint", { name });
  inform(
    `${name} 第 ${x.version} 版驻留 ${x.resident} 页，其中 ${x.empty_resident} 页为空。零页读入也可能计入驻留。`,
  );
});
bind("verify", async () => {
  const name = current().name,
    x = await call("verify", { name });
  inform(
    `${name} 第 ${x.version} 版摘要${x.match ? "一致" : "异常"} · ${x.sha256}`,
    !x.match,
  );
});
bind("raw", () => {
  location.href = "/furrow/raw/" + current().name;
});
try {
  await refresh();
  editor(refresh, current, memory.pages, memory.page_bytes);
} catch (e) {
  inform("连接失败，请重新载入。", true);
}
