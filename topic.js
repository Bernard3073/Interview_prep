/* Topic deep-dive reader: renders one pattern subpage from topics-data.js (or a
   data-structure chapter from ds-topics-data.js), builds the sidebar, an auto TOC,
   prev/next, and wires the Python/C++ solution tabs (a shared preference switches
   every solution at once). Entries with a `zh` field are shown in the site language. */
(function () {
  const { t } = I18N;
  const THEME_KEY = "rp_prep_theme";
  const LANG_KEY = "rp_topic_lang";
  const params = new URLSearchParams(location.search);

  // Two subpage collections share this reader, chosen by ?c=. Default is the
  // LeetCode patterns so existing topic.html?t=… links keep working unchanged.
  const COLLECTIONS = {
    patterns: {
      data: typeof TOPICS !== "undefined" ? TOPICS : [],
      noun: t("Pattern", "解題模式"), plural: t("Patterns", "解題模式"),
      back: "lecture.html?week=2", backLabel: t("← Back to Week 2 patterns", "← 回到第 2 週解題模式"),
    },
    ds: {
      data: typeof DS_TOPICS !== "undefined" ? DS_TOPICS : [],
      noun: t("Data structure", "資料結構"), plural: t("Data Structures", "資料結構與演算法"),
      back: "lecture.html?week=1", backLabel: t("← Back to Week 1 data structures", "← 回到第 1 週資料結構"),
    },
  };
  const cname = COLLECTIONS[params.get("c")] ? params.get("c") : "patterns";
  const coll = COLLECTIONS[cname];
  const LIST = coll.data;
  const qc = cname === "patterns" ? "" : "c=" + cname + "&";   // query prefix that keeps ?c
  const href = (s) => `topic.html?${qc}t=${s}`;

  const slugs = LIST.map((t) => t.slug);
  let slug = params.get("t");
  if (!slugs.includes(slug)) slug = slugs[0];
  const idx = slugs.indexOf(slug);
  const topic = LIST[idx];

  // ---- theme (shared with tracker/lecture) ----
  function applyTheme(t) {
    document.documentElement.setAttribute("data-theme", t);
    document.getElementById("theme-btn").textContent = t === "light" ? "☀️" : "🌙";
    localStorage.setItem(THEME_KEY, t);
  }
  document.getElementById("theme-btn").addEventListener("click", () => {
    const cur = document.documentElement.getAttribute("data-theme") === "light" ? "dark" : "light";
    applyTheme(cur);
  });
  applyTheme(localStorage.getItem(THEME_KEY) || "dark");

  // ---- collection-specific chrome (sidebar title, header, back-link) ----
  const deepDive = t(" Deep-Dive", "深入解說");
  const sideTitle = document.querySelector(".lec-sidebar .sidebar-title");
  if (sideTitle) sideTitle.textContent = coll.plural;
  const brandH1 = document.querySelector(".brand h1");
  if (brandH1) brandH1.textContent = `${coll.noun}${deepDive}`;
  const backLink = document.querySelector(".subtitle .back-link");
  if (backLink) { backLink.href = coll.back; backLink.textContent = coll.backLabel; }

  const view = (x) => (I18N.zh && x.zh) || x;              // fields for the current language
  const labelOf = (x) => view(x).label || x.label || view(x).title.replace(/\s*—.*$/, "");   // drop "— common …" tail
  const numOf = (x, i) => x.num || String(i + 1);

  const nav = document.getElementById("topic-nav");
  const tocNav = document.getElementById("toc-nav");
  const tocAside = document.querySelector(".lec-toc");
  function closeTocMobile() { tocAside.classList.remove("open"); }
  let headings = [], tocLinks = [];

  // ---- VS Code-style code blocks (window chrome + Dark+ syntax highlighting) ----
  function styleCodeBlocks() {
    const pseudo = t("pseudocode", "虛擬碼");
    const LABELS = {
      python: "Python", py: "Python",
      cpp: "C++", "c++": "C++", cc: "C++", cxx: "C++", c: "C",
      text: pseudo, plaintext: pseudo, pseudocode: pseudo,
      bash: "bash", sh: "shell", js: "JavaScript", javascript: "JavaScript",
    };
    const HL = { python: "python", py: "python", cpp: "cpp", "c++": "cpp", cc: "cpp", cxx: "cpp" };
    document.querySelectorAll("#lec-body pre.lec-pre").forEach((pre) => {
      const lang = (pre.getAttribute("data-lang") || "").toLowerCase();
      const code = pre.querySelector("code");
      const raw = code ? code.textContent : "";
      if (HL[lang] && code && window.highlightCode) {
        code.innerHTML = window.highlightCode(raw, HL[lang]);
      }
      const win = document.createElement("div");
      win.className = "code-window";
      const bar = document.createElement("div");
      bar.className = "code-titlebar";
      bar.innerHTML =
        `<span class="code-dots"><i></i><i></i><i></i></span>` +
        `<span class="code-lang">${LABELS[lang] || lang || t("code", "程式碼")}</span>` +
        `<button class="code-copy" type="button" title="${t("Copy code", "複製程式碼")}">${t("Copy", "複製")}</button>`;
      pre.parentNode.insertBefore(win, pre);
      win.appendChild(bar);
      win.appendChild(pre);
      bar.querySelector(".code-copy").addEventListener("click", (e) => {
        const btn = e.currentTarget;
        if (!navigator.clipboard) return;
        navigator.clipboard.writeText(raw).then(() => {
          btn.textContent = t("Copied ✓", "已複製 ✓");
          setTimeout(() => { btn.textContent = t("Copy", "複製"); }, 1200);
        });
      });
    });
  }

  // ---- Python / C++ solution tabs (shared preference switches all at once) ----
  function wireSolutionTabs() {
    const sols = Array.from(document.querySelectorAll("#lec-body .sol"));
    if (!sols.length) return;
    let lang = localStorage.getItem(LANG_KEY) || "python";

    function show(l) {
      lang = l;
      localStorage.setItem(LANG_KEY, l);
      sols.forEach((sol) => {
        // fall back to whatever pane exists if a solution lacks one language
        const has = Array.from(sol.querySelectorAll(".sol-pane")).some(
          (p) => p.getAttribute("data-lang") === l
        );
        const target = has ? l : sol.querySelector(".sol-pane").getAttribute("data-lang");
        sol.querySelectorAll(".sol-tab").forEach((b) =>
          b.classList.toggle("active", b.dataset.lang === target)
        );
        sol.querySelectorAll(".sol-pane").forEach((p) =>
          (p.hidden = p.getAttribute("data-lang") !== target)
        );
      });
    }

    sols.forEach((sol) => {
      sol.querySelectorAll(".sol-tab").forEach((btn) => {
        btn.addEventListener("click", () => show(btn.dataset.lang));
      });
    });
    show(lang);
  }

  // ---- scroll spy ----
  function onScroll() {
    let cur = 0;
    for (let k = 0; k < headings.length; k++) {
      if (headings[k].getBoundingClientRect().top - 90 <= 0) cur = k;
    }
    tocLinks.forEach((l, k) => l.classList.toggle("active", k === cur));
  }
  document.addEventListener("scroll", onScroll, { passive: true });

  // ---- page content ----
  const v = view(topic);

  // left sidebar: all entries in this collection
  LIST.forEach((x, i) => {
    const a = document.createElement("a");
    a.className = "lec-nav-item" + (x.slug === slug ? " active" : "");
    a.href = href(x.slug);
    a.innerHTML = `<span class="lec-nav-num">${numOf(x, i)}</span><span>${labelOf(x)}</span>`;
    nav.appendChild(a);
  });

  // main content
  const label = labelOf(topic);
  document.title = `${label} — ${coll.noun}${deepDive}`;
  document.getElementById("lec-title").innerHTML =
    `<span class="lec-week-badge">${topic.num && topic.num !== "★" ? coll.noun + " " + topic.num : coll.noun}</span>${label}`;
  document.getElementById("lec-body").innerHTML = v.html;
  styleCodeBlocks();
  wireSolutionTabs();
  Viz.mount(document.getElementById("lec-body"), t);

  // right TOC
  (v.toc || []).forEach((h) => {
    const a = document.createElement("a");
    a.className = "toc-item lvl" + h.level;
    a.href = "#" + h.id;
    a.textContent = h.txt.replace(/^\d+\.\s*/, "").replace(/`/g, "");
    a.addEventListener("click", (e) => {
      e.preventDefault();
      const el = document.getElementById(h.id);
      if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
      history.replaceState(null, "", "#" + h.id);
      closeTocMobile();
    });
    tocNav.appendChild(a);
  });
  headings = (v.toc || []).map((t) => document.getElementById(t.id)).filter(Boolean);
  tocLinks = Array.from(tocNav.querySelectorAll(".toc-item"));
  onScroll();

  // prev / next
  const prev = document.getElementById("lec-prev");
  const next = document.getElementById("lec-next");
  if (idx > 0) {
    const p = LIST[idx - 1];
    prev.href = href(p.slug);
    prev.innerHTML = `← ${labelOf(p)}`;
  } else { prev.classList.add("disabled"); prev.textContent = ""; prev.removeAttribute("href"); }
  if (idx < LIST.length - 1) {
    const n = LIST[idx + 1];
    next.href = href(n.slug);
    next.innerHTML = `${labelOf(n)} →`;
  } else { next.classList.add("disabled"); next.textContent = ""; next.removeAttribute("href"); }

  // ---- mobile TOC toggle ----
  document.getElementById("toc-fab").addEventListener("click", () => {
    tocAside.classList.toggle("open");
  });

  // return to the same section after a language switch, else jump to the hash if present
  if (!I18N.restorePosition() && location.hash) {
    const el = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (el) setTimeout(() => el.scrollIntoView(), 50);
  }
})();
