/* Checks that the Traditional Chinese version of the site is complete.
   Run: node check_i18n.cjs   (exit code 1 if anything is missing or inconsistent)

   Covers problems-zh.js, curriculum-zh.js, the zh pages inside the generated
   *-data.js files, and links from zh pages to headings of other lectures. */
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const load = (file, name) =>
  vm.runInNewContext(fs.readFileSync(path.join(__dirname, file), "utf8") + `\n;${name}`, {});

const CURRICULUM = load("curriculum.js", "CURRICULUM");
const { weeks, terms } = load("curriculum-zh.js", "({ weeks: CURRICULUM_ZH, terms: TERMS_ZH })");
const PROBLEMS = load("problems.js", "PROBLEMS");
const PROBLEMS_ZH = load("problems-zh.js", "PROBLEMS_ZH");
const LECTURES = load("lectures-data.js", "LECTURES");
const TOPICS = load("topics-data.js", "TOPICS");
const DS_TOPICS = load("ds-topics-data.js", "DS_TOPICS");

const errors = [];
const need = (ok, msg) => { if (!ok) errors.push(msg); };

// ---- practice problems ----
const codes = (s) => (s.match(/<code>.*?<\/code>/gs) || []).sort().join();
for (const p of PROBLEMS) {
  const z = PROBLEMS_ZH[p.id];
  need(z && z.length === 4 && z.every(Boolean), `problem ${p.id}: no complete translation`);
  if (z) need(codes(z[1]) === codes(p.statement), `problem ${p.id}: code in the statement differs from the English`);
}
for (const id of Object.keys(PROBLEMS_ZH))
  need(PROBLEMS.some((p) => p.id === id), `problems-zh.js: unknown problem "${id}"`);

// ---- curriculum and tags ----
const tags = new Set(PROBLEMS.flatMap((p) => [p.pattern, p.diff]));
for (const w of CURRICULUM) {
  need(weeks[w.week]?.title && weeks[w.week]?.goal, `curriculum-zh.js: week ${w.week} is not translated`);
  for (const p of [...(w.leetcode || []), ...(w.robotics || [])]) tags.add(p.tag).add(p.diff);
}
for (const tag of tags)
  for (const word of (tag || "").split(/\s*\/\s*/))   // same split as I18N.tag
    need(!word || terms[word] || /^(?:[A-Z*]+|Kadane|Dijkstra)$/.test(word), `curriculum-zh.js: tag word "${word}" is not translated`);

// ---- lectures and topic pages ----
const count = (s, re) => (s.match(re) || []).length;
function page(name, en, sameIds) {
  if (!en.zh) return errors.push(`${name}: no zh page`);
  need(en.zh.title && en.zh.html, `${name}: zh page is empty`);
  if (!sameIds) return;
  need(en.zh.toc.map((h) => h.id).join() === en.toc.map((h) => h.id).join(), `${name}: heading ids differ`);
  for (const [what, re] of [["code blocks", /<pre/g], ["questions", /<details/g], ["images", /<img/g], ["table rows", /<tr>/g], ["list items", /<li>/g]])
    need(count(en.html, re) === count(en.zh.html, re), `${name}: number of ${what} differs from the English`);
  for (const [, week, id] of en.zh.html.matchAll(/href="lecture\.html\?week=(\d+)(?:#([^"]+))?"/g)) {
    need(LECTURES[week], `${name}: link to missing week ${week}`);
    if (id) need(LECTURES[week]?.html.includes(`id="${id}"`), `${name}: link to missing heading #${id} in week ${week}`);
  }
}
for (const w of CURRICULUM) page(`week ${w.week}`, LECTURES[w.week], true);
for (const t of TOPICS) page(`pattern ${t.slug}`, t, true);
for (const t of DS_TOPICS) page(`data structure ${t.slug}`, t, false);

if (errors.length) {
  console.error(errors.map((e) => "✗ " + e).join("\n"));
  process.exit(1);
}
console.log(`OK: zh complete for ${PROBLEMS.length} problems, ${CURRICULUM.length} weeks, ` +
            `${TOPICS.length} pattern pages, ${DS_TOPICS.length} data-structure pages`);
