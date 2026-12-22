---
title: "09 Quick Sort & Merge Sort"
num: "09"
label_en: "Quick sort & merge sort"
label_zh: "快速排序與合併排序"
episodes: "P55–P59"
source: "Obsidian: C++ DSA Course/09-quick-merge-sort.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 09 — Quick sort & merge sort (P55–P59)

← [08 Bubble, selection, insertion, shell sort](topic.html?c=ds&t=basic-sorts) · next: [10 Heap, priority queue, heap sort, radix sort](topic.html?c=ds&t=heap-sort-radix) · see also [Divide & Conquer (LeetCode)](topic.html?t=divide-and-conquer)

## Quick sort (P55–P56)
**Partition** around a pivot so everything left ≤ pivot ≤ everything right, then recurse on both
sides. The pivot lands in its final position after each partition.

"Dig a hole and fill it" partition (pivot = first element):

![Dig-a-hole partition trace with pivot 46](images/dsa-09-partition.svg)

```cpp
int partition(int arr[], int l, int r) {
    int pivot = arr[l];                      // arr[l] is now a "hole"
    while (l < r) {
        while (l < r && arr[r] >= pivot) --r;
        if (l < r) arr[l++] = arr[r];        // fill the left hole, right becomes the hole
        while (l < r && arr[l] <= pivot) ++l;
        if (l < r) arr[r--] = arr[l];        // fill the right hole
    }
    arr[l] = pivot;
    return l;
}

void quickSort(int arr[], int l, int r) {
    if (l >= r) return;
    int p = partition(arr, l, r);
    quickSort(arr, l, p - 1);
    quickSort(arr, p + 1, r);
}
```
- **Average O(n log n)**: balanced splits → log n levels × O(n) partition work per level.
- **Worst O(n²)**: sorted/reverse-sorted input with first-element pivot → depth n.
- Space: O(log n) average stack, O(n) worst. **Unstable.**

## Quick sort optimizations (P57)
1. **Median-of-three pivot** — take the median of `arr[l]`, `arr[mid]`, `arr[r]` and swap it to `l`. Defeats the sorted-input worst case.
2. **Random pivot** — swap a random element to `l`; makes the worst case very unlikely.
3. **Insertion sort for small ranges** — when `r - l < ~16`, insertion sort is faster than recursing.
4. **Three-way partition** (`< pivot`, `== pivot`, `> pivot`) — handles many duplicates in O(n) per level.
5. **Recurse into the smaller side, loop on the larger** — bounds stack depth to O(log n).

`std::sort` = **introsort**: quick sort + switch to heap sort if the recursion is too deep + insertion sort for small ranges → guaranteed O(n log n).

```cpp
#include <utility>

static void insertionRange(int arr[], int l, int r) {
    for (int i = l + 1; i <= r; ++i) {
        int v = arr[i], j = i - 1;
        while (j >= l && arr[j] > v) { arr[j + 1] = arr[j]; --j; }
        arr[j + 1] = v;
    }
}

int partition(int arr[], int l, int r);          // from above

void quickSortOpt(int arr[], int l, int r) {
    while (r - l >= 16) {
        int mid = l + (r - l) / 2;               // median of three → arr[l]
        if (arr[mid] < arr[l]) std::swap(arr[mid], arr[l]);
        if (arr[r]   < arr[l]) std::swap(arr[r], arr[l]);
        if (arr[r]   < arr[mid]) std::swap(arr[r], arr[mid]);
        std::swap(arr[l], arr[mid]);
        int p = partition(arr, l, r);
        if (p - l < r - p) { quickSortOpt(arr, l, p - 1); l = p + 1; }
        else               { quickSortOpt(arr, p + 1, r); r = p - 1; }
    }
    insertionRange(arr, l, r);
}
```

## Merge sort (P58–P59)
Split in half, sort each half recursively, then **merge** two sorted halves with a temporary buffer.

![Merge sort: split down, merge back up](images/dsa-09-merge-sort.svg)

```cpp
#include <vector>

static void merge(int arr[], int l, int m, int r, std::vector<int>& tmp) {
    int i = l, j = m + 1, k = 0;
    while (i <= m && j <= r) tmp[k++] = (arr[i] <= arr[j]) ? arr[i++] : arr[j++];  // <= keeps it stable
    while (i <= m) tmp[k++] = arr[i++];
    while (j <= r) tmp[k++] = arr[j++];
    for (int t = 0; t < k; ++t) arr[l + t] = tmp[t];
}

static void mergeSortRec(int arr[], int l, int r, std::vector<int>& tmp) {
    if (l >= r) return;
    int m = l + (r - l) / 2;
    mergeSortRec(arr, l, m, tmp);
    mergeSortRec(arr, m + 1, r, tmp);
    if (arr[m] <= arr[m + 1]) return;            // already in order — cheap shortcut
    merge(arr, l, m, r, tmp);
}

void mergeSort(int arr[], int n) {
    std::vector<int> tmp(n);                     // allocate once, not per merge
    mergeSortRec(arr, 0, n - 1, tmp);
}
```
- **Always O(n log n)**: `T(n) = 2T(n/2) + O(n)`.
- **O(n) extra space**, **stable**.
- Best choice for **linked lists** (merge needs no extra array) and **external sorting** of data
  larger than memory (merge sorted runs from disk). `std::stable_sort` is a merge sort.

## Quick vs. merge
| | Quick | Merge |
|---|---|---|
| Average | O(n log n), small constant | O(n log n) |
| Worst | O(n²) | O(n log n) |
| Extra space | O(log n) | O(n) |
| Stable | ❌ | ✅ |
| Cache | excellent (in place) | good |

</div>

<div class="lang-zh">

# 09 — 快速排序與合併排序（P55–P59）

← [08 氣泡、選擇、插入、希爾排序](topic.html?c=ds&t=basic-sorts) · 下一篇：[10 堆積、優先佇列、堆積排序、基數排序](topic.html?c=ds&t=heap-sort-radix) · 另見 [Divide & Conquer (LeetCode)](topic.html?t=divide-and-conquer)

## 快速排序（P55–P56）
以基準點（pivot）**分割**，使左邊 ≤ pivot ≤ 右邊，再分別遞迴兩側。每次分割後 pivot 都落在最終位置。

「挖坑填數」分割法（pivot = 第一個元素）：

![以 46 為基準的挖坑填數分割過程](images/dsa-09-partition.svg)

```cpp
int partition(int arr[], int l, int r) {
    int pivot = arr[l];                      // arr[l] 現在是一個「坑」
    while (l < r) {
        while (l < r && arr[r] >= pivot) --r;
        if (l < r) arr[l++] = arr[r];        // 填左坑，右邊變成坑
        while (l < r && arr[l] <= pivot) ++l;
        if (l < r) arr[r--] = arr[l];        // 填右坑
    }
    arr[l] = pivot;
    return l;
}

void quickSort(int arr[], int l, int r) {
    if (l >= r) return;
    int p = partition(arr, l, r);
    quickSort(arr, l, p - 1);
    quickSort(arr, p + 1, r);
}
```
- **平均 O(n log n)**：切分平衡 → log n 層 × 每層 O(n) 分割。
- **最壞 O(n²)**：已排序／逆序輸入又以第一個元素為 pivot → 深度 n。
- 空間：平均 O(log n) 堆疊，最壞 O(n)。**不穩定。**

## 快速排序優化（P57）
1. **三數取中** — 取 `arr[l]`、`arr[mid]`、`arr[r]` 的中位數換到 `l`，避免已排序輸入的最壞情況。
2. **隨機 pivot** — 隨機挑一個元素換到 `l`，讓最壞情況機率極低。
3. **小區段改用插入排序** — 當 `r - l < 約 16` 時，插入排序比繼續遞迴快。
4. **三路分割**（`< pivot`、`== pivot`、`> pivot`）— 大量重複值時每層仍是 O(n)。
5. **遞迴較小側、迴圈處理較大側** — 把堆疊深度限制在 O(log n)。

`std::sort` = **introsort**：快速排序 + 遞迴過深時改用堆積排序 + 小區段插入排序 → 保證 O(n log n)。

```cpp
#include <utility>

static void insertionRange(int arr[], int l, int r) {
    for (int i = l + 1; i <= r; ++i) {
        int v = arr[i], j = i - 1;
        while (j >= l && arr[j] > v) { arr[j + 1] = arr[j]; --j; }
        arr[j + 1] = v;
    }
}

int partition(int arr[], int l, int r);          // 同上

void quickSortOpt(int arr[], int l, int r) {
    while (r - l >= 16) {
        int mid = l + (r - l) / 2;               // 三數取中 → arr[l]
        if (arr[mid] < arr[l]) std::swap(arr[mid], arr[l]);
        if (arr[r]   < arr[l]) std::swap(arr[r], arr[l]);
        if (arr[r]   < arr[mid]) std::swap(arr[r], arr[mid]);
        std::swap(arr[l], arr[mid]);
        int p = partition(arr, l, r);
        if (p - l < r - p) { quickSortOpt(arr, l, p - 1); l = p + 1; }
        else               { quickSortOpt(arr, p + 1, r); r = p - 1; }
    }
    insertionRange(arr, l, r);
}
```

## 合併排序（P58–P59）
對半切分、遞迴排序兩半，再用暫存緩衝區 **合併** 兩個有序段。

![歸併排序：向下拆分、向上合併](images/dsa-09-merge-sort.svg)

```cpp
#include <vector>

static void merge(int arr[], int l, int m, int r, std::vector<int>& tmp) {
    int i = l, j = m + 1, k = 0;
    while (i <= m && j <= r) tmp[k++] = (arr[i] <= arr[j]) ? arr[i++] : arr[j++];  // <= 保持穩定
    while (i <= m) tmp[k++] = arr[i++];
    while (j <= r) tmp[k++] = arr[j++];
    for (int t = 0; t < k; ++t) arr[l + t] = tmp[t];
}

static void mergeSortRec(int arr[], int l, int r, std::vector<int>& tmp) {
    if (l >= r) return;
    int m = l + (r - l) / 2;
    mergeSortRec(arr, l, m, tmp);
    mergeSortRec(arr, m + 1, r, tmp);
    if (arr[m] <= arr[m + 1]) return;            // 已有序，省略合併
    merge(arr, l, m, r, tmp);
}

void mergeSort(int arr[], int n) {
    std::vector<int> tmp(n);                     // 只配置一次，而非每次合併都配置
    mergeSortRec(arr, 0, n - 1, tmp);
}
```
- **永遠 O(n log n)**：`T(n) = 2T(n/2) + O(n)`。
- **O(n) 額外空間**、**穩定**。
- 最適合 **鏈結串列**（合併不需額外陣列）與 **外部排序**（資料大於記憶體時，從磁碟合併已排序的區段）。
  `std::stable_sort` 就是合併排序。

## 快速 vs. 合併
| | 快速 | 合併 |
|---|---|---|
| 平均 | O(n log n)，常數小 | O(n log n) |
| 最壞 | O(n²) | O(n log n) |
| 額外空間 | O(log n) | O(n) |
| 穩定 | ❌ | ✅ |
| 快取 | 極佳（原地） | 良好 |

</div>
