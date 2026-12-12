import { bind, call, el } from "./client.js";
const verbs = {
  search: "集合检索",
  rank: "取号",
  locate: "点查",
  configure: "改档",
  restore: "恢复",
  tune: "调驻",
  publish: "装入",
  remove: "撤词",
  raw: "下载",
  footprint: "采样",
  verify: "复核",
};
function eventText(row) {
  const verb = Object.hasOwn(verbs, row.action)
    ? verbs[row.action]
    : "其他请求";
  let what = "";
  if (row.versions)
    what = Object.entries(row.versions)
      .map(([k, v]) => k + " · " + v)
      .join("，");
  if (row.version || row.removed) what = `第 ${row.version || row.removed} 版`;
  if (row.epoch) what += ` 第 ${row.epoch} 代`;
  const end = row.status ? `响应 ${row.status} · ${row.ms} 毫秒` : "处理中";
  return `#${row.seq} ${verb}　${what}　${end}`;
}
bind("events", async () => {
  const { active, recent } = await call("journal");
  const rows = [...active, ...recent.reverse().slice(0, 12)];
  el("history").replaceChildren(
    ...rows.map((row) => {
      const item = document.createElement("p");
      item.textContent = eventText(row);
      return item;
    }),
  );
  if (!rows.length) el("history").textContent = "尚无操作记录";
});
