/* The step-by-step diagrams of the pattern pages: one per problem, placed by a
   ":::viz <id>" line in study-materials/leetcode-topics/*.md (and zh/).

   run(kit) executes the page's algorithm on the page's example, calling
     step(caption, ...pictures)     for every frame   (t(en, zh) picks the language)
   and returns the answer. `expect` is the answer printed on the page; check_viz.cjs
   compares the two. The drawing functions are documented in viz.js.                   */
const PATTERN_VIZ = {

  /* ===================== recursion ===================== */
  "pow": {
    expect: 1024,
    run({ t, step, arr, vars, span }) {
      const x = 2, calls = [], ret = {};
      const draw = (cap, cls) => step(cap,
        arr(calls.map((k) => `2^${k}`), { label: t("calls (deepest on the right)", "呼叫（最右為最深）"), index: false, w: 58, cls }),
        arr(calls.map((k) => ret[k] ?? "?"), { label: t("returned value", "回傳值"), index: false, w: 58, cls: { good: calls.map((k, i) => (ret[k] != null ? i : -1)) } }));
      const helper = (k) => {
        calls.push(k);
        const me = calls.length - 1;
        if (k === 0) {
          ret[0] = 1;
          draw(t("Base case: `x^0 = 1`. Nothing left to halve, so the answers start flowing back.", "基本情況：`x^0 = 1`。無法再減半，答案開始往回傳。"), { cur: me });
          return 1;
        }
        draw(t(`To get 2^${k}, first ask for half the exponent: 2^${k >> 1}.`, `要算 2^${k}，先求指數減半的 2^${k >> 1}。`), { act: span(0, me - 1), cur: me });
        const half = helper(k >> 1), r = half * half * (k % 2 ? x : 1);
        ret[k] = r;
        draw(k % 2
          ? t(`${k} is odd: square the half and multiply by one extra x: ${half} × ${half} × 2 = ${r}.`, `${k} 是奇數：平方後再多乘一個 x：${half} × ${half} × 2 = ${r}。`)
          : t(`${k} is even: just square the half: ${half} × ${half} = ${r}.`, `${k} 是偶數：直接平方：${half} × ${half} = ${r}。`), { act: span(0, me - 1), cur: me });
        return r;
      };
      return helper(10);
    },
  },

  "reverse-list": {
    expect: [3, 2, 1],
    run({ t, step, graph, arr }) {
      const next = { 1: 2, 2: 3, 3: null }, stack = [];
      const pos = { 1: [30, 45, "1"], 2: [130, 45, "2"], 3: [230, 45, "3"] };
      const draw = (cap, cls, special = {}) => step(cap,
        graph(pos, Object.entries(next).filter(([, b]) => b).map(([a, b]) => [a, b, { dir: 1, bend: next[b] === +a ? 14 : 0, cls: special[a] || "" }]), { cls, w: 260, h: 84 }),
        arr(stack.map((n) => `reverse(${n})`), { label: t("call stack", "呼叫堆疊"), index: false, w: 104 }));
      const rev = (h) => {
        stack.push(h);
        if (next[h] == null) {
          draw(t(`Node ${h} has no next: it is the base case, and becomes the new head.`, `節點 ${h} 沒有下一個節點：這是基本情況，它成為新的 head。`), { cur: h });
          stack.pop();
          return h;
        }
        draw(t(`reverse(${h}): first let recursion reverse everything after ${h}.`, `reverse(${h})：先讓遞迴反轉 ${h} 之後的所有節點。`), { cur: h });
        const head = rev(next[h]), n = next[h];
        next[n] = h;
        draw(t(`Back in reverse(${h}): \`head.next.next = head\` makes ${n} point back at ${h}.`, `回到 reverse(${h})：\`head.next.next = head\` 讓 ${n} 指回 ${h}。`), { cur: h, good: n }, { [n]: "good", [h]: "bad" });
        next[h] = null;
        draw(t(`\`head.next = None\` cuts the old link ${h} → ${n}, otherwise there would be a cycle.`, `\`head.next = None\` 切斷舊連結 ${h} → ${n}，否則會形成環。`), { cur: h }, { [n]: "good" });
        stack.pop();
        return head;
      };
      let n = rev(1);
      const out = [];
      for (; n; n = next[n]) out.push(n);
      draw(t(`Done. Starting from the new head: ${out.join(" → ")}. Each frame fixed exactly one link.`, `完成。從新的 head 開始：${out.join(" → ")}。每一層只修正一條連結。`), { good: out }, { 3: "good", 2: "good" });
      return out;
    },
  },

  "merge-lists": {
    expect: [1, 2, 3, 4, 5],
    run({ t, step, arr, row, span }) {
      const A = [1, 3, 5], B = [2, 4], out = [];
      const draw = (cap, i, j, pick) => step(cap,
        row(arr(A, { label: "a", index: false, cls: { dim: span(0, i - 1), cur: i, ...(pick === "a" ? { good: i } : {}) } }),
          arr(B, { label: "b", index: false, cls: { dim: span(0, j - 1), cur: j, ...(pick === "b" ? { good: j } : {}) } })),
        arr(out, { label: t("merged so far (one node per call)", "目前合併結果（每次呼叫一個節點）"), index: false, cls: { good: span(0, out.length - 1) } }));
      const merge = (i, j) => {
        if (i === A.length || j === B.length) {
          const [name, rest] = i === A.length ? ["b", B.slice(j)] : ["a", A.slice(i)];
          out.push(...rest);
          draw(t(`Base case: one list is empty, so the rest of \`${name}\` (${rest.join(", ")}) is attached as it is.`, `基本情況：其中一個串列已空，\`${name}\` 剩下的（${rest.join(", ")}）直接接上。`), i === A.length ? i : A.length, j === B.length ? j : B.length);
          return;
        }
        draw(t(`Compare the two heads: ${A[i]} and ${B[j]}.`, `比較兩個開頭：${A[i]} 與 ${B[j]}。`), i, j);
        const a = A[i] <= B[j];
        out.push(a ? A[i] : B[j]);
        draw(t(`${a ? A[i] : B[j]} is smaller, so it leads. Its \`next\` is whatever merging the rest returns.`, `${a ? A[i] : B[j]} 較小，排在前面。它的 \`next\` 就是合併其餘部分的結果。`), i, j, a ? "a" : "b");
        a ? merge(i + 1, j) : merge(i, j + 1);
      };
      merge(0, 0);
      return out;
    },
  },

  "fib-memo": {
    expect: 8,
    run({ t, step, graph, tree, arr, span }) {
      const all = [];
      let id = 0;
      const make = (n) => {
        const node = { id: "n" + id++, n, label: String(n), kids: [] };
        all.push(node);
        if (n >= 2) node.kids = [make(n - 1), make(n - 2)];
        return node;
      };
      const root = make(6), T = tree(root, { gapX: 40, gapY: 48 });
      const memo = Array(7).fill("");
      const ids = (f) => all.filter(f).map((x) => x.id);
      const draw = (cap, cls, showMemo) => step(cap, graph(T.nodes, T.edges, { cls }),
        arr(memo, { label: showMemo ? t("cache: fib(k)", "快取：fib(k)") : t("cache (not used by the naive version)", "快取（樸素版本不使用）"), cls: { good: span(0, 6).filter((k) => memo[k] !== "") } }));
      draw(t(`The naive version: a node labelled k is a call to fib(k). fib(6) makes ${all.length} calls.`, `樸素版本：標示 k 的節點就是一次 fib(k) 呼叫。fib(6) 共呼叫 ${all.length} 次。`), {});
      for (const k of [4, 3, 2])
        draw(t(`fib(${k}) is computed ${ids((x) => x.n === k).length} separate times, always with the same answer.`, `fib(${k}) 被重複計算 ${ids((x) => x.n === k).length} 次，答案每次都一樣。`), { bad: ids((x) => x.n === k) });
      const done = [], under = (x) => x.kids.flatMap((k) => [k.id, ...under(k)]), skip = [];
      const fib = (x) => {
        if (memo[x.n] !== "" && x.n >= 2) {
          skip.push(...under(x));
          done.push(x.id);
          draw(t(`fib(${x.n}) is already in the cache (${memo[x.n]}): return it, and the whole subtree below disappears.`, `fib(${x.n}) 已在快取中（${memo[x.n]}）：直接回傳，底下整棵子樹都不必展開。`), { good: done, dim: skip, cur: x.id }, 1);
          return memo[x.n];
        }
        const v = x.n < 2 ? x.n : fib(x.kids[0]) + fib(x.kids[1]);
        memo[x.n] = v;
        done.push(x.id);
        if (x.n >= 2) draw(t(`Memoized: fib(${x.n}) = ${v} is computed once and stored.`, `記憶化：fib(${x.n}) = ${v} 只計算一次並存起來。`), { good: done, dim: skip, cur: x.id }, 1);
        return v;
      };
      const v = fib(root);
      draw(t(`fib(6) = ${v} with ${all.length - skip.length} calls instead of ${all.length}. In general O(n) instead of O(φⁿ).`, `fib(6) = ${v}，只需 ${all.length - skip.length} 次呼叫，而不是 ${all.length} 次。一般而言是 O(n) 而非 O(φⁿ)。`), { good: done, dim: skip }, 1);
      return v;
    },
  },

  /* ===================== two pointers ===================== */
  "palindrome": {
    expect: false,
    run({ t, step, arr, span }) {
      const s = "race a car", ok = (c) => /[a-z0-9]/i.test(c), good = [], skip = [];
      let i = 0, j = s.length - 1;
      const draw = (cap, extra = {}) => step(cap, arr([...s].map((c) => (c === " " ? "␣" : c)), { cls: { dim: skip, good, cur: [i, j], ...extra }, ptr: { i, j } }));
      draw(t("Example `\"race a car\"`: one pointer at each end, walking inward.", "範例 `\"race a car\"`：兩端各放一個指標，往中間走。"));
      while (i < j) {
        while (i < j && !ok(s[i])) { skip.push(i); i++; draw(t("Left pointer skips a non-letter.", "左指標跳過非字母數字。")); }
        while (i < j && !ok(s[j])) { skip.push(j); j--; draw(t("The right pointer was on a space: skip it, no cleaned copy needed.", "右指標停在空格上：直接跳過，不需要建立清理後的副本。")); }
        if (s[i] !== s[j]) {
          draw(t(`'${s[i]}' ≠ '${s[j]}': one mismatch is enough. Not a palindrome.`, `'${s[i]}' ≠ '${s[j]}'：一處不符就夠了，不是回文。`), { bad: [i, j] });
          return false;
        }
        draw(t(`'${s[i]}' = '${s[j]}': matches, move both inward.`, `'${s[i]}' = '${s[j]}'：相符，兩個指標都往內移。`), { good: [...good, i, j] });
        good.push(i, j);
        i++; j--;
      }
      return true;
    },
  },

  "container": {
    expect: 49,
    run({ t, step, bars, vars, span }) {
      const h = [1, 8, 6, 2, 5, 4, 8, 3, 7], n = h.length;
      let i = 0, j = n - 1, best = 0, at = null;
      const draw = (cap, area, cls) => step(cap,
        bars(h, { cls, ptr: { i, j }, area }), vars({ best }));
      while (i < j) {
        const m = Math.min(h[i], h[j]), a = m * (j - i), better = a > best;
        if (better) { best = a; at = [i, j]; }
        const left = h[i] < h[j];
        draw(t(`Water = min(${h[i]}, ${h[j]}) × ${j - i} = ${a}${better ? ", a new best" : ""}. The ${left ? "left" : "right"} wall ${h[i] === h[j] ? "ties, so either may move" : "is shorter, so only moving it can help"}.`,
          `水量 = min(${h[i]}, ${h[j]}) × ${j - i} = ${a}${better ? "，新的最佳值" : ""}。${h[i] === h[j] ? "兩牆等高，移動哪一邊都可以" : `${left ? "左" : "右"}牆較矮，只有移動它才可能變好`}。`),
        { from: i, to: j, h: m, cls: better ? "good" : "" }, { dim: [...span(0, i - 1), ...span(j + 1, n - 1)], cur: [i, j] });
        left ? i++ : j--;
      }
      [i, j] = at;
      draw(t(`The pointers met. Best: walls ${at[0]} and ${at[1]} hold ${best}.`, `兩指標相遇。最佳：索引 ${at[0]} 與 ${at[1]} 的牆，水量 ${best}。`), { from: i, to: j, h: Math.min(h[i], h[j]), cls: "good" }, { good: at });
      return best;
    },
  },

  "two-sum-sorted": {
    expect: [1, 2],
    run({ t, step, arr, vars, span }) {
      const a = [2, 7, 11, 15], target = 9;
      let i = 0, j = a.length - 1;
      for (;;) {
        const s = a[i] + a[j], hit = s === target;
        step(hit
          ? t(`${a[i]} + ${a[j]} = ${s}: found. The problem counts from 1, so return [${i + 1}, ${j + 1}].`, `${a[i]} + ${a[j]} = ${s}：找到了。題目索引從 1 開始，回傳 [${i + 1}, ${j + 1}]。`)
          : t(`${a[i]} + ${a[j]} = ${s} > ${target}: too big. ${a[j]} is too large even with the smallest value left, so drop it.`, `${a[i]} + ${a[j]} = ${s} > ${target}：太大。${a[j]} 連配上剩下最小的值都過大，捨棄它。`),
        arr(a, { cls: { dim: [...span(0, i - 1), ...span(j + 1, 3)], [hit ? "good" : "cur"]: [i, j] }, ptr: { i, j } }),
        vars({ sum: [s, hit ? "good" : ""], target }));
        if (hit) return [i + 1, j + 1];
        s < target ? i++ : j--;
      }
    },
  },

  "move-zeroes": {
    expect: [1, 3, 12, 0, 0],
    run({ t, step, arr, span }) {
      const a = [0, 1, 0, 3, 12];
      let write = 0;
      const draw = (cap, read, extra) => step(cap, arr(a, { w: 44, cls: { good: span(0, write - 1), cur: read, ...extra }, ptr: { read, write } }));
      for (let read = 0; read < a.length; read++) {
        if (a[read] === 0) { draw(t("`read` sees a zero: leave it, `write` stays where the next non-zero must go.", "`read` 遇到 0：略過；`write` 停在下一個非零值該放的位置。"), read); continue; }
        const v = a[read];
        draw(t(`\`read\` finds ${v}: swap it with the value at \`write\`.`, `\`read\` 找到 ${v}：與 \`write\` 位置的值交換。`), read, { act: write });
        [a[write], a[read]] = [a[read], a[write]];
        write++;
        draw(t(`${v} is in place. Everything left of \`write\` is finished and still in order.`, `${v} 已就位。\`write\` 左邊全部完成，且順序不變。`), read);
      }
      step(t("Non-zeros are packed in front in their original order; the zeros ended up behind.", "非零值依原順序集中在前面，0 都落到後面。"), arr(a, { w: 44, cls: { good: span(0, write - 1), dim: span(write, 4) }, ptr: { read: null, write: null } }));
      return a;
    },
  },

  /* ===================== sliding window ===================== */
  "min-window": {
    expect: "BANC",
    run({ t, step, arr, vars, span }) {
      const s = "ADOBECODEBANC", need = { A: 1, B: 1, C: 1 };
      let missing = 3, left = 0, best = null;
      const draw = (cap, right, ok) => {
        const inWin = span(left, right);
        step(cap, arr([...s], { cls: { act: inWin, good: inWin.filter((i) => "ABC".includes(s[i])), ...(ok ? {} : {}), cur: right }, ptr: { left, right } }),
          vars({ missing: [missing, missing ? "" : "good"], best: best ? s.slice(best[0], best[1] + 1) : "–" }));
      };
      for (let right = 0; right < s.length; right++) {
        const c = s[right];
        if (need[c] > 0) missing--;
        need[c] = (need[c] || 0) - 1;
        if (missing) {
          draw("ABC".includes(c)
            ? t(`Grow to '${c}', a letter of t. Still missing ${missing}.`, `往右擴張到 '${c}'，是 t 的字母。還缺 ${missing} 個。`)
            : t(`Grow to '${c}': not needed, but part of the window.`, `往右擴張到 '${c}'：不需要，但仍在視窗內。`), right);
          continue;
        }
        draw(t(`'${c}' completes the set: the window covers A, B and C. Now shrink from the left.`, `'${c}' 湊齊了：視窗已涵蓋 A、B、C。開始從左邊收縮。`), right);
        while (!missing) {
          const w = right - left + 1, better = !best || w < best[1] - best[0] + 1;
          if (better) best = [left, right];
          const d = s[left];
          need[d]++;
          if (need[d] > 0) missing++;
          left++;
          if (missing) draw(t(`Smallest covering window here was "${s.slice(left - 1, right + 1)}"${better ? ", a new best" : ", not better than the best"}. Dropping '${d}' broke it, so grow again.`,
            `這裡最小的涵蓋視窗是「${s.slice(left - 1, right + 1)}」${better ? "，新的最佳值" : "，沒有比最佳值更好"}。移除 '${d}' 後不再涵蓋，繼續擴張。`), right);
        }
      }
      const ans = s.slice(best[0], best[1] + 1);
      step(t(`End of string. The smallest window that ever covered t is "${ans}".`, `字串結束。涵蓋 t 的最小視窗是「${ans}」。`),
        arr([...s], { cls: { good: span(...best) }, ptr: { left: null, right: null } }), vars({ missing, best: [ans, "good"] }));
      return ans;
    },
  },

  "char-replacement": {
    expect: 4,
    run({ t, step, arr, vars, span }) {
      const s = "AABABBA", k = 1, count = { A: 0, B: 0 };
      let left = 0, maxFreq = 0, best = 0;
      const draw = (cap, right, bad) => step(cap, arr([...s], { cls: { [bad ? "bad" : "act"]: span(left, right), cur: right }, ptr: { left, right } }),
        vars({ A: count.A, B: count.B, maxFreq, [t("to replace", "需替換")]: [right - left + 1 - maxFreq, bad ? "bad" : ""], best }));
      for (let right = 0; right < s.length; right++) {
        maxFreq = Math.max(maxFreq, ++count[s[right]]);
        if (right - left + 1 - maxFreq > k) {
          draw(t(`Length ${right - left + 1} − maxFreq ${maxFreq} = ${right - left + 1 - maxFreq} letters to replace, over the budget k = 1.`, `長度 ${right - left + 1} − maxFreq ${maxFreq} = 需替換 ${right - left + 1 - maxFreq} 個字元，超過預算 k = 1。`), right, true);
          count[s[left++]]--;
          draw(t(`Slide \`left\` by one. The window keeps its length ${right - left + 1}: only a longer one could improve the answer.`, `\`left\` 右移一格。視窗長度維持 ${right - left + 1}：只有更長的視窗才能改善答案。`)
            + (Math.max(count.A, count.B) < maxFreq ? t(` (\`maxFreq\` stays at ${maxFreq}, the highest seen so far; it never needs lowering.)`, `（\`maxFreq\` 維持歷來最高的 ${maxFreq}，不需要調低。）`) : ""), right);
        } else {
          best = Math.max(best, right - left + 1);
          draw(t(`Add '${s[right]}'. Letters to replace: ${right - left + 1} − ${maxFreq} = ${right - left + 1 - maxFreq} ≤ 1, so the window is valid; best = ${best}.`, `加入 '${s[right]}'。需替換 ${right - left + 1} − ${maxFreq} = ${right - left + 1 - maxFreq} ≤ 1，視窗有效；best = ${best}。`), right);
        }
      }
      return best;
    },
  },

  "permutation-in-string": {
    expect: true,
    run({ t, step, arr, row, vars, span }) {
      const s1 = "ab", s2 = "eidbaooo", k = s1.length;
      for (let i = 0; i < s2.length; i++) {
        const from = Math.max(0, i - k + 1), win = s2.slice(from, i + 1);
        const c = (w, x) => [...w].filter((y) => y === x).length, others = [...win].filter((x) => !s1.includes(x)).length;
        const hit = win.length === k && [...win].sort().join("") === s1;
        step(hit ? t(`Window "${win}" has one a and one b, exactly like "ab": it is a permutation.`, `視窗「${win}」有一個 a 與一個 b，和 "ab" 完全相同：是一個排列。`)
          : i < k - 1 ? t("Fill the first window: its length is fixed at |s1| = 2.", "先填滿第一個視窗：長度固定為 |s1| = 2。")
            : t(`${i >= k ? `'${s2[i]}' enters and '${s2[i - k]}' leaves. ` : ""}Window "${win}" does not have the same counts as "ab".`, `${i >= k ? `'${s2[i]}' 進入、'${s2[i - k]}' 離開。` : ""}視窗「${win}」的字母計數與 "ab" 不同。`),
        arr([...s2], { cls: { [hit ? "good" : "act"]: span(from, i), dim: span(0, from - 1) }, ptr: {} }),
        arr([1, 1, 0], { label: t("need:   a, b, others", "需要：a、b、其他"), index: false }),
        arr([c(win, "a"), c(win, "b"), others], { label: t("window: a, b, others", "視窗：a、b、其他"), index: false, cls: hit ? { good: [0, 1, 2] } : {} }));
        if (hit) return true;
      }
      return false;
    },
  },

  "longest-ones": {
    expect: 6,
    run({ t, step, arr, vars, span }) {
      const a = [1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 0], k = 2;
      let left = 0, zeros = 0, best = 0, at;
      const draw = (cap, right, bad) => step(cap, arr(a, { cls: { [bad ? "bad" : "act"]: span(left, right), cur: right }, ptr: { left, right } }),
        vars({ zeros: [zeros, bad ? "bad" : ""], k, best }));
      for (let right = 0; right < a.length; right++) {
        if (!a[right]) zeros++;
        if (zeros > k) {
          draw(t(`A third zero: ${zeros} > k = 2, so the window is invalid.`, `第三個 0：${zeros} > k = 2，視窗無效。`), right, true);
          const from = left;
          while (zeros > k) { if (!a[left]) zeros--; left++; }
          draw(t(`Move \`left\` from ${from} to ${left}, just past one zero. Valid again, length ${right - left + 1}.`, `\`left\` 從 ${from} 移到 ${left}，剛好越過一個 0。再度有效，長度 ${right - left + 1}。`), right);
        } else {
          const len = right - left + 1, better = len > best;
          if (better) { best = len; at = [left, right]; }
          draw(a[right]
            ? t(`Add a 1. Length ${len}${better ? ", a new best" : ""}.`, `加入 1。長度 ${len}${better ? "，新的最佳值" : ""}。`)
            : t(`Add a 0 and spend a flip: ${zeros} of 2 used. Length ${len}${better ? ", a new best" : ""}.`, `加入 0，用掉一次翻轉：已用 ${zeros}/2。長度 ${len}${better ? "，新的最佳值" : ""}。`), right);
        }
      }
      step(t(`Best window: indices ${at[0]} to ${at[1]}, length ${best}. Its two zeros are the ones to flip.`, `最佳視窗：索引 ${at[0]} 到 ${at[1]}，長度 ${best}。其中兩個 0 就是要翻轉的。`), arr(a, { cls: { good: span(...at) }, ptr: { left: at[0], right: at[1] } }), vars({ zeros: 2, k, best: [best, "good"] }));
      return best;
    },
  },

  /* ===================== BFS ===================== */
  "rotting-oranges": {
    expect: 4,
    run({ t, step, grid, arr, vars }) {
      const g = [[2, 1, 1], [1, 1, 0], [0, 1, 1]];
      let q = [], fresh = 0, minutes = 0;
      g.forEach((r, y) => r.forEach((v, x) => { if (v === 2) q.push([y, x]); if (v === 1) fresh++; }));
      const cells = (v) => g.flatMap((r, y) => r.map((c, x) => (c === v ? y + "," + x : null)).filter(Boolean));
      const draw = (cap) => step(cap, grid(g, { index: true, label: t("2 = rotten, 1 = fresh, 0 = empty", "2 = 腐爛、1 = 新鮮、0 = 空格"), cls: { dim: cells(0), bad: cells(2), cur: q.map((p) => p + "") } }),
        arr(q.map(([r, c]) => `${r},${c}`), { label: t("queue = the ring that spreads next", "佇列 = 下一輪向外擴散的一圈"), index: false, w: 46 }), vars({ minutes, fresh }));
      draw(t("Minute 0: every rotten orange goes into the queue. Here there is only one.", "第 0 分鐘：所有腐爛的橘子都放入佇列，這裡只有一顆。"));
      while (q.length && fresh) {
        const nxt = [];
        for (const [r, c] of q) for (const [dr, dc] of [[1, 0], [-1, 0], [0, 1], [0, -1]])
          if (g[r + dr]?.[c + dc] === 1) { g[r + dr][c + dc] = 2; fresh--; nxt.push([r + dr, c + dc]); }
        q = nxt; minutes++;
        draw(t(`Minute ${minutes}: one full sweep of the queue. ${nxt.length} more rot together${fresh ? "" : ", and no fresh orange is left"}.`, `第 ${minutes} 分鐘：把佇列完整處理一輪，${nxt.length} 顆同時腐爛${fresh ? "" : "，已沒有新鮮的橘子"}。`));
      }
      return fresh ? -1 : minutes;
    },
  },

  "level-order": {
    expect: [[3], [9, 20], [15, 7]],
    run({ t, step, graph, tree, arr }) {
      const N = (v, ...kids) => ({ id: "n" + v, v, label: String(v), kids });
      const root = N(3, N(9), N(20, N(15), N(7))), T = tree(root, { gapX: 64, gapY: 54 });
      const res = [], done = [];
      let q = [root];
      const draw = (cap, cls) => step(cap, graph(T.nodes, T.edges, { cls: { good: done, act: q.map((n) => n.id), ...cls } }),
        arr(q.map((n) => n.v), { label: t("queue", "佇列"), index: false, cls: { act: q.map((_, i) => i) } }),
        arr(res.map((l) => `[${l}]`), { label: t("result", "結果"), index: false, cls: { good: res.map((_, i) => i) } }));
      draw(t("Start with the root in the queue.", "一開始佇列中只有根節點。"));
      while (q.length) {
        const size = q.length, level = q.map((n) => n.v);
        done.push(...q.map((n) => n.id));
        q = q.flatMap((n) => n.kids);
        res.push(level);
        draw(q.length
          ? t(`The queue held ${size} node${size > 1 ? "s" : ""}, so pop exactly ${size}: level [${level}]. Their children now wait as the next level.`, `佇列原有 ${size} 個節點，就剛好取出 ${size} 個：該層為 [${level}]。它們的子節點排入佇列，成為下一層。`)
          : t(`Pop exactly ${size}: level [${level}]. No children, so the queue is empty and we are done.`, `剛好取出 ${size} 個：該層為 [${level}]。沒有子節點，佇列已空，結束。`));
      }
      return res;
    },
  },

  "matrix-01": {
    expect: [[0, 0, 0], [0, 1, 0], [1, 2, 1]],
    run({ t, step, grid, row }) {
      const m = [[0, 0, 0], [0, 1, 0], [1, 1, 1]], dist = m.map((r) => r.map((v) => (v ? "?" : 0)));
      let q = m.flatMap((r, y) => r.map((v, x) => (v ? null : [y, x])).filter(Boolean)), d = 0;
      const draw = (cap) => step(cap, row(grid(m, { label: t("input", "輸入") }),
        grid(dist, { label: "dist", cls: { good: dist.flatMap((r, y) => r.map((v, x) => (v === "?" ? null : y + "," + x)).filter(Boolean)), cur: q.map((p) => p + "") } })));
      draw(t("All the zeros start in the queue together, at distance 0.", "所有 0 同時放入佇列，距離都是 0。"));
      while (q.length) {
        const nxt = [];
        for (const [r, c] of q) for (const [dr, dc] of [[1, 0], [-1, 0], [0, 1], [0, -1]])
          if (dist[r + dr]?.[c + dc] === "?") { dist[r + dr][c + dc] = dist[r][c] + 1; nxt.push([r + dr, c + dc]); }
        q = nxt; d++;
        if (q.length) draw(t(`The wave moves out one step: ${q.length} cell${q.length > 1 ? "s" : ""} reached for the first time, so the distance is ${d}.`, `波前往外一步：${q.length} 個格子首次被到達，因此距離為 ${d}。`));
      }
      draw(t("The queue is empty and every cell has its shortest distance.", "佇列已空，每個格子都得到最短距離。"));
      return dist;
    },
  },

  "open-lock": {
    expect: 6,
    run({ t, step, arr, vars }) {
      const dead = ["0201", "0101", "0102", "1212", "2002"], target = "0202";
      const parent = { "0000": null }, levels = [["0000"]];
      const turns = (s) => [0, 1, 2, 3].flatMap((i) => [1, 9].map((d) => s.slice(0, i) + ((+s[i] + d) % 10) + s.slice(i + 1)));
      while (!(target in parent)) {
        const nxt = [];
        for (const s of levels[levels.length - 1]) for (const n of turns(s)) if (!(n in parent) && !dead.includes(n)) { parent[n] = s; nxt.push(n); }
        levels.push(nxt);
      }
      const path = [];
      for (let s = target; s; s = parent[s]) path.unshift(s);
      const seen = (d) => levels.slice(0, d + 1).reduce((a, l) => a + l.length, 0);
      const first = turns("0000");
      step(t("Each code is a node. From `0000`, turning one wheel up or down gives 8 neighbours.", "每個密碼是一個節點。從 `0000` 轉動一個轉輪（上或下）可得到 8 個鄰居。"),
        arr(["0000"], { label: t("start", "起點"), index: false, w: 58, cls: { cur: 0 } }), arr(first, { label: t("one turn away", "轉一次可到"), index: false, w: 50, cls: { act: first.map((_, i) => i) } }),
        arr(dead, { label: t("deadends", "死鎖密碼"), index: false, w: 58, cls: { bad: dead.map((_, i) => i) } }));
      for (let d = 1; d < path.length; d++) {
        const wheel = [0, 1, 2, 3].find((i) => path[d][i] !== path[d - 1][i]), last = d === path.length - 1;
        const blocked = turns(path[d]).filter((n) => dead.includes(n));
        step(last ? t(`Level ${d} reaches \`${target}\` for the first time, so ${d} is the fewest moves.`, `第 ${d} 層首次到達 \`${target}\`，因此最少需要 ${d} 步。`)
          : t(`Level ${d}: BFS adds ${levels[d].length} new codes. We follow the one that will lead to the target: \`${path[d]}\`${blocked.length ? `. Next to it, ${blocked.join(", ")} ${blocked.length > 1 ? "are" : "is"} dead` : ""}.`,
            `第 ${d} 層：BFS 新增 ${levels[d].length} 個密碼。我們跟著會通往目標的那一個：\`${path[d]}\`${blocked.length ? `。它旁邊的 ${blocked.join("、")} 是死鎖` : ""}。`),
        arr([...path[d]], { label: t("wheels", "轉輪"), index: false, cls: last ? { good: [0, 1, 2, 3] } : { cur: wheel } }),
        arr(path.slice(0, d + 1), { label: t("path so far (index = number of moves)", "目前路徑（索引 = 步數）"), w: 58, cls: { act: path.map((_, i) => i).slice(0, d), [last ? "good" : "cur"]: last ? path.map((_, i) => i) : d } }),
        arr(dead, { label: t("deadends", "死鎖密碼"), index: false, w: 58, cls: { bad: dead.map((c, i) => (blocked.includes(c) ? i : -1)) } }),
        vars({ [t("codes seen", "已看過的密碼")]: seen(d) }));
      }
      return path.length - 1;
    },
  },

  /* ===================== DFS ===================== */
  "clone-graph": {
    expect: { 1: [2, 4], 2: [1, 3], 3: [2, 4], 4: [1, 3] },
    run({ t, step, graph, row, arr }) {
      const adj = { 1: [2, 4], 2: [1, 3], 3: [2, 4], 4: [1, 3] };
      const xy = { 1: [30, 24], 2: [130, 24], 3: [130, 114], 4: [30, 114] }, clones = {}, stack = [];
      const draw = (cap, cur, reused) => {
        const own = Object.entries(clones).flatMap(([a, l]) => l.map((b) => [a, String(b), { dir: 1, bend: clones[b]?.includes(+a) ? 9 : 0, cls: "good" }]));
        step(cap, row(
          graph(Object.fromEntries(Object.entries(xy).map(([k, p]) => [k, [...p, k]])), [[1, 2], [2, 3], [3, 4], [4, 1]], { label: t("original", "原圖"), w: 160, h: 140, cls: { act: stack, cur } }),
          graph(Object.fromEntries(Object.keys(clones).map((k) => [k, [...xy[k], k + "′"]])), own, { label: t("copy", "副本"), w: 160, h: 140, cls: { good: Object.keys(clones), cur: reused } })),
        arr(stack.map((k) => `dfs(${k})`), { label: t("call stack", "呼叫堆疊"), index: false, w: 62 }));
      };
      const dfs = (n) => {
        clones[n] = [];
        stack.push(n);
        draw(t(`dfs(${n}): make ${n}′ and record it in the map before looking at the neighbours [${adj[n]}].`, `dfs(${n})：先建立 ${n}′ 並記錄到對應表，再處理鄰居 [${adj[n]}]。`), n);
        for (const nb of adj[n]) {
          const known = nb in clones;
          if (!known) dfs(nb);
          clones[n].push(nb);
          draw(known
            ? t(`${n} → ${nb}: ${nb} is already in the map, so link to the existing ${nb}′. This is what stops the endless loop.`, `${n} → ${nb}：${nb} 已在對應表中，直接連到現有的 ${nb}′。這就是避免無限迴圈的關鍵。`)
            : t(`dfs(${nb}) returned ${nb}′: add it to the neighbours of ${n}′.`, `dfs(${nb}) 回傳 ${nb}′：加入 ${n}′ 的鄰居。`), n, nb);
        }
        stack.pop();
      };
      dfs(1);
      draw(t("Every node was cloned once and every edge copied: an independent graph with the same shape.", "每個節點只複製一次，每條邊也都複製完成：結構相同但完全獨立的圖。"));
      return clones;
    },
  },

  "max-area-island": {
    expect: 3,
    run({ t, step, grid, vars }) {
      const g = [[1, 1, 0, 0], [1, 0, 0, 1], [0, 0, 1, 1]];
      let best = 0, area = 0, sunk = [], isle = [];
      const draw = (cap, cur) => step(cap, grid(g, { index: true, cls: { dim: sunk, act: isle, cur } }), vars({ [t("this island", "這座島")]: area, best }));
      const dfs = (r, c) => {
        if (!g[r]?.[c]) return 0;
        g[r][c] = 0; area++; isle.push(r + "," + c);
        draw(area === 1
          ? t(`The scan meets land at (${r},${c}): start a DFS. Sink the cell (set it to 0) and count it.`, `掃描在 (${r},${c}) 遇到陸地：開始 DFS。將該格沉沒（設為 0）並計數。`)
          : t(`DFS reaches (${r},${c}): sink it, area = ${area}.`, `DFS 到達 (${r},${c})：沉沒，面積 = ${area}。`), r + "," + c);
        return 1 + dfs(r + 1, c) + dfs(r - 1, c) + dfs(r, c + 1) + dfs(r, c - 1);
      };
      draw(t("Scan row by row, looking for a 1.", "逐列掃描，尋找 1。"));
      for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) if (g[r][c]) {
        area = 0; isle = [];
        const a = dfs(r, c);
        best = Math.max(best, a);
        draw(t(`No land left next to it: this island has area ${a}, best = ${best}.`, `旁邊已沒有陸地：這座島面積為 ${a}，best = ${best}。`));
        sunk.push(...isle);
      }
      isle = [];
      draw(t(`The rest of the grid is water. Largest area: ${best}.`, `其餘都是水。最大面積：${best}。`));
      return best;
    },
  },

  "pacific-atlantic": {
    expect: [[0, 4], [1, 3], [1, 4], [2, 2], [3, 0], [3, 1], [4, 0]],
    run({ t, step, grid }) {
      const h = [[1, 2, 2, 3, 5], [3, 2, 3, 4, 4], [2, 4, 5, 3, 1], [6, 7, 1, 4, 5], [5, 1, 1, 2, 4]], five = [0, 1, 2, 3, 4];
      const flood = (starts, name) => {
        const seen = new Set(starts.map(String));
        let wave = starts.map((p) => p), n = 0;
        step(t(`${name[0]}: start from every cell on its two edges and walk uphill (water flows the other way).`, `${name[1]}：從它兩側邊界的所有格子出發，往高處走（水則反向流下來）。`), grid(h, { index: true, cls: { act: [...seen], cur: wave.map(String) } }));
        while (wave.length) {
          const nxt = [];
          for (const [r, c] of wave) for (const [dr, dc] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
            const R = r + dr, C = c + dc;
            if (h[R]?.[C] >= h[r][c] && !seen.has(R + "," + C)) { seen.add(R + "," + C); nxt.push([R, C]); }
          }
          wave = nxt;
          if (wave.length) step(t(`${name[0]}: move on to neighbours that are as high or higher. New: ${wave.map((p) => `(${p})`).join(" ")}.`, `${name[1]}：往同高或更高的相鄰格子前進。新增：${wave.map((p) => `(${p})`).join(" ")}。`), grid(h, { index: true, cls: { act: [...seen], cur: wave.map(String) } }));
        }
        return seen;
      };
      const uniq = (l) => [...new Map(l.map((p) => [p + "", p])).values()];
      const pac = flood(uniq([...five.map((r) => [r, 0]), ...five.map((c) => [0, c])]), ["Pacific (top and left)", "太平洋（上方與左側）"]);
      const atl = flood(uniq([...five.map((r) => [r, 4]), ...five.map((c) => [4, c])]), ["Atlantic (bottom and right)", "大西洋（下方與右側）"]);
      const both = five.flatMap((r) => five.map((c) => [r, c])).filter((p) => pac.has(p + "") && atl.has(p + ""));
      step(t(`Cells in both sets can drain to both oceans: ${both.length} cells. (The code goes depth-first; the order differs but the sets are the same.)`, `同時在兩個集合中的格子可流向兩個海洋，共 ${both.length} 格。（程式碼以深度優先走訪；順序不同，但集合相同。）`), grid(h, { index: true, cls: { good: both.map(String) } }));
      return both;
    },
  },

  /* ===================== binary search ===================== */
  "koko": {
    expect: 4,
    run({ t, step, arr, vars, span }) {
      const piles = [3, 6, 7, 11], H = 8, speeds = span(1, 11);
      let lo = 1, hi = 11;
      const out = () => [...span(0, lo - 2), ...span(hi, 10)];
      step(t("The possible answers are the speeds 1 to 11 (the largest pile). Slow speeds fail, fast ones work: search for the border.", "可能的答案是速度 1 到 11（最大的一堆）。慢的不行、快的可以：要找的是分界點。"),
        arr(speeds, { label: t("speed k", "速度 k"), index: false, cls: { act: span(0, 10) }, ptr: { lo: 0, hi: 10, mid: null } }), arr(piles, { label: t("piles", "香蕉堆"), index: false }), arr(["?", "?", "?", "?"], { label: t("hours per pile", "每堆所需小時"), index: false }), vars({ [t("total", "總時數")]: "?", h: H }));
      while (lo < hi) {
        const mid = (lo + hi) >> 1, hrs = piles.map((p) => Math.ceil(p / mid)), sum = hrs.reduce((a, b) => a + b), ok = sum <= H;
        step(ok ? t(`Speed ${mid}: ${hrs.join(" + ")} = ${sum} ≤ 8 hours. It works, so the answer is ${mid} or slower: \`hi = ${mid}\`.`, `速度 ${mid}：${hrs.join(" + ")} = ${sum} ≤ 8 小時，可行。答案是 ${mid} 或更慢：\`hi = ${mid}\`。`)
          : t(`Speed ${mid}: ${hrs.join(" + ")} = ${sum} > 8 hours. Too slow, so the answer is faster: \`lo = ${mid + 1}\`.`, `速度 ${mid}：${hrs.join(" + ")} = ${sum} > 8 小時，太慢。答案更快：\`lo = ${mid + 1}\`。`),
        arr(speeds, { label: t("speed k", "速度 k"), index: false, cls: { act: span(lo - 1, hi - 1), dim: out(), [ok ? "good" : "bad"]: mid - 1 }, ptr: { lo: lo - 1, hi: hi - 1, mid: mid - 1 } }),
        arr(piles, { label: t("piles", "香蕉堆"), index: false }), arr(hrs, { label: t("hours per pile", "每堆所需小時"), index: false }), vars({ [t("total", "總時數")]: [sum, ok ? "good" : "bad"], h: H }));
        ok ? (hi = mid) : (lo = mid + 1);
      }
      const hrs = piles.map((p) => Math.ceil(p / lo));
      step(t(`\`lo\` and \`hi\` meet at ${lo}: the slowest speed that works.`, `\`lo\` 與 \`hi\` 在 ${lo} 相遇：可行的最慢速度。`),
        arr(speeds, { label: t("speed k", "速度 k"), index: false, cls: { dim: out(), good: lo - 1 }, ptr: { lo: lo - 1, hi: hi - 1, mid: null } }), arr(piles, { label: t("piles", "香蕉堆"), index: false }), arr(hrs, { label: t("hours per pile", "每堆所需小時"), index: false }), vars({ [t("total", "總時數")]: [hrs.reduce((a, b) => a + b), "good"], h: H }));
      return lo;
    },
  },

  "rotated-min": {
    expect: 0,
    run({ t, step, bars, span }) {
      const a = [4, 5, 6, 7, 0, 1, 2];
      let lo = 0, hi = 6;
      while (lo < hi) {
        const mid = (lo + hi) >> 1, right = a[mid] > a[hi];
        step(right ? t(`nums[mid] = ${a[mid]} > nums[hi] = ${a[hi]}: the drop is to the right of mid, so \`lo = ${mid + 1}\`.`, `nums[mid] = ${a[mid]} > nums[hi] = ${a[hi]}：斷點在 mid 右側，因此 \`lo = ${mid + 1}\`。`)
          : t(`nums[mid] = ${a[mid]} ≤ nums[hi] = ${a[hi]}: this part is sorted, so the minimum is mid or left of it: \`hi = ${mid}\`.`, `nums[mid] = ${a[mid]} ≤ nums[hi] = ${a[hi]}：這一段已排序，最小值在 mid 或其左側：\`hi = ${mid}\`。`),
        bars(a, { cls: { act: span(lo, hi), dim: [...span(0, lo - 1), ...span(hi + 1, 6)], cur: [mid, hi] }, ptr: { lo, hi, mid } }));
        right ? (lo = mid + 1) : (hi = mid);
      }
      step(t(`One bar left: the minimum is ${a[lo]}, at index ${lo}.`, `只剩一個：最小值為 ${a[lo]}，位於索引 ${lo}。`), bars(a, { cls: { dim: span(0, 6), good: lo }, ptr: { lo, hi, mid: null } }));
      return a[lo];
    },
  },

  "first-last": {
    expect: [3, 4],
    run({ t, step, arr, vars, span }) {
      const a = [5, 7, 7, 8, 8, 10], x = 8, found = [];
      const search = (name, goRight, what) => {
        let lo = 0, hi = a.length;
        while (lo < hi) {
          const mid = (lo + hi) >> 1, r = goRight(a[mid]);
          step(t(`${name}: find the first value ${what}. ${a[mid]} is ${r ? "not, so look right" : "one, so it or something further left is the answer"}: \`${r ? `lo = ${mid + 1}` : `hi = ${mid}`}\`.`,
            `${name}：找第一個 ${what} 的值。${a[mid]} ${r ? "不符合，往右找" : "符合，答案是它或更左邊"}：\`${r ? `lo = ${mid + 1}` : `hi = ${mid}`}\`。`),
          arr(a, { cls: { act: span(lo, hi - 1), dim: [...span(0, lo - 1), ...span(hi, 5)], cur: mid }, ptr: { lo, hi, mid } }), vars({ target: x, first: found[0] ?? "?", last: "?" }));
          r ? (lo = mid + 1) : (hi = mid);
        }
        return lo;
      };
      found.push(search("lower_bound", (v) => v < x, "≥ 8"));
      step(t(`lower_bound lands on index ${found[0]}, and it holds 8, so the target exists. Now search for its end.`, `lower_bound 停在索引 ${found[0]}，該處是 8，所以目標存在。接著找結尾。`), arr(a, { cls: { good: found[0] }, ptr: { lo: found[0], hi: null, mid: null } }), vars({ target: x, first: [found[0], "good"], last: "?" }));
      const ub = search("upper_bound", (v) => v <= x, "> 8");
      found.push(ub - 1);
      step(t(`upper_bound lands on index ${ub}, one past the last 8. Answer: [${found}].`, `upper_bound 停在索引 ${ub}，是最後一個 8 的下一格。答案：[${found}]。`), arr(a, { cls: { good: span(...found) }, ptr: { lo: ub, hi: null, mid: null } }), vars({ target: x, first: [found[0], "good"], last: [found[1], "good"] }));
      return found;
    },
  },

  "matrix-search": {
    expect: true,
    run({ t, step, arr, grid, span }) {
      const m = [[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], n = 4, flat = m.flat(), x = 3;
      let lo = 0, hi = 11;
      const rc = (k) => (k >> 2) + "," + (k % n);
      const draw = (cap, mid, state) => {
        const out = [...span(0, lo - 1), ...span(hi + 1, 11)], act = span(lo, hi);
        step(cap, grid(m, { index: true, cls: { act: act.map(rc), dim: out.map(rc), [state]: mid == null ? [] : rc(mid) } }),
          arr(flat, { label: t("the same cells read as one sorted array", "同樣的格子視為一個排序陣列"), cls: { act, dim: out, [state]: mid }, ptr: { lo, hi, mid } }));
      };
      draw(t("Target 3. Row after row, the matrix is one sorted array of 12 values.", "目標為 3。逐列讀下來，矩陣就是一個有 12 個值的排序陣列。"), null, "cur");
      while (lo <= hi) {
        const mid = (lo + hi) >> 1, v = flat[mid], where = `k = ${mid} → (${mid} / 4, ${mid} % 4) = (${mid >> 2}, ${mid % n})`;
        if (v === x) { draw(t(`${where} holds 3: found.`, `${where} 的值為 3：找到了。`), mid, "good"); return true; }
        draw(v < x ? t(`${where} holds ${v} < 3: go right.`, `${where} 的值為 ${v} < 3：往右。`) : t(`${where} holds ${v} > 3: go left.`, `${where} 的值為 ${v} > 3：往左。`), mid, "cur");
        v < x ? (lo = mid + 1) : (hi = mid - 1);
      }
      return false;
    },
  },

  /* ===================== divide and conquer ===================== */
  "merge-sort": {
    expect: [1, 2, 3, 5],
    run({ t, step, graph, tree, arr, row, span }) {
      const make = (v, id) => ({ id, v, label: v.join(" "), kids: v.length > 1 ? [make(v.slice(0, v.length >> 1), id + "L"), make(v.slice(v.length >> 1), id + "R")] : [] });
      const root = make([5, 2, 3, 1], "r"), shown = new Set(["r"]), done = [];
      const draw = (cap, cur, merge) => {
        const T = tree(root, { gapX: 62, gapY: 52 });
        const keep = Object.fromEntries(Object.entries(T.nodes).filter(([k]) => shown.has(k)));
        const m = merge && row(arr(merge.L, { label: t("left half", "左半"), index: false, cls: { dim: span(0, merge.i - 1), cur: merge.i } }), arr(merge.R, { label: t("right half", "右半"), index: false, cls: { dim: span(0, merge.j - 1), cur: merge.j } }), arr(merge.out, { label: t("merged", "合併結果"), index: false, cls: { good: span(0, merge.out.length - 1) } }));
        step(cap, graph(keep, T.edges.filter(([, b]) => shown.has(b)), { cls: { good: done, cur }, w: 260, h: 142 }), m || arr([], { label: " ", index: false, empty: " " }));
      };
      const sort = (n) => {
        if (n.v.length === 1) { done.push(n.id); return; }
        n.kids.forEach((k) => shown.add(k.id));
        draw(t(`Split [${n.v}] into [${n.kids[0].v}] and [${n.kids[1].v}].${n.v.length === 2 ? " Single elements are already sorted." : ""}`, `把 [${n.v}] 分成 [${n.kids[0].v}] 與 [${n.kids[1].v}]。${n.v.length === 2 ? "單一元素本身已排序。" : ""}`), n.id);
        n.kids.forEach(sort);
        const [L, R] = n.kids.map((k) => k.v), out = [];
        let i = 0, j = 0;
        while (i < L.length && j < R.length) {
          const left = L[i] <= R[j];
          const cap = t(`Merge: compare ${L[i]} and ${R[j]}, take ${left ? L[i] : R[j]}.`, `合併：比較 ${L[i]} 與 ${R[j]}，取 ${left ? L[i] : R[j]}。`);
          out.push(left ? L[i++] : R[j++]);
          draw(cap, n.id, { L, R, i, j, out });
        }
        out.push(...L.slice(i), ...R.slice(j));
        n.v = out; n.label = out.join(" ");
        done.push(n.id);
        draw(t(`One half is used up; copy the rest. Sorted: [${out}].`, `其中一半用完，複製剩下的。已排序：[${out}]。`), null, { L, R, i: L.length, j: R.length, out });
      };
      sort(root);
      return root.v;
    },
  },

  "quickselect": {
    expect: 5,
    run({ t, step, arr, vars, span }) {
      const a = [3, 2, 1, 5, 6, 4], target = a.length - 2;
      let lo = 0, hi = 5;
      const V = () => vars({ target, k: 2 });
      step(t("The 2nd largest of 6 values belongs at sorted index 6 − 2 = 4. (The code picks a random pivot; here we simply take the last element.)", "6 個值中第 2 大的值，排序後位於索引 6 − 2 = 4。（程式碼隨機選樞軸；這裡直接取最後一個元素。）"), arr(a, { cls: { act: span(0, 5) }, ptr: { lo, hi, target } }), V());
      while (lo <= hi) {
        const pivot = a[hi];
        let store = lo;
        const out = [...span(0, lo - 1), ...span(hi + 1, 5)];
        for (let j = lo; j < hi; j++) {
          const less = a[j] < pivot, v = a[j];
          if (less) { [a[store], a[j]] = [a[j], a[store]]; store++; }
          step(less ? t(`${v} < pivot ${pivot}: put it in the "smaller" zone, which now ends before \`store\`.`, `${v} < 樞軸 ${pivot}：放入「較小」區，該區到 \`store\` 之前為止。`) : t(`${v} ≥ pivot ${pivot}: leave it.`, `${v} ≥ 樞軸 ${pivot}：留在原處。`),
            arr(a, { cls: { dim: out, act: span(lo, store - 1), bad: hi, cur: j }, ptr: { store, j, pivot: hi } }), V());
        }
        [a[store], a[hi]] = [a[hi], a[store]];
        const hit = store === target;
        step(hit ? t(`Pivot ${pivot} lands on index ${store}, exactly the target: it is the answer, without sorting the rest.`, `樞軸 ${pivot} 落在索引 ${store}，正是目標：它就是答案，其餘不必排序。`)
          : t(`Pivot ${pivot} lands on its final index ${store}. The target 4 is to the ${store < target ? "right" : "left"}, so ignore the other side completely.`, `樞軸 ${pivot} 落在最終索引 ${store}。目標 4 在${store < target ? "右" : "左"}側，另一側完全不用處理。`),
        arr(a, { cls: { dim: [...out, ...(hit ? [...span(lo, hi)] : store < target ? span(lo, store) : span(store, hi))], good: store }, ptr: { store, target, pivot: null } }), V());
        if (hit) return a[store];
        store < target ? (lo = store + 1) : (hi = store - 1);
      }
    },
  },

  "count-smaller": {
    expect: [2, 1, 1, 0],
    run({ t, step, arr, row, vars, span }) {
      const a = [5, 2, 6, 1], counts = [0, 0, 0, 0], idx = [0, 1, 2, 3];
      const draw = (cap, m, hot) => step(cap, arr(a, { label: "nums", cls: { cur: hot } }), arr(counts, { label: t("counts (smaller to the right)", "counts（右側較小的個數）"), index: false, cls: { good: hot } }),
        ...(m ? [row(arr(m.L.map((i) => a[i]), { label: t("left half", "左半"), index: false, cls: { dim: span(0, m.i - 1), cur: m.i } }), arr(m.R.map((i) => a[i]), { label: t("right half", "右半"), index: false, cls: { dim: span(0, m.j - 1), cur: m.j } }), arr(m.out.map((i) => a[i]), { label: t("merged", "合併結果"), index: false, cls: { act: span(0, m.out.length - 1) } })), vars({ right_smaller: m.rs })] : []));
      const sort = (lo, hi) => {
        if (hi - lo <= 1) return;
        const mid = (lo + hi) >> 1;
        sort(lo, mid); sort(mid, hi);
        const m = { L: idx.slice(lo, mid), R: idx.slice(mid, hi), i: 0, j: 0, out: [], rs: 0 };
        draw(t(`Merge the sorted halves [${m.L.map((i) => a[i])}] and [${m.R.map((i) => a[i])}]. Everything in the right half stands to the right of the left half in the original array.`, `合併已排序的兩半 [${m.L.map((i) => a[i])}] 與 [${m.R.map((i) => a[i])}]。右半的元素在原陣列中都位於左半的右側。`), m);
        while (m.i < m.L.length || m.j < m.R.length) {
          const l = m.L[m.i], r = m.R[m.j];
          if (m.i < m.L.length && !(m.j < m.R.length && a[r] < a[l])) {
            counts[l] += m.rs; m.i++; m.out.push(l);
            draw(t(`${a[l]} is placed after ${m.rs} value${m.rs === 1 ? "" : "s"} from the right half, all smaller: add ${m.rs} to its count.`, `${a[l]} 放入前，右半已有 ${m.rs} 個較小的值先放入：它的計數加 ${m.rs}。`), m, l);
          } else {
            const more = m.i < m.L.length;
            m.j++; m.out.push(r);
            if (more) m.rs++;
            draw(more ? t(`${a[r]} comes from the right and goes first: it is smaller than every value still waiting on the left.`, `${a[r]} 來自右半且先放入：它比左半所有尚未放入的值都小。`) : t(`Left half is empty: copy ${a[r]}, nothing to count.`, `左半已空：直接複製 ${a[r]}，不必計數。`), m);
          }
        }
        idx.splice(lo, hi - lo, ...m.out);
      };
      sort(0, 4);
      draw(t(`Sorted, and the counts came for free: [${counts}].`, `排序完成，計數也順便得到：[${counts}]。`), null, [0, 1, 2, 3]);
      return counts;
    },
  },

  /* ===================== dynamic programming ===================== */
  "house-robber": {
    expect: 12,
    run({ t, step, arr, span }) {
      const a = [2, 7, 9, 3, 1], dp = [];
      a.forEach((x, i) => {
        const skip = dp[i - 1] ?? 0, take = (dp[i - 2] ?? 0) + x, rob = take > skip;
        dp.push(Math.max(skip, take));
        step(t(`House ${i}: skip it and keep ${skip}, or rob it for ${dp[i - 2] ?? 0} + ${x} = ${take}. ${rob ? "Rob" : "Skip"}: dp[${i}] = ${dp[i]}.`, `房屋 ${i}：跳過則維持 ${skip}，搶則為 ${dp[i - 2] ?? 0} + ${x} = ${take}。選擇${rob ? "搶" : "跳過"}：dp[${i}] = ${dp[i]}。`),
          arr(a, { label: t("money in each house", "每間房屋的金額"), w: 44, cls: { cur: i } }),
          arr([...dp, ...Array(4 - i).fill("")], { label: t("dp[i] = best using houses 0..i", "dp[i] = 只考慮房屋 0..i 的最佳值"), w: 44, cls: { act: [rob ? i - 2 : i - 1], good: i } }));
      });
      const picked = [];
      for (let i = 4; i >= 0;) if (dp[i] === (dp[i - 1] ?? 0)) i--; else { picked.unshift(i); i -= 2; }
      step(t(`Best loot ${dp[4]}, from houses ${picked.join(", ")}: ${picked.map((i) => a[i]).join(" + ")}. No two are neighbours.`, `最高金額 ${dp[4]}，來自房屋 ${picked.join("、")}：${picked.map((i) => a[i]).join(" + ")}。彼此都不相鄰。`), arr(a, { label: t("money in each house", "每間房屋的金額"), w: 44, cls: { good: picked, dim: span(0, 4).filter((i) => !picked.includes(i)) } }), arr(dp, { label: "dp", w: 44, cls: { good: 4 } }));
      return dp[4];
    },
  },

  "lis": {
    expect: 4,
    run({ t, step, arr, span }) {
      const a = [10, 9, 2, 5, 3, 7, 101, 18], tails = [];
      a.forEach((x, n) => {
        let i = tails.findIndex((v) => v >= x);
        const add = i < 0, old = tails[i];
        if (add) i = tails.length;
        tails[i] = x;
        step(add ? (n ? t(`${x} is larger than every tail: it extends the longest chain, now length ${tails.length}.`, `${x} 比所有尾端都大：延長最長的序列，長度變為 ${tails.length}。`) : t(`${x} starts a chain of length 1.`, `${x} 開始一個長度 1 的序列。`))
          : t(`${x} replaces ${old}, the first tail ≥ ${x}: a chain of length ${i + 1} can now end lower, which is easier to extend.`, `${x} 取代 ${old}（第一個 ≥ ${x} 的尾端）：長度 ${i + 1} 的序列能以更小的值結尾，更容易延長。`),
        arr(a, { label: "nums", w: 44, cls: { dim: span(0, n - 1), cur: n } }), arr([...tails, ...Array(5 - tails.length).fill("")], { label: t("tails[k] = smallest end of a chain of length k + 1", "tails[k] = 長度 k + 1 的序列可能的最小結尾"), w: 44, cls: { act: span(0, tails.length - 1), good: i } }));
      });
      step(t(`The number of tails is the answer: ${tails.length}. (\`tails\` itself is not always a real subsequence, only its length counts.)`, `tails 的個數就是答案：${tails.length}。（\`tails\` 本身不一定是真正的子序列，只有長度有意義。）`), arr(a, { label: "nums", w: 44 }), arr(tails, { label: "tails", w: 44, cls: { good: span(0, tails.length - 1) } }));
      return tails.length;
    },
  },

  "unique-paths": {
    expect: 28,
    run({ t, step, grid }) {
      const dp = Array.from({ length: 3 }, (_, r) => Array.from({ length: 7 }, (_, c) => (r && c ? "" : 1)));
      const edge = dp.flatMap((r, y) => r.map((v, x) => (v ? y + "," + x : null)).filter(Boolean));
      step(t("Along the top row and left column there is only one way: straight ahead.", "最上列與最左欄都只有一種走法：一直直走。"), grid(dp, { index: true, cls: { good: edge } }));
      for (let r = 1; r < 3; r++) for (let c = 1; c < 7; c++) {
        dp[r][c] = dp[r - 1][c] + dp[r][c - 1];
        const end = r === 2 && c === 6;
        step(t(`Cell (${r},${c}): ${dp[r - 1][c]} from above + ${dp[r][c - 1]} from the left = ${dp[r][c]}.${end ? " That is the finish: 28 paths." : ""}`, `格子 (${r},${c})：上方 ${dp[r - 1][c]} + 左方 ${dp[r][c - 1]} = ${dp[r][c]}。${end ? "這裡就是終點：共 28 條路徑。" : ""}`),
          grid(dp, { index: true, cls: { act: [r - 1 + "," + c, r + "," + (c - 1)], [end ? "good" : "cur"]: r + "," + c } }));
      }
      return dp[2][6];
    },
  },

  "word-break": {
    expect: true,
    run({ t, step, arr, row, span }) {
      const s = "leetcode", words = ["leet", "code"], dp = [true, ...Array(8).fill("")];
      const show = () => dp.map((v) => (v === "" ? "" : v ? "T" : "F"));
      const draw = (cap, seg, i, from) => step(cap, row(arr([...s], { label: "s", cls: seg ? { good: span(seg[0], seg[1] - 1) } : i ? { act: span(0, i - 1) } : {} }), arr(words, { label: t("dictionary", "字典"), index: false, cls: { good: seg ? words.indexOf(s.slice(...seg)) : -1 } })),
        arr(show(), { label: t("dp[i]: can the first i letters be split?", "dp[i]：前 i 個字母能否切分？"), cls: { act: from, [dp[i] === true ? "good" : "cur"]: i } }));
      draw(t("dp[0] is true: the empty prefix needs no words.", "dp[0] 為 true：空字串不需要任何單字。"), null, 0);
      for (let i = 1; i <= 8; i++) {
        const j = span(0, i - 1).find((k) => dp[k] && words.includes(s.slice(k, i)));
        dp[i] = j != null;
        if (dp[i]) draw(t(`i = ${i}: dp[${j}] is true and "${s.slice(j, i)}" is a word, so dp[${i}] is true.`, `i = ${i}：dp[${j}] 為 true 且「${s.slice(j, i)}」是單字，因此 dp[${i}] 為 true。`), [j, i], i, j);
        else {
          const tried = span(0, i - 1).filter((k) => dp[k]).map((k) => `"${s.slice(k, i)}"`);
          draw(t(`i = ${i}: from the true positions the last piece would be ${tried.join(" or ")}, not in the dictionary. dp[${i}] is false.`, `i = ${i}：從為 true 的位置切，最後一段會是 ${tried.join(" 或 ")}，不在字典中。dp[${i}] 為 false。`), null, i, span(0, i - 1).filter((k) => dp[k]));
        }
      }
      return dp[8];
    },
  },

  /* ===================== backtracking ===================== */
  "permutations": {
    expect: [[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]],
    run({ t, step, graph, tree, arr }) {
      const nums = [1, 2, 3], res = [], done = [], visited = ["p"];
      const make = (path) => ({ id: "p" + path.join(""), label: path.join("") || "·", path, kids: nums.filter((n) => !path.includes(n)).map((n) => make([...path, n])) });
      const root = make([]), T = tree(root, { gapX: 54, gapY: 52 });
      const draw = (cap, n, line) => step(cap, graph(Object.fromEntries(Object.entries(T.nodes).filter(([k]) => visited.includes(k))), T.edges.filter(([, b]) => visited.includes(b)), { cls: { dim: visited.filter((v) => !line.includes(v) && !done.includes(v)), good: done, act: line, cur: n.id }, w: 330, h: 196 }),
        arr(nums, { label: t("used so far", "已使用"), index: false, cls: { act: nums.map((x, i) => (n.path.includes(x) ? i : -1)) } }), arr(res.map((p) => p.join("")), { label: t("results", "結果"), index: false, w: 46, cls: { good: res.map((_, i) => i) } }));
      const go = (n, line) => {
        if (!visited.includes(n.id)) visited.push(n.id);
        if (!n.kids.length) {
          res.push(n.path); done.push(n.id);
          draw(t(`All three are placed: record ${n.path.join(", ")}, then undo the last choices and go back up.`, `三個都放好了：記錄 ${n.path.join("、")}，然後撤銷選擇往上回溯。`), n, line);
          return;
        }
        draw(n.path.length ? t(`Choose ${n.path[n.path.length - 1]}. Still free: ${n.kids.map((k) => k.path[k.path.length - 1]).join(", ")}.`, `選擇 ${n.path[n.path.length - 1]}。還可用：${n.kids.map((k) => k.path[k.path.length - 1]).join("、")}。`) : t("Start with an empty path. Each level of the tree fills one position.", "從空的路徑開始。樹的每一層決定一個位置。"), n, line);
        n.kids.forEach((k) => go(k, [...line, k.id]));
      };
      go(root, ["p"]);
      return res;
    },
  },

  "combination-sum": {
    expect: [[2, 2, 3], [7]],
    run({ t, step, graph, tree, arr }) {
      const c = [2, 3, 6, 7], res = [], good = [], bad = [], visited = [];
      const make = (path, start, remain) => ({ id: "c" + path.join("_"), label: String(remain), path, remain, start, elabel: path[path.length - 1], kids: remain ? c.map((x, i) => (i >= start && x <= remain ? make([...path, x], i, remain - x) : null)).filter(Boolean) : [] });
      const root = make([], 0, 7), T = tree(root, { gapX: 58, gapY: 58 });
      const draw = (cap, n) => step(cap, graph(Object.fromEntries(Object.entries(T.nodes).filter(([k]) => visited.includes(k))), T.edges.filter(([, b]) => visited.includes(b)), { label: t("node = amount still needed, edge = number chosen", "節點 = 還需要的數值，邊 = 選擇的數字"), cls: { bad, good, cur: n.id }, w: 330, h: 272 }),
        arr(n.path, { label: t("path", "目前路徑"), index: false, cls: { act: n.path.map((_, i) => i) } }), arr(res.map((p) => p.join("+")), { label: t("results", "結果"), index: false, w: 66, cls: { good: res.map((_, i) => i) } }));
      const go = (n) => {
        visited.push(n.id);
        if (!n.remain) { res.push(n.path); good.push(n.id); draw(t(`Nothing left to reach: ${n.path.join(" + ")} = 7. Record it.`, `剩餘為 0：${n.path.join(" + ")} = 7，記錄下來。`), n); return; }
        if (!n.kids.length) {
          draw(t(`${n.remain} left, but only numbers from ${c[n.start]} up are allowed here, and all are too big. Dead end, go back.`, `還差 ${n.remain}，但這裡只能用 ${c[n.start]} 以上的數字，全都太大。死路，回溯。`), n);
          bad.push(n.id);
          return;
        }
        draw(n.path.length ? t(`Choose ${n.path[n.path.length - 1]}: ${n.remain} left. It may be used again, but nothing smaller may follow.`, `選擇 ${n.path[n.path.length - 1]}：還差 ${n.remain}。它可以重複使用，但之後不能選更小的數。`) : t("Target 7. Candidates 2, 3, 6, 7.", "目標 7。候選數字 2、3、6、7。"), n);
        n.kids.forEach(go);
      };
      go(root);
      return res;
    },
  },

  "word-search": {
    expect: true,
    run({ t, step, grid, arr, span }) {
      const b = ["ABCE", "SFCS", "ADEE"].map((r) => [...r]), word = "ABCCED", path = [];
      const draw = (cap, tried, done) => step(cap, grid(b, { index: true, cls: { bad: tried, [done ? "good" : "act"]: path, ...(done ? {} : { cur: path[path.length - 1] }) } }),
        arr([...word], { label: t("word", "單字"), index: false, cls: { good: span(0, path.length - 1), cur: done ? -1 : path.length } }));
      const dfs = (r, c, k, tried) => {
        if (k === word.length) { draw(t("All six letters matched: the word exists.", "六個字母都相符：單字存在。"), [], true); return true; }
        const key = r + "," + c;
        if (b[r]?.[c] !== word[k] || path.includes(key)) { if (b[r]?.[c] && !path.includes(key)) tried.push(key); return false; }
        const failed = [...tried];
        path.push(key);
        const next = word[k + 1];
        draw(t(`${failed.length ? `Neighbours in red do not match. ` : ""}'${word[k]}' found at (${key}); mark it as used.${next ? ` Next letter: '${next}'.` : ""}`, `${failed.length ? "紅色的相鄰格不相符。" : ""}在 (${key}) 找到 '${word[k]}'，標記為已使用。${next ? `下一個字母：'${next}'。` : ""}`), failed);
        const mine = [];
        const found = dfs(r + 1, c, k + 1, mine) || dfs(r - 1, c, k + 1, mine) || dfs(r, c + 1, k + 1, mine) || dfs(r, c - 1, k + 1, mine);
        if (!found) { path.pop(); draw(t(`No neighbour works: restore (${key}) and step back.`, `相鄰格都不行：還原 (${key}) 並退回。`), mine); }
        return found;
      };
      for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) if (dfs(r, c, 0, [])) return true;
      return false;
    },
  },

  /* ===================== heap ===================== */
  "kth-largest-heap": {
    expect: 5,
    run({ t, step, arr, graph, span }) {
      const a = [3, 2, 1, 5, 6, 4], k = 2, heap = [];
      const spots = [[80, 20], [35, 75], [125, 75]];
      const draw = (cap, n, cls) => step(cap, arr(a, { label: "nums", cls: { dim: span(0, n - 1), cur: n } }),
        graph(Object.fromEntries(heap.map((v, i) => [i, [...spots[i], String(v)]])), heap.slice(1).map((_, i) => [0, i + 1]), { label: t("min-heap: smallest on top", "最小堆積：最小值在頂端"), cls: { act: span(0, heap.length - 1), ...cls }, w: 160, h: 96 }));
      const swap = (i, j) => { [heap[i], heap[j]] = [heap[j], heap[i]]; };
      a.forEach((x, n) => {                       // at most 3 entries, so one swap restores the heap
        heap.push(x);
        if (heap[heap.length - 1] < heap[0]) swap(0, heap.length - 1);
        if (heap.length <= k) { draw(t(`Push ${x}. The heap has ${heap.length} of ${k} places filled.`, `加入 ${x}。堆積已有 ${heap.length}/${k} 個元素。`), n, {}); return; }
        draw(t(`Push ${x}. Three values for two places, so the smallest one, ${heap[0]} on top, has to go.`, `加入 ${x}。三個值只有兩個位置，因此頂端最小的 ${heap[0]} 必須離開。`), n, { bad: 0 });
        const out = heap[0], lastV = heap.pop();
        heap[0] = lastV;
        if (heap[1] < heap[0]) swap(0, 1);
        draw(t(`Pop ${out}. The heap keeps the 2 largest values seen so far: ${[...heap].sort((p, q) => p - q).join(" and ")}.`, `移除 ${out}。堆積保留目前最大的 2 個值：${[...heap].sort((p, q) => p - q).join(" 與 ")}。`), n, {});
      });
      draw(t(`All values seen. The top, ${heap[0]}, is the smaller of the two largest: the 2nd largest.`, `所有值都看過了。頂端的 ${heap[0]} 是最大兩個值中較小的：即第 2 大。`), 6, { good: 0 });
      return heap[0];
    },
  },

  "k-closest": {
    expect: [[-2, 2]],
    run({ t, step, plane, arr, row }) {
      const P = [[1, 3], [-2, 2]], k = 1, d = ([x, y]) => x * x + y * y;
      let heap = [];
      const draw = (cap, cls, r) => step(cap, row(plane(P, { cls, r }), arr(heap.map((i) => d(P[i])), { label: t("max-heap of distance²", "距離² 的最大堆積"), index: false, w: 46, cls: { bad: heap.length > k ? 0 : -1, good: heap.length > k ? -1 : 0 } })));
      draw(t("Two points, keep the k = 1 closest. Compare squared distances: no square root needed.", "兩個點，保留最近的 k = 1 個。比較距離平方即可，不需要開根號。"), {});
      P.forEach((p, i) => {
        heap = [...heap, i].sort((a, b) => d(P[b]) - d(P[a]));
        const calc = `${p[0] < 0 ? `(${p[0]})` : p[0]}² + ${p[1]}² = ${d(p)}`;
        if (heap.length <= k) { draw(t(`(${p.join(", ")}): ${calc}. The heap has room, so keep it. The circle shows its distance.`, `(${p.join(", ")})：${calc}。堆積還有空位，先保留。圓圈表示它的距離。`), { cur: i }, Math.sqrt(d(P[heap[0]]))); return; }
        draw(t(`(${p.join(", ")}): ${calc}. Now there are two; the farthest is on top (${d(P[heap[0]])}).`, `(${p.join(", ")})：${calc}。現在有兩個，最遠的在頂端（${d(P[heap[0]])}）。`), { cur: i, bad: heap[0] }, Math.sqrt(d(P[heap[0]])));
        const out = heap.shift();
        draw(t(`Pop the farthest, (${P[out].join(", ")}). The circle shrinks to the best point left.`, `移除最遠的 (${P[out].join(", ")})。圓圈縮小到剩下的最佳點。`), { good: heap[0], dim: out }, Math.sqrt(d(P[heap[0]])));
      });
      return heap.map((i) => P[i]);
    },
  },

  "median-stream": {
    expect: [1.5, 2],
    run({ t, step, arr, row, vars, span }) {
      let lo = [], hi = [];                        // both kept ascending; the tops face each other
      const ans = [];
      const draw = (cap, cls = {}, median = "") => step(cap, row(
        arr(lo, { label: t("lo: smaller half (top = right end)", "lo：較小的一半（頂端在右）"), index: false, cls: { act: lo.length - 1, ...cls.lo } }),
        arr(hi, { label: t("hi: larger half (top = left end)", "hi：較大的一半（頂端在左）"), index: false, cls: { act: hi.length ? 0 : -1, ...cls.hi } })), vars({ [t("median", "中位數")]: [median === "" ? "?" : median, median === "" ? "" : "good"] }));
      const asc = (x) => x.sort((a, b) => a - b);
      const add = (x) => {
        asc(lo.push(x) && lo);
        draw(t(`addNum(${x}): push it into \`lo\` first.`, `addNum(${x})：先放入 \`lo\`。`), { lo: { cur: lo.indexOf(x) } });
        const m = lo.pop();
        asc(hi.push(m) && hi);
        draw(t(`Move the largest of \`lo\`, ${m}, over to \`hi\`. Now everything in \`lo\` is ≤ everything in \`hi\`.`, `把 \`lo\` 的最大值 ${m} 移到 \`hi\`。如此 \`lo\` 的所有值都 ≤ \`hi\` 的所有值。`), { hi: { cur: hi.indexOf(m) } });
        if (hi.length > lo.length) {
          const b = hi.shift();
          lo.push(b);
          draw(t(`\`hi\` would be the bigger half, so its smallest, ${b}, goes back to \`lo\`.`, `\`hi\` 變得比較多，因此把它的最小值 ${b} 移回 \`lo\`。`), { lo: { cur: lo.length - 1 } });
        }
      };
      const median = () => {
        const even = lo.length === hi.length, a = lo[lo.length - 1], v = even ? (a + hi[0]) / 2 : a;
        ans.push(v);
        draw(even ? t(`findMedian: the halves are equal, so average the two tops: (${a} + ${hi[0]}) / 2 = ${v}.`, `findMedian：兩半一樣多，取兩個頂端的平均：(${a} + ${hi[0]}) / 2 = ${v}。`) : t(`findMedian: \`lo\` has one more, so its top ${v} is the middle value.`, `findMedian：\`lo\` 多一個，頂端 ${v} 就是中間值。`), { lo: { good: lo.length - 1 }, hi: { good: even ? 0 : -1 } }, v);
      };
      add(1); add(2); median(); add(3); median();
      return ans;
    },
  },

  /* ===================== union-find ===================== */
  "redundant-connection": {
    expect: [2, 3],
    run({ t, step, graph, row, arr }) {
      const edges = [[1, 2], [1, 3], [2, 3]], p = [0, 1, 2, 3], rank = [0, 0, 0, 0], used = [];
      const find = (x) => (p[x] === x ? x : find(p[x]));
      const xy = { 1: [80, 20], 2: [30, 95], 3: [130, 95] };
      const draw = (cap, cur, cls, state) => step(cap, row(
        graph(Object.fromEntries(Object.entries(xy).map(([k, v]) => [k, [...v, k]])), [...used.map((e) => [...e, { cls: "good" }]), ...(cur ? [[...cur, { cls: state }]] : [])], { label: t("graph so far", "目前的圖"), cls, w: 160, h: 116 }),
        arr([1, 2, 3].map((i) => p[i]), { label: t("parent of 1, 2, 3", "1、2、3 的 parent"), index: false })), arr(edges.map((e) => e.join("-")), { label: t("edges in input order", "依輸入順序的邊"), index: false, w: 52, cls: { good: used.map((_, i) => i), ...(cur ? { [state]: edges.indexOf(cur) } : {}) } }));
      draw(t("Every node starts as its own set: it is its own parent.", "每個節點一開始自成一個集合：parent 是自己。"));
      for (const e of edges) {
        let [a, b] = e.map(find);
        if (a === b) { draw(t(`Edge ${e.join("-")}: find(${e[0]}) = find(${e[1]}) = ${a}. They are already connected, so this edge closes a cycle. Remove it.`, `邊 ${e.join("-")}：find(${e[0]}) = find(${e[1]}) = ${a}。兩者已相連，這條邊會形成環，應移除。`), e, { act: [1, 2, 3], bad: e }, "bad"); return e; }
        draw(t(`Edge ${e.join("-")}: the roots are ${a} and ${b}, two different sets.`, `邊 ${e.join("-")}：根分別為 ${a} 與 ${b}，屬於不同集合。`), e, { cur: e }, "cur");
        if (rank[a] < rank[b]) [a, b] = [b, a];
        p[b] = a;
        if (rank[a] === rank[b]) rank[a]++;
        used.push(e);
        draw(t(`Union: parent[${b}] = ${a}.`, `合併：parent[${b}] = ${a}。`), null, { act: e });
      }
    },
  },

  "count-components": {
    expect: 2,
    run({ t, step, graph, vars, arr }) {
      const edges = [[0, 1], [1, 2], [3, 4]], p = [0, 1, 2, 3, 4], rank = [0, 0, 0, 0, 0], used = [];
      const find = (x) => (p[x] === x ? x : find(p[x]));
      let count = 5;
      const xy = { 0: [30, 24], 1: [110, 24], 2: [190, 24], 3: [290, 24], 4: [370, 24] };
      const draw = (cap, cur, group = []) => step(cap, graph(Object.fromEntries(Object.entries(xy).map(([k, v]) => [k, [...v, k]])), used.map((e) => [...e, { cls: "good" }]), { cls: { act: group, cur }, w: 390, h: 46 }),
        arr(p, { label: "parent" }), vars({ [t("components", "連通分量")]: count }));
      draw(t("Five nodes, no edges yet: five components.", "五個節點、還沒有邊：五個連通分量。"));
      for (const e of edges) {
        let [a, b] = e.map(find);
        if (a !== b) {
          if (rank[a] < rank[b]) [a, b] = [b, a];
          p[b] = a;
          if (rank[a] === rank[b]) rank[a]++;
          count--;
        }
        used.push(e);
        draw(t(`Edge ${e.join("-")} joins two different sets (parent[${b}] = ${a}), so the count drops to ${count}.`, `邊 ${e.join("-")} 連接兩個不同集合（parent[${b}] = ${a}），數量減為 ${count}。`), e, p.map((_, i) => i).filter((i) => find(i) === a));
      }
      draw(t("Two components remain: {0, 1, 2} and {3, 4}.", "最後剩下兩個連通分量：{0, 1, 2} 與 {3, 4}。"));
      return count;
    },
  },

  "accounts-merge": {
    expect: [["John", "a@x.com", "b@x.com", "c@x.com"], ["Mary", "m@x.com"]],
    run({ t, step, graph }) {
      const acc = [["John", "a@x.com", "b@x.com"], ["John", "b@x.com", "c@x.com"], ["Mary", "m@x.com"]];
      const p = [0, 1, 2], rank = [0, 0, 0], owner = {}, links = [];
      const find = (x) => (p[x] === x ? x : find(p[x]));
      const mails = ["a@x.com", "b@x.com", "c@x.com", "m@x.com"];
      const nodes = { ...Object.fromEntries(acc.map((a, i) => ["A" + i, [58, 24 + i * 64, `${i}: ${a[0]}`]])), ...Object.fromEntries(mails.map((m, i) => [m, [270, 22 + i * 44, m]])) };
      const draw = (cap, cls) => step(cap, graph(nodes, [...links, ...p.flatMap((q, i) => (q !== i ? [["A" + i, "A" + q, { dir: 1, cls: "good" }]] : []))], { cls, w: 330, h: 176 }));
      draw(t("Three accounts on the left, their e-mails on the right. Union-find works on the accounts.", "左邊是三個帳戶，右邊是電子郵件。併查集作用在帳戶上。"), {});
      acc.forEach((a, i) => a.slice(1).forEach((m) => {
        if (m in owner) {
          let [x, y] = [find(i), find(owner[m])];
          links.push(["A" + i, m, { cls: "cur" }]);
          draw(t(`Account ${i} also has ${m}, already owned by account ${owner[m]}: same person.`, `帳戶 ${i} 也有 ${m}，而它已屬於帳戶 ${owner[m]}：是同一人。`), { cur: ["A" + i, "A" + owner[m], m] });
          if (rank[x] < rank[y]) [x, y] = [y, x];
          if (x !== y) { p[y] = x; if (rank[x] === rank[y]) rank[x]++; }
          links[links.length - 1][2].cls = "";
          draw(t(`Union the two accounts: ${y} now points at ${x}.`, `合併兩個帳戶：${y} 指向 ${x}。`), { act: ["A" + x, "A" + y] });
        } else {
          owner[m] = i;
          links.push(["A" + i, m, {}]);
          draw(t(`Account ${i}: ${m} is new, so account ${i} owns it.`, `帳戶 ${i}：${m} 是新的，歸帳戶 ${i} 所有。`), { cur: ["A" + i, m] });
        }
      }));
      const groups = {};
      for (const [m, i] of Object.entries(owner)) (groups[find(i)] ||= []).push(m);
      const out = Object.entries(groups).map(([r, l]) => [acc[r][0], ...l.sort()]);
      const g0 = find(0);
      draw(t(`Group the e-mails by root account: John gets ${groups[g0].length}, Mary keeps ${groups[2].length}.`, `依根帳戶將電子郵件分組：John 有 ${groups[g0].length} 個，Mary 有 ${groups[2].length} 個。`), { good: ["A0", "A1", ...groups[g0]], act: ["A2", ...groups[2]] });
      return out;
    },
  },

  /* ===================== stack ===================== */
  "valid-parentheses": {
    expect: [true, false],
    run({ t, step, arr, span }) {
      const pairs = { ")": "(", "]": "[", "}": "{" };
      const check = (s) => {
        const stack = [];
        const draw = (cap, i, cls, sc = {}) => step(cap, arr([...s], { label: t("input", "輸入"), cls: { dim: span(0, i - 1), cur: i, ...cls } }), arr(stack, { label: t("stack (top on the right)", "堆疊（頂端在右）"), index: false, cls: { act: span(0, stack.length - 1), ...sc } }));
        for (let i = 0; i < s.length; i++) {
          const ch = s[i];
          if (!(ch in pairs)) { stack.push(ch); draw(t(`"${s}": '${ch}' opens, so push it.`, `「${s}」：'${ch}' 是左括號，推入堆疊。`), i, {}); continue; }
          if (stack[stack.length - 1] !== pairs[ch]) { draw(t(`"${s}": '${ch}' needs '${pairs[ch]}' on top, but the top is '${stack[stack.length - 1] ?? " "}'. Invalid.`, `「${s}」：'${ch}' 需要頂端是 '${pairs[ch]}'，但頂端是 '${stack[stack.length - 1] ?? " "}'。無效。`), i, { bad: i }, { bad: stack.length - 1 }); return false; }
          stack.pop();
          draw(t(`"${s}": '${ch}' matches the '${pairs[ch]}' on top, so pop it.`, `「${s}」：'${ch}' 與頂端的 '${pairs[ch]}' 配對，彈出。`), i, { good: i });
        }
        draw(t(`"${s}": end of input and the stack is empty. Valid.`, `「${s}」：輸入結束且堆疊為空。有效。`), s.length, { good: span(0, s.length - 1) });
        return !stack.length;
      };
      return [check("()[]{}"), check("(]")];
    },
  },

  "daily-temperatures": {
    expect: [1, 1, 4, 2, 1, 1, 0, 0],
    run({ t, step, bars, arr, row }) {
      const T = [73, 74, 75, 71, 69, 72, 76, 73], res = Array(8).fill(0), stack = [], solved = [];
      const draw = (cap, i, popped = []) => step(cap, bars(T, { cls: { act: stack, cur: i, good: popped }, min: 66 }),
        arr(stack.map((d) => `${d}:${T[d]}`), { label: t("stack of waiting days (day:temp)", "等待中的日子（索引:溫度）"), index: false, w: 52, cls: { act: stack.map((_, k) => k) } }), arr(res, { label: t("answer", "答案"), index: false, w: 38, cls: { good: solved } }));
      T.forEach((x, i) => {
        const popped = [];
        while (stack.length && T[stack[stack.length - 1]] < x) { const j = stack.pop(); res[j] = i - j; popped.push(j); solved.push(j); }
        stack.push(i);
        draw(popped.length ? t(`Day ${i} (${x}°) is warmer than ${popped.map((j) => `day ${j}`).join(" and ")}: pop and record ${popped.map((j) => `${i} − ${j} = ${res[j]}`).join(", ")}. Then push day ${i}.`, `第 ${i} 天（${x}°）比${popped.map((j) => `第 ${j} 天`).join("、")}暖：彈出並記錄 ${popped.map((j) => `${i} − ${j} = ${res[j]}`).join("、")}。再推入第 ${i} 天。`)
          : !i ? t(`Day 0 (${x}°): nothing to compare with yet, so it waits on the stack.`, `第 0 天（${x}°）：還沒有可比較的日子，推入堆疊等待。`)
            : t(`Day ${i} (${x}°) is not warmer than the day on top, so it just waits on the stack.`, `第 ${i} 天（${x}°）沒有比頂端那天暖，推入堆疊等待。`), i, popped);
      });
      draw(t(`Days ${stack.join(" and ")} never see a warmer day: they keep 0.`, `第 ${stack.join("、")} 天之後都沒有更暖的日子：維持 0。`), -1);
      return res;
    },
  },

  "largest-rectangle": {
    expect: 10,
    run({ t, step, bars, arr, vars }) {
      const h = [2, 1, 5, 6, 2, 3], stack = [];
      let best = 0, where;
      const draw = (cap, i, area, cls = {}) => step(cap, bars(h, { cls: { act: stack, cur: i < 6 ? i : -1, ...cls }, area, ptr: { i } }),
        arr(stack.map((k) => `${k}:${h[k]}`), { label: t("stack, heights rising (index:height)", "堆疊，高度遞增（索引:高度）"), index: false, w: 48, cls: { act: stack.map((_, k) => k) } }), vars({ best }));
      for (let i = 0; i <= 6; i++) {
        const x = h[i] ?? 0;
        while (stack.length && h[stack[stack.length - 1]] >= x) {
          const top = stack.pop(), left = stack.length ? stack[stack.length - 1] + 1 : 0, w = i - left, a = h[top] * w, better = a > best;
          if (better) { best = a; where = { from: left, to: i - 1, h: h[top], whole: true, cls: "good" }; }
          draw(t(`${i < 6 ? `Bar ${i} (height ${x})` : "The end (sentinel 0)"} stops bar ${top}. Its rectangle: height ${h[top]} × width ${w} = ${a}${better ? ", a new best" : ""}.`, `${i < 6 ? `第 ${i} 根（高 ${x}）` : "結尾（哨兵 0）"}擋住了第 ${top} 根。它的矩形：高 ${h[top]} × 寬 ${w} = ${a}${better ? "，新的最佳值" : ""}。`), i, { from: left, to: i - 1, h: h[top], whole: true, cls: better ? "good" : "" });
        }
        if (i < 6) { stack.push(i); draw(t(`Push bar ${i} (height ${x}): it could still extend to the right.`, `推入第 ${i} 根（高 ${x}）：它還可能向右延伸。`), i); }
      }
      draw(t(`Every bar has been measured. Largest rectangle: ${best}.`, `每根長條都計算過了。最大矩形：${best}。`), null, where);
      return best;
    },
  },

  "min-stack": {
    expect: [-3, 0, -2],
    run({ t, step, arr, row, vars }) {
      const s = [], m = [], ans = [];
      const top = (x) => x[x.length - 1];
      const draw = (cap, cls = {}, out) => step(cap, arr(s, { label: t("stack (top on the right)", "stack（頂端在右）"), index: false, w: 48, cls: { act: s.length - 1, ...cls.s } }), arr(m, { label: t("mins: smallest value up to here", "mins：到此為止的最小值"), index: false, w: 48, cls: { act: m.length - 1, ...cls.m } }), vars({ [t("returned", "回傳")]: out == null ? "–" : [out, "good"] }));
      const push = (v) => { const old = top(m); s.push(v); m.push(old == null ? v : Math.min(v, old)); draw(t(`push(${v}): \`mins\` gets min(${v}${old == null ? "" : `, ${old}`}) = ${top(m)}.`, `push(${v})：\`mins\` 放入 min(${v}${old == null ? "" : `, ${old}`}) = ${top(m)}。`), { s: { cur: s.length - 1 }, m: { cur: m.length - 1 } }); };
      const getMin = () => { ans.push(top(m)); draw(t(`getMin(): just read the top of \`mins\`, ${top(m)}. No search.`, `getMin()：直接讀 \`mins\` 的頂端 ${top(m)}，不必搜尋。`), { m: { good: m.length - 1 } }, top(m)); };
      push(-2); push(0); push(-3); getMin();
      const gone = s.pop(); m.pop();
      draw(t(`pop(): ${gone} leaves both stacks together, and the old minimum is on top again.`, `pop()：${gone} 同時離開兩個堆疊，先前的最小值又回到頂端。`));
      ans.push(top(s));
      draw(t(`top(): the last value of \`stack\`, ${top(s)}.`, `top()：\`stack\` 的最後一個值 ${top(s)}。`), { s: { good: s.length - 1 } }, top(s));
      getMin();
      return ans;
    },
  },

  /* ===================== greedy ===================== */
  "gas-station": {
    expect: 3,
    run({ t, step, arr, vars, span }) {
      const gas = [1, 2, 3, 4, 5], cost = [3, 4, 5, 1, 2], net = gas.map((g, i) => g - cost[i]);
      let tank = 0, start = 0;
      const draw = (cap, i, cls, bad) => step(cap, arr(gas, { label: "gas", index: false, cls: { cur: i } }), arr(cost, { label: "cost", index: false, cls: { cur: i } }), arr(net, { label: "gas − cost", cls, ptr: { start, i } }), vars({ tank: [tank, bad ? "bad" : ""] }));
      draw(t("Total gas 15 = total cost 15, so some start works. Only the difference at each station matters.", "總油量 15 = 總花費 15，因此一定有可行的起點。只需要看每站的差值。"), null, {});
      for (let i = 0; i < 5; i++) {
        tank += net[i];
        if (tank < 0) {
          draw(t(`Station ${i}: the tank drops to ${tank}. A start at ${start} cannot get past here${start < i ? `, and neither can any station up to ${i}` : ""}.`, `第 ${i} 站：油量降到 ${tank}。從第 ${start} 站出發無法通過這裡${start < i ? `，到第 ${i} 站為止的任何一站也一樣` : ""}。`), i, { dim: span(0, start - 1), bad: span(start, i) }, true);
          start = i + 1; tank = 0;
          draw(t(`So the next possible start is station ${start}, with an empty tank.`, `因此下一個可能的起點是第 ${start} 站，油箱歸零。`), null, { dim: span(0, i) });
        } else draw(t(`Station ${i}: ${net[i] >= 0 ? "+" : ""}${net[i]} leaves ${tank} in the tank. Keep going from start ${start}.`, `第 ${i} 站：${net[i] >= 0 ? "+" : ""}${net[i]}，油箱剩 ${tank}。維持起點 ${start} 繼續前進。`), i, { dim: span(0, start - 1), act: span(start, i) });
      }
      draw(t(`The ${tank} left over pays exactly for stations 0 to 2 when the loop wraps around. Answer: ${start}.`, `剩下的 ${tank} 剛好足以繞回去走完第 0 到 2 站。答案：${start}。`), null, { good: start });
      return start;
    },
  },

  "jump-game-ii": {
    expect: 2,
    run({ t, step, arr, vars, span }) {
      const a = [2, 3, 1, 1, 4];
      let jumps = 0, end = 0, far = 0, from = 0;
      const draw = (cap, i) => step(cap, arr(a, { w: 46, cls: { dim: span(0, from - 1), act: span(from, Math.min(end, 4)), cur: i }, ptr: { cur_end: Math.min(end, 4), farthest: Math.min(far, 4) } }), vars({ jumps }));
      draw(t("With 0 jumps we can only stand on index 0.", "跳 0 次時只能站在索引 0。"), null);
      for (let i = 0; i < 4; i++) {
        const old = far;
        far = Math.max(far, i + a[i]);
        draw(t(`Index ${i} reaches ${i} + ${a[i]} = ${i + a[i]}${far > old ? `, so \`farthest\` = ${far}` : `, no further than ${far}`}.`, `索引 ${i} 可到 ${i} + ${a[i]} = ${i + a[i]}${far > old ? `，因此 \`farthest\` = ${far}` : `，沒有超過 ${far}`}。`), i);
        if (i === end) {
          jumps++; from = i + 1; end = far;
          draw(t(`End of the current range: jump number ${jumps} is unavoidable. It can land anywhere in ${from} to ${Math.min(end, 4)}.`, `到了目前範圍的盡頭：必須跳第 ${jumps} 次，可落在 ${from} 到 ${Math.min(end, 4)} 的任何位置。`), null);
        }
      }
      step(t(`The range now includes the last index: ${jumps} jumps (0 → 1 → 4).`, `範圍已包含最後一個索引：共 ${jumps} 次（0 → 1 → 4）。`), arr(a, { w: 46, cls: { good: [0, 1, 4] }, ptr: { cur_end: 4, farthest: 4 } }), vars({ jumps: [jumps, "good"] }));
      return jumps;
    },
  },

  "merge-intervals": {
    expect: [[1, 6], [8, 10], [15, 18]],
    run({ t, step, intervals, span }) {
      const v = [[1, 3], [2, 6], [8, 10], [15, 18]], out = [], R = { min: 0, max: 18 };
      const draw = (cap, i, cls = {}) => step(cap, intervals(v, { ...R, label: t("sorted by start", "依起點排序"), cls: { dim: span(0, i - 1), cur: i } }), intervals(out.length ? out : [], { ...R, label: t("merged", "合併結果"), cls: { act: span(0, out.length - 1), ...cls } }));
      v.forEach(([s, e], i) => {
        const L = out[out.length - 1];
        if (L && s <= L[1]) {
          const old = L[1];
          L[1] = Math.max(old, e);
          draw(t(`[${s},${e}] starts at ${s} ≤ ${old}, inside the last merged interval: extend its end to ${L[1]}.`, `[${s},${e}] 起點 ${s} ≤ ${old}，落在最後一個合併區間內：把終點延長到 ${L[1]}。`), i, { good: out.length - 1 });
        } else {
          out.push([s, e]);
          draw(L ? t(`[${s},${e}] starts at ${s} > ${L[1]}: there is a gap, so start a new interval.`, `[${s},${e}] 起點 ${s} > ${L[1]}：中間有空隙，開始新的區間。`) : t(`[${s},${e}] is the first interval: just take it.`, `[${s},${e}] 是第一個區間：直接加入。`), i, { good: out.length - 1 });
        }
      });
      draw(t(`Four intervals became ${out.length}.`, `四個區間合併成 ${out.length} 個。`), 4, { good: span(0, out.length - 1) });
      return out;
    },
  },

  "non-overlapping": {
    expect: 1,
    run({ t, step, intervals, vars, span }) {
      const v = [[1, 2], [2, 3], [3, 4], [1, 3]].sort((a, b) => a[1] - b[1]), keep = [], drop = [];
      let end = null;
      const draw = (cap, i) => step(cap, intervals(v, { min: 0, max: 5, mark: end, label: t("sorted by end; dashed line = last kept end", "依終點排序；虛線 = 最後保留的終點"), cls: { good: keep, bad: drop, cur: i } }), vars({ [t("removed", "移除")]: drop.length }));
      draw(t("Sort by end time: finishing early leaves the most room for the rest.", "依結束時間排序：越早結束，留給後面的空間越多。"));
      v.forEach(([s, e], i) => {
        const ok = end == null || s >= end, was = end;
        draw(ok ? t(`[${s},${e}] ${was == null ? "finishes first" : `starts at ${s} ≥ ${was}`}: keep it.`, `[${s},${e}] ${was == null ? "最早結束" : `起點 ${s} ≥ ${was}`}：保留。`) : t(`[${s},${e}] starts at ${s} < ${was}: it overlaps an interval we kept, so remove it.`, `[${s},${e}] 起點 ${s} < ${was}：與已保留的區間重疊，移除。`), i);
        if (ok) { keep.push(i); end = e; } else drop.push(i);
      });
      draw(t(`${keep.length} intervals stay and ${drop.length} is removed. (Touching ends do not count as an overlap.)`, `保留 ${keep.length} 個、移除 ${drop.length} 個。（端點相接不算重疊。）`));
      return drop.length;
    },
  },
};

if (typeof module !== "undefined") module.exports = { PATTERN_VIZ };
