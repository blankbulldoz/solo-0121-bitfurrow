import { el, call, bind, mode } from "./client.js";
const selected = new Set();
function expression() {
  const symbol = { and: " ∩ ", or: " ∪ ", minus: " − " }[el("op").value];
  el("expr").textContent = Array.from(selected).join(symbol) || "尚未选词";
}
export function render(items) {
  for (const name of selected)
    if (!items.some((x) => x.name === name)) selected.delete(name);
  const list = el("words");
  list.innerHTML = items.length
    ? '<div class="row"><span></span><span>词名 · 版号</span><span>命中数</span><span>非空页</span><span>已用档位</span></div>'
    : '<div class="empty"><strong>还没有装入词</strong>用示例比较集中、分散和边界编号，也可以装入自己的区间。</div>';
  for (const x of items) {
    const row = document.createElement("label");
    row.className = "row";
    row.innerHTML = `<input type="checkbox"><b>${x.name} · ${x.version}</b><span>${x.count.toLocaleString()}</span><span>${x.used}</span><span>${mode(x.mode)} · ${x.epoch} 代</span>`;
    const box = row.firstChild;
    box.checked = selected.has(x.name);
    box.onchange = () => {
      box.checked ? selected.add(x.name) : selected.delete(x.name);
      expression();
    };
    list.append(row);
  }
  expression();
}
export function choose(name) {
  selected.add(name);
}
el("op").onchange = expression;
bind(
  "search",
  async () => {
    const result = await call("search", selection());
    const versions = Object.entries(result.versions)
      .map(([k, v]) => `${k} · ${v}`)
      .join("，");
    el("result").innerHTML =
      `<strong>${result.count.toLocaleString()} 个命中</strong>${result.head.join("　") || "此范围内无命中"}<p class="hint">本次词版　${versions}</p>`;
  },
  "submit",
);
export function selection() {
  return {
    terms: [...selected],
    op: el("op").value,
    start: +el("start").value,
    end: +el("end").value,
  };
}
