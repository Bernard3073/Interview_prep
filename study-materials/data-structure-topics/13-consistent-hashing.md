---
title: "13 Consistent Hashing & MD5"
num: "13"
label_en: "Consistent hashing & MD5"
label_zh: "一致性雜湊與 MD5"
episodes: "P90–P94"
source: "Obsidian: C++ DSA Course/13-consistent-hashing.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 13 — Consistent hashing & MD5 (P90–P94)

← [12 Big-data dedup, bitmap, Bloom filter, top-k](topic.html?c=ds&t=big-data) · next: [14 Binary tree & BST](topic.html?c=ds&t=bst)

## The problem (P90)
Spreading keys (cache entries, sessions, shards) across `N` servers with `server = hash(key) % N`
works until `N` changes. Adding or removing **one** server changes the result for almost every key
(~`(N-1)/N` of them), which causes a cache stampede or a massive data migration.

## Consistent hashing (P90–P91)
1. Map hash values onto a **ring** `[0, 2³² - 1]`.
2. Hash each **server** (e.g. its IP) to a point on the ring.
3. Hash each **key**; walk **clockwise** to the first server point. That server owns the key.

Adding a server only takes over keys between it and its counter-clockwise neighbor. Removing
one only moves its own keys to the next server. **About K/N keys move** instead of almost all.

### Virtual nodes
With few servers, points cluster and load is uneven (**data skew**). Fix: give each physical
server many **virtual nodes** (`"10.0.0.1#0"`, `"10.0.0.1#1"`, … ~100–200 each). They spread
around the ring, which evens out load and spreads a failed server's keys over **many** servers
instead of dumping them all on one neighbor.

![Consistent-hash ring with virtual nodes](images/dsa-13-ring.svg)


## Implementation (P92–P93)
An ordered map from ring position to physical node: `lower_bound(hash(key))` finds the first
point clockwise; wrap to `begin()` when it reaches the end. Lookup is O(log V), V = number of
virtual nodes.
```cpp
#include <cstdint>
#include <iterator>
#include <map>
#include <stdexcept>
#include <string>

class ConsistentHash {
public:
    explicit ConsistentHash(int vnodes = 150) : vnodes_(vnodes) {}

    void addNode(const std::string& node) {
        for (int i = 0; i < vnodes_; ++i)
            ring_[hash(node + "#" + std::to_string(i))] = node;
    }
    void removeNode(const std::string& node) {
        for (int i = 0; i < vnodes_; ++i)
            ring_.erase(hash(node + "#" + std::to_string(i)));
    }
    const std::string& getNode(const std::string& key) const {
        if (ring_.empty()) throw std::runtime_error("no nodes");
        auto it = ring_.lower_bound(hash(key));
        if (it == ring_.end()) it = ring_.begin();          // wrap around the ring
        return it->second;
    }
private:
    // Any well-mixed 32-bit hash works; production code often uses MD5 or MurmurHash.
    static uint32_t hash(const std::string& s) {
        uint32_t h = 2166136261u;                           // FNV-1a
        for (unsigned char c : s) { h ^= c; h *= 16777619u; }
        h ^= h >> 16; h *= 0x85ebca6bu; h ^= h >> 13;      // extra avalanche mixing
        return h;
    }
    std::map<uint32_t, std::string> ring_;
    int vnodes_;
};
```
Hash collisions between virtual nodes simply overwrite each other in the map; with a 32-bit
space and a few thousand points that is rare and harmless.

Real-world uses: memcached client sharding (ketama), Amazon Dynamo/Cassandra partitioning,
Nginx `hash ... consistent`, load balancers with sticky sessions.

## MD5 (P94)
- Produces a **128-bit** digest (32 hex characters) from any input. Deterministic and fast,
  and a 1-bit change in the input flips about half of the output bits (**avalanche effect**).
- Internally: pad the message to a multiple of 512 bits, then run 64 rounds of mixing per block
  over four 32-bit state words.
- **Not secure** for cryptography: practical collisions exist since 2004. Don't use it for
  passwords or signatures — use SHA-256, or bcrypt/Argon2 for passwords.
- Still fine as a **non-adversarial checksum** or as a well-distributed hash, e.g. ketama takes
  4 ring positions from each 16-byte MD5 digest.

Use a library instead of writing MD5 yourself:
```cpp
// OpenSSL 3: link with -lcrypto
#include <openssl/evp.h>
#include <cstdio>
#include <string>

std::string md5Hex(const std::string& data) {
    unsigned char digest[EVP_MAX_MD_SIZE];
    unsigned int len = 0;
    EVP_Digest(data.data(), data.size(), digest, &len, EVP_md5(), nullptr);
    std::string hex;
    char buf[3];
    for (unsigned int i = 0; i < len; ++i) { std::snprintf(buf, sizeof buf, "%02x", digest[i]); hex += buf; }
    return hex;   // md5Hex("") == "d41d8cd98f00b204e9800998ecf8427e"
}
```
Command line: `md5 -s "hello"` (macOS) or `echo -n hello | md5sum` (Linux).

</div>

<div class="lang-zh">

# 13 — 一致性雜湊與 MD5（P90–P94）

← [12 大數據查重、位圖、布隆過濾器、top-k](topic.html?c=ds&t=big-data) · 下一篇：[14 二元樹與 BST](topic.html?c=ds&t=bst)

## 問題（P90）
用 `server = hash(key) % N` 把鍵（快取項目、session、分片）分散到 `N` 台伺服器，在 `N` 改變前都沒問題。
只要新增或移除 **一台** 伺服器，幾乎所有鍵（約 `(N-1)/N`）的結果都會改變，造成快取雪崩或大規模資料搬遷。

## 一致性雜湊（P90–P91）
1. 把雜湊值對應到一個 **環** `[0, 2³² - 1]`。
2. 把每台 **伺服器**（例如 IP）雜湊到環上的一點。
3. 把每個 **鍵** 雜湊後，**順時針** 找到第一個伺服器點，該伺服器就負責這個鍵。

新增伺服器時，只會接手它與逆時針鄰居之間的鍵；移除時，只會把自己的鍵移給下一台。
**大約只有 K/N 個鍵需要搬移**，而不是幾乎全部。

### 虛擬節點
伺服器少時，點會聚集，造成負載不均（**資料傾斜**）。解法：每台實體伺服器配置大量 **虛擬節點**
（`"10.0.0.1#0"`、`"10.0.0.1#1"`……每台約 100–200 個）。它們散布在環上，使負載平均，
也讓故障伺服器的鍵分散給 **多台** 伺服器，而不是全部丟給一個鄰居。

![含虛擬節點的一致性雜湊環](images/dsa-13-ring.svg)


## 實作（P92–P93）
用有序 map 儲存「環上位置 → 實體節點」：`lower_bound(hash(key))` 找到順時針第一個點；到尾端時繞回 `begin()`。
查找為 O(log V)，V = 虛擬節點數。
```cpp
#include <cstdint>
#include <iterator>
#include <map>
#include <stdexcept>
#include <string>

class ConsistentHash {
public:
    explicit ConsistentHash(int vnodes = 150) : vnodes_(vnodes) {}

    void addNode(const std::string& node) {
        for (int i = 0; i < vnodes_; ++i)
            ring_[hash(node + "#" + std::to_string(i))] = node;
    }
    void removeNode(const std::string& node) {
        for (int i = 0; i < vnodes_; ++i)
            ring_.erase(hash(node + "#" + std::to_string(i)));
    }
    const std::string& getNode(const std::string& key) const {
        if (ring_.empty()) throw std::runtime_error("no nodes");
        auto it = ring_.lower_bound(hash(key));
        if (it == ring_.end()) it = ring_.begin();          // 繞回環的起點
        return it->second;
    }
private:
    // 任何分布良好的 32 位元雜湊都可以；實務上常用 MD5 或 MurmurHash。
    static uint32_t hash(const std::string& s) {
        uint32_t h = 2166136261u;                           // FNV-1a
        for (unsigned char c : s) { h ^= c; h *= 16777619u; }
        h ^= h >> 16; h *= 0x85ebca6bu; h ^= h >> 13;      // 額外的雪崩混合
        return h;
    }
    std::map<uint32_t, std::string> ring_;
    int vnodes_;
};
```
虛擬節點之間的雜湊碰撞只會在 map 中互相覆蓋；在 32 位元空間中只有幾千個點時很少見，也無害。

實際應用：memcached 用戶端分片（ketama）、Amazon Dynamo／Cassandra 分區、Nginx `hash ... consistent`、
需要黏性連線的負載平衡器。

## MD5（P94）
- 對任意輸入產生 **128 位元** 摘要（32 個十六進位字元）。決定性、快速，輸入改變 1 個位元時約有一半的輸出位元會翻轉（**雪崩效應**）。
- 內部流程：把訊息填充到 512 位元的倍數，每個區塊對四個 32 位元狀態字執行 64 輪混合。
- 在密碼學上 **不安全**：2004 年起已有實際可行的碰撞攻擊。不要用於密碼或簽章 — 改用 SHA-256，密碼請用 bcrypt／Argon2。
- 作為 **非對抗情境的校驗碼** 或分布均勻的雜湊仍然可以，例如 ketama 從每個 16 位元組的 MD5 摘要取出 4 個環上位置。

不要自己實作 MD5，使用函式庫即可：
```cpp
// OpenSSL 3：連結時加 -lcrypto
#include <openssl/evp.h>
#include <cstdio>
#include <string>

std::string md5Hex(const std::string& data) {
    unsigned char digest[EVP_MAX_MD_SIZE];
    unsigned int len = 0;
    EVP_Digest(data.data(), data.size(), digest, &len, EVP_md5(), nullptr);
    std::string hex;
    char buf[3];
    for (unsigned int i = 0; i < len; ++i) { std::snprintf(buf, sizeof buf, "%02x", digest[i]); hex += buf; }
    return hex;   // md5Hex("") == "d41d8cd98f00b204e9800998ecf8427e"
}
```
命令列：`md5 -s "hello"`（macOS）或 `echo -n hello | md5sum`（Linux）。

</div>
