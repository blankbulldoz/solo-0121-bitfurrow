export const el = (id) => document.getElementById(id);
export const mode = (value) => (value === "warm" ? "全驻" : "省驻");
export function inform(text, error = false) {
  el("notice").textContent = text;
  el("notice").classList.toggle("error", error);
}
export async function call(action, data = {}) {
  const response = await fetch("/furrow/" + action, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  const out = await response.json();
  if (!response.ok) throw new Error(out.error);
  return out;
}
export function bind(id, fn, event = "click") {
  el(id).addEventListener(event, async (e) => {
    e.preventDefault();
    try {
      await fn();
    } catch (err) {
      inform(err.message, true);
    }
  });
}
