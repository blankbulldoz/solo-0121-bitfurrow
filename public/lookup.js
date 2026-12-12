import { el, call, bind } from "./client.js";
import { selection } from "./selection.js";
function receipt(response, text) {
  const versions = Object.entries(response.versions)
    .map(([name, v]) => `${name} · ${v}`)
    .join("，");
  el("pointResult").textContent = `${text}（${versions}）`;
}
bind(
  "rank",
  async () => {
    const rank = +el("rankNo").value;
    const response = await call("rank", { ...selection(), rank });
    receipt(
      response,
      response.id === null
        ? "名次超过命中数"
        : `第 ${rank} 名为 ${response.id}`,
    );
  },
  "submit",
);
bind(
  "points",
  async () => {
    const ids = el("ids").value.trim().split(/\s+/).map(Number);
    const response = await call("locate", { terms: selection().terms, ids });
    receipt(
      response,
      response.hits
        .map((row, i) => `${ids[i]} 属于 ${row.join("、") || "所选词以外"}`)
        .join("，"),
    );
  },
  "submit",
);
