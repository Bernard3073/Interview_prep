/* Shared by build_lectures.cjs and build_topics.cjs: loads the Traditional Chinese
   version of a markdown source, kept in a zh/ folder next to the English file.

   Code is never duplicated. A line "{{code N}}" in the zh file is replaced by the Nth
   fenced block of the English file, so both languages always show the same code.

   Headings must match the English file one-to-one: the zh page reuses the English
   heading ids, so #links work in both languages. A mismatch fails the build.

   The first line of a zh file records a hash of the English source it was translated
   from; if the English changes later the build warns that the translation is stale.
   After updating a translation, refresh the hashes with: node zh_source.cjs --stamp   */
const fs = require("fs");
const path = require("path");
const crypto = require("crypto");

// Like the renderer, any line that starts with ``` closes the block, whatever follows it.
const FENCE = /^[ \t]*```[^\n]*\n[\s\S]*?^[ \t]*```[^\n]*$/gm;
const STAMP = /^<!-- en:([0-9a-f]+) -->\n/;
const hash = (s) => crypto.createHash("sha1").update(s).digest("hex").slice(0, 10);
const headings = (s) => (s.replace(FENCE, "").match(/^#{1,4}(?=\s)/gm) || []).join(" ");

function loadZh(dir, file) {
  const zhPath = path.join(dir, "zh", file);
  if (!fs.existsSync(zhPath)) { console.warn(`  ! no zh translation: ${file}`); return null; }
  const en = fs.readFileSync(path.join(dir, file), "utf8").replace(/\r\n/g, "\n");
  let zh = fs.readFileSync(zhPath, "utf8").replace(/\r\n/g, "\n");

  const stamp = zh.match(STAMP);
  if (stamp) zh = zh.slice(stamp[0].length);
  if (!stamp || stamp[1] !== hash(en)) console.warn(`  ! zh translation may be stale: ${file}`);

  const blocks = en.match(FENCE) || [];
  const used = [];
  zh = zh.replace(/^\{\{code (\d+)\}\}$/gm, (_, n) => {
    if (!blocks[n - 1]) throw new Error(`${zhPath}: no code block ${n} in the English file`);
    used.push(+n);
    return blocks[n - 1];
  });
  if (used.join() !== blocks.map((_, i) => i + 1).join())
    throw new Error(`${zhPath}: expected code blocks 1..${blocks.length} in order, got [${used}]`);
  if (headings(en) !== headings(zh))
    throw new Error(`${zhPath}: headings do not match the English file`);
  return zh;
}

module.exports = { loadZh, FENCE };

if (require.main === module && process.argv[2] === "--stamp") {
  for (const d of ["study-materials", "study-materials/leetcode-topics"]) {
    const dir = path.join(__dirname, d);
    for (const f of fs.readdirSync(path.join(dir, "zh")).filter((f) => f.endsWith(".md"))) {
      const p = path.join(dir, "zh", f);
      const en = fs.readFileSync(path.join(dir, f), "utf8").replace(/\r\n/g, "\n");
      fs.writeFileSync(p, `<!-- en:${hash(en)} -->\n` + fs.readFileSync(p, "utf8").replace(STAMP, ""));
    }
  }
  console.log("stamped zh translations");
}
