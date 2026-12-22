---
title: "25 Skip List"
num: "25"
label_en: "Skip list"
label_zh: "跳躍串列"
episodes: "P188–P191"
source: "Obsidian: C++ DSA Course/25-skip-list.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 25 — Skip list (P188–P191)

← [24 Trie (prefix tree)](topic.html?c=ds&t=trie) · next: [26 Inverted index & local search engine](topic.html?c=ds&t=inverted-index)

## Idea (P188)
A sorted linked list is O(n) to search because you can't jump. A **skip list** adds **express
lanes**: level 0 holds every node, level 1 about half of them, level 2 about a quarter, and so on.
Search starts at the top level and moves right while the next key is smaller, then drops down a level.

![Skip-list search for 40: right while smaller, otherwise drop a level](images/dsa-25-skip-list.svg)


```
L3: head ─────────────────────────────▶ 50
L2: head ───────────▶ 20 ─────────────▶ 50
L1: head ────▶ 10 ──▶ 20 ────▶ 35 ────▶ 50 ──▶ 70
L0: head ─▶ 5 ▶ 10 ─▶ 20 ▶ 30 ▶ 35 ▶ 40 ▶ 50 ▶ 70
```
- A new node's level is chosen **at random**: keep flipping a coin with p = 1/2 (cap it at MAX_LEVEL).
- **Expected** O(log n) search/insert/delete and O(n) space (about 2n pointers with p = 1/2).
- Much simpler than a red-black tree, has no rotations, supports ordered iteration and range queries,
  and makes lock-free concurrent versions easier.
- Used in **Redis sorted sets (ZSET)**, LevelDB/RocksDB memtables, and Java's `ConcurrentSkipListMap`.

| | Red-black tree | Skip list |
|---|---|---|
| Guarantee | worst-case O(log n) | expected O(log n) |
| Implementation | complex (rotations) | simple |
| Range scan | in-order walk | walk level 0 |
| Concurrency | hard | easier (local pointer updates) |

## Implementation (P189–P191)
`find` (P189) walks down from the top level. `add` (P190) records, for each level, the last node
before the insertion point (`update[]`), then splices the new node in on levels `0..lvl`.
`remove` (P191) uses the same `update[]` to unlink it on every level it appears on.
```cpp
#include <cstdlib>
#include <iostream>
#include <random>
#include <vector>

class SkipList {
    static constexpr int MAX_LEVEL = 16;
    struct Node {
        int key;
        std::vector<Node*> next;                      // next[i] = successor on level i
        Node(int k, int lvl) : key(k), next(lvl + 1, nullptr) {}
    };
public:
    SkipList() : head_(new Node(0, MAX_LEVEL)), level_(0), rng_(std::random_device{}()) {}
    ~SkipList() {
        Node* p = head_;
        while (p) { Node* n = p->next[0]; delete p; p = n; }
    }
    SkipList(const SkipList&) = delete;
    SkipList& operator=(const SkipList&) = delete;

    bool find(int key) const {                        // P189
        Node* p = head_;
        for (int i = level_; i >= 0; --i)
            while (p->next[i] && p->next[i]->key < key) p = p->next[i];
        p = p->next[0];
        return p && p->key == key;
    }

    bool add(int key) {                               // P190
        std::vector<Node*> update(MAX_LEVEL + 1, head_);
        Node* p = head_;
        for (int i = level_; i >= 0; --i) {
            while (p->next[i] && p->next[i]->key < key) p = p->next[i];
            update[i] = p;                            // last node before key on level i
        }
        if (p->next[0] && p->next[0]->key == key) return false;   // no duplicates

        int lvl = randomLevel();
        if (lvl > level_) level_ = lvl;               // update[] above old level is already head_
        Node* n = new Node(key, lvl);
        for (int i = 0; i <= lvl; ++i) {
            n->next[i] = update[i]->next[i];
            update[i]->next[i] = n;
        }
        return true;
    }

    bool remove(int key) {                            // P191
        std::vector<Node*> update(MAX_LEVEL + 1, head_);
        Node* p = head_;
        for (int i = level_; i >= 0; --i) {
            while (p->next[i] && p->next[i]->key < key) p = p->next[i];
            update[i] = p;
        }
        Node* target = p->next[0];
        if (!target || target->key != key) return false;

        for (int i = 0; i <= level_; ++i) {
            if (update[i]->next[i] != target) break;  // target doesn't reach this level
            update[i]->next[i] = target->next[i];
        }
        delete target;
        while (level_ > 0 && !head_->next[level_]) --level_;   // drop empty top levels
        return true;
    }

    void show() const {
        for (int i = level_; i >= 0; --i) {
            std::cout << "L" << i << ": ";
            for (Node* p = head_->next[i]; p; p = p->next[i]) std::cout << p->key << ' ';
            std::cout << '\n';
        }
    }

private:
    int randomLevel() {                               // P(level ≥ k) = 1/2^k
        int lvl = 0;
        while (lvl < MAX_LEVEL && (rng_() & 1)) ++lvl;
        return lvl;
    }
    Node* head_;
    int level_;                                       // highest level currently in use
    std::mt19937 rng_;
};
```
**Notes**
- `MAX_LEVEL ≈ log₂(expected n)`; 16 is plenty for ~65k elements and 32 covers billions.
- Redis uses p = 1/4 (fewer pointers, slightly longer searches) and stores a **span** per pointer
  so it can compute a node's **rank** in O(log n) (`ZRANK`).

</div>

<div class="lang-zh">

# 25 — 跳躍串列（P188–P191）

← [24 Trie 字典樹（前綴樹）](topic.html?c=ds&t=trie) · 下一篇：[26 倒排索引與本地搜尋引擎](topic.html?c=ds&t=inverted-index)

## 概念（P188）
有序鏈結串列無法跳躍，所以搜尋是 O(n)。**跳躍串列** 加上 **快速車道**：第 0 層包含所有節點，
第 1 層約一半，第 2 層約四分之一，依此類推。搜尋從最高層開始，當下一個鍵較小就往右走，否則往下一層。

![跳躍串列搜尋 40：較小就往右，否則往下一層](images/dsa-25-skip-list.svg)


```
L3: head ─────────────────────────────▶ 50
L2: head ───────────▶ 20 ─────────────▶ 50
L1: head ────▶ 10 ──▶ 20 ────▶ 35 ────▶ 50 ──▶ 70
L0: head ─▶ 5 ▶ 10 ─▶ 20 ▶ 30 ▶ 35 ▶ 40 ▶ 50 ▶ 70
```
- 新節點的層數 **隨機** 決定：以 p = 1/2 持續擲硬幣（上限為 MAX_LEVEL）。
- 搜尋／插入／刪除 **期望** O(log n)，空間 O(n)（p = 1/2 時約 2n 個指標）。
- 比紅黑樹簡單得多、不需要旋轉、支援有序走訪與範圍查詢，也更容易做成無鎖並行版本。
- 應用：**Redis 有序集合（ZSET）**、LevelDB/RocksDB 的 memtable、Java 的 `ConcurrentSkipListMap`。

| | 紅黑樹 | 跳躍串列 |
|---|---|---|
| 保證 | 最壞 O(log n) | 期望 O(log n) |
| 實作 | 複雜（旋轉） | 簡單 |
| 範圍掃描 | 中序走訪 | 走第 0 層 |
| 並行 | 困難 | 較容易（只更新局部指標） |

## 實作（P189–P191）
`find`（P189）從最高層往下走。`add`（P190）記錄每一層中插入點之前的最後一個節點（`update[]`），
再把新節點接到 `0..lvl` 各層。`remove`（P191）用同樣的 `update[]` 在它出現的每一層把它移除。
```cpp
#include <cstdlib>
#include <iostream>
#include <random>
#include <vector>

class SkipList {
    static constexpr int MAX_LEVEL = 16;
    struct Node {
        int key;
        std::vector<Node*> next;                      // next[i] = 第 i 層的後繼
        Node(int k, int lvl) : key(k), next(lvl + 1, nullptr) {}
    };
public:
    SkipList() : head_(new Node(0, MAX_LEVEL)), level_(0), rng_(std::random_device{}()) {}
    ~SkipList() {
        Node* p = head_;
        while (p) { Node* n = p->next[0]; delete p; p = n; }
    }
    SkipList(const SkipList&) = delete;
    SkipList& operator=(const SkipList&) = delete;

    bool find(int key) const {                        // P189
        Node* p = head_;
        for (int i = level_; i >= 0; --i)
            while (p->next[i] && p->next[i]->key < key) p = p->next[i];
        p = p->next[0];
        return p && p->key == key;
    }

    bool add(int key) {                               // P190
        std::vector<Node*> update(MAX_LEVEL + 1, head_);
        Node* p = head_;
        for (int i = level_; i >= 0; --i) {
            while (p->next[i] && p->next[i]->key < key) p = p->next[i];
            update[i] = p;                            // 第 i 層中 key 之前的最後一個節點
        }
        if (p->next[0] && p->next[0]->key == key) return false;   // 不允許重複

        int lvl = randomLevel();
        if (lvl > level_) level_ = lvl;               // 舊層數以上的 update[] 已經是 head_
        Node* n = new Node(key, lvl);
        for (int i = 0; i <= lvl; ++i) {
            n->next[i] = update[i]->next[i];
            update[i]->next[i] = n;
        }
        return true;
    }

    bool remove(int key) {                            // P191
        std::vector<Node*> update(MAX_LEVEL + 1, head_);
        Node* p = head_;
        for (int i = level_; i >= 0; --i) {
            while (p->next[i] && p->next[i]->key < key) p = p->next[i];
            update[i] = p;
        }
        Node* target = p->next[0];
        if (!target || target->key != key) return false;

        for (int i = 0; i <= level_; ++i) {
            if (update[i]->next[i] != target) break;  // target 沒有到達這一層
            update[i]->next[i] = target->next[i];
        }
        delete target;
        while (level_ > 0 && !head_->next[level_]) --level_;   // 移除空的最上層
        return true;
    }

    void show() const {
        for (int i = level_; i >= 0; --i) {
            std::cout << "L" << i << ": ";
            for (Node* p = head_->next[i]; p; p = p->next[i]) std::cout << p->key << ' ';
            std::cout << '\n';
        }
    }

private:
    int randomLevel() {                               // P(level ≥ k) = 1/2^k
        int lvl = 0;
        while (lvl < MAX_LEVEL && (rng_() & 1)) ++lvl;
        return lvl;
    }
    Node* head_;
    int level_;                                       // 目前使用中的最高層
    std::mt19937 rng_;
};
```
**備註**
- `MAX_LEVEL ≈ log₂(預期 n)`；16 對約 6.5 萬個元素綽綽有餘，32 可涵蓋數十億個。
- Redis 使用 p = 1/4（指標較少、搜尋稍長），並為每個指標記錄 **跨度（span）**，因此能在 O(log n) 內算出節點的 **排名**（`ZRANK`）。

</div>
