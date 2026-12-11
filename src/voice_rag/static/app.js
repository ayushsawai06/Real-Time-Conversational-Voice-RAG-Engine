const messages = document.querySelector("#messages");
const question = document.querySelector("#question");
const history = [];
let recorder;
let chunks = [];

function addMessage(role, text, sources = []) {
  const element = document.createElement("div");
  element.className = `message ${role}`;
  element.textContent = text;
  sources.forEach((source) => {
    const citation = document.createElement("span");
    citation.className = "source";
    citation.textContent = `Source: ${source.metadata.title || "Untitled"} · score ${source.score}`;
    element.appendChild(citation);
  });
  messages.appendChild(element);
  messages.scrollTop = messages.scrollHeight;
  history.push({ role: role === "assistant" ? "assistant" : "user", content: text });
}

async function ask() {
  const text = question.value.trim();
  if (!text) return;
  addMessage("user", text);
  question.value = "";
  try {
    const response = await fetch("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: text, history: history.slice(0, -1) })
    });
    if (!response.ok) throw new Error(await response.text());
    const data = await response.json();
    addMessage("assistant", data.answer, data.sources);
  } catch (error) {
    addMessage("assistant", `Request failed: ${error.message}`);
  }
}

document.querySelector("#ask").addEventListener("click", ask);
question.addEventListener("keydown", (event) => {
  if (event.key === "Enter") ask();
});

document.querySelector("#ingest").addEventListener("click", async () => {
  const status = document.querySelector("#ingest-status");
  const text = document.querySelector("#document").value.trim();
  if (!text) {
    status.textContent = "Add document text first.";
    return;
  }
  status.textContent = "Indexing...";
  const response = await fetch("/api/ingest", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, title: document.querySelector("#title").value || "Untitled" })
  });
  const data = await response.json();
  status.textContent = response.ok ? `Indexed ${data.chunks_added} chunk(s).` : data.detail || "Indexing failed.";
});

async function refreshHealth() {
  const response = await fetch("/api/health");
  const data = await response.json();
  document.querySelector("#health").textContent =
    `ASR ${data.asr} · LLM ${data.llm} · TTS ${data.tts}`;
}

document.querySelector("#record").addEventListener("click", async (event) => {
  const button = event.currentTarget;
  if (recorder && recorder.state === "recording") {
    recorder.stop();
    return;
  }
  if (!navigator.mediaDevices?.getUserMedia) {
    button.textContent = "N/A";
    return;
  }
  const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  chunks = [];
  recorder = new MediaRecorder(stream);
  recorder.ondataavailable = (event) => chunks.push(event.data);
  recorder.onstop = async () => {
    button.classList.remove("recording");
    button.textContent = "Mic";
    stream.getTracks().forEach((track) => track.stop());
    const blob = new Blob(chunks, { type: "audio/webm" });
    const form = new FormData();
    form.append("file", blob, "recording.webm");
    const response = await fetch("/api/transcribe", { method: "POST", body: form });
    const data = await response.json();
    question.value = data.text || "";
  };
  recorder.start();
  button.classList.add("recording");
  button.textContent = "Stop";
});

refreshHealth();
