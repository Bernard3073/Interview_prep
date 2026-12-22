---
title: "10 Heap, Priority Queue, Heap Sort, Radix Sort"
num: "10"
label_en: "Heap, priority queue, heap sort, radix sort"
label_zh: "堆積、優先佇列、堆積排序、基數排序"
episodes: "P60–P68"
source: "Obsidian: C++ DSA Course/10-heap-sort-radix.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 10 — Heap, priority queue, heap sort, radix sort (P60–P68)

← [09 Quick sort & merge sort](topic.html?c=ds&t=quick-merge-sort) · next: [11 Hash tables](topic.html?c=ds&t=hash-table) · see also [Heap / Top-K (LeetCode)](topic.html?t=heap), std::priority_queue

## Binary heap (P60)
A **complete binary tree** ([definition](topic.html?c=ds&t=bst#binary-tree-shapes)) stored in an array (no pointers needed). For index `i` (0-based):
- parent `(i - 1) / 2`, left child `2i + 1`, right child `2i + 2`
- last non-leaf node: `(n - 2) / 2`

**Max-heap:** every parent ≥ its children (root is the max). **Min-heap:** every parent ≤ its children.
A heap is *not* sorted — only the root is guaranteed.

## Sift up / sift down (P61)
- **Push:** append at the end, **sift up** (swap with parent while larger) — O(log n).
- **Pop:** move the last element to the root, **sift down** (swap with the larger child while smaller) — O(log n).

![Max-heap as an array, and sift-up after inserting 85](images/dsa-10-heap.svg)

![Animated: building a max-heap from an unsorted array, step by step](images/lc-heap-build.gif)

![Animated: push (sift-up) and pop (sift-down) on a heap tree](images/lc-heap-push-pop.gif)


## Priority queue (P62)
```cpp
#include <functional>
#include <stdexcept>
#include <vector>

class PriorityQueue {
public:
    using Cmp = std::function<bool(int, int)>;        // cmp(a, b) true → a has higher priority
    explicit PriorityQueue(Cmp cmp = [](int a, int b) { return a > b; }) : cmp_(std::move(cmp)) {}

    void push(int v) {
        h_.push_back(v);
        siftUp(static_cast<int>(h_.size()) - 1);
    }
    void pop() {
        if (h_.empty()) throw std::runtime_error("empty");
        h_[0] = h_.back();
        h_.pop_back();
        if (!h_.empty()) siftDown(0);
    }
    int top() const { if (h_.empty()) throw std::runtime_error("empty"); return h_[0]; }
    bool empty() const { return h_.empty(); }
    int size() const { return static_cast<int>(h_.size()); }
private:
    void siftUp(int i) {
        int v = h_[i];
        while (i > 0) {
            int parent = (i - 1) / 2;
            if (!cmp_(v, h_[parent])) break;
            h_[i] = h_[parent];               // move parent down instead of swapping
            i = parent;
        }
        h_[i] = v;
    }
    void siftDown(int i) {
        int n = static_cast<int>(h_.size());
        int v = h_[i];
        while (2 * i + 1 < n) {
            int c = 2 * i + 1;
            if (c + 1 < n && cmp_(h_[c + 1], h_[c])) ++c;     // pick higher-priority child
            if (!cmp_(h_[c], v)) break;
            h_[i] = h_[c];
            i = c;
        }
        h_[i] = v;
    }
    std::vector<int> h_;
    Cmp cmp_;
};
```
Default comparator `a > b` gives a **max-heap**; pass `a < b` for a min-heap.

## Heap sort (P63)
1. **Heapify** in place: sift down every non-leaf node from `(n-2)/2` down to 0 — **O(n)** total
   (most nodes are near the bottom and move little).
2. Repeat: swap root (max) with the last element, shrink the heap by one, sift down the new root.
```cpp
#include <utility>

static void siftDown(int arr[], int i, int n) {
    int v = arr[i];
    while (2 * i + 1 < n) {
        int c = 2 * i + 1;
        if (c + 1 < n && arr[c + 1] > arr[c]) ++c;
        if (arr[c] <= v) break;
        arr[i] = arr[c];
        i = c;
    }
    arr[i] = v;
}

void heapSort(int arr[], int n) {
    for (int i = (n - 2) / 2; i >= 0; --i) siftDown(arr, i, n);   // build max-heap
    for (int end = n - 1; end > 0; --end) {
        std::swap(arr[0], arr[end]);                              // max → final slot
        siftDown(arr, 0, end);
    }
}
```
**O(n log n) always**, O(1) space, **unstable**. In practice slower than quick sort: parent/child
jumps across the array have poor cache locality, and sift-down compares many elements that end
up near the bottom anyway.

## Benchmark & common questions (P64–P66)
Typical ranking on large random data: **quick < merge ≈ heap < shell**.

Common interview questions:
- *Why is quick sort usually fastest?* In place, sequential memory access, small constant factor.
- *When does quick sort degrade?* Sorted input / many duplicates with a naive pivot → O(n²).
  Fix with median-of-three, random pivot, or three-way partition.
- *Which sorts are stable?* Bubble, insertion, merge, radix (counting).
- *Sorting a linked list?* Merge sort.
- *Data larger than memory?* External merge sort.
- *Find top-k without fully sorting?* Heap (O(n log k)) or quickselect (O(n) average) — see [12 Big-data dedup, bitmap, Bloom filter, top-k](topic.html?c=ds&t=big-data).

## Radix sort (P67–P68)
Non-comparison sort. Distribute numbers into 10 buckets by the **ones digit**, collect in order,
then repeat for tens, hundreds, … up to the longest number (LSD radix sort). Each pass must be
**stable** so that earlier digit orderings are preserved.

![Radix sort: one pass per digit into 10 buckets](images/dsa-10-radix.svg)

```cpp
#include <algorithm>
#include <cstdlib>
#include <string>
#include <vector>

void radixSort(int arr[], int n) {                      // non-negative ints
    if (n <= 0) return;
    int maxVal = *std::max_element(arr, arr + n);
    std::vector<std::vector<int>> buckets(10);
    for (int exp = 1; maxVal / exp > 0; exp *= 10) {
        for (int i = 0; i < n; ++i) buckets[(arr[i] / exp) % 10].push_back(arr[i]);
        int k = 0;
        for (auto& b : buckets) { for (int v : b) arr[k++] = v; b.clear(); }
    }
}
```
- Time **O(d · (n + r))**, d = number of digits, r = radix (10). Space O(n + r). **Stable.**
- Negative numbers: use 19 buckets (digit + 9), or sort negatives and positives separately.
- Good for fixed-length keys (phone numbers, IDs); not general-purpose like comparison sorts.

</div>

<div class="lang-zh">

# 10 — 堆積、優先佇列、堆積排序、基數排序（P60–P68）

← [09 快速排序與合併排序](topic.html?c=ds&t=quick-merge-sort) · 下一篇：[11 雜湊表](topic.html?c=ds&t=hash-table) · 另見 [Heap / Top-K (LeetCode)](topic.html?t=heap)、std::priority_queue

## 二元堆積（P60）
用陣列儲存的 **完全二元樹**（[定義](topic.html?c=ds&t=bst#zh-二元樹的形狀)）（不需指標）。對索引 `i`（從 0 開始）：
- 父節點 `(i - 1) / 2`，左子 `2i + 1`，右子 `2i + 2`
- 最後一個非葉節點：`(n - 2) / 2`

**大根堆：** 每個父節點 ≥ 子節點（根是最大值）。**小根堆：** 每個父節點 ≤ 子節點。
堆積 *不是* 排序好的，只保證根節點。

## 上浮／下沉（P61）
- **Push：** 放到尾端後 **上浮**（比父大就交換）— O(log n)。
- **Pop：** 把最後一個元素移到根，**下沉**（比較大的子節點小就交換）— O(log n)。

![以陣列表示的大根堆，以及插入 85 後的上浮](images/dsa-10-heap.svg)

![動畫：由未排序陣列逐步建成 max-heap 的過程](images/lc-heap-build.gif)

![動畫：在堆積樹上執行 push（sift-up）與 pop（sift-down）](images/lc-heap-push-pop.gif)


## 優先佇列（P62）
```cpp
#include <functional>
#include <stdexcept>
#include <vector>

class PriorityQueue {
public:
    using Cmp = std::function<bool(int, int)>;        // cmp(a, b) 為真 → a 優先權較高
    explicit PriorityQueue(Cmp cmp = [](int a, int b) { return a > b; }) : cmp_(std::move(cmp)) {}

    void push(int v) {
        h_.push_back(v);
        siftUp(static_cast<int>(h_.size()) - 1);
    }
    void pop() {
        if (h_.empty()) throw std::runtime_error("empty");
        h_[0] = h_.back();
        h_.pop_back();
        if (!h_.empty()) siftDown(0);
    }
    int top() const { if (h_.empty()) throw std::runtime_error("empty"); return h_[0]; }
    bool empty() const { return h_.empty(); }
    int size() const { return static_cast<int>(h_.size()); }
private:
    void siftUp(int i) {
        int v = h_[i];
        while (i > 0) {
            int parent = (i - 1) / 2;
            if (!cmp_(v, h_[parent])) break;
            h_[i] = h_[parent];               // 把父節點往下移，取代交換
            i = parent;
        }
        h_[i] = v;
    }
    void siftDown(int i) {
        int n = static_cast<int>(h_.size());
        int v = h_[i];
        while (2 * i + 1 < n) {
            int c = 2 * i + 1;
            if (c + 1 < n && cmp_(h_[c + 1], h_[c])) ++c;     // 選優先權較高的子節點
            if (!cmp_(h_[c], v)) break;
            h_[i] = h_[c];
            i = c;
        }
        h_[i] = v;
    }
    std::vector<int> h_;
    Cmp cmp_;
};
```
預設比較 `a > b` 是 **大根堆**；傳入 `a < b` 即為小根堆。

## 堆積排序（P63）
1. 原地 **建堆**：從 `(n-2)/2` 到 0 對每個非葉節點下沉 — 總共 **O(n)**（多數節點靠近底部，移動很少）。
2. 重複：把根（最大值）與最後一個元素交換，堆積大小減一，再下沉新的根。
```cpp
#include <utility>

static void siftDown(int arr[], int i, int n) {
    int v = arr[i];
    while (2 * i + 1 < n) {
        int c = 2 * i + 1;
        if (c + 1 < n && arr[c + 1] > arr[c]) ++c;
        if (arr[c] <= v) break;
        arr[i] = arr[c];
        i = c;
    }
    arr[i] = v;
}

void heapSort(int arr[], int n) {
    for (int i = (n - 2) / 2; i >= 0; --i) siftDown(arr, i, n);   // 建立大根堆
    for (int end = n - 1; end > 0; --end) {
        std::swap(arr[0], arr[end]);                              // 最大值放到最終位置
        siftDown(arr, 0, end);
    }
}
```
**永遠 O(n log n)**、O(1) 空間、**不穩定**。實務上比快速排序慢：父子節點在陣列中跳躍，快取區域性差；
而且下沉時要比較許多最後仍會落到底部的元素。

## 效能測試與常見問題（P64–P66）
大量隨機資料的典型排名：**快速 < 合併 ≈ 堆積 < 希爾**。

常見面試題：
- *為什麼快速排序通常最快？* 原地、循序存取記憶體、常數因子小。
- *快速排序何時退化？* 已排序輸入／大量重複值搭配樸素 pivot → O(n²)。可用三數取中、隨機 pivot 或三路分割修正。
- *哪些排序穩定？* 氣泡、插入、合併、基數（計數）。
- *排序鏈結串列？* 合併排序。
- *資料大於記憶體？* 外部合併排序。
- *不完整排序就找出 top-k？* 堆積（O(n log k)）或 quickselect（平均 O(n)）— 見 [12 大數據查重、位圖、布隆過濾器、top-k](topic.html?c=ds&t=big-data)。

## 基數排序（P67–P68）
非比較式排序。依 **個位數** 把數字分配到 10 個桶中，依序收集，再對十位、百位……重複，直到最長數字的位數
（LSD 基數排序）。每一輪都必須 **穩定**，才能保留前面位數的排序結果。

![基數排序：每一位數做一趟、分進 10 個桶](images/dsa-10-radix.svg)

```cpp
#include <algorithm>
#include <cstdlib>
#include <string>
#include <vector>

void radixSort(int arr[], int n) {                      // 非負整數
    if (n <= 0) return;
    int maxVal = *std::max_element(arr, arr + n);
    std::vector<std::vector<int>> buckets(10);
    for (int exp = 1; maxVal / exp > 0; exp *= 10) {
        for (int i = 0; i < n; ++i) buckets[(arr[i] / exp) % 10].push_back(arr[i]);
        int k = 0;
        for (auto& b : buckets) { for (int v : b) arr[k++] = v; b.clear(); }
    }
}
```
- 時間 **O(d · (n + r))**，d = 位數，r = 基數（10）。空間 O(n + r)。**穩定。**
- 負數：使用 19 個桶（位數 + 9），或把正負數分開排序。
- 適合固定長度的鍵（電話號碼、ID）；不像比較式排序那樣通用。

</div>
