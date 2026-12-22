---
title: "11 Hash Tables"
num: "11"
label_en: "Hash tables"
label_zh: "雜湊表"
episodes: "P69–P78"
source: "Obsidian: C++ DSA Course/11-hash-table.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 11 — Hash tables (P69–P78)

← [10 Heap, priority queue, heap sort, radix sort](topic.html?c=ds&t=heap-sort-radix) · next: [12 Big-data dedup, bitmap, Bloom filter, top-k](topic.html?c=ds&t=big-data)

## Theory (P69–P70)
Map a key to an array index with a **hash function** → average **O(1)** insert, search and delete.
- **Good hash function:** deterministic, fast, spreads keys uniformly. Common choice for ints:
  **division method** `key % tableSize`, with a **prime** table size (fewer patterns collide).
- **Collision:** two keys map to the same bucket. Unavoidable (pigeonhole), so it must be handled.
- **Load factor** `α = size / tableSize`. When α passes a threshold (≈0.75), **rehash**: grow the
  table (next prime ≈ 2×) and reinsert every element, because each index depends on `tableSize`.

| Collision strategy | How | Pros | Cons |
|---|---|---|---|
| **Open addressing — linear probing** | try `i, i+1, i+2, …` | cache friendly, no pointers | clustering; deletes need tombstones |
| Quadratic probing | try `i+1², i+2², …` | less clustering | may miss free slots |
| **Separate chaining** | each bucket holds a linked list | simple deletes, tolerates α > 1 | pointer chasing, extra memory |

## Linear-probing hash table (P71–P74)
Each slot is `UNUSE` (never used), `USING`, or `DEL` (deleted — a **tombstone**).
- **Search** stops at `UNUSE`, but keeps going past `DEL` — the key may sit after a deleted slot.
- **Insert** may reuse the first `DEL`/`UNUSE` slot.

![Linear probing with a DEL tombstone](images/dsa-11-linear-probing.svg)

```cpp
#include <stdexcept>

enum State { UNUSE, USING, DEL };
struct Bucket { int key = 0; State state = UNUSE; };

class LinearHashTable {
public:
    explicit LinearHashTable(int size = 3, double loadFactor = 0.75)
        : loadFactor_(loadFactor), primeIdx_(0) {
        while (primeIdx_ < kPrimeCount - 1 && kPrimes[primeIdx_] < size) ++primeIdx_;
        tableSize_ = kPrimes[primeIdx_];
        table_ = new Bucket[tableSize_];
    }
    ~LinearHashTable() { delete[] table_; }
    LinearHashTable(const LinearHashTable&) = delete;
    LinearHashTable& operator=(const LinearHashTable&) = delete;

    bool insert(int key) {
        if (find(key)) return false;                     // no duplicates
        if ((useBucketNum_ + 1) * 1.0 / tableSize_ > loadFactor_) expand();
        int idx = key % tableSize_;
        if (idx < 0) idx += tableSize_;
        for (int i = idx;; i = (i + 1) % tableSize_) {
            if (table_[i].state != USING) {
                table_[i].key = key;
                table_[i].state = USING;
                ++useBucketNum_;
                return true;
            }
        }
    }
    bool erase(int key) {
        int i = locate(key);
        if (i < 0) return false;
        table_[i].state = DEL;                           // tombstone, do not set UNUSE
        --useBucketNum_;
        return true;
    }
    bool find(int key) const { return locate(key) >= 0; }

private:
    int locate(int key) const {
        int idx = key % tableSize_;
        if (idx < 0) idx += tableSize_;
        int i = idx;
        do {
            if (table_[i].state == UNUSE) return -1;     // never used → key not present
            if (table_[i].state == USING && table_[i].key == key) return i;
            i = (i + 1) % tableSize_;
        } while (i != idx);
        return -1;
    }
    void expand() {
        if (primeIdx_ + 1 >= kPrimeCount) throw std::runtime_error("table too large");
        int newSize = kPrimes[++primeIdx_];
        Bucket* nt = new Bucket[newSize];
        for (int i = 0; i < tableSize_; ++i) {
            if (table_[i].state != USING) continue;      // tombstones are dropped
            int j = table_[i].key % newSize;
            if (j < 0) j += newSize;
            while (nt[j].state == USING) j = (j + 1) % newSize;
            nt[j] = table_[i];
        }
        delete[] table_;
        table_ = nt;
        tableSize_ = newSize;
    }

    static constexpr int kPrimeCount = 10;
    static constexpr int kPrimes[kPrimeCount] = {3, 7, 23, 47, 97, 251, 443, 911, 1471, 42773};
    Bucket* table_;
    int tableSize_;
    int useBucketNum_ = 0;
    double loadFactor_;
    int primeIdx_;
};
```
**Pitfalls:** marking deleted slots `UNUSE` breaks later searches; a full probe loop must stop
after one lap; negative keys need the `idx < 0` fix.

## Chained hash table (P75–P77)

![Separate chaining: each bucket is a linked list](images/dsa-11-chaining.svg)

```cpp
#include <algorithm>
#include <list>
#include <vector>

class ChainHashTable {
public:
    explicit ChainHashTable(int size = 7, double loadFactor = 0.75)
        : table_(size), loadFactor_(loadFactor) {}

    void insert(int key) {
        if ((used_ + 1) * 1.0 / table_.size() > loadFactor_) expand();
        auto& bucket = table_[index(key, table_.size())];
        if (bucket.empty()) ++used_;
        if (std::find(bucket.begin(), bucket.end(), key) == bucket.end())
            bucket.push_front(key);
    }
    void erase(int key) {
        auto& bucket = table_[index(key, table_.size())];
        auto it = std::find(bucket.begin(), bucket.end(), key);
        if (it != bucket.end()) {
            bucket.erase(it);
            if (bucket.empty()) --used_;
        }
    }
    bool find(int key) const {
        const auto& bucket = table_[index(key, table_.size())];
        return std::find(bucket.begin(), bucket.end(), key) != bucket.end();
    }
private:
    static size_t index(int key, size_t n) {
        long long k = key % static_cast<long long>(n);
        return static_cast<size_t>(k < 0 ? k + static_cast<long long>(n) : k);
    }
    void expand() {
        std::vector<std::list<int>> nt(table_.size() * 2 + 1);
        used_ = 0;
        for (auto& bucket : table_)
            for (int key : bucket) {
                auto& b = nt[index(key, nt.size())];
                if (b.empty()) ++used_;
                b.push_front(key);
            }
        table_.swap(nt);
    }
    std::vector<std::list<int>> table_;
    int used_ = 0;                  // non-empty buckets
    double loadFactor_;
};
```
**Long chains:** if one bucket gets very long, search degrades to O(n). Java's `HashMap` turns a
chain into a red-black tree once it passes 8 nodes (O(log n)).

## Summary (P78)
- Average O(1), worst O(n) (all keys in one bucket — bad hash or adversarial input).
- **Unordered**: no ordered traversal or range queries → use `std::map` (red-black tree) for those.
- `std::unordered_map`/`unordered_set` use **separate chaining** with `max_load_factor() == 1.0`
  by default. Call `reserve(n)` up front to avoid repeated rehashing.
- Custom key type needs a `std::hash` specialization (or a functor) and `operator==`.

</div>

<div class="lang-zh">

# 11 — 雜湊表（P69–P78）

← [10 堆積、優先佇列、堆積排序、基數排序](topic.html?c=ds&t=heap-sort-radix) · 下一篇：[12 大數據查重、位圖、布隆過濾器、top-k](topic.html?c=ds&t=big-data)

## 理論（P69–P70）
用 **雜湊函式** 把鍵對應到陣列索引 → 插入、搜尋、刪除平均 **O(1)**。
- **好的雜湊函式：** 決定性、快速、讓鍵分布均勻。整數常用 **除法取餘** `key % tableSize`，表長取 **質數**（較少規律性衝突）。
- **衝突：** 兩個鍵對應到同一個桶。由鴿籠原理可知無法避免，必須處理。
- **負載因子** `α = size / tableSize`。α 超過門檻（約 0.75）時要 **rehash**：擴大表格（約 2 倍的下一個質數）
  並重新插入所有元素，因為每個索引都依賴 `tableSize`。

| 衝突處理 | 做法 | 優點 | 缺點 |
|---|---|---|---|
| **開放定址 — 線性探測** | 依序試 `i, i+1, i+2, …` | 快取友善、無指標 | 叢集現象；刪除需要墓碑標記 |
| 二次探測 | 試 `i+1², i+2², …` | 叢集較少 | 可能找不到空位 |
| **鏈地址法** | 每個桶是一條鏈結串列 | 刪除簡單、可容忍 α > 1 | 指標追蹤、記憶體較多 |

## 線性探測雜湊表（P71–P74）
每個槽位狀態為 `UNUSE`（從未使用）、`USING`（使用中）或 `DEL`（已刪除，**墓碑**）。
- **搜尋** 遇到 `UNUSE` 才停，遇到 `DEL` 要繼續往下找，因為鍵可能在被刪除槽位的後面。
- **插入** 可以重用第一個 `DEL`／`UNUSE` 槽位。

![線性探測與 DEL 墓碑標記](images/dsa-11-linear-probing.svg)

```cpp
#include <stdexcept>

enum State { UNUSE, USING, DEL };
struct Bucket { int key = 0; State state = UNUSE; };

class LinearHashTable {
public:
    explicit LinearHashTable(int size = 3, double loadFactor = 0.75)
        : loadFactor_(loadFactor), primeIdx_(0) {
        while (primeIdx_ < kPrimeCount - 1 && kPrimes[primeIdx_] < size) ++primeIdx_;
        tableSize_ = kPrimes[primeIdx_];
        table_ = new Bucket[tableSize_];
    }
    ~LinearHashTable() { delete[] table_; }
    LinearHashTable(const LinearHashTable&) = delete;
    LinearHashTable& operator=(const LinearHashTable&) = delete;

    bool insert(int key) {
        if (find(key)) return false;                     // 不允許重複
        if ((useBucketNum_ + 1) * 1.0 / tableSize_ > loadFactor_) expand();
        int idx = key % tableSize_;
        if (idx < 0) idx += tableSize_;
        for (int i = idx;; i = (i + 1) % tableSize_) {
            if (table_[i].state != USING) {
                table_[i].key = key;
                table_[i].state = USING;
                ++useBucketNum_;
                return true;
            }
        }
    }
    bool erase(int key) {
        int i = locate(key);
        if (i < 0) return false;
        table_[i].state = DEL;                           // 墓碑，不能設成 UNUSE
        --useBucketNum_;
        return true;
    }
    bool find(int key) const { return locate(key) >= 0; }

private:
    int locate(int key) const {
        int idx = key % tableSize_;
        if (idx < 0) idx += tableSize_;
        int i = idx;
        do {
            if (table_[i].state == UNUSE) return -1;     // 從未使用 → 鍵不存在
            if (table_[i].state == USING && table_[i].key == key) return i;
            i = (i + 1) % tableSize_;
        } while (i != idx);
        return -1;
    }
    void expand() {
        if (primeIdx_ + 1 >= kPrimeCount) throw std::runtime_error("table too large");
        int newSize = kPrimes[++primeIdx_];
        Bucket* nt = new Bucket[newSize];
        for (int i = 0; i < tableSize_; ++i) {
            if (table_[i].state != USING) continue;      // 墓碑直接丟棄
            int j = table_[i].key % newSize;
            if (j < 0) j += newSize;
            while (nt[j].state == USING) j = (j + 1) % newSize;
            nt[j] = table_[i];
        }
        delete[] table_;
        table_ = nt;
        tableSize_ = newSize;
    }

    static constexpr int kPrimeCount = 10;
    static constexpr int kPrimes[kPrimeCount] = {3, 7, 23, 47, 97, 251, 443, 911, 1471, 42773};
    Bucket* table_;
    int tableSize_;
    int useBucketNum_ = 0;
    double loadFactor_;
    int primeIdx_;
};
```
**易錯點：** 把刪除的槽位設成 `UNUSE` 會讓之後的搜尋出錯；完整探測一圈後必須停止；負數鍵需要 `idx < 0` 修正。

## 鏈式雜湊表（P75–P77）

![鏈地址法：每個桶是一條鏈結串列](images/dsa-11-chaining.svg)

```cpp
#include <algorithm>
#include <list>
#include <vector>

class ChainHashTable {
public:
    explicit ChainHashTable(int size = 7, double loadFactor = 0.75)
        : table_(size), loadFactor_(loadFactor) {}

    void insert(int key) {
        if ((used_ + 1) * 1.0 / table_.size() > loadFactor_) expand();
        auto& bucket = table_[index(key, table_.size())];
        if (bucket.empty()) ++used_;
        if (std::find(bucket.begin(), bucket.end(), key) == bucket.end())
            bucket.push_front(key);
    }
    void erase(int key) {
        auto& bucket = table_[index(key, table_.size())];
        auto it = std::find(bucket.begin(), bucket.end(), key);
        if (it != bucket.end()) {
            bucket.erase(it);
            if (bucket.empty()) --used_;
        }
    }
    bool find(int key) const {
        const auto& bucket = table_[index(key, table_.size())];
        return std::find(bucket.begin(), bucket.end(), key) != bucket.end();
    }
private:
    static size_t index(int key, size_t n) {
        long long k = key % static_cast<long long>(n);
        return static_cast<size_t>(k < 0 ? k + static_cast<long long>(n) : k);
    }
    void expand() {
        std::vector<std::list<int>> nt(table_.size() * 2 + 1);
        used_ = 0;
        for (auto& bucket : table_)
            for (int key : bucket) {
                auto& b = nt[index(key, nt.size())];
                if (b.empty()) ++used_;
                b.push_front(key);
            }
        table_.swap(nt);
    }
    std::vector<std::list<int>> table_;
    int used_ = 0;                  // 非空的桶數
    double loadFactor_;
};
```
**鏈太長：** 若某個桶變得很長，搜尋會退化成 O(n)。Java 的 `HashMap` 在鏈超過 8 個節點時會轉成紅黑樹（O(log n)）。

## 總結（P78）
- 平均 O(1)，最壞 O(n)（所有鍵落在同一個桶 — 雜湊函式差或惡意輸入）。
- **無序**：無法有序走訪或做範圍查詢 → 需要時用 `std::map`（紅黑樹）。
- `std::unordered_map`／`unordered_set` 使用 **鏈地址法**，預設 `max_load_factor() == 1.0`。
  事先呼叫 `reserve(n)` 可避免反覆 rehash。
- 自訂鍵型別需要特化 `std::hash`（或提供仿函式）以及 `operator==`。

</div>
