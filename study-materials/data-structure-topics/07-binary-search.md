---
title: "07 Binary Search"
num: "07"
label_en: "Binary search & recursion"
label_zh: "二分搜尋與遞迴"
episodes: "P42–P45"
source: "Obsidian: C++ DSA Course/07-binary-search.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 07 — Binary search & recursion (P42–P45)

← [06 Queue](topic.html?c=ds&t=queue) · next: [08 Bubble, selection, insertion, shell sort](topic.html?c=ds&t=basic-sorts) · see also [Binary Search (LeetCode)](topic.html?t=binary-search), [Recursion (LeetCode)](topic.html?t=recursion)

## Idea
On a **sorted** array, compare the target with the middle element and discard half of the range
each step.

![Binary search for 23 — the range halves each step](images/dsa-07-binary-search.svg)


## Iterative (P42)
```cpp
int binarySearch(const int arr[], int n, int target) {
    int lo = 0, hi = n - 1;                  // closed interval [lo, hi]
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;        // avoids overflow of (lo + hi)
        if (arr[mid] == target) return mid;
        if (arr[mid] < target) lo = mid + 1;
        else                   hi = mid - 1;
    }
    return -1;
}
```
**Invariants:** with `[lo, hi]` closed, the loop is `lo <= hi` and the updates are `mid ± 1`.
Mixing conventions (e.g. `hi = n` with `hi = mid - 1`) causes infinite loops or missed elements.

## Complexity (P43)
After k steps the range is `n / 2^k`. It reaches 1 when `k = log₂ n` → **O(log n)** time, O(1)
space. You can picture the search as a walk down a balanced BST of height log n.

## Recursion review (P44)
Every recursive function needs:
1. **Base case** — when to stop.
2. **Recurrence** — how the problem shrinks into a smaller instance of itself.
3. Trust the recursive call to solve the subproblem ("leap of faith"); only reason about one level.

Recursion uses the call stack: depth `d` costs O(d) space and can overflow on deep inputs.

## Recursive version (P45)
```cpp
int binarySearchRec(const int arr[], int lo, int hi, int target) {
    if (lo > hi) return -1;                  // base case: empty range
    int mid = lo + (hi - lo) / 2;
    if (arr[mid] == target) return mid;
    if (arr[mid] < target) return binarySearchRec(arr, mid + 1, hi, target);
    return binarySearchRec(arr, lo, mid - 1, target);
}
```
`T(n) = T(n/2) + O(1) = O(log n)`; space O(log n) for the stack (the iterative version is O(1)).

## Useful variants
```cpp
#include <vector>

// first index with arr[i] >= target (== std::lower_bound); returns n if none
int lowerBound(const std::vector<int>& a, int target) {
    int lo = 0, hi = static_cast<int>(a.size());   // half-open [lo, hi)
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (a[mid] < target) lo = mid + 1;
        else                 hi = mid;
    }
    return lo;
}
```
- `upperBound`: change `<` to `<=` → first element **>** target.
- Count of `target` = `upperBound - lowerBound`.
- STL: `std::binary_search`, `std::lower_bound`, `std::upper_bound`, `std::equal_range`.

</div>

<div class="lang-zh">

# 07 — 二分搜尋與遞迴（P42–P45）

← [06 佇列](topic.html?c=ds&t=queue) · 下一篇：[08 氣泡、選擇、插入、希爾排序](topic.html?c=ds&t=basic-sorts) · 另見 [Binary Search (LeetCode)](topic.html?t=binary-search)、[Recursion (LeetCode)](topic.html?t=recursion)

## 概念
在 **已排序** 陣列上，把目標與中間元素比較，每一步丟掉一半範圍。

![二分搜尋 23 — 每一步範圍減半](images/dsa-07-binary-search.svg)


## 非遞迴版（P42）
```cpp
int binarySearch(const int arr[], int n, int target) {
    int lo = 0, hi = n - 1;                  // 閉區間 [lo, hi]
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;        // 避免 (lo + hi) 溢位
        if (arr[mid] == target) return mid;
        if (arr[mid] < target) lo = mid + 1;
        else                   hi = mid - 1;
    }
    return -1;
}
```
**不變式：** 使用閉區間 `[lo, hi]` 時，條件是 `lo <= hi`，更新為 `mid ± 1`。
混用寫法（例如 `hi = n` 卻配 `hi = mid - 1`）會造成無窮迴圈或漏找元素。

## 複雜度（P43）
k 步後範圍剩 `n / 2^k`，當 `k = log₂ n` 時剩 1 → **O(log n)** 時間、O(1) 空間。
可以把搜尋想像成沿著一棵高度為 log n 的平衡 BST 往下走。

## 遞迴回顧（P44）
每個遞迴函式都需要：
1. **終止條件** — 何時停止。
2. **遞迴關係** — 問題如何縮小成同類型的較小問題。
3. 相信遞迴呼叫能解決子問題（「信任跳躍」），只需思考單一層。

遞迴使用呼叫堆疊：深度 `d` 耗費 O(d) 空間，輸入過深可能堆疊溢位。

## 遞迴版（P45）
```cpp
int binarySearchRec(const int arr[], int lo, int hi, int target) {
    if (lo > hi) return -1;                  // 終止條件：空範圍
    int mid = lo + (hi - lo) / 2;
    if (arr[mid] == target) return mid;
    if (arr[mid] < target) return binarySearchRec(arr, mid + 1, hi, target);
    return binarySearchRec(arr, lo, mid - 1, target);
}
```
`T(n) = T(n/2) + O(1) = O(log n)`；堆疊空間 O(log n)（非遞迴版是 O(1)）。

## 常用變形
```cpp
#include <vector>

// 第一個 arr[i] >= target 的索引（== std::lower_bound）；不存在則回傳 n
int lowerBound(const std::vector<int>& a, int target) {
    int lo = 0, hi = static_cast<int>(a.size());   // 半開區間 [lo, hi)
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (a[mid] < target) lo = mid + 1;
        else                 hi = mid;
    }
    return lo;
}
```
- `upperBound`：把 `<` 改成 `<=` → 第一個 **>** target 的元素。
- `target` 出現次數 = `upperBound - lowerBound`。
- STL：`std::binary_search`、`std::lower_bound`、`std::upper_bound`、`std::equal_range`。

</div>
