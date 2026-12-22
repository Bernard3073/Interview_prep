---
title: "C++ DSA Course Index"
num: "★"
label_en: "Course overview & cheat sheets"
label_zh: "課程總覽與速查表"
source: "Obsidian: C++ DSA Course/C++ DSA Course - Index.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# C++ Data Structures & Algorithms — Course Notes

Study notes that follow the chapter order of the Bilibili playlist
[C++全套数据结构算法-进阶高级开发](https://www.bilibili.com/video/BV1FT421k7LL/) (198 episodes).
The notes are my own write-ups of each topic (concepts, complexity, C++ code, pitfalls), not
transcripts of the videos.

| # | Note | Episodes |
|---|---|---|
| 01 | [Complexity & environment](topic.html?c=ds&t=complexity) | P1–P3 |
| 02 | [Arrays](topic.html?c=ds&t=array) | P4–P9 |
| 03 | [Singly linked list & classic problems](topic.html?c=ds&t=singly-linked-list) | P10–P23 |
| 04 | [Circular / doubly linked lists, Josephus](topic.html?c=ds&t=circular-doubly-list) | P24–P29 |
| 05 | [Stack & expression problems](topic.html?c=ds&t=stack) | P30–P36 |
| 06 | [Queue, two-stack queue, two-queue stack](topic.html?c=ds&t=queue) | P37–P41 |
| 07 | [Binary search & recursion](topic.html?c=ds&t=binary-search) | P42–P45 |
| 08 | [Bubble / selection / insertion / shell sort](topic.html?c=ds&t=basic-sorts) | P46–P54 |
| 09 | [Quick sort & merge sort](topic.html?c=ds&t=quick-merge-sort) | P55–P59 |
| 10 | [Heap, priority queue, heap sort, radix sort](topic.html?c=ds&t=heap-sort-radix) | P60–P68 |
| 11 | [Hash tables](topic.html?c=ds&t=hash-table) | P69–P78 |
| 12 | [Big-data dedup, bitmap, Bloom filter, top-k](topic.html?c=ds&t=big-data) | P79–P89 |
| 13 | [Consistent hashing & MD5](topic.html?c=ds&t=consistent-hashing) | P90–P94 |
| 14 | [Binary tree & BST](topic.html?c=ds&t=bst) | P95–P118 |
| 15 | [AVL tree](topic.html?c=ds&t=avl-tree) | P119–P122 |
| 16 | [Red-black tree](topic.html?c=ds&t=red-black-tree) | P123–P130 |
| 17 | [B-tree & B+ tree](topic.html?c=ds&t=b-tree) | P131–P135 |
| 18 | [Backtracking](topic.html?c=ds&t=backtracking) | P136–P145 |
| 19 | [Divide and conquer](topic.html?c=ds&t=divide-and-conquer) | P146–P152 |
| 20 | [Dynamic programming](topic.html?c=ds&t=dynamic-programming) | P153–P165 |
| 21 | [Greedy](topic.html?c=ds&t=greedy) | P166–P169 |
| 22 | [Branch and bound](topic.html?c=ds&t=branch-and-bound) | P170–P175 |
| 23 | [BF & KMP string matching](topic.html?c=ds&t=string-matching) | P176–P181 |
| 24 | [Trie](topic.html?c=ds&t=trie) | P182–P187 |
| 25 | [Skip list](topic.html?c=ds&t=skip-list) | P188–P191 |
| 26 | [Inverted index & local search engine](topic.html?c=ds&t=inverted-index) | P192–P198 |
| 27 | [Union-find (DSU)](topic.html?c=ds&t=union-find) | supplementary |
| 28 | [Graph basics: BFS, DFS, topological sort, Dijkstra](topic.html?c=ds&t=graph-basics) | supplementary |

Chapters 27–28 aren't in the video course. They hold the theory the LeetCode notes need, so every
data structure and algorithm is explained in one place.

**How the two folders split the work**
- **C++ DSA Course (this folder):** how each structure and algorithm works: concepts, internals,
  complexity, diagrams and reference C++ implementations.
- **[LeetCode](lecture.html?week=2):** when to use each pattern, templates, and interview problems with
  Python + C++ solutions. Each LeetCode note opens with a 📘 link back to the chapters here.
- A problem is solved in only one place. If a lecture covers a LeetCode problem that already has a
  full solution in the LeetCode notes, the chapter links to it instead of repeating the code.

**Related notes in this vault:** [LeetCode patterns](lecture.html?week=2), std::priority_queue.

## Complexity cheat sheet

| Structure / algorithm | Search | Insert | Delete | Notes |
|---|---|---|---|---|
| Array | O(n) / O(1) by index | O(n) (O(1) at end) | O(n) | contiguous, cache-friendly |
| Linked list | O(n) | O(1) at known node | O(1) at known node | no random access |
| Stack / queue | — | O(1) | O(1) | LIFO / FIFO |
| Hash table | O(1) avg | O(1) avg | O(1) avg | O(n) worst |
| BST | O(h) | O(h) | O(h) | h = n when skewed |
| AVL / red-black | O(log n) | O(log n) | O(log n) | balanced |
| Heap | O(n) | O(log n) | O(log n) top | O(1) peek |
| Skip list | O(log n) exp. | O(log n) exp. | O(log n) exp. | randomized |
| Trie | O(L) | O(L) | O(L) | L = key length |

| Sort | Best | Average | Worst | Space | Stable |
|---|---|---|---|---|---|
| Bubble | O(n) | O(n²) | O(n²) | O(1) | ✅ |
| Selection | O(n²) | O(n²) | O(n²) | O(1) | ❌ |
| Insertion | O(n) | O(n²) | O(n²) | O(1) | ✅ |
| Shell | O(n) | ~O(n^1.3) | O(n²) | O(1) | ❌ |
| Quick | O(n log n) | O(n log n) | O(n²) | O(log n) | ❌ |
| Merge | O(n log n) | O(n log n) | O(n log n) | O(n) | ✅ |
| Heap | O(n log n) | O(n log n) | O(n log n) | O(1) | ❌ |
| Radix | O(d·n) | O(d·n) | O(d·n) | O(n) | ✅ |

</div>

<div class="lang-zh">

# C++ 資料結構與演算法 — 課程筆記

依照 Bilibili 課程
[C++全套数据结构算法-进阶高级开发](https://www.bilibili.com/video/BV1FT421k7LL/)（共 198 集）的章節順序整理的學習筆記。
內容是我自己對每個主題的整理（概念、複雜度、C++ 程式碼、易錯點），不是影片逐字稿。

| # | 筆記 | 集數 |
|---|---|---|
| 01 | [複雜度與環境](topic.html?c=ds&t=complexity) | P1–P3 |
| 02 | [陣列](topic.html?c=ds&t=array) | P4–P9 |
| 03 | [單向鏈結串列與經典題](topic.html?c=ds&t=singly-linked-list) | P10–P23 |
| 04 | [循環／雙向鏈結串列、約瑟夫環](topic.html?c=ds&t=circular-doubly-list) | P24–P29 |
| 05 | [堆疊與運算式問題](topic.html?c=ds&t=stack) | P30–P36 |
| 06 | [佇列、兩個堆疊實作佇列、兩個佇列實作堆疊](topic.html?c=ds&t=queue) | P37–P41 |
| 07 | [二分搜尋與遞迴](topic.html?c=ds&t=binary-search) | P42–P45 |
| 08 | [氣泡／選擇／插入／希爾排序](topic.html?c=ds&t=basic-sorts) | P46–P54 |
| 09 | [快速排序與合併排序](topic.html?c=ds&t=quick-merge-sort) | P55–P59 |
| 10 | [堆積、優先佇列、堆積排序、基數排序](topic.html?c=ds&t=heap-sort-radix) | P60–P68 |
| 11 | [雜湊表](topic.html?c=ds&t=hash-table) | P69–P78 |
| 12 | [大數據查重、位圖、布隆過濾器、top-k](topic.html?c=ds&t=big-data) | P79–P89 |
| 13 | [一致性雜湊與 MD5](topic.html?c=ds&t=consistent-hashing) | P90–P94 |
| 14 | [二元樹與 BST](topic.html?c=ds&t=bst) | P95–P118 |
| 15 | [AVL 樹](topic.html?c=ds&t=avl-tree) | P119–P122 |
| 16 | [紅黑樹](topic.html?c=ds&t=red-black-tree) | P123–P130 |
| 17 | [B 樹與 B+ 樹](topic.html?c=ds&t=b-tree) | P131–P135 |
| 18 | [回溯法](topic.html?c=ds&t=backtracking) | P136–P145 |
| 19 | [分治法](topic.html?c=ds&t=divide-and-conquer) | P146–P152 |
| 20 | [動態規劃](topic.html?c=ds&t=dynamic-programming) | P153–P165 |
| 21 | [貪婪法](topic.html?c=ds&t=greedy) | P166–P169 |
| 22 | [分支限界法](topic.html?c=ds&t=branch-and-bound) | P170–P175 |
| 23 | [BF 與 KMP 字串比對](topic.html?c=ds&t=string-matching) | P176–P181 |
| 24 | [Trie 字典樹](topic.html?c=ds&t=trie) | P182–P187 |
| 25 | [跳躍串列](topic.html?c=ds&t=skip-list) | P188–P191 |
| 26 | [倒排索引與本地搜尋引擎](topic.html?c=ds&t=inverted-index) | P192–P198 |
| 27 | [併查集（DSU）](topic.html?c=ds&t=union-find) | 補充 |
| 28 | [圖的基礎：BFS、DFS、拓撲排序、Dijkstra](topic.html?c=ds&t=graph-basics) | 補充 |

第 27–28 章不在影片課程中，收錄 LeetCode 筆記需要的理論，讓所有資料結構與演算法都集中在同一處說明。

**兩個資料夾的分工**
- **C++ DSA Course（本資料夾）：** 每種資料結構與演算法的運作原理：概念、內部機制、複雜度、圖解與 C++ 參考實作。
- **[LeetCode](lecture.html?week=2)：** 何時使用哪種解題模式、範本，以及附 Python + C++ 解法的面試題。每篇 LeetCode 筆記開頭都有 📘 連結回到這裡的章節。
- 每道題只在一處提供解法。若某堂課講到的 LeetCode 題目在 LeetCode 筆記中已有完整解法，章節會改為連結過去，不再重複程式碼。

**本筆記庫相關筆記：** [LeetCode 解題模式](lecture.html?week=2)、std::priority_queue。

## 複雜度速查表

| 結構／演算法 | 搜尋 | 插入 | 刪除 | 備註 |
|---|---|---|---|---|
| 陣列 | O(n)／索引 O(1) | O(n)（尾端 O(1)） | O(n) | 連續記憶體、快取友善 |
| 鏈結串列 | O(n) | 已知節點 O(1) | 已知節點 O(1) | 無法隨機存取 |
| 堆疊／佇列 | — | O(1) | O(1) | LIFO／FIFO |
| 雜湊表 | 平均 O(1) | 平均 O(1) | 平均 O(1) | 最壞 O(n) |
| BST | O(h) | O(h) | O(h) | 退化時 h = n |
| AVL／紅黑樹 | O(log n) | O(log n) | O(log n) | 平衡 |
| 堆積 | O(n) | O(log n) | 取頂 O(log n) | 查看頂端 O(1) |
| 跳躍串列 | 期望 O(log n) | 期望 O(log n) | 期望 O(log n) | 隨機化 |
| Trie | O(L) | O(L) | O(L) | L = 字串長度 |

| 排序 | 最佳 | 平均 | 最壞 | 空間 | 穩定 |
|---|---|---|---|---|---|
| 氣泡 | O(n) | O(n²) | O(n²) | O(1) | ✅ |
| 選擇 | O(n²) | O(n²) | O(n²) | O(1) | ❌ |
| 插入 | O(n) | O(n²) | O(n²) | O(1) | ✅ |
| 希爾 | O(n) | 約 O(n^1.3) | O(n²) | O(1) | ❌ |
| 快速 | O(n log n) | O(n log n) | O(n²) | O(log n) | ❌ |
| 合併 | O(n log n) | O(n log n) | O(n log n) | O(n) | ✅ |
| 堆積 | O(n log n) | O(n log n) | O(n log n) | O(1) | ❌ |
| 基數 | O(d·n) | O(d·n) | O(d·n) | O(n) | ✅ |

</div>
