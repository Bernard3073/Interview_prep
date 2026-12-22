---
title: "08 Basic Sorts"
num: "08"
label_en: "Bubble, selection, insertion, shell sort"
label_zh: "氣泡、選擇、插入、希爾排序"
episodes: "P46–P54"
source: "Obsidian: C++ DSA Course/08-basic-sorts.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 08 — Bubble, selection, insertion, shell sort (P46–P54)

← [07 Binary search & recursion](topic.html?c=ds&t=binary-search) · next: [09 Quick sort & merge sort](topic.html?c=ds&t=quick-merge-sort)

**Stable** = equal keys keep their original relative order (matters when sorting records by one
field after another).

## Bubble sort (P46–P47)
Repeatedly swap adjacent out-of-order pairs; after pass `i`, the largest remaining element has
"bubbled" to the end. Stop early if a pass makes no swap.

![One pass of bubble, selection, insertion and shell sort](images/dsa-08-basic-sorts.svg)

```cpp
#include <utility>

void bubbleSort(int arr[], int n) {
    for (int i = 0; i < n - 1; ++i) {
        bool swapped = false;
        for (int j = 0; j < n - 1 - i; ++j) {
            if (arr[j] > arr[j + 1]) { std::swap(arr[j], arr[j + 1]); swapped = true; }
        }
        if (!swapped) break;                 // already sorted → best case O(n)
    }
}
```
Best O(n), avg/worst O(n²), O(1) space, **stable**. The most swaps of any sort here, so the slowest in practice.

## Selection sort (P48–P49)
Each pass selects the minimum of the unsorted suffix and swaps it into place.
```cpp
#include <utility>

void selectionSort(int arr[], int n) {
    for (int i = 0; i < n - 1; ++i) {
        int minIdx = i;
        for (int j = i + 1; j < n; ++j)
            if (arr[j] < arr[minIdx]) minIdx = j;
        if (minIdx != i) std::swap(arr[i], arr[minIdx]);
    }
}
```
Always O(n²) comparisons, but only O(n) swaps. **Unstable**: e.g. `5a 8 5b 2` → swapping `2`
with `5a` puts `5a` after `5b`.

## Insertion sort (P50–P51)
Grow a sorted prefix; insert each new element by shifting larger ones right.
```cpp
void insertionSort(int arr[], int n) {
    for (int i = 1; i < n; ++i) {
        int val = arr[i];
        int j = i - 1;
        while (j >= 0 && arr[j] > val) { arr[j + 1] = arr[j]; --j; }   // shift, not swap
        arr[j + 1] = val;
    }
}
```
Best O(n) (already sorted), avg/worst O(n²), O(1), **stable**.
**The fastest O(n²) sort on nearly-sorted or small data**: it shifts instead of swapping and
stops early. That is why `std::sort` (introsort) switches to insertion sort for small partitions
(~16 elements).

## Shell sort (P52–P53)
Insertion sort on elements `gap` apart, with the gap shrinking (`n/2, n/4, …, 1`). Big gaps move
far-away elements quickly; the final `gap = 1` pass runs on nearly-sorted data.
```cpp
void shellSort(int arr[], int n) {
    for (int gap = n / 2; gap > 0; gap /= 2) {
        for (int i = gap; i < n; ++i) {
            int val = arr[i];
            int j = i - gap;
            while (j >= 0 && arr[j] > val) { arr[j + gap] = arr[j]; j -= gap; }
            arr[j + gap] = val;
        }
    }
}
```
Complexity depends on the gap sequence: roughly O(n^1.3) in practice, O(n²) worst with `n/2^k`.
O(1) space, **unstable** (equal elements can move in different gap groups).

## Benchmark summary (P54)
Typical result on random data (e.g. 10⁵ ints): **shell ≪ insertion < selection < bubble**.
Insertion beats selection because it shifts (one write per step) and exits early; bubble is
last because of its many swaps (three writes per swap).

| Sort | Best | Avg | Worst | Space | Stable |
|---|---|---|---|---|---|
| Bubble | O(n) | O(n²) | O(n²) | O(1) | ✅ |
| Selection | O(n²) | O(n²) | O(n²) | O(1) | ❌ |
| Insertion | O(n) | O(n²) | O(n²) | O(1) | ✅ |
| Shell | O(n) | ~O(n^1.3) | O(n²) | O(1) | ❌ |

</div>

<div class="lang-zh">

# 08 — 氣泡、選擇、插入、希爾排序（P46–P54）

← [07 二分搜尋與遞迴](topic.html?c=ds&t=binary-search) · 下一篇：[09 快速排序與合併排序](topic.html?c=ds&t=quick-merge-sort)

**穩定** = 相同鍵值的元素維持原本的相對順序（依多個欄位先後排序時很重要）。

## 氣泡排序（P46–P47）
反覆交換相鄰的逆序對；第 `i` 輪結束後，剩餘最大值會「冒泡」到尾端。若某輪沒有交換就提前結束。

![冒泡、選擇、插入、希爾排序各一趟的效果](images/dsa-08-basic-sorts.svg)

```cpp
#include <utility>

void bubbleSort(int arr[], int n) {
    for (int i = 0; i < n - 1; ++i) {
        bool swapped = false;
        for (int j = 0; j < n - 1 - i; ++j) {
            if (arr[j] > arr[j + 1]) { std::swap(arr[j], arr[j + 1]); swapped = true; }
        }
        if (!swapped) break;                 // 已排序 → 最佳 O(n)
    }
}
```
最佳 O(n)，平均／最壞 O(n²)，O(1) 空間，**穩定**。交換次數最多，實務上最慢。

## 選擇排序（P48–P49）
每輪從未排序的後段選出最小值，交換到定位。
```cpp
#include <utility>

void selectionSort(int arr[], int n) {
    for (int i = 0; i < n - 1; ++i) {
        int minIdx = i;
        for (int j = i + 1; j < n; ++j)
            if (arr[j] < arr[minIdx]) minIdx = j;
        if (minIdx != i) std::swap(arr[i], arr[minIdx]);
    }
}
```
比較次數永遠 O(n²)，但交換只有 O(n) 次。**不穩定**：例如 `5a 8 5b 2`，把 `2` 與 `5a` 交換後 `5a` 跑到 `5b` 後面。

## 插入排序（P50–P51）
逐步擴大已排序的前段；把新元素插入時，將較大的元素往右移。
```cpp
void insertionSort(int arr[], int n) {
    for (int i = 1; i < n; ++i) {
        int val = arr[i];
        int j = i - 1;
        while (j >= 0 && arr[j] > val) { arr[j + 1] = arr[j]; --j; }   // 移動而非交換
        arr[j + 1] = val;
    }
}
```
最佳 O(n)（已排序），平均／最壞 O(n²)，O(1)，**穩定**。
**在接近有序或資料量小時是最快的 O(n²) 排序**：它用移動取代交換且能提早停止。
因此 `std::sort`（introsort）在小區段（約 16 個元素）時會改用插入排序。

## 希爾排序（P52–P53）
對間隔為 `gap` 的元素做插入排序，gap 逐漸縮小（`n/2, n/4, …, 1`）。大間隔讓距離遠的元素快速歸位；
最後 `gap = 1` 那輪面對的是接近有序的資料。
```cpp
void shellSort(int arr[], int n) {
    for (int gap = n / 2; gap > 0; gap /= 2) {
        for (int i = gap; i < n; ++i) {
            int val = arr[i];
            int j = i - gap;
            while (j >= 0 && arr[j] > val) { arr[j + gap] = arr[j]; j -= gap; }
            arr[j + gap] = val;
        }
    }
}
```
複雜度取決於間隔序列：實務上約 O(n^1.3)，使用 `n/2^k` 時最壞 O(n²)。O(1) 空間，
**不穩定**（相同元素可能分到不同的間隔組而換位）。

## 效能測試總結（P54）
隨機資料（例如 10⁵ 個 int）的典型結果：**希爾 ≪ 插入 < 選擇 < 氣泡**。
插入勝過選擇，因為它是移動（每步一次寫入）且能提早結束；氣泡最慢，因為交換次數多（每次交換三次寫入）。

| 排序 | 最佳 | 平均 | 最壞 | 空間 | 穩定 |
|---|---|---|---|---|---|
| 氣泡 | O(n) | O(n²) | O(n²) | O(1) | ✅ |
| 選擇 | O(n²) | O(n²) | O(n²) | O(1) | ❌ |
| 插入 | O(n) | O(n²) | O(n²) | O(1) | ✅ |
| 希爾 | O(n) | 約 O(n^1.3) | O(n²) | O(1) | ❌ |

</div>
