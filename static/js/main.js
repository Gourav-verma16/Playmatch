"use strict";

const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];

async function api(url, { method = "GET", body } = {}) {
  const headers = { "X-CSRF-Token": $('meta[name="csrf-token"]').content };
  if (body !== undefined) headers["Content-Type"] = "application/json";
  let response;
  try {
    response = await fetch(url, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch {
    throw new Error("Cannot reach the server. Is the Flask app running?");
  }
  const payload = await response.json().catch(() => null);
  if (!response.ok || !payload?.ok) {
    throw new Error(payload?.error || "The request failed.");
  }
  return payload.data;
}

function showError(element, message) {
  element.textContent = message || "";
  element.hidden = !message;
}

// Theme: stored in localStorage, applied to <html data-theme>.
const root = document.documentElement;
try {
  const saved = localStorage.getItem("playmatch:theme");
  if (saved) root.dataset.theme = saved;
} catch { /* theme just stays dark */ }
$("#theme-toggle")?.addEventListener("click", () => {
  root.dataset.theme = root.dataset.theme === "light" ? "dark" : "light";
  try { localStorage.setItem("playmatch:theme", root.dataset.theme); } catch { /* ignore */ }
});

$(".sidebar [aria-current]")?.scrollIntoView({ block: "nearest", inline: "center" });

for (const time of $$("time[datetime]")) {
  time.textContent = new Date(time.dateTime).toLocaleString([], {
    dateStyle: "medium",
    timeStyle: "short",
  });
}
