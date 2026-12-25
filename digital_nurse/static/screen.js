const $ = (id) => document.getElementById(id);
const STATUS = { idle: "", listening: "● listening", thinking: "… thinking", error: "! voice unavailable" };

function show(state) {
  $("screen").style.setProperty("--bg", state.color || "#101418");
  $("label").textContent = state.label || "Digital Nurse";
  $("status").textContent = STATUS[state.status] || "";
  $("heard").textContent = state.heard ? `“${state.heard}”` : "";
  $("text").textContent = state.text;
  document.querySelectorAll("[data-need]").forEach((b) =>
    b.classList.toggle("active", b.dataset.need === state.need));
}

async function call(url, body) {
  const response = await fetch(url, body === undefined ? undefined : {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (response.ok) show(await response.json());
  return response.ok;
}

document.querySelectorAll("[data-need]").forEach((button) =>
  button.addEventListener("click", () => call(`/api/press/${button.dataset.need}`, {})));

$("ask")?.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (await call("/api/ask", { text: $("question").value })) $("question").value = "";
});

setInterval(() => call("/api/state").catch(() => {}), 500);
