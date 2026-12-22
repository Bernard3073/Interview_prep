---
title: "28 Graph Basics"
num: "28"
label_en: "Graph basics: representation, BFS, DFS, topological sort, shortest paths"
label_zh: "圖的基礎：表示法、BFS、DFS、拓撲排序、最短路徑"
episodes: "supplementary (not in the video course)"
source: "Obsidian: C++ DSA Course/28-graph-basics.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 28 — Graph basics: representation, BFS, DFS, topological sort, shortest paths (supplementary)

← [27 Union-find / disjoint set union](topic.html?c=ds&t=union-find) · back to [Course overview & cheat sheets](topic.html?c=ds&t=course-index) · practice: [BFS (LeetCode)](topic.html?t=bfs), [DFS (LeetCode)](topic.html?t=dfs), [Union-Find (LeetCode)](topic.html?t=union-find)

> Not part of the video course. This chapter holds the graph theory that used to sit in the
> LeetCode notes. The patterns and problems stay in [BFS (LeetCode)](topic.html?t=bfs) and [DFS (LeetCode)](topic.html?t=dfs).

## Representation
A graph is V vertices plus E edges. Edges can be directed or undirected, weighted or unweighted.

| | Adjacency matrix | Adjacency list |
|---|---|---|
| Space | O(V²) | O(V + E) |
| "Is u–v an edge?" | O(1) | O(deg u) |
| Loop over u's neighbours | O(V) | O(deg u) |
| Good for | dense graphs, Floyd–Warshall | sparse graphs: almost every interview graph |

A **grid** is an implicit graph: each cell's neighbours are its 4 (or 8) adjacent cells, so you
don't build any adjacency structure.

![A graph, its adjacency list, and BFS distance layers from vertex 0](images/dsa-28-graph.svg)

```cpp
#include <climits>
#include <functional>
#include <queue>
#include <utility>
#include <vector>

using Graph = std::vector<std::vector<int>>;                     // adjacency list
```

## BFS — breadth-first search
Uses a **queue** and visits vertices **layer by layer**. In an **unweighted** graph, the first
time BFS reaches a vertex is along a path with the fewest edges, which is why BFS is *the*
shortest-path tool for unweighted graphs.
- **Mark a vertex visited when you enqueue it**, not when you dequeue it. Otherwise the same
  vertex can be enqueued many times.
- O(V + E) time. Memory is O(width), the largest layer.
- Multi-source BFS: put all sources in the queue at distance 0.
- Binary tree level order is BFS on a tree ([14 Binary tree & BST](topic.html?c=ds&t=bst)).
```cpp
// BFS: fewest edges from src to every vertex (-1 = unreachable)
std::vector<int> bfsDist(const Graph& g, int src) {
    std::vector<int> dist(g.size(), -1);
    std::queue<int> q;
    dist[src] = 0;                                               // mark on ENQUEUE
    q.push(src);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        for (int v : g[u])
            if (dist[v] == -1) { dist[v] = dist[u] + 1; q.push(v); }
    }
    return dist;
}
```

## DFS — depth-first search
Goes as deep as possible, then backs up. It is naturally recursive, or uses an explicit stack.
DFS doesn't give shortest paths. It is the tool for **reachability, connected components, cycle
detection, topological order and enumerating all paths** (backtracking is DFS over a solution
tree, see [18 Backtracking](topic.html?c=ds&t=backtracking)).
- O(V + E) time, O(depth) memory. Very deep graphs or grids can overflow the call stack, so
  switch to an explicit stack.
```cpp
// DFS (recursive): visit everything reachable from u
void dfs(const Graph& g, int u, std::vector<bool>& seen, std::vector<int>& order) {
    seen[u] = true;
    order.push_back(u);                                          // pre-order
    for (int v : g[u])
        if (!seen[v]) dfs(g, v, seen, order);
}

int countComponents(const Graph& g) {                            // undirected graph
    std::vector<bool> seen(g.size(), false);
    std::vector<int> order;
    int c = 0;
    for (int u = 0; u < static_cast<int>(g.size()); ++u)
        if (!seen[u]) { dfs(g, u, seen, order); ++c; }
    return c;
}
```

**BFS vs. DFS in one line:** if you need the *shortest path or fewest steps*, use BFS. If you need
*whether something exists, all of them, or an ordering*, use DFS. Both are O(V + E).

## Topological sort (directed acyclic graphs)
Orders the vertices so that every edge goes from earlier to later: course prerequisites, build
order, task scheduling.
- **Kahn's algorithm (BFS on in-degrees):** repeatedly output a vertex with in-degree 0 and
  remove its edges. If some vertices are never output, the graph has a **cycle**.
- **DFS:** add each vertex to a list after all its descendants are finished (post-order), then
  reverse the list. With 3 colours (unvisited / on the stack / done), reaching a vertex that is
  still *on the stack* is a **back edge**, which means there is a cycle.
```cpp
// Kahn's topological sort on a directed graph; empty result → there is a cycle
std::vector<int> topoSort(const Graph& g) {
    int n = static_cast<int>(g.size());
    std::vector<int> indeg(n, 0), order;
    for (int u = 0; u < n; ++u) for (int v : g[u]) ++indeg[v];
    std::queue<int> q;
    for (int u = 0; u < n; ++u) if (indeg[u] == 0) q.push(u);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        order.push_back(u);
        for (int v : g[u]) if (--indeg[v] == 0) q.push(v);
    }
    if (static_cast<int>(order.size()) != n) order.clear();      // leftover vertices sit on a cycle
    return order;
}
```

## Shortest paths with weights
Edge weights break BFS's guarantee: a path with more edges can still be cheaper.

| Algorithm | Weights | Time |
|---|---|---|
| BFS | all equal | O(V + E) |
| 0-1 BFS (deque: weight 0 → push front, weight 1 → push back) | 0 or 1 | O(V + E) |
| **Dijkstra** (min-heap, [10 Heap, priority queue, heap sort, radix sort](topic.html?c=ds&t=heap-sort-radix)) | non-negative | O((V + E) log V) |
| Bellman–Ford | negative allowed, detects negative cycles | O(V·E) |
| Floyd–Warshall (DP over intermediate vertices) | all pairs | O(V³) |

```cpp
// Dijkstra: non-negative weights, adjacency list of (neighbor, weight)
using WGraph = std::vector<std::vector<std::pair<int, int>>>;

std::vector<long long> dijkstra(const WGraph& g, int src) {
    std::vector<long long> dist(g.size(), LLONG_MAX);
    using Item = std::pair<long long, int>;                      // (distance, vertex)
    std::priority_queue<Item, std::vector<Item>, std::greater<Item>> pq;
    dist[src] = 0;
    pq.push({0, src});
    while (!pq.empty()) {
        auto [d, u] = pq.top(); pq.pop();
        if (d > dist[u]) continue;                               // stale entry, skip
        for (auto [v, w] : g[u])
            if (dist[u] + w < dist[v]) { dist[v] = dist[u] + w; pq.push({dist[v], v}); }
    }
    return dist;
}
```
`std::priority_queue` has no decrease-key, so we push duplicates and skip stale entries when they
are popped.

Undirected connectivity and minimum spanning trees (Kruskal) use [27 Union-find / disjoint set union](topic.html?c=ds&t=union-find).

</div>

<div class="lang-zh">

# 28 — 圖的基礎：表示法、BFS、DFS、拓撲排序、最短路徑（補充章節）

← [27 併查集](topic.html?c=ds&t=union-find) · 回到 [課程總覽與速查表](topic.html?c=ds&t=course-index) · 練習：[BFS (LeetCode)](topic.html?t=bfs)、[DFS (LeetCode)](topic.html?t=dfs)、[Union-Find (LeetCode)](topic.html?t=union-find)

> 不屬於影片課程。本章收錄原本放在 LeetCode 筆記中的圖論理論；解題模式與題目仍保留在 [BFS (LeetCode)](topic.html?t=bfs) 與 [DFS (LeetCode)](topic.html?t=dfs)。

## 表示法
圖由 V 個頂點與 E 條邊組成。邊可以有向或無向、有權重或無權重。

| | 鄰接矩陣 | 鄰接表 |
|---|---|---|
| 空間 | O(V²) | O(V + E) |
| 「u–v 是否有邊？」 | O(1) | O(deg u) |
| 走訪 u 的鄰居 | O(V) | O(deg u) |
| 適用 | 稠密圖、Floyd–Warshall | 稀疏圖：幾乎所有面試題 |

**網格** 是隱式圖：每格的鄰居就是上下左右（或 8 方向）的格子，不需要建立任何鄰接結構。

![一張圖、它的鄰接表，以及從頂點 0 出發的 BFS 距離分層](images/dsa-28-graph.svg)

```cpp
#include <climits>
#include <functional>
#include <queue>
#include <utility>
#include <vector>

using Graph = std::vector<std::vector<int>>;                     // 鄰接表
```

## BFS — 廣度優先搜尋
使用 **佇列**，**一層一層** 拜訪頂點。在 **無權重** 圖中，BFS 第一次抵達某頂點時走的就是邊數最少的路徑，因此 BFS 是無權重圖求最短路徑的 *首選* 工具。
- **入佇列時就標記已拜訪**，而不是出佇列時。否則同一個頂點可能被重複加入很多次。
- 時間 O(V + E)。記憶體 O(寬度)，也就是最大的一層。
- 多源 BFS：把所有起點以距離 0 放入佇列。
- 二元樹的層序走訪就是樹上的 BFS（[14 二元樹與 BST](topic.html?c=ds&t=bst)）。
```cpp
// BFS：從 src 到每個頂點的最少邊數（-1 = 無法抵達）
std::vector<int> bfsDist(const Graph& g, int src) {
    std::vector<int> dist(g.size(), -1);
    std::queue<int> q;
    dist[src] = 0;                                               // 入佇列時標記
    q.push(src);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        for (int v : g[u])
            if (dist[v] == -1) { dist[v] = dist[u] + 1; q.push(v); }
    }
    return dist;
}
```

## DFS — 深度優先搜尋
盡量往深處走，走不下去再退回。天生適合遞迴，也可以用顯式堆疊。DFS 不保證最短路徑，而是用來處理 **可達性、連通分量、環偵測、拓撲順序與列舉所有路徑**（回溯就是在解空間樹上做 DFS，見 [18 回溯法](topic.html?c=ds&t=backtracking)）。
- 時間 O(V + E)，記憶體 O(深度)。很深的圖或網格可能讓呼叫堆疊溢位，這時改用顯式堆疊。
```cpp
// DFS（遞迴）：拜訪從 u 出發可到達的所有頂點
void dfs(const Graph& g, int u, std::vector<bool>& seen, std::vector<int>& order) {
    seen[u] = true;
    order.push_back(u);                                          // 前序
    for (int v : g[u])
        if (!seen[v]) dfs(g, v, seen, order);
}

int countComponents(const Graph& g) {                            // 無向圖
    std::vector<bool> seen(g.size(), false);
    std::vector<int> order;
    int c = 0;
    for (int u = 0; u < static_cast<int>(g.size()); ++u)
        if (!seen[u]) { dfs(g, u, seen, order); ++c; }
    return c;
}
```

**一句話比較 BFS 與 DFS：** 需要 *最短路徑或最少步數* 就用 BFS；需要 *判斷是否存在、全部列舉或排出順序* 就用 DFS。兩者皆為 O(V + E)。

## 拓撲排序（有向無環圖）
把頂點排成一列，使每條邊都從前面指向後面：課程先修、建置順序、工作排程。
- **Kahn 演算法（以入度做 BFS）：** 反覆輸出入度為 0 的頂點並移除它的邊。若有頂點始終無法輸出，代表圖中有 **環**。
- **DFS：** 每個頂點在其所有後代都處理完後才加入清單（後序），最後把清單反轉。使用三色標記（未拜訪／在堆疊上／完成）時，若碰到仍 *在堆疊上* 的頂點，那就是 **回邊**，代表有環。
```cpp
// 有向圖的 Kahn 拓撲排序；回傳空陣列 → 有環
std::vector<int> topoSort(const Graph& g) {
    int n = static_cast<int>(g.size());
    std::vector<int> indeg(n, 0), order;
    for (int u = 0; u < n; ++u) for (int v : g[u]) ++indeg[v];
    std::queue<int> q;
    for (int u = 0; u < n; ++u) if (indeg[u] == 0) q.push(u);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        order.push_back(u);
        for (int v : g[u]) if (--indeg[v] == 0) q.push(v);
    }
    if (static_cast<int>(order.size()) != n) order.clear();      // 剩下的頂點位於環上
    return order;
}
```

## 帶權重的最短路徑
邊有權重時 BFS 的保證就失效了：邊數較多的路徑仍可能比較便宜。

| 演算法 | 權重 | 時間 |
|---|---|---|
| BFS | 全部相同 | O(V + E) |
| 0-1 BFS（deque：權重 0 放前面，權重 1 放後面） | 0 或 1 | O(V + E) |
| **Dijkstra**（小根堆，[10 堆積、優先佇列、堆積排序、基數排序](topic.html?c=ds&t=heap-sort-radix)） | 非負 | O((V + E) log V) |
| Bellman–Ford | 可有負權重，能偵測負環 | O(V·E) |
| Floyd–Warshall（以中繼頂點做 DP） | 所有點對 | O(V³) |

```cpp
// Dijkstra：非負權重，鄰接表元素為 (鄰居, 權重)
using WGraph = std::vector<std::vector<std::pair<int, int>>>;

std::vector<long long> dijkstra(const WGraph& g, int src) {
    std::vector<long long> dist(g.size(), LLONG_MAX);
    using Item = std::pair<long long, int>;                      // (距離, 頂點)
    std::priority_queue<Item, std::vector<Item>, std::greater<Item>> pq;
    dist[src] = 0;
    pq.push({0, src});
    while (!pq.empty()) {
        auto [d, u] = pq.top(); pq.pop();
        if (d > dist[u]) continue;                               // 過期的項目，略過
        for (auto [v, w] : g[u])
            if (dist[u] + w < dist[v]) { dist[v] = dist[u] + w; pq.push({dist[v], v}); }
    }
    return dist;
}
```
`std::priority_queue` 沒有 decrease-key，所以直接推入重複項目，彈出時略過過期的即可。

無向連通性與最小生成樹（Kruskal）使用 [27 併查集](topic.html?c=ds&t=union-find)。

</div>
