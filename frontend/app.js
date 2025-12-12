// frontend/app.js

const startBtn = document.getElementById("startBtn");
const stopBtn = document.getElementById("stopBtn");
const sendBtn = document.getElementById("sendBtn");
const textInput = document.getElementById("textInput");

const youEl = document.getElementById("you");
const agentEl = document.getElementById("agent");

// Use 127.0.0.1 to avoid some localhost quirks
const API_URL = "http://127.0.0.1:9000/voice/chat";

function getSessionId() {
  let sid = localStorage.getItem("voice_agent_session_id");
  if (!sid) {
    // crypto.randomUUID() is supported in modern Chrome/Edge
    sid = "sess_" + crypto.randomUUID();
    localStorage.setItem("voice_agent_session_id", sid);
  }
  return sid;
}

const SESSION_ID = getSessionId();

// Optional: show session id in console for debugging
console.log("SESSION_ID:", SESSION_ID);

function speak(text) {
  const clean = String(text || "").replace(/\*\*/g, ""); // if backend sends markdown **bold**
  const u = new SpeechSynthesisUtterance(clean);
  window.speechSynthesis.cancel();
  window.speechSynthesis.speak(u);
}

async function sendToAgent(text) {
  const userText = String(text || "").trim();
  if (!userText) return;

  youEl.textContent = userText;
  agentEl.textContent = "Thinking...";

  try {
    const res = await fetch(API_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        user_text: userText,
        session_id: SESSION_ID,
      }),
    });

    // Handle non-200 responses cleanly
    if (!res.ok) {
      const errText = await res.text();
      agentEl.textContent = `API error (${res.status}): ${errText}`;
      return;
    }

    const data = await res.json();
    agentEl.textContent = data.reply_text || "(no reply)";
    speak(data.reply_text || "");
  } catch (err) {
    agentEl.textContent = "Network error: " + (err?.message || String(err));
  }
}

sendBtn.onclick = () => {
  sendToAgent(textInput.value);
};

// ---- Browser STT (SpeechRecognition) ----
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

if (!SpeechRecognition) {
  agentEl.textContent = "SpeechRecognition not supported. Use Chrome/Edge.";
}

let rec = null;

startBtn.onclick = () => {
  if (!SpeechRecognition) return;

  rec = new SpeechRecognition();
  rec.lang = "en-US";
  rec.interimResults = false;
  rec.continuous = false;

  rec.onresult = (event) => {
    const text = event?.results?.[0]?.[0]?.transcript || "";
    sendToAgent(text);
  };

  rec.onerror = (e) => {
    agentEl.textContent = "STT error: " + (e?.error || "unknown");
  };

  rec.onend = () => {
    startBtn.disabled = false;
    stopBtn.disabled = true;
  };

  startBtn.disabled = true;
  stopBtn.disabled = false;
  agentEl.textContent = "Listening...";
  rec.start();
};

stopBtn.onclick = () => {
  if (rec) rec.stop();
};
