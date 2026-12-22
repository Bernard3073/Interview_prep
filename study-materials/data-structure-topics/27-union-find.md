---
title: "27 Union-Find"
num: "27"
label_en: "Union-find / disjoint set union"
label_zh: "併查集"
episodes: "supplementary (not in the video course)"
source: "Obsidian: C++ DSA Course/27-union-find.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 27 — Union-find / disjoint set union (supplementary)

← [26 Inverted index & local search engine](topic.html?c=ds&t=inverted-index) · next: [28 Graph basics: representation, BFS, DFS, topological sort, shortest paths](topic.html?c=ds&t=graph-basics) · practice: [Union-Find (LeetCode)](topic.html?t=union-find)

> Not part of the video course. This chapter holds the data-structure theory that used to sit
> in the LeetCode notes, so all of it lives in one place. The problems stay in [Union-Find (LeetCode)](topic.html?t=union-find).

## Idea
Union-find keeps elements `0 … n−1` split into **disjoint sets** and supports two operations:
- `find(x)` returns the **representative** (root) of x's set. Two elements are in the same set
  if and only if they have the same root.
- `unite(a, b)` merges the two sets that contain a and b.

Each set is a **tree of parent pointers**: `parent[x]` points up, and a root points to itself.
Without any tricks the trees can turn into long chains, making `find` O(n).

## Two optimizations
- **Path compression:** while walking up in `find`, re-point nodes closer to the root. *Path
  halving* (`parent[x] = parent[parent[x]]`) is the one-line iterative form. Full compression
  points every node on the path straight at the root.
- **Union by size (or rank):** hang the root of the **smaller** tree under the root of the larger
  one. On its own this keeps the height ≤ log₂ n.
- With **both**, every operation is amortized **O(α(n))**. α is the inverse Ackermann function,
  which is ≤ 4 for any n you will ever see, so in practice it is constant time.

![Path compression flattens a chain; union by size keeps trees shallow](images/dsa-27-union-find.svg)

## Implementation
```cpp
#include <algorithm>
#include <numeric>
#include <tuple>
#include <vector>

class DSU {
public:
    explicit DSU(int n) : parent_(n), size_(n, 1), count_(n) {
        std::iota(parent_.begin(), parent_.end(), 0);   // every element is its own root
    }

    int find(int x) {
        while (parent_[x] != x) {
            parent_[x] = parent_[parent_[x]];          // path halving: skip to grandparent
            x = parent_[x];
        }
        return x;
    }

    bool unite(int a, int b) {                          // false → already in the same set
        int ra = find(a), rb = find(b);
        if (ra == rb) return false;
        if (size_[ra] < size_[rb]) std::swap(ra, rb);   // union by size: small under big
        parent_[rb] = ra;
        size_[ra] += size_[rb];
        --count_;
        return true;
    }

    bool connected(int a, int b) { return find(a) == find(b); }
    int setSize(int x) { return size_[find(x)]; }
    int count() const { return count_; }                // number of disjoint sets

private:
    std::vector<int> parent_, size_;
    int count_;
};
```

## Uses
| Use | How |
|---|---|
| Number of connected components | start with n sets; each successful `unite` does `count--` |
| Cycle in an **undirected** graph | `unite(u, v)` returns false → u and v were already connected → this edge closes a cycle |
| Kruskal's minimum spanning tree | sort edges by weight; keep each edge whose `unite` succeeds |
| Grouping equivalent items | accounts sharing an email, synonyms, pixels of one region |

```cpp
// Kruskal's minimum spanning tree: edges as (weight, u, v)
long long kruskal(int n, std::vector<std::tuple<int, int, int>> edges) {
    std::sort(edges.begin(), edges.end());              // lightest edge first
    DSU dsu(n);
    long long total = 0;
    int used = 0;
    for (auto [w, u, v] : edges) {
        if (dsu.unite(u, v)) {                          // skip edges that would form a cycle
            total += w;
            if (++used == n - 1) break;
        }
    }
    return used == n - 1 ? total : -1;                  // -1 → graph is not connected
}
```
O(E log E) for the sort, plus about O(E·α(V)) for the unions.

**Limits:** union-find can't **split** sets or delete edges. It also only handles undirected
connectivity: reachability in a directed graph needs DFS/BFS (see [28 Graph basics: representation, BFS, DFS, topological sort, shortest paths](topic.html?c=ds&t=graph-basics)).

</div>

<div class="lang-zh">

# 27 — 併查集（補充章節）

← [26 倒排索引與本地搜尋引擎](topic.html?c=ds&t=inverted-index) · 下一篇：[28 圖的基礎：表示法、BFS、DFS、拓撲排序、最短路徑](topic.html?c=ds&t=graph-basics) · 練習：[Union-Find (LeetCode)](topic.html?t=union-find)

> 不屬於影片課程。本章收錄原本放在 LeetCode 筆記中的資料結構理論，讓所有理論集中在同一處。題目仍保留在 [Union-Find (LeetCode)](topic.html?t=union-find)。

## 概念
併查集把元素 `0 … n−1` 分成數個 **互不相交的集合**，支援兩種操作：
- `find(x)` 回傳 x 所在集合的 **代表元**（根）。兩個元素在同一集合，若且唯若它們的根相同。
- `unite(a, b)` 合併 a 與 b 所在的兩個集合。

每個集合是一棵 **父指標樹**：`parent[x]` 指向上層，根指向自己。若不做任何優化，樹可能退化成長鏈，`find` 變成 O(n)。

## 兩種優化
- **路徑壓縮：** `find` 往上走時，把節點改指向更靠近根的位置。*路徑減半*（`parent[x] = parent[parent[x]]`）是一行的迭代寫法；完整壓縮則把路徑上每個節點都直接指向根。
- **按大小（或秩）合併：** 把 **較小** 樹的根掛到較大樹的根底下。單獨使用時，高度 ≤ log₂ n。
- **兩者併用** 時，每次操作均攤 **O(α(n))**。α 是反阿克曼函數，對任何實際的 n 都 ≤ 4，因此實務上可視為常數時間。

![路徑壓縮把長鏈壓平；按大小合併讓樹保持很淺](images/dsa-27-union-find.svg)

## 實作
```cpp
#include <algorithm>
#include <numeric>
#include <tuple>
#include <vector>

class DSU {
public:
    explicit DSU(int n) : parent_(n), size_(n, 1), count_(n) {
        std::iota(parent_.begin(), parent_.end(), 0);   // 每個元素一開始都是自己的根
    }

    int find(int x) {
        while (parent_[x] != x) {
            parent_[x] = parent_[parent_[x]];          // 路徑減半：直接跳到祖父節點
            x = parent_[x];
        }
        return x;
    }

    bool unite(int a, int b) {                          // false → 已在同一集合
        int ra = find(a), rb = find(b);
        if (ra == rb) return false;
        if (size_[ra] < size_[rb]) std::swap(ra, rb);   // 按大小合併：小樹掛到大樹下
        parent_[rb] = ra;
        size_[ra] += size_[rb];
        --count_;
        return true;
    }

    bool connected(int a, int b) { return find(a) == find(b); }
    int setSize(int x) { return size_[find(x)]; }
    int count() const { return count_; }                // 不相交集合的數量

private:
    std::vector<int> parent_, size_;
    int count_;
};
```

## 用途
| 用途 | 作法 |
|---|---|
| 連通分量數 | 一開始有 n 個集合；每次 `unite` 成功就 `count--` |
| **無向** 圖的環 | `unite(u, v)` 回傳 false → u、v 原本就已連通 → 這條邊形成環 |
| Kruskal 最小生成樹 | 邊依權重排序；保留 `unite` 成功的邊 |
| 等價分組 | 共用 email 的帳號、同義詞、同一區域的像素 |

```cpp
// Kruskal 最小生成樹：邊以 (權重, u, v) 表示
long long kruskal(int n, std::vector<std::tuple<int, int, int>> edges) {
    std::sort(edges.begin(), edges.end());              // 由最輕的邊開始
    DSU dsu(n);
    long long total = 0;
    int used = 0;
    for (auto [w, u, v] : edges) {
        if (dsu.unite(u, v)) {                          // 跳過會形成環的邊
            total += w;
            if (++used == n - 1) break;
        }
    }
    return used == n - 1 ? total : -1;                  // -1 → 圖不連通
}
```
排序 O(E log E)，合併約 O(E·α(V))。

**限制：** 併查集無法 **拆分** 集合或刪除邊，而且只處理無向連通性：有向圖的可達性需要 DFS/BFS（見 [28 圖的基礎：表示法、BFS、DFS、拓撲排序、最短路徑](topic.html?c=ds&t=graph-basics)）。

</div>
