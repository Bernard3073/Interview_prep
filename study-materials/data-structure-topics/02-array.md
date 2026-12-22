---
title: "02 Arrays"
num: "02"
label_en: "Arrays"
label_zh: "陣列"
episodes: "P4–P9"
source: "Obsidian: C++ DSA Course/02-array.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 02 — Arrays (P4–P9)

← [01 Complexity analysis & environment](topic.html?c=ds&t=complexity) · next: [03 Singly linked list & classic problems](topic.html?c=ds&t=singly-linked-list) · see also [Two Pointers (LeetCode)](topic.html?t=two-pointers)

## Concept
- A **contiguous** block of same-type elements. Address of `a[i]` = `base + i * sizeof(T)` → **O(1)
  random access**.
- Insert/delete in the middle shifts elements → **O(n)**. At the end → O(1).
- **Pros:** random access, cache locality, no per-node pointer overhead.
  **Cons:** costly middle insert/delete, needs one large contiguous block, fixed size unless dynamic.

| Operation | Cost |
|---|---|
| `a[i]` | O(1) |
| search unsorted / sorted | O(n) / O(log n) |
| push/pop back | O(1) amortized |
| insert/erase at `pos` | O(n) |

## Dynamic array (P5–P6)
Grows by allocating 2× capacity, copying, and freeing the old block. Doubling makes
`push_back` **amortized O(1)**: the total copy work over n pushes is `1 + 2 + 4 + … < 2n`.

![Array insert shifts elements; a full array doubles its capacity](images/dsa-02-dynamic-array.svg)


```cpp
#include <iostream>
#include <stdexcept>

class Array {
public:
    explicit Array(int cap = 10) : mpArr(new int[cap]), mCap(cap), mCur(0) {}
    ~Array() { delete[] mpArr; }
    Array(const Array&) = delete;
    Array& operator=(const Array&) = delete;

    void push_back(int val) {
        if (mCur == mCap) expand(2 * mCap);
        mpArr[mCur++] = val;
    }
    void pop_back() { if (mCur > 0) --mCur; }

    void insert(int pos, int val) {
        if (pos < 0 || pos > mCur) throw std::out_of_range("bad pos");
        if (mCur == mCap) expand(2 * mCap);
        for (int i = mCur - 1; i >= pos; --i) mpArr[i + 1] = mpArr[i];
        mpArr[pos] = val;
        ++mCur;
    }
    void erase(int pos) {
        if (pos < 0 || pos >= mCur) throw std::out_of_range("bad pos");
        for (int i = pos + 1; i < mCur; ++i) mpArr[i - 1] = mpArr[i];
        --mCur;
    }
    int find(int val) const {
        for (int i = 0; i < mCur; ++i) if (mpArr[i] == val) return i;
        return -1;
    }
    int size() const { return mCur; }
    void show() const {
        for (int i = 0; i < mCur; ++i) std::cout << mpArr[i] << ' ';
        std::cout << '\n';
    }
private:
    void expand(int newCap) {
        int* p = new int[newCap];
        for (int i = 0; i < mCur; ++i) p[i] = mpArr[i];
        delete[] mpArr;
        mpArr = p;
        mCap = newCap;
    }
    int* mpArr;
    int  mCap;
    int  mCur;
};
```

**Pitfalls:** deleting while iterating forward skips elements; pointers/iterators into the array
are invalidated after `expand` (same as `std::vector`).

## Classic problems (P7–P9) — two pointers

### Reverse an array in place

![Two-pointer reverse and even/odd split](images/dsa-02-two-pointers.svg)

```cpp
#include <utility>
void reverse(int arr[], int n) {
    int l = 0, r = n - 1;
    while (l < r) std::swap(arr[l++], arr[r--]);
}
```

### Move evens left, odds right (or vice versa)
Left pointer stops at an element that belongs on the right, right pointer stops at one that
belongs on the left, then swap. O(n) time, O(1) space.
```cpp
#include <utility>
void evenOddAdjust(int arr[], int n) {           // evens first, odds after
    int l = 0, r = n - 1;
    while (l < r) {
        while (l < r && arr[l] % 2 == 0) ++l;   // find an odd on the left
        while (l < r && arr[r] % 2 != 0) --r;   // find an even on the right
        if (l < r) std::swap(arr[l++], arr[r--]);
    }
}
```

### Remove element (LeetCode 27)
Slow pointer = next write position; fast pointer scans.
```cpp
#include <vector>
int removeElement(std::vector<int>& nums, int val) {
    int k = 0;
    for (int x : nums)
        if (x != val) nums[k++] = x;
    return k;   // new length
}
```

</div>

<div class="lang-zh">

# 02 — 陣列（P4–P9）

← [01 複雜度分析與環境設定](topic.html?c=ds&t=complexity) · 下一篇：[03 單向鏈結串列與經典題](topic.html?c=ds&t=singly-linked-list) · 另見 [Two Pointers (LeetCode)](topic.html?t=two-pointers)

## 概念
- **連續** 的同型別元素區塊。`a[i]` 位址 = `base + i * sizeof(T)` → **O(1) 隨機存取**。
- 中間插入／刪除需要搬移元素 → **O(n)**；尾端操作 → O(1)。
- **優點：** 隨機存取、快取區域性佳、沒有節點指標的額外開銷。
  **缺點：** 中間插入／刪除成本高、需要一大塊連續記憶體、非動態時大小固定。

| 操作 | 成本 |
|---|---|
| `a[i]` | O(1) |
| 未排序／已排序搜尋 | O(n)／O(log n) |
| 尾端 push/pop | 攤銷 O(1) |
| 在 `pos` 插入／刪除 | O(n) |

## 動態陣列（P5–P6）
容量滿時配置 2 倍空間、複製、釋放舊區塊。倍增使 `push_back` 為 **攤銷 O(1)**：
n 次 push 的總複製量為 `1 + 2 + 4 + … < 2n`。

![陣列插入需搬移元素；滿了就把容量加倍](images/dsa-02-dynamic-array.svg)


```cpp
#include <iostream>
#include <stdexcept>

class Array {
public:
    explicit Array(int cap = 10) : mpArr(new int[cap]), mCap(cap), mCur(0) {}
    ~Array() { delete[] mpArr; }
    Array(const Array&) = delete;
    Array& operator=(const Array&) = delete;

    void push_back(int val) {
        if (mCur == mCap) expand(2 * mCap);
        mpArr[mCur++] = val;
    }
    void pop_back() { if (mCur > 0) --mCur; }

    void insert(int pos, int val) {
        if (pos < 0 || pos > mCur) throw std::out_of_range("bad pos");
        if (mCur == mCap) expand(2 * mCap);
        for (int i = mCur - 1; i >= pos; --i) mpArr[i + 1] = mpArr[i];
        mpArr[pos] = val;
        ++mCur;
    }
    void erase(int pos) {
        if (pos < 0 || pos >= mCur) throw std::out_of_range("bad pos");
        for (int i = pos + 1; i < mCur; ++i) mpArr[i - 1] = mpArr[i];
        --mCur;
    }
    int find(int val) const {
        for (int i = 0; i < mCur; ++i) if (mpArr[i] == val) return i;
        return -1;
    }
    int size() const { return mCur; }
    void show() const {
        for (int i = 0; i < mCur; ++i) std::cout << mpArr[i] << ' ';
        std::cout << '\n';
    }
private:
    void expand(int newCap) {
        int* p = new int[newCap];
        for (int i = 0; i < mCur; ++i) p[i] = mpArr[i];
        delete[] mpArr;
        mpArr = p;
        mCap = newCap;
    }
    int* mpArr;   // 堆積上的儲存空間
    int  mCap;    // 容量
    int  mCur;    // 目前元素數
};
```

**易錯點：** 向前走訪時刪除會跳過元素；`expand` 之後原本指向陣列的指標／迭代器全部失效（與 `std::vector` 相同）。

## 經典題（P7–P9）— 雙指標

### 原地反轉陣列

![雙指標反轉與奇偶分離](images/dsa-02-two-pointers.svg)

```cpp
#include <utility>
void reverse(int arr[], int n) {
    int l = 0, r = n - 1;
    while (l < r) std::swap(arr[l++], arr[r--]);
}
```

### 偶數放左、奇數放右
左指標停在應該放右邊的元素，右指標停在應該放左邊的元素，然後交換。O(n) 時間、O(1) 空間。
```cpp
#include <utility>
void evenOddAdjust(int arr[], int n) {           // 偶數在前、奇數在後
    int l = 0, r = n - 1;
    while (l < r) {
        while (l < r && arr[l] % 2 == 0) ++l;   // 左邊找奇數
        while (l < r && arr[r] % 2 != 0) --r;   // 右邊找偶數
        if (l < r) std::swap(arr[l++], arr[r--]);
    }
}
```

### 移除元素（LeetCode 27）
慢指標 = 下一個寫入位置；快指標負責掃描。
```cpp
#include <vector>
int removeElement(std::vector<int>& nums, int val) {
    int k = 0;
    for (int x : nums)
        if (x != val) nums[k++] = x;
    return k;   // 新長度
}
```

</div>
