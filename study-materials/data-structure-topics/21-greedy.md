---
title: "21 Greedy"
num: "21"
label_en: "Greedy"
label_zh: "貪婪法"
episodes: "P166–P169"
source: "Obsidian: C++ DSA Course/21-greedy.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 21 — Greedy (P166–P169)

← [20 Dynamic programming](topic.html?c=ds&t=dynamic-programming) · next: [22 Branch and bound](topic.html?c=ds&t=branch-and-bound) · see also [Greedy (LeetCode)](topic.html?t=greedy)

## Idea (P166)
At each step, make the choice that looks best **right now** and never revisit it. Fast and simple,
but only correct when the problem has:
1. **Greedy-choice property** — some optimal solution starts with the greedy choice.
2. **Optimal substructure** — after that choice, the rest is a smaller instance of the same problem.

Prove it with an **exchange argument**: take any optimal solution that differs from the greedy one,
swap in the greedy choice, and show the result is no worse. If you can't prove it, find a
counterexample — or use DP instead.

Classic greedy algorithms: Huffman coding, Dijkstra, Prim/Kruskal MST, activity selection
(earliest finish time first).

## Coin change (P167)
Take as many of the largest coin as fit, then the next one, and so on.

![Greedy coin change can fail; fractional knapsack by value density](images/dsa-21-greedy.svg)

```cpp
#include <algorithm>
#include <functional>
#include <vector>

int greedyCoins(std::vector<int> coins, int amount) {   // returns -1 if it gets stuck
    std::sort(coins.begin(), coins.end(), std::greater<int>());
    int count = 0;
    for (int c : coins) {
        count += amount / c;
        amount %= c;
    }
    return amount == 0 ? count : -1;
}
```
- **Correct** for "canonical" coin systems such as `{1, 5, 10, 25}` or `{1, 2, 5, 10, 20, 50, 100}`.
- **Wrong** in general: `{1, 3, 4}`, amount 6 → greedy 4+1+1 = 3 coins, optimal 3+3 = 2. Use DP
  ([20 Dynamic programming](topic.html?c=ds&t=dynamic-programming)).

## Fractional knapsack (P168)
Items may be **split**. Sort by **value per unit of weight** (`v/w`), descending; take whole items
while they fit, then a fraction of the next. O(n log n), and provably optimal (exchange argument).
For the **0-1** knapsack (no splitting) greedy is wrong — use DP or branch and bound. The fractional
value does make a good **upper bound** for pruning those searches.
```cpp
#include <algorithm>
#include <vector>

struct Item { double w, v; };

double fractionalKnapsack(std::vector<Item> items, double C) {
    std::sort(items.begin(), items.end(),
              [](const Item& a, const Item& b) { return a.v / a.w > b.v / b.w; });
    double total = 0;
    for (const auto& it : items) {
        if (C <= 0) break;
        double take = std::min(it.w, C);
        total += take * (it.v / it.w);
        C -= take;
    }
    return total;
}
```

## Counter service / minimum total waiting time (P169)
*n customers with service times `t[i]`, one counter. Minimize the total (or average) waiting time.*
Serve **shortest jobs first** (SJF). The customer in position k delays everyone behind them, so short
jobs should go first. Exchange argument: if a longer job is right before a shorter one, swapping
them reduces the total wait.

![Shortest job first minimizes total waiting time](images/dsa-21-sjf.svg)

```cpp
#include <algorithm>
#include <vector>

long long minTotalWait(std::vector<int> t) {
    std::sort(t.begin(), t.end());
    long long wait = 0, elapsed = 0;
    for (int x : t) { wait += elapsed; elapsed += x; }   // each waits for everyone before them
    return wait;
}
```
**k counters:** sort ascending and assign customer `i` to counter `i % k` (round-robin) — still optimal.

</div>

<div class="lang-zh">

# 21 — 貪婪法（P166–P169）

← [20 動態規劃](topic.html?c=ds&t=dynamic-programming) · 下一篇：[22 分支限界法](topic.html?c=ds&t=branch-and-bound) · 另見 [Greedy (LeetCode)](topic.html?t=greedy)

## 概念（P166）
每一步都做 **當下看起來最好** 的選擇，而且不再回頭修改。快速又簡單，但只有在問題具備以下性質時才正確：
1. **貪婪選擇性質** — 存在某個最優解是從貪婪選擇開始的。
2. **最優子結構** — 做完該選擇後，剩下的是同類型的較小問題。

用 **交換論證** 證明：取任一與貪婪解不同的最優解，把貪婪選擇換進去，證明結果不會更差。
如果證明不出來，就試著找反例，或改用 DP。

經典貪婪演算法：霍夫曼編碼、Dijkstra、Prim/Kruskal 最小生成樹、活動選擇（最早結束者優先）。

## 硬幣找零（P167）
盡可能多用最大面額，再用次大的，依此類推。

![貪心找零可能失敗；部分背包依價值密度選取](images/dsa-21-greedy.svg)

```cpp
#include <algorithm>
#include <functional>
#include <vector>

int greedyCoins(std::vector<int> coins, int amount) {   // 卡住時回傳 -1
    std::sort(coins.begin(), coins.end(), std::greater<int>());
    int count = 0;
    for (int c : coins) {
        count += amount / c;
        amount %= c;
    }
    return amount == 0 ? count : -1;
}
```
- 對 `{1, 5, 10, 25}` 或 `{1, 2, 5, 10, 20, 50, 100}` 這類「標準」幣制是 **正確** 的。
- 一般情況下 **錯誤**：`{1, 3, 4}`、金額 6 → 貪婪 4+1+1 = 3 枚，最優 3+3 = 2 枚。應使用 DP（[20 動態規劃](topic.html?c=ds&t=dynamic-programming)）。

## 部分背包（P168）
物品可以 **切分**。依 **單位重量價值**（`v/w`）由大到小排序；放得下就整個放，最後放入下一個物品的一部分。
O(n log n)，可證明為最優（交換論證）。**0-1** 背包（不能切分）用貪婪是錯的 — 應使用 DP 或分支限界。
不過部分背包的價值可以作為那些搜尋的剪枝 **上界**。
```cpp
#include <algorithm>
#include <vector>

struct Item { double w, v; };

double fractionalKnapsack(std::vector<Item> items, double C) {
    std::sort(items.begin(), items.end(),
              [](const Item& a, const Item& b) { return a.v / a.w > b.v / b.w; });
    double total = 0;
    for (const auto& it : items) {
        if (C <= 0) break;
        double take = std::min(it.w, C);
        total += take * (it.v / it.w);
        C -= take;
    }
    return total;
}
```

## 櫃台服務／最小總等待時間（P169）
*n 位顧客，服務時間為 `t[i]`，只有一個櫃台。使總（或平均）等待時間最小。*
**短作業優先**（SJF）。排在第 k 位的顧客會延誤後面所有人，因此短的應該先服務。
交換論證：若較長的工作緊接在較短的之前，交換兩者會減少總等待時間。

![最短作業優先使總等待時間最小](images/dsa-21-sjf.svg)

```cpp
#include <algorithm>
#include <vector>

long long minTotalWait(std::vector<int> t) {
    std::sort(t.begin(), t.end());
    long long wait = 0, elapsed = 0;
    for (int x : t) { wait += elapsed; elapsed += x; }   // 每個人等待前面所有人
    return wait;
}
```
**k 個櫃台：** 遞增排序後把第 `i` 位顧客分配到櫃台 `i % k`（輪流分配），仍為最優。

</div>
