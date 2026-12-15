"use strict";

// Live-refresh the discovery results as filters change, using the same
// /api/players endpoint the server-rendered page uses.
const results = document.getElementById("results");
const form = document.querySelector("form.filters");
if (results && form) {
  const error = document.querySelector("[data-error]");
  form.addEventListener("change", async () => {
    const params = new URLSearchParams(new FormData(form));
    try {
      const data = await api("/api/players?" + params.toString());
      if (!data.players.length) {
        results.innerHTML = "";
        const p = document.createElement("p");
        p.className = "empty";
        p.textContent = "No players match those filters. Try clearing a filter.";
        results.append(p);
        return;
      }
      results.innerHTML = "";
      const grid = document.createElement("div");
      grid.className = "grid";
      for (const player of data.players) {
        const profile = player.profile;
        const card = document.createElement("article");
        card.className = "card player-card";
        const body = document.createElement("div");
        body.className = "card-body";
        const h3 = document.createElement("h3");
        const link = document.createElement("a");
        link.href = "/players/" + player.id;
        link.textContent = profile.name;
        h3.append(link);
        const meta = document.createElement("p");
        meta.className = "muted";
        meta.textContent = profile.city + " · " + profile.skill_level + " · " + profile.preferred_time;
        const score = document.createElement("p");
        score.className = "score";
        score.textContent = "Compatibility " + player.score + "%";
        body.append(h3, meta, score);
        card.append(body);
        grid.append(card);
      }
      results.append(grid);
    } catch (err) {
      showError(error, err.message);
    }
  });
}
