---
title: "20 Dynamic Programming"
num: "20"
label_en: "Dynamic programming"
label_zh: "動態規劃"
episodes: "P153–P165"
source: "Obsidian: C++ DSA Course/20-dynamic-programming.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 20 — Dynamic programming (P153–P165)

← [19 Divide and conquer](topic.html?c=ds&t=divide-and-conquer) · next: [21 Greedy](topic.html?c=ds&t=greedy) · see also [Dynamic Programming (LeetCode)](topic.html?t=dynamic-programming)

## Idea (P153)
DP applies when a problem has:
1. **Optimal substructure** — an optimal solution is built from optimal solutions of subproblems.
2. **Overlapping subproblems** — the same subproblems recur, so store their answers (memoize)
   instead of recomputing them.

Recipe:
1. Define the **state** `dp[...]` precisely, in words.
2. Write the **transition** (recurrence).
3. Set the **base cases**.
4. Choose the **evaluation order** (top-down with memoization, or a bottom-up table).
5. Optionally **compress space** (keep only the rows you need).

## Coin change — fewest coins (P154–P155, LeetCode 322)
`dp[a]` = fewest coins that make amount `a`. `dp[a] = min over coins c ≤ a of dp[a - c] + 1`.
O(amount × coins).

![Coin change DP table for coins {1,3,4}, amount 6](images/dsa-20-coin-change.svg)

```cpp
#include <algorithm>
#include <climits>
#include <vector>

int coinChange(const std::vector<int>& coins, int amount) {
    std::vector<int> dp(amount + 1, INT_MAX);
    dp[0] = 0;
    for (int a = 1; a <= amount; ++a)
        for (int c : coins)
            if (c <= a && dp[a - c] != INT_MAX)
                dp[a] = std::min(dp[a], dp[a - c] + 1);
    return dp[amount] == INT_MAX ? -1 : dp[amount];
}
```
Greedy (largest coin first) fails for e.g. coins `{1, 3, 4}`, amount 6: greedy gives 4+1+1 (3 coins),
DP finds 3+3 (2 coins). See [21 Greedy](topic.html?c=ds&t=greedy).

## Fibonacci (P156) — why memoization matters
Naive recursion is O(2ⁿ) because `fib(n-2)` is computed again inside `fib(n-1)`. Memoization or a
loop makes it O(n), and two variables make it O(1) space.

![Naive Fibonacci recomputes subproblems; memoization stores them](images/dsa-20-fib.svg)

```cpp
long long fib(int n) {
    if (n < 2) return n;
    long long a = 0, b = 1;
    for (int i = 2; i <= n; ++i) { long long c = a + b; a = b; b = c; }
    return b;
}
```

## Maximum subarray sum (P157, LeetCode 53) — Kadane
`dp[i]` = best sum of a subarray **ending at i** = `max(a[i], dp[i-1] + a[i])`. Answer = `max dp[i]`.
```cpp
#include <algorithm>
#include <vector>

int maxSubArray(const std::vector<int>& a) {
    int cur = a[0], best = a[0];
    for (size_t i = 1; i < a.size(); ++i) {
        cur = std::max(a[i], cur + a[i]);       // extend or start fresh
        best = std::max(best, cur);
    }
    return best;
}
```

## Longest non-decreasing subsequence (P158)
`dp[i]` = length of the longest subsequence **ending at i** = `1 + max dp[j]` over `j < i` with
`a[j] ≤ a[i]`. O(n²).
```cpp
#include <algorithm>
#include <vector>

int longestNonDecreasing(const std::vector<int>& a) {
    int n = static_cast<int>(a.size()), best = 0;
    std::vector<int> dp(n, 1);
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < i; ++j)
            if (a[j] <= a[i]) dp[i] = std::max(dp[i], dp[j] + 1);
        best = std::max(best, dp[i]);
    }
    return best;
}
```
**O(n log n):** keep `tails[k]` = smallest possible tail of a subsequence of length k+1 and
binary-search where each element goes (`upper_bound` for non-decreasing, `lower_bound` for strictly
increasing, LeetCode 300).

## Longest common subsequence (P159–P161, LeetCode 1143)
`dp[i][j]` = LCS length of `X[0..i)` and `Y[0..j)`:
- `X[i-1] == Y[j-1]` → `dp[i-1][j-1] + 1`
- else → `max(dp[i-1][j], dp[i][j-1])`

O(m·n). To **rebuild the string**, walk back from `dp[m][n]`: on a match, take the character and go
diagonally; otherwise move toward the larger neighbor.

![LCS table for ABCBDAB vs BDCABA with the traceback path](images/dsa-20-lcs.svg)

```cpp
#include <algorithm>
#include <string>
#include <vector>

std::string lcs(const std::string& X, const std::string& Y) {
    int m = static_cast<int>(X.size()), n = static_cast<int>(Y.size());
    std::vector<std::vector<int>> dp(m + 1, std::vector<int>(n + 1, 0));
    for (int i = 1; i <= m; ++i)
        for (int j = 1; j <= n; ++j)
            dp[i][j] = (X[i - 1] == Y[j - 1]) ? dp[i - 1][j - 1] + 1
                                              : std::max(dp[i - 1][j], dp[i][j - 1]);
    std::string out;                                  // backtrack
    for (int i = m, j = n; i > 0 && j > 0;) {
        if (X[i - 1] == Y[j - 1]) { out += X[i - 1]; --i; --j; }
        else if (dp[i - 1][j] >= dp[i][j - 1]) --i;
        else --j;
    }
    std::reverse(out.begin(), out.end());
    return out;                                       // lcs("ABCBDAB", "BDCABA").size() == 4
}
```
The top-down version with a memo table (P159) is the same recurrence; without the memo it's O(2^(m+n)).

## 0-1 knapsack (P162–P164)
`dp[i][c]` = best value using items `i..n-1` (or `0..i`) with capacity `c`:
`dp[i][c] = max(dp[i-1][c], dp[i-1][c - w[i]] + v[i])` when `w[i] ≤ c`.
Space can be reduced to **1D** by looping capacity **downward**, so each item is used at most once
(looping upward gives the *unbounded* knapsack).

![0-1 knapsack DP table](images/dsa-20-knapsack.svg)

```cpp
#include <algorithm>
#include <vector>

int knapsack01(const std::vector<int>& w, const std::vector<int>& v, int C) {
    std::vector<int> dp(C + 1, 0);
    for (size_t i = 0; i < w.size(); ++i)
        for (int c = C; c >= w[i]; --c)              // downward!
            dp[c] = std::max(dp[c], dp[c - w[i]] + v[i]);
    return dp[C];
}
```
To recover **which** items were taken, keep the 2D table and walk back: if `dp[i][c] != dp[i-1][c]`,
item i was taken, so `c -= w[i]`. O(n·C) time — **pseudo-polynomial**, since C can be huge.

## Triangle minimum path sum (P165, LeetCode 120)
Bottom-up: `dp[j] = tri[i][j] + min(dp[j], dp[j+1])`, going from the last row up. Answer `dp[0]`.
O(n²) time, O(n) space, and no edge cases.
```cpp
#include <algorithm>
#include <vector>

int minimumTotal(const std::vector<std::vector<int>>& tri) {
    std::vector<int> dp(tri.back());
    for (int i = static_cast<int>(tri.size()) - 2; i >= 0; --i)
        for (int j = 0; j <= i; ++j)
            dp[j] = tri[i][j] + std::min(dp[j], dp[j + 1]);
    return dp[0];
}
```

## DP vs. D&C vs. greedy vs. backtracking
| | Subproblems | Picks | Guarantees optimum? |
|---|---|---|---|
| D&C | independent | — | n/a |
| DP | overlapping | all options, stored | ✅ |
| Greedy | one at a time | the locally best | only with the greedy-choice property |
| Backtracking | search tree | all, with pruning | ✅ (exponential) |

</div>

<div class="lang-zh">

# 20 — 動態規劃（P153–P165）

← [19 分治法](topic.html?c=ds&t=divide-and-conquer) · 下一篇：[21 貪婪法](topic.html?c=ds&t=greedy) · 另見 [Dynamic Programming (LeetCode)](topic.html?t=dynamic-programming)

## 概念（P153）
問題具有以下性質時適用 DP：
1. **最優子結構** — 最優解由子問題的最優解構成。
2. **重疊子問題** — 相同的子問題反覆出現，因此把答案存起來（記憶化），而不是重算。

解題步驟：
1. 用文字精確定義 **狀態** `dp[...]`。
2. 寫出 **狀態轉移**（遞迴式）。
3. 設定 **初始條件**。
4. 選擇 **計算順序**（由上而下加記憶化，或由下而上填表）。
5. 視需要 **壓縮空間**（只保留需要的列）。

## 硬幣找零 — 最少枚數（P154–P155，LeetCode 322）
`dp[a]` = 湊出金額 `a` 的最少枚數。`dp[a] = min（對所有 c ≤ a 的硬幣）dp[a - c] + 1`。O(金額 × 硬幣種類)。

![硬幣找零 DP 表：硬幣 {1,3,4}，金額 6](images/dsa-20-coin-change.svg)

```cpp
#include <algorithm>
#include <climits>
#include <vector>

int coinChange(const std::vector<int>& coins, int amount) {
    std::vector<int> dp(amount + 1, INT_MAX);
    dp[0] = 0;
    for (int a = 1; a <= amount; ++a)
        for (int c : coins)
            if (c <= a && dp[a - c] != INT_MAX)
                dp[a] = std::min(dp[a], dp[a - c] + 1);
    return dp[amount] == INT_MAX ? -1 : dp[amount];
}
```
貪婪（先用最大面額）在某些情況會失敗，例如硬幣 `{1, 3, 4}`、金額 6：貪婪得到 4+1+1（3 枚），DP 找到 3+3（2 枚）。見 [21 貪婪法](topic.html?c=ds&t=greedy)。

## 費氏數列（P156）— 記憶化的重要性
樸素遞迴是 O(2ⁿ)，因為 `fib(n-2)` 在 `fib(n-1)` 裡又被算一次。記憶化或迴圈讓它變成 O(n)，只用兩個變數則空間為 O(1)。

![樸素費氏遞迴重複計算子問題；記憶化將其儲存](images/dsa-20-fib.svg)

```cpp
long long fib(int n) {
    if (n < 2) return n;
    long long a = 0, b = 1;
    for (int i = 2; i <= n; ++i) { long long c = a + b; a = b; b = c; }
    return b;
}
```

## 最大子段和（P157，LeetCode 53）— Kadane
`dp[i]` = **以 i 結尾** 的子陣列最大和 = `max(a[i], dp[i-1] + a[i])`。答案 = `max dp[i]`。
```cpp
#include <algorithm>
#include <vector>

int maxSubArray(const std::vector<int>& a) {
    int cur = a[0], best = a[0];
    for (size_t i = 1; i < a.size(); ++i) {
        cur = std::max(a[i], cur + a[i]);       // 延續或重新開始
        best = std::max(best, cur);
    }
    return best;
}
```

## 最長非遞減子序列（P158）
`dp[i]` = **以 i 結尾** 的最長子序列長度 = `1 + max dp[j]`（`j < i` 且 `a[j] ≤ a[i]`）。O(n²)。
```cpp
#include <algorithm>
#include <vector>

int longestNonDecreasing(const std::vector<int>& a) {
    int n = static_cast<int>(a.size()), best = 0;
    std::vector<int> dp(n, 1);
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < i; ++j)
            if (a[j] <= a[i]) dp[i] = std::max(dp[i], dp[j] + 1);
        best = std::max(best, dp[i]);
    }
    return best;
}
```
**O(n log n)：** 維護 `tails[k]` = 長度 k+1 的子序列可能的最小結尾，並用二分搜尋決定每個元素的位置
（非遞減用 `upper_bound`，嚴格遞增用 `lower_bound`，即 LeetCode 300）。

## 最長公共子序列（P159–P161，LeetCode 1143）
`dp[i][j]` = `X[0..i)` 與 `Y[0..j)` 的 LCS 長度：
- `X[i-1] == Y[j-1]` → `dp[i-1][j-1] + 1`
- 否則 → `max(dp[i-1][j], dp[i][j-1])`

O(m·n)。要 **還原字串**，從 `dp[m][n]` 往回走：字元相同就取用並走對角線；否則往較大的鄰格移動。

![ABCBDAB 與 BDCABA 的 LCS 表及回溯路徑](images/dsa-20-lcs.svg)

```cpp
#include <algorithm>
#include <string>
#include <vector>

std::string lcs(const std::string& X, const std::string& Y) {
    int m = static_cast<int>(X.size()), n = static_cast<int>(Y.size());
    std::vector<std::vector<int>> dp(m + 1, std::vector<int>(n + 1, 0));
    for (int i = 1; i <= m; ++i)
        for (int j = 1; j <= n; ++j)
            dp[i][j] = (X[i - 1] == Y[j - 1]) ? dp[i - 1][j - 1] + 1
                                              : std::max(dp[i - 1][j], dp[i][j - 1]);
    std::string out;                                  // 回溯
    for (int i = m, j = n; i > 0 && j > 0;) {
        if (X[i - 1] == Y[j - 1]) { out += X[i - 1]; --i; --j; }
        else if (dp[i - 1][j] >= dp[i][j - 1]) --i;
        else --j;
    }
    std::reverse(out.begin(), out.end());
    return out;                                       // lcs("ABCBDAB", "BDCABA").size() == 4
}
```
帶備忘表的由上而下版本（P159）使用相同的遞迴式；沒有備忘表則是 O(2^(m+n))。

## 0-1 背包（P162–P164）
`dp[i][c]` = 使用物品 `i..n-1`（或 `0..i`）、容量為 `c` 時的最大價值：
`dp[i][c] = max(dp[i-1][c], dp[i-1][c - w[i]] + v[i])`（當 `w[i] ≤ c`）。
容量 **由大到小** 迴圈即可把空間壓縮成 **一維**，確保每個物品最多用一次（由小到大則變成 *完全* 背包）。

![0-1 背包 DP 表](images/dsa-20-knapsack.svg)

```cpp
#include <algorithm>
#include <vector>

int knapsack01(const std::vector<int>& w, const std::vector<int>& v, int C) {
    std::vector<int> dp(C + 1, 0);
    for (size_t i = 0; i < w.size(); ++i)
        for (int c = C; c >= w[i]; --c)              // 由大到小！
            dp[c] = std::max(dp[c], dp[c - w[i]] + v[i]);
    return dp[C];
}
```
要找出 **選了哪些** 物品，保留二維表並往回走：若 `dp[i][c] != dp[i-1][c]`，代表選了物品 i，令 `c -= w[i]`。
時間 O(n·C) — 屬於 **偽多項式**，因為 C 可能非常大。

## 三角形最小路徑和（P165，LeetCode 120）
由下而上：從最後一列往上，`dp[j] = tri[i][j] + min(dp[j], dp[j+1])`。答案為 `dp[0]`。
O(n²) 時間、O(n) 空間，而且沒有邊界特例。
```cpp
#include <algorithm>
#include <vector>

int minimumTotal(const std::vector<std::vector<int>>& tri) {
    std::vector<int> dp(tri.back());
    for (int i = static_cast<int>(tri.size()) - 2; i >= 0; --i)
        for (int j = 0; j <= i; ++j)
            dp[j] = tri[i][j] + std::min(dp[j], dp[j + 1]);
    return dp[0];
}
```

## DP vs. 分治 vs. 貪婪 vs. 回溯
| | 子問題 | 選擇方式 | 保證最優？ |
|---|---|---|---|
| 分治 | 互相獨立 | — | 不適用 |
| DP | 重疊 | 考慮所有選項並儲存 | ✅ |
| 貪婪 | 一次一個 | 局部最佳 | 僅在具有貪婪選擇性質時 |
| 回溯 | 搜尋樹 | 全部，搭配剪枝 | ✅（指數時間） |

</div>
