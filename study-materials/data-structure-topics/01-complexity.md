---
title: "01 Complexity & Environment"
num: "01"
label_en: "Complexity analysis & environment"
label_zh: "複雜度分析與環境設定"
episodes: "P1–P3"
source: "Obsidian: C++ DSA Course/01-complexity.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 01 — Complexity analysis & environment (P1–P3)

← [Course overview & cheat sheets](topic.html?c=ds&t=course-index) · next: [02 Arrays](topic.html?c=ds&t=array)

## Data structure vs. algorithm
- **Data structure:** how data is organized in memory and the relationships between elements.
  - *Logical structure:* linear (array, list, stack, queue), tree, graph, set.
  - *Physical (storage) structure:* **sequential** (contiguous memory) or **linked** (nodes + pointers).
- **Algorithm:** a finite sequence of steps that solves a problem. Judged by correctness,
  readability, robustness, and **efficiency** (time and space).

## Big-O
Big-O describes how cost **grows** as input size `n` grows, keeping only the dominant term
and dropping constants: `3n² + 10n + 7 → O(n²)`.

| Class | Name | Typical example |
|---|---|---|
| O(1) | constant | array index, hash lookup (avg) |
| O(log n) | logarithmic | binary search, balanced-tree ops |
| O(n) | linear | single loop, linear search |
| O(n log n) | linearithmic | quick/merge/heap sort |
| O(n²) | quadratic | nested loops, bubble sort |
| O(2ⁿ) | exponential | subset enumeration |
| O(n!) | factorial | full permutation |

### Reading complexity from code

![Growth of common complexity classes](images/dsa-01-growth.svg)

```cpp
// O(log n): the loop variable doubles each time
for (int i = 1; i < n; i *= 2) { /* ... */ }

// O(n log n): outer n times, inner log n times
for (int i = 0; i < n; ++i)
    for (int j = 1; j < n; j *= 2) { /* ... */ }

// O(n^2): inner loop depends on outer — n(n-1)/2 iterations is still O(n^2)
for (int i = 0; i < n; ++i)
    for (int j = i + 1; j < n; ++j) { /* ... */ }
```

### Recursion
Cost = (number of calls) × (work per call). Write the recurrence:
- Binary search: `T(n) = T(n/2) + O(1) → O(log n)`
- Merge sort: `T(n) = 2T(n/2) + O(n) → O(n log n)`
- Naive Fibonacci: `T(n) = T(n-1) + T(n-2) + O(1) → O(2ⁿ)`

**Space complexity** counts extra memory, including the **recursion stack** (depth × frame size).

### Best / average / worst / amortized
- Quick sort: average O(n log n), worst O(n²) (already-sorted input with a bad pivot).
- `vector::push_back`: worst O(n) (reallocation), **amortized O(1)**.

## Environment (P3)
Practice LeetCode inside VS Code: install the **LeetCode** extension, sign in, choose C++ as the
default language, and solve/submit from the editor. A local `g++`/`clang++` with `-std=c++17
-g -fsanitize=address,undefined` catches memory errors that the online judge only reports as
"runtime error".

</div>

<div class="lang-zh">

# 01 — 複雜度分析與環境設定（P1–P3）

← [課程總覽與速查表](topic.html?c=ds&t=course-index) · 下一篇：[02 陣列](topic.html?c=ds&t=array)

## 資料結構與演算法
- **資料結構：** 資料在記憶體中的組織方式，以及元素之間的關係。
  - *邏輯結構：* 線性（陣列、串列、堆疊、佇列）、樹、圖、集合。
  - *實體（儲存）結構：* **順序**（連續記憶體）或 **鏈式**（節點 + 指標）。
- **演算法：** 解決問題的有限步驟。評估標準：正確性、可讀性、健壯性與 **效率**（時間與空間）。

## Big-O
Big-O 描述當輸入規模 `n` 增加時成本的 **成長趨勢**，只保留最高次項並省略常數：
`3n² + 10n + 7 → O(n²)`。

| 等級 | 名稱 | 典型例子 |
|---|---|---|
| O(1) | 常數 | 陣列索引、雜湊查找（平均） |
| O(log n) | 對數 | 二分搜尋、平衡樹操作 |
| O(n) | 線性 | 單層迴圈、線性搜尋 |
| O(n log n) | 線性對數 | 快速／合併／堆積排序 |
| O(n²) | 平方 | 雙層迴圈、氣泡排序 |
| O(2ⁿ) | 指數 | 列舉子集合 |
| O(n!) | 階乘 | 全排列 |

### 從程式碼判斷複雜度

![常見複雜度的成長曲線](images/dsa-01-growth.svg)

```cpp
// O(log n)：迴圈變數每次加倍
for (int i = 1; i < n; i *= 2) { /* ... */ }

// O(n log n)：外層 n 次，內層 log n 次
for (int i = 0; i < n; ++i)
    for (int j = 1; j < n; j *= 2) { /* ... */ }

// O(n^2)：內層依賴外層，n(n-1)/2 次仍是 O(n^2)
for (int i = 0; i < n; ++i)
    for (int j = i + 1; j < n; ++j) { /* ... */ }
```

### 遞迴
成本 =（呼叫次數）×（每次呼叫的工作量）。寫出遞迴式：
- 二分搜尋：`T(n) = T(n/2) + O(1) → O(log n)`
- 合併排序：`T(n) = 2T(n/2) + O(n) → O(n log n)`
- 樸素費氏數列：`T(n) = T(n-1) + T(n-2) + O(1) → O(2ⁿ)`

**空間複雜度** 計算額外記憶體，包含 **遞迴堆疊**（深度 × 每層大小）。

### 最佳／平均／最壞／攤銷
- 快速排序：平均 O(n log n)，最壞 O(n²)（已排序輸入配上差的基準點）。
- `vector::push_back`：最壞 O(n)（重新配置），**攤銷 O(1)**。

## 環境設定（P3）
在 VS Code 刷 LeetCode：安裝 **LeetCode** 擴充套件、登入、預設語言選 C++，即可在編輯器內解題提交。
本機用 `g++`/`clang++` 搭配 `-std=c++17 -g -fsanitize=address,undefined`，能抓到線上評測只顯示為
「runtime error」的記憶體錯誤。

</div>
