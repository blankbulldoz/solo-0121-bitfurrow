import { el, bind, call, inform } from "./client.js";
import { choose } from "./selection.js";
export function editor(refresh, current, pageCount, pageBytes) {
  let expected;
  function open(item) {
    expected = item?.version || 0;
    el("caption").textContent = item ? `替换第 ${expected} 版` : "装入新词";
    el("name").value = item?.name || "";
    el("name").readOnly = !!item;
    el("validation").textContent = "";
    el("ranges").value = "";
    el("editor").showModal();
  }
  bind("open", () => open());
  bind("replace", () => open(current()));
  bind("cancel", () => el("editor").close());
  bind(
    "sow",
    async () => {
      const name = el("name").value;
      const ranges = el("ranges")
        .value.split("\n")
        .map((s) => s.trim())
        .filter(Boolean)
        .map((s) => s.split(/\s+/).map(Number));
      try {
        const data = await call("publish", { name, expected, ranges });
        el("editor").close();
        choose(name);
        await refresh(name);
        inform(`${name} 已装入第 ${data.version} 版`);
      } catch (e) {
        el("validation").textContent = e.message;
      }
    },
    "submit",
  );
  bind("sample", async () => {
    const data = {
      clay: [[0, pageCount]],
      reed: Array.from({ length: pageCount }, (_, i) => [
        i * pageBytes * 8,
        i * pageBytes * 8 + 1,
      ]),
      rim: [
        [7, 10],
        [32767, 32770],
        [67108863, 67108864],
      ],
    };
    const known = (await call("state")).terms.map((x) => x.name);
    try {
      for (const [name, ranges] of Object.entries(data)) {
        if (!known.includes(name))
          await call("publish", { name, expected: 0, ranges });
        if (name !== "rim") choose(name);
      }
    } finally {
      await refresh("clay");
    }
    inform("示例已就绪，同名词保留原内容。可先查交集，再比较非空页。");
  });
}
