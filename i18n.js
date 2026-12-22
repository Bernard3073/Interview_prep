/* Site language (English / Traditional Chinese), shared by every page.

   - The choice is stored in localStorage; the EN / 中 toggle in the header reloads the
     page in the other language and returns to the section that was on screen.
   - Static text: put the Chinese next to the English in the HTML as data-zh="…"
     (or data-zh-title="…" for tooltips).
   - Text built in JS: I18N.t("English", "中文").
   - Translated content comes from curriculum-zh.js, problems-zh.js and the `zh` field
     of the generated *-data.js files. Anything untranslated falls back to English.   */
const I18N = (() => {
  const KEY = "rp_ui_lang";
  const ANCHOR_KEY = "rp_lang_anchor";
  const HEADINGS = "#lec-body h2[id], #lec-body h3[id]";

  let zh = localStorage.getItem(KEY) === "zh";
  // Data-structure pages use different heading ids per language ("zh-…" for Chinese),
  // so a link to one of their headings decides the language.
  if (location.hash && new URLSearchParams(location.search).get("c") === "ds") {
    zh = location.hash.startsWith("#zh-");
    localStorage.setItem(KEY, zh ? "zh" : "en");
  }

  const t = (en, zhText) => (zh ? zhText : en);

  document.documentElement.lang = t("en", "zh-Hant");
  if (zh) {
    document.querySelectorAll("[data-zh]").forEach((el) => { el.innerHTML = el.dataset.zh; });
    document.querySelectorAll("[data-zh-title]").forEach((el) => { el.title = el.dataset.zhTitle; });
  }

  // ---- toggle ----
  function switchTo(lang) {
    localStorage.setItem(KEY, lang);
    // Remember the heading being read, by id and by position (ids can differ per language).
    const hs = Array.from(document.querySelectorAll(HEADINGS));
    let i = -1;
    hs.forEach((h, k) => { if (h.getBoundingClientRect().top <= 90) i = k; });
    if (i >= 0) {
      sessionStorage.setItem(ANCHOR_KEY, JSON.stringify({ id: hs[i].id, i, n: hs.length }));
      history.scrollRestoration = "manual";
    }
    history.replaceState(null, "", location.pathname + location.search);   // drop the old #heading
    location.reload();
  }

  // Called by the reader pages once their content is in place. Returns true if it scrolled.
  function restorePosition() {
    const saved = sessionStorage.getItem(ANCHOR_KEY);
    sessionStorage.removeItem(ANCHOR_KEY);
    if (!saved) return false;
    const { id, i, n } = JSON.parse(saved);
    const hs = document.querySelectorAll(HEADINGS);
    const el = document.getElementById(id) || (hs.length === n ? hs[i] : null);
    setTimeout(() => {
      if (el) el.scrollIntoView();
      history.scrollRestoration = "auto";
    }, 50);
    return true;
  }

  const actions = document.querySelector(".header-actions");
  const box = document.createElement("div");
  box.className = "lang-toggle";
  box.setAttribute("role", "group");
  box.setAttribute("aria-label", "Language / 語言");
  [["en", "EN", "English"], ["zh", "中", "繁體中文"]].forEach(([lang, text, name]) => {
    const on = zh === (lang === "zh");
    const b = document.createElement("button");
    b.type = "button";
    b.className = "lang-btn" + (on ? " active" : "");
    b.textContent = text;
    b.title = name;
    b.lang = lang === "zh" ? "zh-Hant" : "en";
    b.setAttribute("aria-pressed", String(on));
    b.addEventListener("click", () => { if (!on) switchTo(lang); });
    box.appendChild(b);
  });
  actions.insertBefore(box, actions.firstChild);

  // Going back to a page kept in memory after switching language elsewhere: refresh it.
  window.addEventListener("pageshow", (e) => {
    if (e.persisted && (localStorage.getItem(KEY) === "zh") !== zh) location.reload();
  });

  // ---- translated content ----
  const terms = typeof TERMS_ZH !== "undefined" ? TERMS_ZH : {};
  const weeks = typeof CURRICULUM_ZH !== "undefined" ? CURRICULUM_ZH : {};
  const problems = typeof PROBLEMS_ZH !== "undefined" ? PROBLEMS_ZH : {};

  return {
    zh, t, restorePosition,
    week: (n) => t(`Week ${n}`, `第 ${n} 週`),
    // {title, goal} of a curriculum entry
    weekText: (w) => (zh && weeks[w.week]) || w,
    // difficulty or tag
    tag: (s) => (zh && s ? s.split(/\s*\/\s*/).map((x) => terms[x] || x).join(" / ") : s || ""),
    problemTitle: (id, en) => (zh && problems[id] ? problems[id][0] : en),
    // {title, statement, inputFormat, outputFormat} of a practice problem
    problem(p) {
      const z = zh && problems[p.id];
      if (!z) return p;
      return {
        title: z[0],
        statement: z[1].split("\n").map((s) => `<p>${s}</p>`).join(""),
        inputFormat: z[2], outputFormat: z[3],
      };
    },
  };
})();
