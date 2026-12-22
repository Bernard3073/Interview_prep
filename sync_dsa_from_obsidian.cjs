/* Sync the Obsidian "C++ DSA Course" notes into the site's data-structure deep-dive pages.

     Obsidian vault (source of truth)          ->  this repo
     <vault>/C++ DSA Course/NN-*.md             ->  study-materials/data-structure-topics/NN-*.md
     <vault>/C++ DSA Course/C++ DSA Course - Index.md -> study-materials/data-structure-topics/00-course-index.md
     <vault>/C++ DSA Course/images/*            ->  study-materials/images/*

   What changes on the way:
     - Obsidian [[wikilinks]] become site links: course chapters -> topic.html?c=ds&t=…,
       LeetCode notes -> topic.html?t=… (pattern pages), other vault notes -> plain text.
     - The EN / 中 toggle markup is dropped; the <div class="lang-en"> / <div class="lang-zh">
       sections are kept, and build_ds_topics.cjs renders each as its own language.
     - Frontmatter gains num / label_en / label_zh for the sidebar.

   Then it runs build_ds_topics.cjs (-> ds-topics-data.js) and build_lectures.cjs (the Week 1
   lecture lists the chapters).

   Run:  node sync_dsa_from_obsidian.cjs [path/to/"C++ DSA Course"]
   Default source: ~/Documents/notebook/C++ DSA Course  (or set DSA_VAULT_DIR)            */
const fs = require("fs");
const path = require("path");
const os = require("os");
const { execFileSync } = require("child_process");

const SRC = process.argv[2] || process.env.DSA_VAULT_DIR ||
  path.join(os.homedir(), "Documents", "notebook", "C++ DSA Course");
const OUT = path.join(__dirname, "study-materials", "data-structure-topics");
const IMG_OUT = path.join(__dirname, "study-materials", "images");
const LC_DIR = path.join(__dirname, "study-materials", "leetcode-topics");
const INDEX_NAME = "C++ DSA Course - Index";

if (!fs.existsSync(SRC)) { console.error(`source not found: ${SRC}`); process.exit(1); }

// ---------- collect notes ----------
const chapterFiles = fs.readdirSync(SRC).filter(f => /^\d\d-.*\.md$/.test(f)).sort();
const notes = [];                                    // { name, slug, num, file, raw }
notes.push({ name: INDEX_NAME, slug: "course-index", num: "★", out: "00-course-index.md",
             raw: fs.readFileSync(path.join(SRC, INDEX_NAME + ".md"), "utf8") });
for (const f of chapterFiles) {
  const name = f.replace(/\.md$/, "");
  notes.push({ name, slug: name.replace(/^\d\d-/, ""), num: name.slice(0, 2), out: f,
               raw: fs.readFileSync(path.join(SRC, f), "utf8") });
}
const byName = Object.fromEntries(notes.map(n => [n.name, n]));
const lcNames = fs.existsSync(LC_DIR)
  ? fs.readdirSync(LC_DIR).filter(f => /^\d\d-.*\.md$/.test(f)).map(f => f.replace(/\.md$/, ""))
  : [];
// "# Heap / Top-K — common interview questions" -> "Heap / Top-K"
const lcTitle = Object.fromEntries(lcNames.map(n => {
  const h1 = fs.readFileSync(path.join(LC_DIR, n + ".md"), "utf8").split("\n").find(l => /^# /.test(l)) || n;
  return [n, h1.replace(/^#\s+/, "").replace(/\s*—.*$/, "").trim()];
}));

// ---------- helpers shared with the build scripts ----------
const isCJK = s => /[㐀-鿿＀-￯]/.test(s);
// Same id scheme as build_ds_topics.cjs (unicode-aware; zh headings get a "zh-" prefix).
const dsSlug = (txt, zh) => (zh ? "zh-" : "") +
  txt.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, "-").replace(/^-|-$/g, "");
// Same id scheme as build_topics.cjs (ASCII only) for the LeetCode pattern pages.
const lcSlug = txt => txt.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");

function splitLang(body) {
  const en = body.indexOf('<div class="lang-en">'), zh = body.indexOf('<div class="lang-zh">');
  if (en < 0 || zh < 0) return { en: body, zh: null };
  const strip = s => s.replace(/\n<\/div>\s*$/, "\n");
  return { en: strip(body.slice(en + 21, zh).trimEnd()), zh: strip(body.slice(zh + 21).trimEnd()) };
}
function frontmatter(raw) {
  const m = raw.match(/^---\n([\s\S]*?)\n---\n/);
  const meta = {};
  if (m) for (const ln of m[1].split("\n")) {
    const kv = ln.match(/^(\w+):\s*(.*)$/);
    if (kv) meta[kv[1]] = kv[2].replace(/^"|"$/g, "");
  }
  return { meta, body: m ? raw.slice(m[0].length) : raw };
}
// "# 14 — Binary tree & BST (P95–P118)" -> "Binary tree & BST"
function labelFrom(part) {
  const h1 = (part || "").split("\n").find(l => /^# /.test(l)) || "";
  return h1.replace(/^#\s+/, "").replace(/^\d\d\s*—\s*/, "")
    .replace(/\s*[（(]P\d+[–-]P?\d+[)）]\s*$/, "").replace(/\s*[（(](supplementary|補充章節)[)）]\s*$/, "").trim();
}

for (const n of notes) {
  const { meta, body } = frontmatter(n.raw);
  n.meta = meta; n.body = body;
  const parts = splitLang(body);
  n.label_en = n.name === INDEX_NAME ? "Course overview & cheat sheets" : labelFrom(parts.en);
  n.label_zh = n.name === INDEX_NAME ? "課程總覽與速查表" : (labelFrom(parts.zh) || n.label_en);
}

// ---------- wikilinks ----------
function rewriteLinks(text, lang) {
  return text.replace(/(!?)\[\[([^\]]+?)\]\]/g, (all, bang, inner) => {
    if (bang) return all;                                         // no ![[embeds]] in these notes
    const [targetPart, ...aliasParts] = inner.split(/\\?\|/);
    const alias = aliasParts.join("|").trim();
    let [target, heading] = targetPart.split("#");
    target = target.trim(); heading = heading ? heading.trim() : "";
    if (/^-?\d+\s*,/.test(inner)) return all;                     // e.g. [[-2,2]] in example text

    let url = null, text_ = alias;
    if (!target) {                                                 // [[#Heading]] in this note
      url = "#" + dsSlug(heading, isCJK(heading));
      text_ = text_ || heading;
    } else if (byName[target]) {
      const t = byName[target];
      url = `topic.html?c=ds&t=${t.slug}` + (heading ? "#" + dsSlug(heading, isCJK(heading)) : "");
      text_ = text_ || (heading || (t.num !== "★" ? `${t.num} ` : "") + (lang === "zh" ? t.label_zh : t.label_en));
    } else if (lcNames.includes(target)) {
      url = `topic.html?t=${target.replace(/^\d\d-/, "")}` + (heading ? "#" + lcSlug(heading) : "");
      text_ = text_ || heading || `${lcTitle[target]} (LeetCode)`;
    } else if (target === "LeetCode - Index") {
      url = "lecture.html?week=2";
      text_ = text_ || (lang === "zh" ? "LeetCode 解題模式" : "LeetCode patterns");
    } else {
      return alias || (heading ? `${target} › ${heading}` : target);   // not on the site
    }
    return `[${text_}](${url})`;
  });
}

// ---------- write chapters ----------
fs.mkdirSync(OUT, { recursive: true });
for (const f of fs.readdirSync(OUT)) if (/\.md$/.test(f)) fs.unlinkSync(path.join(OUT, f));
for (const n of notes) {
  const parts = splitLang(n.body);
  let md = "---\n" +
    `title: "${(n.meta.title || n.label_en).replace(/"/g, "'")}"\n` +
    `num: "${n.num}"\n` +
    `label_en: "${n.label_en.replace(/"/g, "'")}"\n` +
    `label_zh: "${n.label_zh.replace(/"/g, "'")}"\n` +
    (n.meta.episodes ? `episodes: "${n.meta.episodes}"\n` : "") +
    `source: "Obsidian: C++ DSA Course/${n.name}.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"\n` +
    "---\n\n";
  md += '<div class="lang-en">\n\n' + rewriteLinks(parts.en, "en").trim() + "\n\n</div>\n";
  if (parts.zh) md += '\n<div class="lang-zh">\n\n' + rewriteLinks(parts.zh, "zh").trim() + "\n\n</div>\n";
  fs.writeFileSync(path.join(OUT, n.out), md);
}
console.log(`synced ${notes.length} notes -> ${path.relative(__dirname, OUT)}`);

// ---------- images ----------
const imgSrc = path.join(SRC, "images");
let copied = 0;
if (fs.existsSync(imgSrc)) for (const f of fs.readdirSync(imgSrc)) {
  if (!/\.(svg|png|gif|jpe?g|webp)$/i.test(f)) continue;
  fs.copyFileSync(path.join(imgSrc, f), path.join(IMG_OUT, f)); copied++;
}
console.log(`copied ${copied} images -> ${path.relative(__dirname, IMG_OUT)}`);

// ---------- Week 1 lecture: chapter table ----------
const W1 = path.join(__dirname, "study-materials", "01-data-structures.md");
const rows = notes.map(n =>
  `| [${n.num === "★" ? "" : n.num + " · "}${n.label_en}](topic.html?c=ds&t=${n.slug}) | ${n.label_zh} | ${n.meta.episodes || ""} |`).join("\n");
fs.writeFileSync(W1, `# Week 1 — Core Data Structures

## Deep-dive subpages

The data-structure pages are the **C++ DSA Course** notes, synced from Obsidian. They follow the
chapter order of the Bilibili course
[C++全套数据结构算法](https://www.bilibili.com/video/BV1FT421k7LL/): concepts, complexity, diagrams and
tested C++ implementations, in English and 中文 (switch with the **EN / 中** button on each page).
Chapters 27–28 are supplementary. Interview problems for each topic are on the
[Week 2 pattern pages](lecture.html?week=2).

| Chapter | 中文 | Episodes |
|---|---|---|
${rows}
`);
console.log("rewrote study-materials/01-data-structures.md");

// The Traditional Chinese Week 1 page: only its table rows are generated, the prose is hand-written.
const W1_ZH = path.join(__dirname, "study-materials", "zh", "01-data-structures.md");
const rowsZh = notes.map(n =>
  `| [${n.num === "★" ? "" : n.num + " · "}${n.label_zh}](topic.html?c=ds&t=${n.slug}) | ` +
  `${(n.meta.episodes || "").replace("supplementary (not in the video course)", "補充（影片課程未收錄）")} |`).join("\n");
fs.writeFileSync(W1_ZH, fs.readFileSync(W1_ZH, "utf8").replace(/(\|---\|---\|\n)[\s\S]*$/, (_, head) => head + rowsZh + "\n"));
console.log("updated study-materials/zh/01-data-structures.md");

execFileSync("node", [path.join(__dirname, "build_ds_topics.cjs")], { stdio: "inherit" });
execFileSync("node", [path.join(__dirname, "build_lectures.cjs")], { stdio: "inherit" });
