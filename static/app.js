const log = document.getElementById("log");
const form = document.getElementById("composer");
const input = document.getElementById("input");
const resetBtn = document.getElementById("reset-btn");
const turnTag = document.getElementById("turn-tag");

function addLine(role, text) {
  const line = document.createElement("div");
  line.className = `line ${role}`;
  const promptChar = role === "user" ? "you>" : role === "assistant" ? "ai>" : role === "error" ? "err>" : ">";
  line.innerHTML = `<span class="prompt">${promptChar}</span><span class="text"></span>`;
  line.querySelector(".text").textContent = text;
  log.appendChild(line);
  log.scrollTop = log.scrollHeight;
  return line;
}

function addTyping() {
  const line = document.createElement("div");
  line.className = "line assistant";
  line.innerHTML = `<span class="prompt">ai></span><span class="text typing"><span>.</span><span>.</span><span>.</span></span>`;
  log.appendChild(line);
  log.scrollTop = log.scrollHeight;
  return line;
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const message = input.value;
  if (!message.trim()) return;

  addLine("user", message);
  input.value = "";
  input.disabled = true;

  const typingLine = addTyping();

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    });
    const data = await res.json();
    typingLine.remove();

    if (!res.ok) {
      addLine("error", data.error || "Something went wrong.");
    } else {
      addLine("assistant", data.reply);
      turnTag.textContent = `turns: ${data.turn_count}`;
    }
  } catch (err) {
    typingLine.remove();
    addLine("error", "Network error: " + err.message);
  } finally {
    input.disabled = false;
    input.focus();
  }
});

resetBtn.addEventListener("click", async () => {
  await fetch("/api/reset", { method: "POST" });
  log.innerHTML = "";
  addLine("system", "Memory array cleared. H = []. Fresh session started.");
  turnTag.textContent = "turns: 0";
  input.focus();
});

input.focus();
