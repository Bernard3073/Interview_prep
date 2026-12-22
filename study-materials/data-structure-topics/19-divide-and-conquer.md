---
title: "19 Divide and Conquer"
num: "19"
label_en: "Divide and conquer"
label_zh: "分治法"
episodes: "P146–P152"
source: "Obsidian: C++ DSA Course/19-divide-and-conquer.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 19 — Divide and conquer (P146–P152)

← [18 Backtracking](topic.html?c=ds&t=backtracking) · next: [20 Dynamic programming](topic.html?c=ds&t=dynamic-programming) · see also [Divide & Conquer (LeetCode)](topic.html?t=divide-and-conquer)

## Idea (P146)
1. **Divide** the problem into smaller, *independent* subproblems of the same kind.
2. **Conquer** each subproblem recursively (solve directly once small enough).
3. **Combine** the sub-results.

D&C fits when the subproblems **don't overlap**. When they overlap (same subproblem solved many
times), use **dynamic programming** instead — see [20 Dynamic programming](topic.html?c=ds&t=dynamic-programming).

**Master theorem** for `T(n) = a·T(n/b) + O(n^d)`:
- `d > log_b a` → O(n^d)
- `d = log_b a` → O(n^d log n) (merge sort: a = 2, b = 2, d = 1 → O(n log n))
- `d < log_b a` → O(n^(log_b a))

## Quick sort as D&C (P147)
Divide = partition (the expensive step); combine = nothing. See [09 Quick sort & merge sort](topic.html?c=ds&t=quick-merge-sort).

## Top-k with partition (P148)
Quickselect: recurse into only the side containing index k → `T(n) = T(n/2) + O(n)` = **O(n)**
average. See [12 Big-data dedup, bitmap, Bloom filter, top-k](topic.html?c=ds&t=big-data).

## Merge sort as D&C (P149)
Divide = split at the middle (trivial); combine = merge (the expensive step). See [09 Quick sort & merge sort](topic.html?c=ds&t=quick-merge-sort).

## Merge k sorted lists (P150, LeetCode 23)
Pairwise D&C merging: merge lists `[l, mid]` and `[mid+1, r]` recursively, then merge the two
results. Every element takes part in log k merges → **O(N log k)** (N = total nodes). Same bound as
the min-heap approach, without the heap.

![Merge k sorted lists by pairing them up](images/dsa-19-merge-k.svg)

```cpp
#include <vector>

struct ListNode { int val; ListNode* next; ListNode(int v) : val(v), next(nullptr) {} };

static ListNode* merge2(ListNode* a, ListNode* b) {
    ListNode dummy(0);
    ListNode* t = &dummy;
    while (a && b) {
        if (a->val <= b->val) { t->next = a; a = a->next; }
        else                  { t->next = b; b = b->next; }
        t = t->next;
    }
    t->next = a ? a : b;
    return dummy.next;
}

static ListNode* mergeRange(std::vector<ListNode*>& lists, int l, int r) {
    if (l > r) return nullptr;
    if (l == r) return lists[l];
    int mid = l + (r - l) / 2;
    return merge2(mergeRange(lists, l, mid), mergeRange(lists, mid + 1, r));
}

ListNode* mergeKLists(std::vector<ListNode*>& lists) {
    return mergeRange(lists, 0, static_cast<int>(lists.size()) - 1);
}
```
Merging the lists one by one into a growing result is O(N·k) — avoid it.

## Median of two sorted arrays in O(log(min(m, n))) (P151–P152, LeetCode 4)
**Idea:** split both arrays so the left halves together hold `(m + n + 1) / 2` elements, and
every left element ≤ every right element. Binary-search the cut `i` in the **shorter** array
`A`; the cut in `B` is then forced: `j = half - i`.

Valid cut: `A[i-1] ≤ B[j]` and `B[j-1] ≤ A[i]`.
- If `A[i-1] > B[j]` → cut too far right in A → move left.
- Otherwise, if `B[j-1] > A[i]` → move right.

Median = `max(left side)` when the total is odd, `(max(left) + min(right)) / 2` when even.

![Median of two sorted arrays via a balanced partition](images/dsa-19-median.svg)

```cpp
#include <algorithm>
#include <climits>
#include <vector>

double findMedianSortedArrays(const std::vector<int>& A, const std::vector<int>& B) {
    if (A.size() > B.size()) return findMedianSortedArrays(B, A);   // search the shorter one
    int m = static_cast<int>(A.size()), n = static_cast<int>(B.size());
    int half = (m + n + 1) / 2;
    int lo = 0, hi = m;
    while (lo <= hi) {
        int i = lo + (hi - lo) / 2;          // elements taken from A
        int j = half - i;                    // elements taken from B
        int aL = (i == 0) ? INT_MIN : A[i - 1];
        int aR = (i == m) ? INT_MAX : A[i];
        int bL = (j == 0) ? INT_MIN : B[j - 1];
        int bR = (j == n) ? INT_MAX : B[j];
        if (aL > bR)      hi = i - 1;
        else if (bL > aR) lo = i + 1;
        else {
            int leftMax = std::max(aL, bL);
            if ((m + n) % 2 == 1) return leftMax;
            return (leftMax + static_cast<double>(std::min(aR, bR))) / 2.0;
        }
    }
    return 0.0;                              // unreachable for valid sorted input
}
```
`INT_MIN`/`INT_MAX` sentinels handle cuts at an array's edge. Merging both arrays would be O(m + n).

</div>

<div class="lang-zh">

# 19 — 分治法（P146–P152）

← [18 回溯法](topic.html?c=ds&t=backtracking) · 下一篇：[20 動態規劃](topic.html?c=ds&t=dynamic-programming) · 另見 [Divide & Conquer (LeetCode)](topic.html?t=divide-and-conquer)

## 概念（P146）
1. **分解**：把問題拆成較小、*彼此獨立* 的同類子問題。
2. **解決**：遞迴解決每個子問題（夠小時直接求解）。
3. **合併**：把子結果組合起來。

分治適用於子問題 **不重疊** 的情況。若子問題重疊（同一個子問題被重複求解），應改用 **動態規劃**，見 [20 動態規劃](topic.html?c=ds&t=dynamic-programming)。

**主定理**：`T(n) = a·T(n/b) + O(n^d)`
- `d > log_b a` → O(n^d)
- `d = log_b a` → O(n^d log n)（合併排序：a = 2、b = 2、d = 1 → O(n log n)）
- `d < log_b a` → O(n^(log_b a))

## 快速排序與分治（P147）
分解 = 分割（成本主要在這裡）；合併 = 不需要。見 [09 快速排序與合併排序](topic.html?c=ds&t=quick-merge-sort)。

## 用分割求 top-k（P148）
Quickselect：只遞迴包含索引 k 的那一側 → `T(n) = T(n/2) + O(n)` = 平均 **O(n)**。見 [12 大數據查重、位圖、布隆過濾器、top-k](topic.html?c=ds&t=big-data)。

## 合併排序與分治（P149）
分解 = 從中間切開（很簡單）；合併 = merge（成本主要在這裡）。見 [09 快速排序與合併排序](topic.html?c=ds&t=quick-merge-sort)。

## 合併 k 個有序串列（P150，LeetCode 23）
兩兩分治合併：遞迴合併 `[l, mid]` 與 `[mid+1, r]`，再合併兩個結果。每個元素參與 log k 次合併 →
**O(N log k)**（N = 節點總數）。與小根堆做法的界相同，但不需要堆積。

![兩兩合併 k 條有序串列](images/dsa-19-merge-k.svg)

```cpp
#include <vector>

struct ListNode { int val; ListNode* next; ListNode(int v) : val(v), next(nullptr) {} };

static ListNode* merge2(ListNode* a, ListNode* b) {
    ListNode dummy(0);
    ListNode* t = &dummy;
    while (a && b) {
        if (a->val <= b->val) { t->next = a; a = a->next; }
        else                  { t->next = b; b = b->next; }
        t = t->next;
    }
    t->next = a ? a : b;
    return dummy.next;
}

static ListNode* mergeRange(std::vector<ListNode*>& lists, int l, int r) {
    if (l > r) return nullptr;
    if (l == r) return lists[l];
    int mid = l + (r - l) / 2;
    return merge2(mergeRange(lists, l, mid), mergeRange(lists, mid + 1, r));
}

ListNode* mergeKLists(std::vector<ListNode*>& lists) {
    return mergeRange(lists, 0, static_cast<int>(lists.size()) - 1);
}
```
逐一把串列合併到不斷變長的結果中是 O(N·k)，應避免。

## O(log(min(m, n))) 求兩個有序陣列的中位數（P151–P152，LeetCode 4）
**概念：** 切分兩個陣列，使兩個左半部合計有 `(m + n + 1) / 2` 個元素，且左邊每個元素 ≤ 右邊每個元素。
在 **較短** 的陣列 `A` 上二分搜尋切點 `i`；`B` 的切點就被決定為 `j = half - i`。

合法切點：`A[i-1] ≤ B[j]` 且 `B[j-1] ≤ A[i]`。
- 若 `A[i-1] > B[j]` → A 切得太右 → 往左移。
- 否則若 `B[j-1] > A[i]` → 往右移。

總數為奇數時中位數 = `max(左側)`，偶數時 = `(max(左側) + min(右側)) / 2`。

![以平衡切分求兩個有序陣列的中位數](images/dsa-19-median.svg)

```cpp
#include <algorithm>
#include <climits>
#include <vector>

double findMedianSortedArrays(const std::vector<int>& A, const std::vector<int>& B) {
    if (A.size() > B.size()) return findMedianSortedArrays(B, A);   // 在較短的陣列上搜尋
    int m = static_cast<int>(A.size()), n = static_cast<int>(B.size());
    int half = (m + n + 1) / 2;
    int lo = 0, hi = m;
    while (lo <= hi) {
        int i = lo + (hi - lo) / 2;          // 從 A 取的元素數
        int j = half - i;                    // 從 B 取的元素數
        int aL = (i == 0) ? INT_MIN : A[i - 1];
        int aR = (i == m) ? INT_MAX : A[i];
        int bL = (j == 0) ? INT_MIN : B[j - 1];
        int bR = (j == n) ? INT_MAX : B[j];
        if (aL > bR)      hi = i - 1;
        else if (bL > aR) lo = i + 1;
        else {
            int leftMax = std::max(aL, bL);
            if ((m + n) % 2 == 1) return leftMax;
            return (leftMax + static_cast<double>(std::min(aR, bR))) / 2.0;
        }
    }
    return 0.0;                              // 合法的有序輸入不會走到這裡
}
```
`INT_MIN`/`INT_MAX` 哨兵處理切在陣列邊緣的情況。直接合併兩個陣列是 O(m + n)。

</div>
