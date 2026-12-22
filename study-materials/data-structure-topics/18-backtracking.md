---
title: "18 Backtracking"
num: "18"
label_en: "Backtracking"
label_zh: "回溯法"
episodes: "P136–P145"
source: "Obsidian: C++ DSA Course/18-backtracking.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 18 — Backtracking (P136–P145)

← [17 B-tree & B+ tree](topic.html?c=ds&t=b-tree) · next: [19 Divide and conquer](topic.html?c=ds&t=divide-and-conquer) · see also [Backtracking (LeetCode)](topic.html?t=backtracking)

## Idea (P136–P137)
A **depth-first search of the solution space tree**. At each level, make one choice, recurse, then
**undo** the choice and try the next one. **Pruning** cuts branches that cannot lead to a (better)
solution.

Two standard solution-space trees:
| Tree | Question at each level | Leaves | Examples |
|---|---|---|---|
| **Subset tree** | take element i or not? | 2ⁿ | subset sum, 0-1 knapsack |
| **Permutation tree** | which unused element goes in slot i? | n! | permutations, N-queens, TSP |

Template:
```text
backtrack(i):
    if i == n: record/evaluate the current solution; return
    for each choice c at level i:
        if c is feasible (constraint) and promising (bound):
            apply c
            backtrack(i + 1)
            undo c
```
- **Constraint pruning** (left branch): drop choices that violate the rules.
- **Bound pruning** (right branch): drop branches whose best possible result can't beat the best
  found so far.

## Subset tree — enumerate all subsets

![Subset tree for {1, 2, 3}: take / skip at each level](images/dsa-18-subset-tree.svg)

```cpp
#include <iostream>
#include <vector>

void subsets(const std::vector<int>& a, int i, std::vector<bool>& take) {
    if (i == static_cast<int>(a.size())) {
        for (int j = 0; j < i; ++j) if (take[j]) std::cout << a[j] << ' ';
        std::cout << '\n';
        return;
    }
    take[i] = true;  subsets(a, i + 1, take);   // left: take a[i]
    take[i] = false; subsets(a, i + 1, take);   // right: skip a[i]
}
```

## Integer selection (P138–P139)
*Given 2n integers, pick n of them so that the sum of the picked ones is as close as possible to
the sum of the rest.*
Subset tree with **two prunings**: stop taking once n are picked, and stop skipping when the
remaining elements are only just enough to reach n.
```cpp
#include <climits>
#include <cstdlib>
#include <vector>

struct IntSelect {
    std::vector<int> a;
    int n = 0, total = 0, bestDiff = INT_MAX;
    std::vector<bool> take, best;

    void solve(int i, int picked, int sum) {
        int m = static_cast<int>(a.size());
        if (i == m) {
            if (picked != n) return;
            int diff = std::abs(sum - (total - sum));
            if (diff < bestDiff) { bestDiff = diff; best = take; }
            return;
        }
        if (picked < n) {                               // can still take
            take[i] = true;
            solve(i + 1, picked + 1, sum + a[i]);
            take[i] = false;
        }
        if (m - (i + 1) >= n - picked)                  // enough left to reach n without a[i]
            solve(i + 1, picked, sum);
    }
    void run(const std::vector<int>& v) {
        a = v; n = static_cast<int>(v.size()) / 2;
        total = 0; for (int x : v) total += x;
        take.assign(v.size(), false);
        solve(0, 0, 0);
    }
};
```

## Pick numbers that sum to a target (P140–P141)
*Pick numbers from a set whose sum is exactly `target`.*
Prune when `sum > target` (all positive) and when `sum + remaining < target`. A faster version
loops over the **next index to take** instead of take/skip, so each subset is visited once and the
loop can `break` early on sorted input.
```cpp
#include <algorithm>
#include <iostream>
#include <vector>

void pickSum(const std::vector<int>& a, int start, int remain, std::vector<int>& path) {
    if (remain == 0) {
        for (int x : path) std::cout << x << ' ';
        std::cout << '\n';
        return;
    }
    for (int i = start; i < static_cast<int>(a.size()); ++i) {
        if (a[i] > remain) break;                    // a is sorted ascending → rest are larger
        path.push_back(a[i]);
        pickSum(a, i + 1, remain - a[i], path);      // i + 1: each number used at most once
        path.pop_back();
    }
}
// usage: std::sort(a.begin(), a.end()); std::vector<int> p; pickSum(a, 0, target, p);
```

## 0-1 knapsack by backtracking (P142)
Weights `w`, values `v`, capacity `C`. Constraint: `curW + w[i] ≤ C`. Bound: `curV + remaining
value > bestV` (a tighter bound uses the fractional-knapsack value, see [21 Greedy](topic.html?c=ds&t=greedy)).
```cpp
#include <vector>

struct Knapsack01 {
    std::vector<int> w, v;
    int C = 0, bestV = 0, curW = 0, curV = 0;
    std::vector<int> restV;                          // restV[i] = sum of v[i..n-1]
    std::vector<bool> take, best;

    void dfs(int i) {
        int n = static_cast<int>(w.size());
        if (i == n) { if (curV > bestV) { bestV = curV; best = take; } return; }
        if (curW + w[i] <= C) {                      // constraint: fits
            curW += w[i]; curV += v[i]; take[i] = true;
            dfs(i + 1);
            curW -= w[i]; curV -= v[i]; take[i] = false;
        }
        if (curV + (i + 1 < n ? restV[i + 1] : 0) > bestV)   // bound: can still win
            dfs(i + 1);
    }
    int solve() {
        int n = static_cast<int>(w.size());
        restV.assign(n + 1, 0);
        for (int i = n - 1; i >= 0; --i) restV[i] = restV[i + 1] + v[i];
        take.assign(n, false);
        dfs(0);
        return bestV;
    }
};
```

## Permutation tree (P143)
Swap-based: slot `i` takes each element from `i..n-1` by swapping it into place.
```cpp
#include <iostream>
#include <utility>
#include <vector>

void permute(std::vector<int>& a, int i) {
    if (i == static_cast<int>(a.size())) {
        for (int x : a) std::cout << x << ' ';
        std::cout << '\n';
        return;
    }
    for (int k = i; k < static_cast<int>(a.size()); ++k) {
        std::swap(a[i], a[k]);
        permute(a, i + 1);
        std::swap(a[i], a[k]);                       // undo
    }
}
```

## N-queens (P144, LeetCode 51)
Permutation tree over columns: `col[r]` = column of the queen in row r. Each row gets exactly one
queen, so only columns and diagonals need checking. Track them in boolean arrays for O(1) checks:
`r - c + n - 1` indexes one diagonal direction, `r + c` the other.

![4-queens: place row by row, backtrack on conflict](images/dsa-18-n-queens.svg)

```cpp
#include <vector>

int totalNQueens(int n) {
    std::vector<bool> col(n), d1(2 * n - 1), d2(2 * n - 1);
    int count = 0;
    auto dfs = [&](auto&& self, int r) -> void {
        if (r == n) { ++count; return; }
        for (int c = 0; c < n; ++c) {
            if (col[c] || d1[r - c + n - 1] || d2[r + c]) continue;     // prune attacked squares
            col[c] = d1[r - c + n - 1] = d2[r + c] = true;
            self(self, r + 1);
            col[c] = d1[r - c + n - 1] = d2[r + c] = false;
        }
    };
    dfs(dfs, 0);
    return count;                                    // n = 8 → 92
}
```

## Permutations by brute force with a `used` array (P145)
Builds permutations **in lexicographic order** (the swap version doesn't), and extends easily to
skip duplicates.
With sorted input, add `if (i > 0 && a[i] == a[i-1] && !used[i-1]) continue;` to get only unique
permutations. Full solution (Python + C++): [1. Permutations](topic.html?t=backtracking#1-permutations).

</div>

<div class="lang-zh">

# 18 — 回溯法（P136–P145）

← [17 B 樹與 B+ 樹](topic.html?c=ds&t=b-tree) · 下一篇：[19 分治法](topic.html?c=ds&t=divide-and-conquer) · 另見 [Backtracking (LeetCode)](topic.html?t=backtracking)

## 概念（P136–P137）
對 **解空間樹做深度優先搜尋**。每一層做一個選擇、遞迴，然後 **撤銷** 該選擇再嘗試下一個。
**剪枝** 會切掉不可能得到（更好）解的分支。

兩種標準解空間樹：
| 樹 | 每層的問題 | 葉節點數 | 例子 |
|---|---|---|---|
| **子集樹** | 第 i 個元素選或不選？ | 2ⁿ | 子集和、0-1 背包 |
| **排列樹** | 第 i 個位置放哪個未用過的元素？ | n! | 全排列、N 皇后、TSP |

模板：
```text
backtrack(i):
    if i == n: 記錄／評估目前的解; return
    for 第 i 層的每個選擇 c:
        if c 可行（約束）且有希望（限界）:
            套用 c
            backtrack(i + 1)
            撤銷 c
```
- **約束剪枝**（左分支）：排除違反規則的選擇。
- **限界剪枝**（右分支）：排除最佳可能結果仍無法超越目前最佳解的分支。

## 子集樹 — 列舉所有子集

![{1, 2, 3} 的子集樹：每層選或不選](images/dsa-18-subset-tree.svg)

```cpp
#include <iostream>
#include <vector>

void subsets(const std::vector<int>& a, int i, std::vector<bool>& take) {
    if (i == static_cast<int>(a.size())) {
        for (int j = 0; j < i; ++j) if (take[j]) std::cout << a[j] << ' ';
        std::cout << '\n';
        return;
    }
    take[i] = true;  subsets(a, i + 1, take);   // 左：選 a[i]
    take[i] = false; subsets(a, i + 1, take);   // 右：不選 a[i]
}
```

## 整數選擇問題（P138–P139）
*給定 2n 個整數，選出 n 個，使選出的總和與其餘的總和盡量接近。*
子集樹加上 **兩種剪枝**：已選滿 n 個就不再選；剩下的元素剛好夠湊滿 n 個時就不能再跳過。
```cpp
#include <climits>
#include <cstdlib>
#include <vector>

struct IntSelect {
    std::vector<int> a;
    int n = 0, total = 0, bestDiff = INT_MAX;
    std::vector<bool> take, best;

    void solve(int i, int picked, int sum) {
        int m = static_cast<int>(a.size());
        if (i == m) {
            if (picked != n) return;
            int diff = std::abs(sum - (total - sum));
            if (diff < bestDiff) { bestDiff = diff; best = take; }
            return;
        }
        if (picked < n) {                               // 還能選
            take[i] = true;
            solve(i + 1, picked + 1, sum + a[i]);
            take[i] = false;
        }
        if (m - (i + 1) >= n - picked)                  // 不選 a[i] 剩下的仍夠湊滿 n 個
            solve(i + 1, picked, sum);
    }
    void run(const std::vector<int>& v) {
        a = v; n = static_cast<int>(v.size()) / 2;
        total = 0; for (int x : v) total += x;
        take.assign(v.size(), false);
        solve(0, 0, 0);
    }
};
```

## 挑數字湊出目標和（P140–P141）
*從集合中挑出總和恰好為 `target` 的數字。*
當 `sum > target`（全為正數）或 `sum + 剩餘總和 < target` 時剪枝。較快的版本改為迴圈列舉 **下一個要選的索引**，
而非選／不選，這樣每個子集只會走訪一次，且在已排序的輸入上可以提早 `break`。
```cpp
#include <algorithm>
#include <iostream>
#include <vector>

void pickSum(const std::vector<int>& a, int start, int remain, std::vector<int>& path) {
    if (remain == 0) {
        for (int x : path) std::cout << x << ' ';
        std::cout << '\n';
        return;
    }
    for (int i = start; i < static_cast<int>(a.size()); ++i) {
        if (a[i] > remain) break;                    // a 已遞增排序 → 後面都更大
        path.push_back(a[i]);
        pickSum(a, i + 1, remain - a[i], path);      // i + 1：每個數最多用一次
        path.pop_back();
    }
}
// 用法：std::sort(a.begin(), a.end()); std::vector<int> p; pickSum(a, 0, target, p);
```

## 用回溯解 0-1 背包（P142）
重量 `w`、價值 `v`、容量 `C`。約束：`curW + w[i] ≤ C`。限界：`curV + 剩餘價值 > bestV`
（更緊的界可用分數背包的價值，見 [21 貪婪法](topic.html?c=ds&t=greedy)）。
```cpp
#include <vector>

struct Knapsack01 {
    std::vector<int> w, v;
    int C = 0, bestV = 0, curW = 0, curV = 0;
    std::vector<int> restV;                          // restV[i] = v[i..n-1] 的總和
    std::vector<bool> take, best;

    void dfs(int i) {
        int n = static_cast<int>(w.size());
        if (i == n) { if (curV > bestV) { bestV = curV; best = take; } return; }
        if (curW + w[i] <= C) {                      // 約束：放得下
            curW += w[i]; curV += v[i]; take[i] = true;
            dfs(i + 1);
            curW -= w[i]; curV -= v[i]; take[i] = false;
        }
        if (curV + (i + 1 < n ? restV[i + 1] : 0) > bestV)   // 限界：仍可能勝出
            dfs(i + 1);
    }
    int solve() {
        int n = static_cast<int>(w.size());
        restV.assign(n + 1, 0);
        for (int i = n - 1; i >= 0; --i) restV[i] = restV[i + 1] + v[i];
        take.assign(n, false);
        dfs(0);
        return bestV;
    }
};
```

## 排列樹（P143）
交換法：第 `i` 個位置依序把 `i..n-1` 的每個元素交換到此處。
```cpp
#include <iostream>
#include <utility>
#include <vector>

void permute(std::vector<int>& a, int i) {
    if (i == static_cast<int>(a.size())) {
        for (int x : a) std::cout << x << ' ';
        std::cout << '\n';
        return;
    }
    for (int k = i; k < static_cast<int>(a.size()); ++k) {
        std::swap(a[i], a[k]);
        permute(a, i + 1);
        std::swap(a[i], a[k]);                       // 撤銷
    }
}
```

## N 皇后（P144，LeetCode 51）
以欄為對象的排列樹：`col[r]` = 第 r 列皇后所在的欄。每列恰好一個皇后，所以只需檢查欄與對角線。
用布林陣列記錄以達到 O(1) 檢查：`r - c + n - 1` 代表一個對角方向，`r + c` 代表另一個。

![四皇后：逐列放置，衝突就回溯](images/dsa-18-n-queens.svg)

```cpp
#include <vector>

int totalNQueens(int n) {
    std::vector<bool> col(n), d1(2 * n - 1), d2(2 * n - 1);
    int count = 0;
    auto dfs = [&](auto&& self, int r) -> void {
        if (r == n) { ++count; return; }
        for (int c = 0; c < n; ++c) {
            if (col[c] || d1[r - c + n - 1] || d2[r + c]) continue;     // 剪掉被攻擊的格子
            col[c] = d1[r - c + n - 1] = d2[r + c] = true;
            self(self, r + 1);
            col[c] = d1[r - c + n - 1] = d2[r + c] = false;
        }
    };
    dfs(dfs, 0);
    return count;                                    // n = 8 → 92
}
```

## 以窮舉法（`used` 陣列）產生全排列（P145）
依 **字典序** 產生排列（交換法不會），也很容易擴充成跳過重複。
輸入已排序時，加上 `if (i > 0 && a[i] == a[i-1] && !used[i-1]) continue;` 即可只產生不重複的排列。
完整解法（Python + C++）：[1. Permutations](topic.html?t=backtracking#1-permutations)。

</div>
