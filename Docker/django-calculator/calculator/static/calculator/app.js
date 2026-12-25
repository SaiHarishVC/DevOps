const display = document.getElementById("display");
const errorBox = document.getElementById("error");
const list = document.getElementById("history");
const token = document.querySelector("[name=csrfmiddlewaretoken]").value;
let busy = false;

async function api(url, method = "GET", body) {
  const response = await fetch(url, {
    method,
    headers: { "Content-Type": "application/json", "X-CSRFToken": token },
    body: body && JSON.stringify(body),
  });
  const data = await response.json().catch(() => ({ error: "Server error" }));
  if (!response.ok) throw new Error(data.error || "Server error");
  return data;
}

function showHistory(items) {
  list.replaceChildren(...items.map(({ expression, result }) => {
    const li = document.createElement("li");
    const button = document.createElement("button");
    button.textContent = `${expression} = ${result}`;
    button.onclick = () => { display.value = result; errorBox.textContent = ""; };
    li.append(button);
    return li;
  }));
}

function insert(text) {
  errorBox.textContent = "";
  display.setRangeText(text, display.selectionStart, display.selectionEnd, "end");
}

async function calculate() {
  if (busy || !display.value.trim()) return;
  busy = true;
  try {
    const data = await api("/api/calculate/", "POST", { expression: display.value });
    display.value = data.result;
    errorBox.textContent = "";
    showHistory(data.history);
  } catch (error) {
    errorBox.textContent = error.message;
  } finally {
    busy = false;
  }
}

function clearDisplay() {
  display.value = errorBox.textContent = "";
}

function backspace() {
  const { selectionStart: start, selectionEnd: end } = display;
  display.setRangeText("", start === end ? Math.max(0, start - 1) : start, end, "end");
}

document.getElementById("pad").addEventListener("click", (event) => {
  const button = event.target.closest("button");
  if (!button) return;
  const { value, action } = button.dataset;
  if (value) insert(value);
  else ({ clear: clearDisplay, back: backspace, equals: calculate })[action]();
});

document.addEventListener("keydown", (event) => {
  if (event.ctrlKey || event.metaKey || event.altKey) return;
  // Let Enter/Space activate a focused button normally.
  if (event.target.tagName === "BUTTON" && ["Enter", " "].includes(event.key)) return;
  if (event.key === "Enter" || event.key === "=") { event.preventDefault(); calculate(); }
  else if (event.key === "Escape") clearDisplay();
  else if (event.target !== display) {
    if (/^[0-9+\-*/().]$/.test(event.key)) { event.preventDefault(); insert(event.key); }
    else if (event.key === "Backspace") backspace();
  }
});

document.getElementById("wipe").onclick = async () => {
  try { showHistory((await api("/api/history/", "DELETE")).history); }
  catch (error) { errorBox.textContent = error.message; }
};

api("/api/history/").then((data) => showHistory(data.history))
  .catch((error) => { errorBox.textContent = error.message; });
