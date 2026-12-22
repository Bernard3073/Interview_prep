---
title: "17 B-Tree & B+ Tree"
num: "17"
label_en: "B-tree & B+ tree"
label_zh: "B 樹與 B+ 樹"
episodes: "P131–P135"
source: "Obsidian: C++ DSA Course/17-b-tree.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 17 — B-tree & B+ tree (P131–P135)

← [16 Red-black tree](topic.html?c=ds&t=red-black-tree) · next: [18 Backtracking](topic.html?c=ds&t=backtracking)

## Why not a binary tree on disk?
A disk or SSD reads whole **pages** (4–16 KB), and one random read costs far more than thousands of
in-memory comparisons. A balanced binary tree of 10⁹ keys is about 30 levels deep → 30 random I/Os
per lookup. A **multi-way** tree with hundreds of keys per node is only **3–4 levels deep** → 3–4
I/Os, and the top levels usually stay cached in memory.

## B-tree of order m (P131)
- Each node holds up to `m - 1` sorted keys and up to `m` children.
- Every non-root node holds at least `⌈m/2⌉ - 1` keys (nodes are at least half full).
- **All leaves are at the same depth** — the tree grows and shrinks at the **root**.
- Keys **and their data** live in every node, internal nodes included.
- Inside a node, keys are binary-searched; `child[i]` holds keys between `key[i-1]` and `key[i]`.

### Insert (P131)
Insert into the correct **leaf**. If it overflows (m keys):
1. **Split** it into two nodes around the median key.
2. Push the median **up** into the parent.
3. If the parent overflows, split it too. A split of the root creates a new root — the only way
   the height grows.

Example, order 3 (≤ 2 keys/node), insert 1..7:

![B-tree node split and a B+ tree with linked leaves](images/dsa-17-btree.svg)

```
[1 2] → insert 3 → overflow [1 2 3] → split → [2] / ([1] [3])
… insert 7 eventually gives:        [4]
                                 /       \
                              [2]         [6]
                             /   \       /   \
                           [1]   [3]   [5]   [7]
```

### Delete (P132)
1. Deleting from an **internal** node → replace with the predecessor/successor from a leaf, then
   delete that key from the leaf.
2. If a leaf **underflows** (fewer than `⌈m/2⌉ - 1` keys):
   - **Borrow** from a sibling with spare keys: rotate through the parent (parent key comes down,
     sibling key goes up).
   - Otherwise **merge** with a sibling plus the separating parent key. The parent may underflow →
     repeat upward. If the root becomes empty, its only child becomes the new root (height shrinks).

## Disk I/O and search efficiency (P133)
With `m` children per node, height ≈ `log_m n`. With m = 1000, n = 10⁹ gives height ≈ 3.
Node size is chosen to match a page so one node = one I/O. CPU cost per node is `O(log m)`
(binary search), total O(log n) comparisons — but what dominates is the **number of I/Os**, not
the comparisons.

## B+ tree (P134)
The variant used by almost every relational database index (MySQL InnoDB, PostgreSQL, SQLite)
and many file systems.
- **Internal nodes store keys only** (no data), so more keys fit per page → higher fan-out → even
  shorter tree.
- **All data lives in leaves**; every key appears in a leaf (internal keys are copies used as guides).
- **Leaves are linked** in a sorted list → range queries (`BETWEEN`, `ORDER BY`, `> x`) are one
  descent + a sequential scan.
- Every lookup goes all the way to a leaf → **stable, predictable** query cost.

| | B-tree | B+ tree |
|---|---|---|
| Data in internal nodes | ✅ | ❌ (keys only) |
| Fan-out | lower | higher |
| Point lookup | may stop early | always reaches a leaf |
| Range scan | in-order tree walk | follow the leaf chain |
| Typical use | some file systems, MongoDB (WiredTiger) | RDBMS indexes |

**InnoDB detail:** the **clustered index** is a B+ tree on the primary key whose leaves hold the
full rows. **Secondary indexes** store the primary key in their leaves, so a lookup that needs other
columns does a second descent ("back to table"), unless a **covering index** has every needed column.

## "B tree" naming (P135)
"B-tree" and "B tree" are the same structure (the hyphen is not a minus). Related variants:
**B\* tree** keeps nodes ≥ 2/3 full by redistributing to siblings before splitting.
Compare with an **LSM tree** (LevelDB/RocksDB): writes go to memory and are flushed sequentially →
faster writes, slower reads (Bloom filters help, see [12 Big-data dedup, bitmap, Bloom filter, top-k](topic.html?c=ds&t=big-data)).

## Minimal search sketch
```cpp
#include <algorithm>
#include <vector>

struct BNode {
    std::vector<int> keys;          // sorted
    std::vector<BNode*> children;   // empty for a leaf; otherwise keys.size() + 1 entries
    bool leaf() const { return children.empty(); }
};

bool bSearch(const BNode* n, int key) {
    while (n) {
        auto it = std::lower_bound(n->keys.begin(), n->keys.end(), key);
        if (it != n->keys.end() && *it == key) return true;
        if (n->leaf()) return false;
        n = n->children[it - n->keys.begin()];   // descend between neighbors
    }
    return false;
}
```

</div>

<div class="lang-zh">

# 17 — B 樹與 B+ 樹（P131–P135）

← [16 紅黑樹](topic.html?c=ds&t=red-black-tree) · 下一篇：[18 回溯法](topic.html?c=ds&t=backtracking)

## 為什麼磁碟上不用二元樹？
磁碟或 SSD 以 **頁** 為單位讀取（4–16 KB），一次隨機讀取的成本遠高於數千次記憶體比較。
10⁹ 個鍵的平衡二元樹約有 30 層 → 每次查找 30 次隨機 I/O。每個節點存數百個鍵的 **多路** 樹只有 **3–4 層** →
3–4 次 I/O，而且上層通常會常駐記憶體快取。

## m 階 B 樹（P131）
- 每個節點最多 `m - 1` 個有序鍵、最多 `m` 個子節點。
- 每個非根節點至少有 `⌈m/2⌉ - 1` 個鍵（節點至少半滿）。
- **所有葉節點在同一深度**，樹在 **根部** 長高或變矮。
- 每個節點（包含內部節點）都存放鍵 **與資料**。
- 節點內用二分搜尋鍵；`child[i]` 存放介於 `key[i-1]` 與 `key[i]` 之間的鍵。

### 插入（P131）
插入到正確的 **葉節點**。若溢位（m 個鍵）：
1. 以中位數鍵為界 **分裂** 成兩個節點。
2. 把中位數 **上推** 到父節點。
3. 若父節點也溢位就繼續分裂。根分裂時會產生新根，這是高度增加的唯一方式。

例：3 階（每節點 ≤ 2 個鍵），插入 1..7：

![B 樹節點分裂與葉節點相連的 B+ 樹](images/dsa-17-btree.svg)

```
[1 2] → 插入 3 → 溢位 [1 2 3] → 分裂 → [2] / ([1] [3])
… 插入到 7 最終得到：                [4]
                                 /       \
                              [2]         [6]
                             /   \       /   \
                           [1]   [3]   [5]   [7]
```

### 刪除（P132）
1. 從 **內部** 節點刪除 → 用葉節點中的前驅／後繼取代，再從葉節點刪除該鍵。
2. 若葉節點 **下溢**（少於 `⌈m/2⌉ - 1` 個鍵）：
   - 向有多餘鍵的兄弟 **借**：透過父節點旋轉（父鍵下移、兄弟鍵上移）。
   - 否則與兄弟及中間的父鍵 **合併**。父節點可能因此下溢 → 往上重複。若根變空，它唯一的子節點成為新根（高度減少）。

## 磁碟 I/O 與搜尋效率（P133）
每節點有 `m` 個子節點時，高度約 `log_m n`。m = 1000、n = 10⁹ 時高度約 3。
節點大小設定為一頁，因此一個節點 = 一次 I/O。每個節點的 CPU 成本為 `O(log m)`（二分搜尋），總比較次數 O(log n)，
但真正主導成本的是 **I/O 次數**，不是比較次數。

## B+ 樹（P134）
幾乎所有關聯式資料庫索引（MySQL InnoDB、PostgreSQL、SQLite）與許多檔案系統使用的變形。
- **內部節點只存鍵**（不存資料），每頁能放更多鍵 → 扇出更大 → 樹更矮。
- **所有資料都在葉節點**；每個鍵都會出現在葉節點（內部鍵只是引導用的副本）。
- **葉節點串成有序鏈結串列** → 範圍查詢（`BETWEEN`、`ORDER BY`、`> x`）只需一次下降加上循序掃描。
- 每次查找都走到葉節點 → 查詢成本 **穩定、可預測**。

| | B 樹 | B+ 樹 |
|---|---|---|
| 內部節點存資料 | ✅ | ❌（只存鍵） |
| 扇出 | 較低 | 較高 |
| 單點查找 | 可能提早結束 | 一定走到葉節點 |
| 範圍掃描 | 中序走訪樹 | 沿葉節點鏈走 |
| 典型用途 | 部分檔案系統、MongoDB（WiredTiger） | RDBMS 索引 |

**InnoDB 細節：** **聚簇索引** 是以主鍵建立的 B+ 樹，葉節點存放整列資料。**次要索引** 的葉節點存主鍵，
所以需要其他欄位時要再下降一次（「回表」），除非 **覆蓋索引** 已包含所有需要的欄位。

## 「B 樹」的命名（P135）
「B-tree」和「B 樹」是同一種結構（連字號不是減號）。相關變形：**B\* 樹** 在分裂前先把鍵重新分配給兄弟，使節點保持 ≥ 2/3 滿。
與 **LSM 樹**（LevelDB/RocksDB）比較：寫入先進記憶體再循序刷到磁碟 → 寫入較快、讀取較慢（可用布隆過濾器輔助，見 [12 大數據查重、位圖、布隆過濾器、top-k](topic.html?c=ds&t=big-data)）。

## 最小搜尋示意
```cpp
#include <algorithm>
#include <vector>

struct BNode {
    std::vector<int> keys;          // 有序
    std::vector<BNode*> children;   // 葉節點為空；否則有 keys.size() + 1 個
    bool leaf() const { return children.empty(); }
};

bool bSearch(const BNode* n, int key) {
    while (n) {
        auto it = std::lower_bound(n->keys.begin(), n->keys.end(), key);
        if (it != n->keys.end() && *it == key) return true;
        if (n->leaf()) return false;
        n = n->children[it - n->keys.begin()];   // 往兩鍵之間的子樹下降
    }
    return false;
}
```

</div>
