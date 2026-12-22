/* Tracker logic: renders the curriculum as a list of links to the lecture
   notes, and shows per-week progress from problems solved in the in-site
   practice page (localStorage). */
(function () {
  const STORE_KEY = "rp_prep_progress_v1";
  const SOLVED_KEY = "rp_prep_solved";
  const THEME_KEY = "rp_prep_theme";
  const { t } = I18N;
  const weeksEl = document.getElementById("weeks");

  // Problems solved in the in-site practice page.
  function solvedSet() {
    try { return JSON.parse(localStorage.getItem(SOLVED_KEY)) || {}; }
    catch { return {}; }
  }

  // Every in-site problem for a week (LeetCode + robotics tasks).
  function weekProblems(w) {
    return [].concat(w.leetcode || [], w.robotics || []).filter((p) => p.pid);
  }

  function render() {
    weeksEl.innerHTML = "";
    CURRICULUM.forEach((w) => {
      const text = I18N.weekText(w);
      const card = document.createElement("a");
      card.className = "week-card";
      card.href = w.lecture;
      card.dataset.week = w.week;

      const nProblems = weekProblems(w).length;
      const nTopics = (w.topics || []).length;
      const meta = [
        nTopics ? t(`${nTopics} topic${nTopics === 1 ? "" : "s"}`, `${nTopics} 個主題`) : "",
        nProblems ? t(`${nProblems} problem${nProblems === 1 ? "" : "s"}`, `${nProblems} 題`) : "",
      ].filter(Boolean).join(" · ");

      const head = document.createElement("div");
      head.className = "week-head";
      head.innerHTML = `
        <span class="week-num">${I18N.week(w.week)}</span>
        <div style="flex:1">
          <h2>${text.title}</h2>
          <p class="week-goal">${text.goal}</p>
          ${meta ? `<p class="week-meta">${meta}</p>` : ""}
        </div>
        <span class="week-pct" data-pct>0%</span>
        <span class="go-arrow">→</span>`;

      const mini = document.createElement("div");
      mini.className = "week-mini-track";
      mini.innerHTML = `<div class="week-mini-fill" data-minifill></div>`;

      card.append(head, mini);
      weeksEl.appendChild(card);
    });
  }

  function update() {
    const solved = solvedSet();
    let total = 0, done = 0, weeksComplete = 0;
    CURRICULUM.forEach((w) => {
      const probs = weekProblems(w);
      const wd = probs.filter((p) => solved[p.pid]).length;
      total += probs.length; done += wd;
      if (probs.length > 0 && wd === probs.length) weeksComplete++;
      const card = weeksEl.querySelector(`.week-card[data-week="${w.week}"]`);
      if (card) {
        // Weeks with no in-site problems have nothing to track — show "—".
        const pct = probs.length ? Math.round((wd / probs.length) * 100) : 0;
        card.querySelector("[data-pct]").textContent = probs.length ? pct + "%" : "—";
        card.querySelector("[data-minifill]").style.width = pct + "%";
      }
    });
    const pct = total ? Math.round((done / total) * 100) : 0;
    document.getElementById("overall-pct").textContent = pct + "%";
    document.getElementById("overall-fill").style.width = pct + "%";
    document.getElementById("done-count").textContent = done;
    document.getElementById("total-count").textContent = total;
    document.getElementById("streak").textContent = weeksComplete;
  }

  // Theme
  function applyTheme(t) {
    document.documentElement.setAttribute("data-theme", t);
    document.getElementById("theme-btn").textContent = t === "light" ? "☀️" : "🌙";
    localStorage.setItem(THEME_KEY, t);
  }
  document.getElementById("theme-btn").addEventListener("click", () => {
    const cur = document.documentElement.getAttribute("data-theme") === "light" ? "dark" : "light";
    applyTheme(cur);
  });
  document.getElementById("reset-btn").addEventListener("click", () => {
    if (confirm(t(
      "Reset ALL progress? This clears which problems are marked solved (your saved code is kept). This cannot be undone.",
      "要重設所有進度嗎？這會清除已解出的標記（保留你儲存的程式碼），而且無法復原。"))) {
      localStorage.removeItem(STORE_KEY);
      localStorage.removeItem(SOLVED_KEY);
      update();
    }
  });

  applyTheme(localStorage.getItem(THEME_KEY) || "dark");
  render();
  update();

  // Refresh counts when returning from the practice page (bfcache included).
  window.addEventListener("pageshow", update);
})();
