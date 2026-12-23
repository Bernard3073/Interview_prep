/* Checks the step-by-step diagrams of the pattern pages.   Run: node check_viz.cjs
   - each one is run in both languages and must return the answer it promises (`expect`)
   - drawings contain no undefined / NaN, captions are in the right language
   - every ":::viz id" exists, every diagram is used, and zh pages use the same ones */
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const read = (f) => fs.readFileSync(path.join(__dirname, f), "utf8");
const { Viz, PATTERN_VIZ } = vm.runInNewContext(read("viz.js") + "\n" + read("pattern-viz.js") + "\n;({ Viz, PATTERN_VIZ })", {});
const errors = [];
const need = (ok, msg) => { if (!ok) errors.push(msg); };

let frames = 0;
for (const id of Object.keys(PATTERN_VIZ)) {
  const counts = [];
  for (const lang of ["en", "zh"]) {
    try {
      const { steps, result } = Viz.build(id, (en, zh) => (lang === "zh" ? zh : en));
      const want = JSON.stringify(PATTERN_VIZ[id].expect);
      need(JSON.stringify(result) === want, `${id}: returned ${JSON.stringify(result)}, expected ${want}`);
      steps.forEach((s, i) => {
        need(!/undefined|NaN|Infinity|null/.test(s.svg + s.caption), `${id} (${lang}) step ${i + 1}: undefined / NaN in the output`);
        const cjk = /[\u3000-\u9fff\uff00-\uffef]/;
        need(cjk.test(s.caption) === (lang === "zh"), `${id} (${lang}) step ${i + 1}: caption in the wrong language: ${s.caption}`);
        need(lang === "zh" || !cjk.test(s.svg), `${id} (en) step ${i + 1}: Chinese text in the drawing`);
      });
      counts.push(steps.length);
    } catch (e) { errors.push(`${id} (${lang}): ${e.stack.split("\n").slice(0, 3).join(" ")}`); }
  }
  need(counts[0] === counts[1], `${id}: number of steps differs between languages`);
  frames += counts[0] || 0;
}

const DIR = "study-materials/leetcode-topics";
const used = new Set();
for (const f of fs.readdirSync(path.join(__dirname, DIR)).filter((x) => /^\d\d-.*\.md$/.test(x))) {
  const ids = (p) => [...read(p).matchAll(/^:::viz\s+(\S+)\s*$/gm)].map((m) => m[1]);
  const en = ids(`${DIR}/${f}`), zh = ids(`${DIR}/zh/${f}`);
  need(en.join() === zh.join(), `${f}: the zh page has different diagrams`);
  for (const id of en) { need(PATTERN_VIZ[id], `${f}: unknown diagram "${id}"`); used.add(id); }
}
for (const id of Object.keys(PATTERN_VIZ)) need(used.has(id), `diagram "${id}" is not used on any page`);

if (errors.length) { console.error(errors.map((e) => "✗ " + e).join("\n")); process.exit(1); }
console.log(`OK: ${Object.keys(PATTERN_VIZ).length} diagrams, ${frames} steps, answers correct in both languages`);
