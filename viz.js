/* Step-by-step diagrams for the pattern pages (topic.html).

   A page asks for one with a ":::viz <id>" line in its markdown; the diagrams themselves
   are in pattern-viz.js. Each is a function that RUNS the algorithm on the example from the
   page and calls step(caption, ...pictures) along the way, so what is drawn is what the code
   does. It returns the answer, which check_viz.cjs compares with the one on the page.

   VizKit   the pictures: arr, grid, bars, graph, tree, plane, intervals, vars, row
   Viz      build(id, t) → { steps, result };  mount(root) turns placeholders into players

   Cell / node states (the `cls` option, { state: [keys…] }, later ones win):
     act  in play     cur  looked at now     good  found / settled
     bad  conflict    dim  ruled out                                                       */
const VizKit = (() => {
  const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  const textW = (s, px = 13) => [...String(s)].reduce((a, c) => a + (c.charCodeAt(0) > 0x2e7f ? px : px * 0.61), 0);
  const text = (x, y, s, cls = "", anchor = "middle") =>
    `<text x="${+x.toFixed(1)}" y="${+y.toFixed(1)}" class="${cls}" text-anchor="${anchor}">${esc(s)}</text>`;
  const box = (x, y, w, h, cls, r = 6) =>
    `<rect x="${+x.toFixed(1)}" y="${+y.toFixed(1)}" width="${+w.toFixed(1)}" height="${+h.toFixed(1)}" rx="${r}" class="${cls}"/>`;

  // { state: [keys] } → function(key) → state name
  const resolver = (cls = {}) => {
    const m = new Map();
    for (const k of Object.keys(cls)) for (const key of [].concat(cls[k] ?? [])) m.set(String(key), k);
    return (key) => m.get(String(key)) || "";
  };
  const labelled = (label, p) => !label ? p : {
    w: Math.max(p.w, textW(label, 12) + 4), h: p.h + 20,
    svg: text(0, 11, label, "v-label", "start") + `<g transform="translate(0 20)">${p.svg}</g>`,
  };

  // names under the cells; a name that would touch another one moves down a line
  function pointers(ptr, xOf, y) {
    if (!ptr) return { w: 0, h: 0, svg: "" };
    const lines = [], marked = new Set();
    let svg = "", w = 0;
    for (const [name, i] of Object.entries(ptr)) {
      if (i == null) continue;
      const half = textW(name, 12) / 2 + 3, x = Math.max(xOf(i), half);   // not past the left edge
      let n = lines.findIndex((l) => l.every(([a, b]) => x + half <= a || x - half >= b));
      if (n < 0) n = lines.push([]) - 1;
      lines[n].push([x - half, x + half]);
      if (!marked.has(i)) svg += `<path d="M${xOf(i)} ${y + 2}l5 8h-10z" class="v-ptr"/>`;
      marked.add(i);
      svg += text(x, y + 22 + n * 13, name, "v-ptr-t");
      w = Math.max(w, x + half);
    }
    return { w, h: 12 + 13 * Object.keys(ptr).length, svg };
  }

  // a row of cells: array, string, stack, queue. index: false hides the index digits.
  function arr(vals, { label, cls, ptr, index = true, w, empty = "–" } = {}) {
    const st = resolver(cls), H = 36;
    if (!vals.length) return labelled(label, { w: 40, h: H + (index ? 16 : 0), svg: box(1, 1, 38, H - 2, "v-empty") + text(20, 23, empty, "v-idx") });
    const cw = w || Math.max(36, ...vals.map((v) => textW(v, 15) + 14));
    let svg = "";
    vals.forEach((v, i) => {
      const s = st(i);
      svg += `<g class="v-cell ${s}">${box(i * cw + 1, 1, cw - 3, H - 2, "v-box")}${text(i * cw + cw / 2 - 0.5, 23, v, "v-val")}</g>`;
      if (index) svg += text(i * cw + cw / 2, H + 12, i, "v-idx");
    });
    const y = H + (index ? 16 : 0), p = pointers(ptr, (i) => i * cw + cw / 2, y);
    const over = ptr && Object.values(ptr).some((i) => i >= vals.length) ? cw : 0;
    return labelled(label, { w: Math.max(vals.length * cw + over, p.w), h: y + p.h, svg: svg + p.svg });
  }

  // rows of cells; keys are "r,c"
  function grid(rows, { label, cls, w, index = false } = {}) {
    const st = resolver(cls), off = index ? 18 : 0;
    const cw = w || Math.max(36, ...rows.flat().map((v) => textW(v, 15) + 14)), ch = 36;
    let svg = "";
    rows.forEach((r, y) => {
      if (index) svg += text(8, off + y * ch + 22, y, "v-idx");
      r.forEach((v, x) => {
        if (index && !y) svg += text(off + x * cw + cw / 2, 11, x, "v-idx");
        svg += `<g class="v-cell ${st(y + "," + x)}">${box(off + x * cw + 1, off + y * ch + 1, cw - 3, ch - 3, "v-box", 5)}${text(off + x * cw + cw / 2 - 0.5, off + y * ch + 23, v, "v-val")}</g>`;
      });
    });
    return labelled(label, { w: off + rows[0].length * cw, h: off + rows.length * ch, svg });
  }

  // vertical bars; area {from, to, h, cls, whole} shades a rectangle of height h over bars
  // from..to (between the middles of the two bars, or over their full width with whole)
  function bars(hs, { label, cls, ptr, area, min = 0 } = {}) {
    const st = resolver(cls), W = 38, H = 112, max = Math.max(...hs, 1);
    const px = (v) => ((v - min) / (max - min)) * (H - 22) + 4;
    let svg = "";
    hs.forEach((v, i) => {
      svg += `<g class="v-cell ${st(i)}">${box(i * W + 3, H - px(v), W - 6, px(v), "v-box", 3)}${text(i * W + W / 2, H - px(v) - 5, v, "v-val")}</g>` +
        text(i * W + W / 2, H + 13, i, "v-idx");
    });
    if (area) {
      const x0 = area.from * W + (area.whole ? 3 : W / 2), x1 = area.to * W + (area.whole ? W - 3 : W / 2);
      svg += box(x0, H - px(area.h), x1 - x0, px(area.h), "v-area " + (area.cls || ""), 2);
    }
    const p = pointers(ptr, (i) => i * W + W / 2, H + 16);
    const over = ptr && Object.values(ptr).some((i) => i >= hs.length) ? W : 0;
    return labelled(label, { w: Math.max(hs.length * W + over, p.w), h: H + 16 + p.h, svg: svg + p.svg });
  }

  // nodes { id: [x, y, label, note?] };  edges [from, to, { dir, bend, label, cls }]
  function graph(nodes, edges, { label, cls, w, h } = {}) {
    const st = resolver(cls), R = 17;
    const half = (id) => Math.max(R, textW(nodes[id][2], 14) / 2 + 8);
    const round = (id) => half(id) === R;
    let svg = "", W = 0, H = 0;
    for (const id in nodes) {
      W = Math.max(W, nodes[id][0] + half(id) + 2, nodes[id][3] != null ? nodes[id][0] + textW(nodes[id][3], 11) / 2 + 2 : 0);
      H = Math.max(H, nodes[id][1] + R + (nodes[id][3] != null ? 18 : 2));
    }
    const rim = (id, tx, ty) => {      // point on the edge of node `id` towards (tx, ty)
      const [x, y] = nodes[id], dx = tx - x, dy = ty - y, d = Math.hypot(dx, dy) || 1;
      const k = round(id) ? R / d : Math.min(half(id) / (Math.abs(dx) || 1e-6), R / (Math.abs(dy) || 1e-6));
      return [x + dx * k, y + dy * k];
    };
    for (const [a, b, o = {}] of edges) {
      const [ax, ay] = nodes[a], [bx, by] = nodes[b], d = Math.hypot(bx - ax, by - ay) || 1;
      const mx = (ax + bx) / 2 - ((by - ay) / d) * (o.bend || 0), my = (ay + by) / 2 + ((bx - ax) / d) * (o.bend || 0);
      const p = rim(a, mx, my), q = rim(b, mx, my);
      let s = `<path d="M${p[0].toFixed(1)} ${p[1].toFixed(1)}Q${mx.toFixed(1)} ${my.toFixed(1)} ${q[0].toFixed(1)} ${q[1].toFixed(1)}" class="v-line"/>`;
      if (o.dir) {
        const ang = (Math.atan2(q[1] - my, q[0] - mx) * 180) / Math.PI;
        s += `<path d="M0 0l-9 -4.5v9z" transform="translate(${q[0].toFixed(1)} ${q[1].toFixed(1)}) rotate(${ang.toFixed(1)})" class="v-head"/>`;
      }
      if (o.label != null) s += text((mx + (ax + bx) / 2) / 2 + (ax === bx ? 9 : 0) + (bx < ax ? -9 : bx > ax && by !== ay ? 9 : 0), (my + (ay + by) / 2) / 2 + 2, o.label, "v-elabel");
      svg += `<g class="v-edge ${o.cls || ""}">${s}</g>`;
    }
    for (const id in nodes) {
      const [x, y, lab, note] = nodes[id];
      svg += `<g class="v-cell ${st(id)}">${box(x - half(id), y - R, half(id) * 2, R * 2, "v-box", round(id) ? R : 8)}${text(x, y + 5, lab, "v-val v-node")}</g>`;
      if (note != null) svg += text(x, y + R + 13, note, "v-idx");
    }
    return labelled(label, { w: Math.max(w || 0, W), h: Math.max(h || 0, H), svg });
  }

  // { id, label, note?, elabel?, kids: [] } → { nodes, edges } for graph()
  function tree(root, { gapX = 46, gapY = 58 } = {}) {
    const nodes = {}, edges = [];
    let leaf = 0;
    const width = (n) => Math.max(gapX, textW(n.label, 14) + 26);
    (function place(n, depth) {
      const kids = (n.kids || []).filter(Boolean);
      kids.forEach((k) => place(k, depth + 1));
      let x;
      if (kids.length) x = (nodes[kids[0].id][0] + nodes[kids[kids.length - 1].id][0]) / 2;
      else { x = leaf + width(n) / 2; leaf += width(n); }
      nodes[n.id] = [x, 19 + depth * gapY, n.label, n.note];
      kids.forEach((k) => edges.push([n.id, k.id, { label: k.elabel, cls: k.ecls }]));
    })(root, 0);
    return { nodes, edges };
  }

  // points around the origin, with an optional circle of radius r
  function plane(points, { label, cls, r, range = 4 } = {}) {
    const st = resolver(cls), S = 200, u = S / 2 / range, X = (x) => S / 2 + x * u, Y = (y) => S / 2 - y * u;
    let svg = "";
    for (let g = -range; g <= range; g++)
      svg += `<path d="M${X(g)} 0V${S}M0 ${Y(g)}H${S}" class="v-gridline${g ? "" : " axis"}"/>`;
    if (r) svg += `<circle cx="${X(0)}" cy="${Y(0)}" r="${(r * u).toFixed(1)}" class="v-area good"/>`;
    points.forEach(([x, y], i) => {
      svg += `<g class="v-cell ${st(i)}"><path d="M${X(0)} ${Y(0)}L${X(x)} ${Y(y)}" class="v-ray"/><circle cx="${X(x)}" cy="${Y(y)}" r="7" class="v-box"/></g>` +
        text(X(x), Y(y) - 11, `(${x}, ${y})`, "v-idx");
    });
    return labelled(label, { w: S, h: S, svg });
  }

  // one line per interval above a shared number line
  function intervals(list, { label, cls, min, max, mark } = {}) {
    const st = resolver(cls), W = 400, X = (v) => 12 + ((v - min) / (max - min)) * (W - 24), rowH = 26;
    let svg = "";
    if (mark != null && mark >= min) svg += `<path d="M${X(mark)} 0V${list.length * rowH + 4}" class="v-mark"/>`;
    list.forEach(([a, b], i) => {
      svg += `<g class="v-cell ${st(i)}">${box(X(a), i * rowH + 2, X(b) - X(a), 20, "v-box", 4)}${text((X(a) + X(b)) / 2, i * rowH + 16.5, `[${a},${b}]`, "v-val v-small")}</g>`;
    });
    const y = list.length * rowH + 6;
    svg += `<path d="M4 ${y}H${W - 4}" class="v-axis"/>`;
    const stepBy = max - min > 10 ? 2 : 1;
    for (let v = min; v <= max; v += stepBy) svg += `<path d="M${X(v)} ${y}v4" class="v-axis"/>` + text(X(v), y + 16, v, "v-idx");
    return labelled(label, { w: W, h: y + 20, svg });
  }

  // name = value chips; a value given as [value, state] is coloured
  function vars(o) {
    let x = 0, svg = "";
    for (const [k, v0] of Object.entries(o)) {
      const [v, s] = Array.isArray(v0) ? v0 : [v0, ""];
      const kw = textW(k + " = ", 13), w = kw + textW(v, 13) + 18;
      svg += `<g class="v-cell ${s}">${box(x + 1, 1, w, 26, "v-box v-chip", 13)}${text(x + 10, 18.5, k + " =", "v-key", "start")}${text(x + 10 + kw, 18.5, v, "v-chipval", "start")}</g>`;
      x += w + 8;
    }
    return { w: x, h: 28, svg };
  }

  function row(...items) {
    let x = 0, h = 0, svg = "";
    for (const p of items.filter(Boolean)) {
      svg += `<g transform="translate(${x.toFixed(1)} 0)">${p.svg}</g>`;
      x += p.w + 30; h = Math.max(h, p.h);
    }
    return { w: x - 30, h, svg };
  }

  // integers from a to b, both included
  const span = (a, b) => Array.from({ length: Math.max(0, b - a + 1) }, (_, i) => a + i);

  return { arr, grid, bars, graph, tree, plane, intervals, vars, row, span, esc };
})();

const Viz = (() => {
  const GAP = 14;
  const { esc } = VizKit;

  function build(id, t) {
    const steps = [];
    const step = (caption, ...items) => {
      let y = 0, w = 0, svg = "";
      for (const p of items.filter(Boolean)) {
        svg += `<g transform="translate(0 ${y})">${p.svg}</g>`;
        y += p.h + GAP; w = Math.max(w, p.w);
      }
      steps.push({ caption, svg, w, h: y - GAP });
    };
    const result = PATTERN_VIZ[id].run({ ...VizKit, t, step });
    return { steps, result };
  }

  function legend(steps, t) {
    const all = steps.map((s) => s.svg).join("");
    const names = {
      act: t("in play", "處理範圍"), cur: t("looking at now", "目前檢查"), good: t("found / settled", "找到／確定"),
      bad: t("conflict", "衝突"), dim: t("ruled out", "已排除"),
    };
    return Object.keys(names)
      .filter((k) => new RegExp(`class="v-(cell|edge|area) ${k}"`).test(all))
      .map((k) => `<span class="v-key-${k}"><i></i>${names[k]}</span>`).join("");
  }

  function player(el, t) {
    const { steps } = build(el.dataset.viz, t);
    const w = Math.ceil(Math.max(...steps.map((s) => s.w))) + 4, h = Math.ceil(Math.max(...steps.map((s) => s.h))) + 4;
    const last = steps.length - 1;
    el.innerHTML =
      `<div class="viz-head"><span class="viz-title">${t("Step by step", "逐步圖解")}</span><span class="viz-legend">${legend(steps, t)}</span></div>` +
      `<div class="viz-stage"><svg viewBox="-2 -2 ${w} ${h}" width="${w}" style="min-width:${Math.round(w * 0.55)}px" role="img"></svg></div>` +
      `<p class="viz-caption" aria-live="polite"></p>` +
      `<div class="viz-controls">` +
        `<button type="button" class="viz-btn" data-do="prev">${t("← Back", "← 上一步")}</button>` +
        `<button type="button" class="viz-btn" data-do="play"></button>` +
        `<button type="button" class="viz-btn main" data-do="next">${t("Next →", "下一步 →")}</button>` +
        `<input type="range" min="0" max="${last}" value="0" aria-label="${t("Step", "步驟")}">` +
        `<span class="viz-count"></span></div>`;
    const q = (s) => el.querySelector(s);
    const svg = q("svg"), cap = q(".viz-caption"), range = q("input"), count = q(".viz-count");
    const btn = (d) => q(`[data-do="${d}"]`);
    let at = 0, timer = null;

    // every caption is laid out once, so the controls below it never move
    const reserve = () => {
      let max = 0;
      cap.style.minHeight = "";
      for (const s of steps) { cap.innerHTML = s.html; max = Math.max(max, cap.offsetHeight); }
      cap.style.minHeight = max + "px";
      cap.innerHTML = steps[at].html;
    };
    const playLabel = () => { btn("play").textContent = timer ? t("❚❚ Pause", "❚❚ 暫停") : t("▶ Play", "▶ 播放"); };
    const show = (i) => {
      at = Math.max(0, Math.min(last, i));
      svg.innerHTML = steps[at].svg;
      cap.innerHTML = steps[at].html;
      svg.setAttribute("aria-label", cap.textContent);
      range.value = at;
      count.textContent = `${at + 1} / ${steps.length}`;
      btn("prev").disabled = at === 0;
      btn("next").disabled = at === last;
    };
    const stop = () => { clearInterval(timer); timer = null; playLabel(); };
    const play = () => {
      if (at === last) show(0);
      timer = setInterval(() => { show(at + 1); if (at === last) stop(); }, 1800);
      playLabel();
    };
    for (const s of steps) s.html = esc(s.caption).replace(/`([^`]+)`/g, "<code>$1</code>");
    btn("prev").addEventListener("click", () => { stop(); show(at - 1); });
    btn("next").addEventListener("click", () => { stop(); show(at + 1); });
    btn("play").addEventListener("click", () => (timer ? stop() : play()));
    range.addEventListener("input", () => { stop(); show(+range.value); });
    playLabel(); show(0); reserve();
    let lastW = el.offsetWidth;
    addEventListener("resize", () => { if (el.offsetWidth !== lastW) { lastW = el.offsetWidth; reserve(); } });
  }

  const mount = (root, t) => root.querySelectorAll(".viz[data-viz]").forEach((el) => player(el, t));
  return { build, mount };
})();

if (typeof module !== "undefined") module.exports = { VizKit, Viz };
