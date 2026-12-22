---
title: "12 Big-Data Dedup, Bitmap, Bloom Filter, Top-K"
num: "12"
label_en: "Big-data dedup, bitmap, Bloom filter, top-k"
label_zh: "大數據查重、位圖、布隆過濾器、top-k"
episodes: "P79–P89"
source: "Obsidian: C++ DSA Course/12-big-data.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 12 — Big-data dedup, bitmap, Bloom filter, top-k (P79–P89)

← [11 Hash tables](topic.html?c=ds&t=hash-table) · next: [13 Consistent hashing & MD5](topic.html?c=ds&t=consistent-hashing) · see also [Heap / Top-K (LeetCode)](topic.html?t=heap)

## Dedup with a hash table (P79–P80)
"Find duplicates / the first repeated item / count each item" → `unordered_set` or
`unordered_map<T, int>` in O(n).
```cpp
#include <unordered_map>
#include <unordered_set>
#include <vector>

int firstDuplicate(const std::vector<int>& v) {
    std::unordered_set<int> seen;
    for (int x : v) if (!seen.insert(x).second) return x;
    return -1;
}

std::unordered_map<int, int> countAll(const std::vector<int>& v) {
    std::unordered_map<int, int> cnt;
    for (int x : v) ++cnt[x];
    return cnt;
}
```
**Too big for memory?** (e.g. 5 billion ints, 400 MB RAM) → **divide and conquer by hash**:
stream the data and write each item to small file `hash(x) % k`. Equal items always land in the
same file, so each file can be deduplicated independently in memory.
Two huge files A and B, find common items: split both with the same hash, then compare
`A_i` with `B_i` only.

## Bitmap (P81–P82)
One **bit** per possible value: bit `x` = 1 means "x seen". For values in `[0, max]` this takes
`max / 8` bytes: all 32-bit ints fit in 512 MB, 100 million numbers up to 10⁸ in about 12 MB.

![Bitmap indexing and a Bloom filter with 3 hashes](images/dsa-12-bitmap-bloom.svg)

```cpp
#include <cstdint>
#include <vector>

class Bitmap {
public:
    explicit Bitmap(uint32_t maxVal) : bits_(maxVal / 32 + 1, 0) {}
    void set(uint32_t x)        { bits_[x / 32] |=  (1u << (x % 32)); }
    void reset(uint32_t x)      { bits_[x / 32] &= ~(1u << (x % 32)); }
    bool test(uint32_t x) const { return bits_[x / 32] &   (1u << (x % 32)); }
private:
    std::vector<uint32_t> bits_;
};
```
- Exact, O(1), tiny if the value range is **dense**; wasteful if values are sparse but huge
  (e.g. 10 numbers up to 2³²).
- Bitmaps also sort distinct integers in O(range): set all bits, then scan.
- STL: `std::bitset<N>` (size fixed at compile time), `std::vector<bool>`.

## Bloom filter (P83–P85)
A bit array of size `m` plus `k` independent hash functions.
- **add(x):** set bits `h₁(x) … h_k(x)`.
- **query(x):** if **any** of those bits is 0 → **definitely absent**; if all are 1 → **probably present**.
- **No false negatives; some false positives.** **Cannot delete** (clearing a bit might remove
  other keys; counting Bloom filters fix this with counters).
- False-positive rate ≈ `(1 - e^(-kn/m))^k`. Best `k = (m/n)·ln 2`. Around 10 bits per element
  with k ≈ 7 gives ~1% false positives.

Uses: URL blacklists, "is this username taken?", **cache-penetration protection** (check before
hitting the DB), LSM-tree SSTable lookups (LevelDB/RocksDB), web crawler visited-set.
```cpp
#include <cstdint>
#include <string>
#include <vector>

class BloomFilter {
public:
    explicit BloomFilter(size_t bits = 1 << 20, int k = 3) : bits_(bits, false), k_(k) {}
    void add(const std::string& s) {
        for (int i = 0; i < k_; ++i) bits_[hash(s, i) % bits_.size()] = true;
    }
    bool mightContain(const std::string& s) const {
        for (int i = 0; i < k_; ++i)
            if (!bits_[hash(s, i) % bits_.size()]) return false;   // definitely not present
        return true;                                                // probably present
    }
private:
    static uint64_t hash(const std::string& s, int seed) {        // FNV-1a with a seed
        uint64_t h = 1469598103934665603ULL ^ (static_cast<uint64_t>(seed) * 0x9E3779B97F4A7C15ULL);
        for (unsigned char c : s) { h ^= c; h *= 1099511628211ULL; }
        return h;
    }
    std::vector<bool> bits_;
    int k_;
};
```
In production use double hashing `h_i = h1 + i·h2` instead of k separate functions.

## Top-k with a heap (P86–P87)
- **k largest** → keep a **min-heap** of size k. For each new value larger than the heap top,
  pop the top and push the value. The heap ends up holding the k largest.
- **k smallest** → keep a **max-heap** of size k.
- O(n log k) time, O(k) memory. Works on a **stream**, so the data never needs to fit in memory.

![Top-k largest with a size-k min-heap](images/dsa-12-topk-heap.svg)

```cpp
#include <functional>
#include <queue>
#include <vector>

std::vector<int> topKLargest(const std::vector<int>& v, int k) {
    std::priority_queue<int, std::vector<int>, std::greater<int>> minHeap;
    for (int x : v) {
        if (static_cast<int>(minHeap.size()) < k) minHeap.push(x);
        else if (x > minHeap.top()) { minHeap.pop(); minHeap.push(x); }
    }
    std::vector<int> res;
    while (!minHeap.empty()) { res.push_back(minHeap.top()); minHeap.pop(); }
    return res;                          // ascending
}
```
**Top-k most frequent:** count with `unordered_map`, then run the same heap over `(count, key)`
pairs. For data too big for memory, first split it by hash into small files, take the top-k of
each file, then merge those results.

## Top-k with quick-sort partition (P88–P89) — quickselect
After one partition the pivot sits at its final index `p`. If `p == k-1`, everything left of it
is the answer; otherwise recurse into **one** side only.
`T(n) = T(n/2) + O(n)` → **O(n) average**, O(n²) worst (randomize the pivot). Needs all the data
in memory and **reorders** the array.
```cpp
#include <utility>
#include <vector>

static int partitionDesc(std::vector<int>& a, int l, int r) {       // larger values first
    int pivot = a[l];
    while (l < r) {
        while (l < r && a[r] <= pivot) --r;
        if (l < r) a[l++] = a[r];
        while (l < r && a[l] >= pivot) ++l;
        if (l < r) a[r--] = a[l];
    }
    a[l] = pivot;
    return l;
}

// after the call, a[0..k-1] are the k largest (unordered)
void selectTopK(std::vector<int>& a, int k) {
    int l = 0, r = static_cast<int>(a.size()) - 1;
    if (k <= 0 || k > r + 1) return;
    while (l <= r) {
        int p = partitionDesc(a, l, r);
        if (p == k - 1) return;
        if (p < k - 1) l = p + 1;
        else           r = p - 1;
    }
}
```
STL equivalent: `std::nth_element(a.begin(), a.begin() + k - 1, a.end(), std::greater<>())`.

| Method | Time | Memory | Streams? |
|---|---|---|---|
| Sort | O(n log n) | O(n) | no |
| Heap of size k | O(n log k) | O(k) | ✅ |
| Quickselect | O(n) avg | O(n) | no |

</div>

<div class="lang-zh">

# 12 — 大數據查重、位圖、布隆過濾器、top-k（P79–P89）

← [11 雜湊表](topic.html?c=ds&t=hash-table) · 下一篇：[13 一致性雜湊與 MD5](topic.html?c=ds&t=consistent-hashing) · 另見 [Heap / Top-K (LeetCode)](topic.html?t=heap)

## 用雜湊表查重（P79–P80）
「找重複／第一個重複的元素／統計每個元素次數」→ 用 `unordered_set` 或 `unordered_map<T, int>`，O(n)。
```cpp
#include <unordered_map>
#include <unordered_set>
#include <vector>

int firstDuplicate(const std::vector<int>& v) {
    std::unordered_set<int> seen;
    for (int x : v) if (!seen.insert(x).second) return x;
    return -1;
}

std::unordered_map<int, int> countAll(const std::vector<int>& v) {
    std::unordered_map<int, int> cnt;
    for (int x : v) ++cnt[x];
    return cnt;
}
```
**記憶體放不下？**（例如 50 億個整數、只有 400 MB 記憶體）→ **以雜湊分治**：串流讀取資料，把每個元素寫入小檔案
`hash(x) % k`。相同元素一定落在同一個檔案，所以每個檔案可以獨立在記憶體中查重。
兩個超大檔案 A 與 B 找共同元素：用相同的雜湊切分兩者，只需比較 `A_i` 與 `B_i`。

## 位圖（P81–P82）
每個可能的值用一個 **位元**：第 `x` 位為 1 代表「看過 x」。值域為 `[0, max]` 時需要 `max / 8` 位元組：
所有 32 位元整數只需 512 MB，1 億個不超過 10⁸ 的數約 12 MB。

![位圖索引與使用 3 個雜湊的布隆過濾器](images/dsa-12-bitmap-bloom.svg)

```cpp
#include <cstdint>
#include <vector>

class Bitmap {
public:
    explicit Bitmap(uint32_t maxVal) : bits_(maxVal / 32 + 1, 0) {}
    void set(uint32_t x)        { bits_[x / 32] |=  (1u << (x % 32)); }
    void reset(uint32_t x)      { bits_[x / 32] &= ~(1u << (x % 32)); }
    bool test(uint32_t x) const { return bits_[x / 32] &   (1u << (x % 32)); }
private:
    std::vector<uint32_t> bits_;
};
```
- 精確、O(1)，值域 **密集** 時非常省空間；值稀疏但範圍很大時（例如 10 個數、最大到 2³²）反而浪費。
- 位圖也能在 O(值域) 內排序不重複的整數：把所有位元設好再掃描一次。
- STL：`std::bitset<N>`（大小在編譯期固定）、`std::vector<bool>`。

## 布隆過濾器（P83–P85）
大小為 `m` 的位元陣列，加上 `k` 個獨立的雜湊函式。
- **add(x)：** 把 `h₁(x) … h_k(x)` 這些位元設為 1。
- **query(x)：** 只要 **任一** 位元為 0 → **一定不存在**；全部為 1 → **可能存在**。
- **不會誤判不存在；會有一定機率誤判存在。** **無法刪除**（清掉位元可能影響其他鍵；計數型布隆過濾器用計數器解決）。
- 誤判率 ≈ `(1 - e^(-kn/m))^k`。最佳 `k = (m/n)·ln 2`。每個元素約 10 個位元、k ≈ 7 時誤判率約 1%。

用途：網址黑名單、「此使用者名稱是否已被使用？」、**快取穿透防護**（查資料庫前先檢查）、
LSM 樹的 SSTable 查找（LevelDB/RocksDB）、爬蟲的已造訪集合。
```cpp
#include <cstdint>
#include <string>
#include <vector>

class BloomFilter {
public:
    explicit BloomFilter(size_t bits = 1 << 20, int k = 3) : bits_(bits, false), k_(k) {}
    void add(const std::string& s) {
        for (int i = 0; i < k_; ++i) bits_[hash(s, i) % bits_.size()] = true;
    }
    bool mightContain(const std::string& s) const {
        for (int i = 0; i < k_; ++i)
            if (!bits_[hash(s, i) % bits_.size()]) return false;   // 一定不存在
        return true;                                                // 可能存在
    }
private:
    static uint64_t hash(const std::string& s, int seed) {        // 帶種子的 FNV-1a
        uint64_t h = 1469598103934665603ULL ^ (static_cast<uint64_t>(seed) * 0x9E3779B97F4A7C15ULL);
        for (unsigned char c : s) { h ^= c; h *= 1099511628211ULL; }
        return h;
    }
    std::vector<bool> bits_;
    int k_;
};
```
實務上會用雙重雜湊 `h_i = h1 + i·h2`，取代 k 個獨立函式。

## 用堆積解 top-k（P86–P87）
- **最大的 k 個** → 維護大小為 k 的 **小根堆**。新值比堆頂大時，彈出堆頂再放入新值。最後堆中就是最大的 k 個。
- **最小的 k 個** → 維護大小為 k 的 **大根堆**。
- O(n log k) 時間、O(k) 記憶體。可處理 **串流**，資料不需全部載入記憶體。

![以大小為 k 的小根堆求前 k 大](images/dsa-12-topk-heap.svg)

```cpp
#include <functional>
#include <queue>
#include <vector>

std::vector<int> topKLargest(const std::vector<int>& v, int k) {
    std::priority_queue<int, std::vector<int>, std::greater<int>> minHeap;
    for (int x : v) {
        if (static_cast<int>(minHeap.size()) < k) minHeap.push(x);
        else if (x > minHeap.top()) { minHeap.pop(); minHeap.push(x); }
    }
    std::vector<int> res;
    while (!minHeap.empty()) { res.push_back(minHeap.top()); minHeap.pop(); }
    return res;                          // 由小到大
}
```
**出現次數最多的 k 個：** 先用 `unordered_map` 計數，再對 `(次數, 鍵)` 做同樣的堆積處理。
資料大到記憶體放不下時，先用雜湊切成小檔，各取 top-k，再合併結果。

## 用快排分割解 top-k（P88–P89）— quickselect
一次分割後 pivot 落在最終索引 `p`。若 `p == k-1`，它左邊的就是答案；否則只遞迴 **一側**。
`T(n) = T(n/2) + O(n)` → **平均 O(n)**，最壞 O(n²)（pivot 要隨機化）。需要資料全部在記憶體中，而且會 **改變** 陣列順序。
```cpp
#include <utility>
#include <vector>

static int partitionDesc(std::vector<int>& a, int l, int r) {       // 大的在前
    int pivot = a[l];
    while (l < r) {
        while (l < r && a[r] <= pivot) --r;
        if (l < r) a[l++] = a[r];
        while (l < r && a[l] >= pivot) ++l;
        if (l < r) a[r--] = a[l];
    }
    a[l] = pivot;
    return l;
}

// 呼叫後 a[0..k-1] 為最大的 k 個（無序）
void selectTopK(std::vector<int>& a, int k) {
    int l = 0, r = static_cast<int>(a.size()) - 1;
    if (k <= 0 || k > r + 1) return;
    while (l <= r) {
        int p = partitionDesc(a, l, r);
        if (p == k - 1) return;
        if (p < k - 1) l = p + 1;
        else           r = p - 1;
    }
}
```
STL 對應：`std::nth_element(a.begin(), a.begin() + k - 1, a.end(), std::greater<>())`。

| 方法 | 時間 | 記憶體 | 可串流？ |
|---|---|---|---|
| 排序 | O(n log n) | O(n) | 否 |
| 大小為 k 的堆積 | O(n log k) | O(k) | ✅ |
| Quickselect | 平均 O(n) | O(n) | 否 |

</div>
