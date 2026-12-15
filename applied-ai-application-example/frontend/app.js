"use strict";

const API_BASE_URL = (window.APP_CONFIG && window.APP_CONFIG.apiBaseUrl) || "/api/v1";
// /health lives at the server root, outside the versioned API prefix.
const HEALTH_URL = new URL("/health", new URL(API_BASE_URL, window.location.href)).toString();

const form = document.getElementById("chat-form");
const input = document.getElementById("message");
const sendButton = document.getElementById("send");
const resetButton = document.getElementById("reset");
const streamToggle = document.getElementById("stream");
const messagesEl = document.getElementById("messages");
const statusEl = document.getElementById("status");

/** Conversation history sent to the backend as `messages`. */
let history = [];

function addMessage(role, text) {
  const empty = messagesEl.querySelector(".messages__empty");
  if (empty) empty.remove();

  const el = document.createElement("article");
  el.className = `message message--${role}`;
  el.textContent = text;
  messagesEl.appendChild(el);
  messagesEl.scrollTop = messagesEl.scrollHeight;
  return el;
}

function setBusy(busy) {
  sendButton.disabled = busy;
  input.disabled = busy;
  sendButton.textContent = busy ? "Thinking…" : "Send";
}

async function readError(response) {
  try {
    const body = await response.json();
    return body.error?.message || `Request failed with status ${response.status}`;
  } catch {
    return `Request failed with status ${response.status}`;
  }
}

async function sendMessage(message) {
  const response = await fetch(`${API_BASE_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, messages: history }),
  });
  if (!response.ok) throw new Error(await readError(response));
  const body = await response.json();
  return body.answer;
}

/**
 * Calls the SSE endpoint and reports each `data:` chunk through onChunk.
 * fetch() is used instead of EventSource because the endpoint is a POST.
 */
async function streamMessage(message, onChunk) {
  const response = await fetch(`${API_BASE_URL}/chat/stream`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Accept: "text/event-stream" },
    body: JSON.stringify({ message, messages: history }),
  });
  if (!response.ok) throw new Error(await readError(response));

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  for (;;) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true }).replace(/\r\n/g, "\n");

    // SSE events are separated by a blank line.
    let boundary;
    while ((boundary = buffer.indexOf("\n\n")) !== -1) {
      const rawEvent = buffer.slice(0, boundary);
      buffer = buffer.slice(boundary + 2);

      const data = rawEvent
        .split("\n")
        .filter((line) => line.startsWith("data:")) // skips ": ping" keep-alive comments
        .map((line) => line.slice(5).replace(/^ /, ""))
        .join("\n");
      if (data) onChunk(data);
    }
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = input.value.trim();
  if (!message) return;

  addMessage("user", message);
  input.value = "";
  setBusy(true);

  const assistantEl = addMessage("assistant", "");
  assistantEl.classList.add("message--pending");

  try {
    let answer = "";
    if (streamToggle.checked) {
      await streamMessage(message, (chunk) => {
        answer += chunk;
        assistantEl.textContent = answer;
        messagesEl.scrollTop = messagesEl.scrollHeight;
      });
    } else {
      answer = await sendMessage(message);
      assistantEl.textContent = answer;
    }
    history.push({ role: "user", content: message }, { role: "assistant", content: answer });
  } catch (error) {
    assistantEl.classList.add("message--error");
    assistantEl.textContent = error.message;
  } finally {
    assistantEl.classList.remove("message--pending");
    setBusy(false);
    input.focus();
  }
});

input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    form.requestSubmit();
  }
});

resetButton.addEventListener("click", () => {
  history = [];
  messagesEl.innerHTML = '<p class="messages__empty">Ask something to start the conversation.</p>';
  input.focus();
});

async function checkHealth() {
  try {
    const response = await fetch(HEALTH_URL);
    if (!response.ok) throw new Error();
    const body = await response.json();
    statusEl.textContent = `${body.environment} · online`;
    statusEl.className = "status status--ok";
  } catch {
    statusEl.textContent = "backend offline";
    statusEl.className = "status status--down";
  }
}

checkHealth();
