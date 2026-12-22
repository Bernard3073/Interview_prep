---
title: "22 Branch and Bound"
num: "22"
label_en: "Branch and bound"
label_zh: "分支限界法"
episodes: "P170–P175"
source: "Obsidian: C++ DSA Course/22-branch-and-bound.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 22 — Branch and bound (P170–P175)

← [21 Greedy](topic.html?c=ds&t=greedy) · next: [23 BF & KMP string matching](topic.html?c=ds&t=string-matching)

## Idea (P170)
Explores the same solution-space tree as backtracking ([18 Backtracking](topic.html?c=ds&t=backtracking)), but **breadth-first**
using a queue of "live" nodes:
- **Branch:** expand a live node into all its children at once.
- **Bound:** discard a child that violates the constraints or whose **upper bound** can't beat the
  best solution found so far.

| | Backtracking | Branch and bound |
|---|---|---|
| Search order | DFS (recursion/stack) | BFS (FIFO queue) or best-first (priority queue) |
| Typical goal | all solutions, or any/optimal | one optimal solution |
| Memory | O(depth) | can be large (whole frontier) |
| Each node expanded | step by step, one child at a time | all children at once |

Variants: **FIFO B&B** (plain queue) and **LC / priority-queue B&B** (always expand the node with
the best bound). The priority-queue variant usually reaches the optimum much sooner.

Each node must carry its own state (level, current weight/value, which choices it made), because
there is no call stack to undo choices.

## Container loading (P171–P173)
*Load containers of weights `w[i]` onto a ship of capacity `C`, maximizing the total loaded weight.*
(It's a 0-1 knapsack where value = weight.)

Level i of the subset tree decides container i. Prune the **left child** (load it) if it exceeds
`C`. Prune the **right child** (skip it) if `cur + remaining ≤ best`. Rebuild the actual choices by
keeping parent pointers in the nodes.

![FIFO branch-and-bound tree for container loading](images/dsa-22-loading.svg)

```cpp
#include <memory>
#include <queue>
#include <vector>

struct LoadNode {
    int level;            // next container to decide
    int weight;           // loaded so far
    bool taken;           // decision that created this node
    std::shared_ptr<LoadNode> parent;
};

int maxLoading(const std::vector<int>& w, int C, std::vector<bool>& chosen) {
    int n = static_cast<int>(w.size());
    std::vector<int> rest(n + 1, 0);                 // rest[i] = w[i] + ... + w[n-1]
    for (int i = n - 1; i >= 0; --i) rest[i] = rest[i + 1] + w[i];

    int best = 0;
    std::shared_ptr<LoadNode> bestLeaf;
    std::queue<std::shared_ptr<LoadNode>> q;
    q.push(std::make_shared<LoadNode>(LoadNode{0, 0, false, nullptr}));

    while (!q.empty()) {
        auto node = q.front(); q.pop();
        int i = node->level;
        if (i == n) {
            if (node->weight >= best) { best = node->weight; bestLeaf = node; }
            continue;
        }
        if (node->weight + w[i] <= C) {              // left child: load container i
            int nw = node->weight + w[i];
            if (nw > best) best = nw;                // update early → stronger pruning
            q.push(std::make_shared<LoadNode>(LoadNode{i + 1, nw, true, node}));
        }
        if (node->weight + rest[i + 1] >= best)      // right child: skip container i
            q.push(std::make_shared<LoadNode>(LoadNode{i + 1, node->weight, false, node}));
    }

    chosen.assign(n, false);                         // rebuild the solution via parents
    for (auto p = bestLeaf; p && p->parent; p = p->parent) chosen[p->level - 1] = p->taken;
    return best;
}
```

## 0-1 knapsack — FIFO queue (P174)
Same pattern with a value: a node stores `(level, weight, value)`. Left child if it fits; right child
only if `value + bound(rest) > bestV`. The **bound** is the fractional-knapsack value of the
remaining items with items sorted by `v/w` ([21 Greedy](topic.html?c=ds&t=greedy)) — much tighter than "sum of the remaining
values".

## 0-1 knapsack — priority queue (P175)
Use a **max-heap keyed on the upper bound**. The first time you pop a **leaf**, it's optimal: every
other live node has a bound ≤ that leaf's value. This usually expands far fewer nodes than FIFO.
```cpp
#include <algorithm>
#include <queue>
#include <vector>

struct KItem { int w, v; };

int knapsackBB(std::vector<KItem> items, int C) {
    std::sort(items.begin(), items.end(),
              [](const KItem& a, const KItem& b) { return a.v * 1.0 / a.w > b.v * 1.0 / b.w; });
    int n = static_cast<int>(items.size());

    auto bound = [&](int level, int w, int v) {      // fractional fill of remaining capacity
        double b = v;
        int cap = C - w;
        for (int i = level; i < n && cap > 0; ++i) {
            if (items[i].w <= cap) { cap -= items[i].w; b += items[i].v; }
            else { b += items[i].v * 1.0 * cap / items[i].w; break; }
        }
        return b;
    };

    struct Node { int level, w, v; double ub; };
    auto cmp = [](const Node& a, const Node& b) { return a.ub < b.ub; };   // max-heap on ub
    std::priority_queue<Node, std::vector<Node>, decltype(cmp)> pq(cmp);

    int best = 0;
    pq.push({0, 0, 0, bound(0, 0, 0)});
    while (!pq.empty()) {
        Node nd = pq.top(); pq.pop();
        if (nd.ub <= best) continue;                 // can't improve any more
        if (nd.level == n) { best = std::max(best, nd.v); continue; }
        const KItem& it = items[nd.level];
        if (nd.w + it.w <= C) {                      // take
            Node l{nd.level + 1, nd.w + it.w, nd.v + it.v, 0};
            l.ub = bound(l.level, l.w, l.v);
            best = std::max(best, l.v);
            if (l.ub > best) pq.push(l);
        }
        Node r{nd.level + 1, nd.w, nd.v, 0};         // skip
        r.ub = bound(r.level, r.w, r.v);
        if (r.ub > best) pq.push(r);
    }
    return best;
}
```

</div>

<div class="lang-zh">

# 22 — 分支限界法（P170–P175）

← [21 貪婪法](topic.html?c=ds&t=greedy) · 下一篇：[23 BF 與 KMP 字串比對](topic.html?c=ds&t=string-matching)

## 概念（P170）
與回溯（[18 回溯法](topic.html?c=ds&t=backtracking)）探索相同的解空間樹，但改用「活節點」佇列進行 **廣度優先**：
- **分支：** 一次把活節點的所有子節點展開。
- **限界：** 丟棄違反約束，或 **上界** 無法超越目前最佳解的子節點。

| | 回溯 | 分支限界 |
|---|---|---|
| 搜尋順序 | DFS（遞迴／堆疊） | BFS（FIFO 佇列）或最佳優先（優先佇列） |
| 典型目標 | 所有解，或任一／最優解 | 一個最優解 |
| 記憶體 | O(深度) | 可能很大（整個前沿） |
| 節點展開方式 | 逐步、一次一個子節點 | 一次展開所有子節點 |

變形：**FIFO 分支限界**（一般佇列）與 **LC／優先佇列分支限界**（永遠展開界最好的節點）。
優先佇列版本通常能更快到達最優解。

每個節點必須自帶狀態（層級、目前重量／價值、做了哪些選擇），因為沒有呼叫堆疊可以用來撤銷選擇。

## 裝載問題（P171–P173）
*把重量為 `w[i]` 的貨櫃裝上容量為 `C` 的船，使裝載總重量最大。*（這是價值 = 重量的 0-1 背包。）

子集樹的第 i 層決定第 i 個貨櫃。若 **左子節點**（裝入）超過 `C` 就剪掉；若 `cur + 剩餘 ≤ best`，
就剪掉 **右子節點**（不裝）。在節點中保留父指標，以還原實際的選擇。

![裝載問題的 FIFO 分支限界樹](images/dsa-22-loading.svg)

```cpp
#include <memory>
#include <queue>
#include <vector>

struct LoadNode {
    int level;            // 下一個要決定的貨櫃
    int weight;           // 目前已裝載重量
    bool taken;           // 產生此節點的決定
    std::shared_ptr<LoadNode> parent;
};

int maxLoading(const std::vector<int>& w, int C, std::vector<bool>& chosen) {
    int n = static_cast<int>(w.size());
    std::vector<int> rest(n + 1, 0);                 // rest[i] = w[i] + ... + w[n-1]
    for (int i = n - 1; i >= 0; --i) rest[i] = rest[i + 1] + w[i];

    int best = 0;
    std::shared_ptr<LoadNode> bestLeaf;
    std::queue<std::shared_ptr<LoadNode>> q;
    q.push(std::make_shared<LoadNode>(LoadNode{0, 0, false, nullptr}));

    while (!q.empty()) {
        auto node = q.front(); q.pop();
        int i = node->level;
        if (i == n) {
            if (node->weight >= best) { best = node->weight; bestLeaf = node; }
            continue;
        }
        if (node->weight + w[i] <= C) {              // 左子：裝入貨櫃 i
            int nw = node->weight + w[i];
            if (nw > best) best = nw;                // 提早更新 → 剪枝更強
            q.push(std::make_shared<LoadNode>(LoadNode{i + 1, nw, true, node}));
        }
        if (node->weight + rest[i + 1] >= best)      // 右子：不裝貨櫃 i
            q.push(std::make_shared<LoadNode>(LoadNode{i + 1, node->weight, false, node}));
    }

    chosen.assign(n, false);                         // 透過父指標還原解
    for (auto p = bestLeaf; p && p->parent; p = p->parent) chosen[p->level - 1] = p->taken;
    return best;
}
```

## 0-1 背包 — FIFO 佇列（P174）
同樣的模式加上價值：節點儲存 `(層級, 重量, 價值)`。放得下才產生左子；只有 `價值 + bound(剩餘) > bestV`
時才產生右子。**界** 是把剩餘物品依 `v/w` 排序後的部分背包價值（[21 貪婪法](topic.html?c=ds&t=greedy)）— 比「剩餘價值總和」緊得多。

## 0-1 背包 — 優先佇列（P175）
使用 **以上界為鍵的大根堆**。第一次彈出 **葉節點** 時它就是最優解：其他活節點的界都 ≤ 該葉節點的價值。
通常比 FIFO 展開少得多的節點。
```cpp
#include <algorithm>
#include <queue>
#include <vector>

struct KItem { int w, v; };

int knapsackBB(std::vector<KItem> items, int C) {
    std::sort(items.begin(), items.end(),
              [](const KItem& a, const KItem& b) { return a.v * 1.0 / a.w > b.v * 1.0 / b.w; });
    int n = static_cast<int>(items.size());

    auto bound = [&](int level, int w, int v) {      // 以分數方式填滿剩餘容量
        double b = v;
        int cap = C - w;
        for (int i = level; i < n && cap > 0; ++i) {
            if (items[i].w <= cap) { cap -= items[i].w; b += items[i].v; }
            else { b += items[i].v * 1.0 * cap / items[i].w; break; }
        }
        return b;
    };

    struct Node { int level, w, v; double ub; };
    auto cmp = [](const Node& a, const Node& b) { return a.ub < b.ub; };   // 以 ub 為鍵的大根堆
    std::priority_queue<Node, std::vector<Node>, decltype(cmp)> pq(cmp);

    int best = 0;
    pq.push({0, 0, 0, bound(0, 0, 0)});
    while (!pq.empty()) {
        Node nd = pq.top(); pq.pop();
        if (nd.ub <= best) continue;                 // 已無法再改善
        if (nd.level == n) { best = std::max(best, nd.v); continue; }
        const KItem& it = items[nd.level];
        if (nd.w + it.w <= C) {                      // 放入
            Node l{nd.level + 1, nd.w + it.w, nd.v + it.v, 0};
            l.ub = bound(l.level, l.w, l.v);
            best = std::max(best, l.v);
            if (l.ub > best) pq.push(l);
        }
        Node r{nd.level + 1, nd.w, nd.v, 0};         // 不放
        r.ub = bound(r.level, r.w, r.v);
        if (r.ub > best) pq.push(r);
    }
    return best;
}
```

</div>
