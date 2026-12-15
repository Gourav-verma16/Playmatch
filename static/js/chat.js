"use strict";

const panel = document.getElementById("chat-panel");
if (panel) {
  const log = panel.querySelector("[data-log]");
  const error = panel.querySelector("[data-error]");
  const form = panel.querySelector("[data-form]");
  const input = panel.querySelector("#message");
  const listUrl = panel.dataset.listUrl;
  const sendUrl = panel.dataset.sendUrl;

  function render(messages) {
    log.replaceChildren();
    for (const message of messages) {
      const p = document.createElement("p");
      const strong = document.createElement("strong");
      strong.textContent = message.sender + ": ";
      p.append(strong, document.createTextNode(message.content));
      log.append(p);
    }
    log.scrollTop = log.scrollHeight;
  }

  async function refresh() {
    try {
      const data = await api(listUrl);
      render(data.messages);
    } catch (err) {
      showError(error, err.message);
    }
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const content = input.value.trim();
    if (!content) return;
    try {
      await api(sendUrl, { method: "POST", body: { content } });
      input.value = "";
      showError(error, "");
      await refresh();
    } catch (err) {
      showError(error, err.message);
    }
  });

  setInterval(refresh, 3000);
}
