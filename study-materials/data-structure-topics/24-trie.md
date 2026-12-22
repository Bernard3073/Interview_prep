---
title: "24 Trie"
num: "24"
label_en: "Trie (prefix tree)"
label_zh: "Trie 字典樹（前綴樹）"
episodes: "P182–P187"
source: "Obsidian: C++ DSA Course/24-trie.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 24 — Trie (prefix tree) (P182–P187)

← [23 BF & KMP string matching](topic.html?c=ds&t=string-matching) · next: [25 Skip list](topic.html?c=ds&t=skip-list)

## Idea (P182)
A tree in which each **edge is a character**. A path from the root spells a prefix, and nodes mark
where words end (with a count of how many times each word was added).
- add/query/remove are **O(L)** (L = word length), independent of how many words are stored.
- Words that share a prefix **share nodes** → saves memory when prefixes overlap a lot.
- **Pre-order traversal visits words in lexicographic order** when children are ordered.

Uses: autocomplete, spell checking, IP routing (longest-prefix match), word-frequency counting,
Aho–Corasick multi-pattern matching, the "Word Search II" style of problem.

**Children storage:**
| Option | Lookup | Memory | Ordered? |
|---|---|---|---|
| `Node* child[26]` | O(1) | 26 pointers per node | ✅ |
| `std::map<char, Node*>` | O(log σ) | only used edges | ✅ |
| `std::unordered_map<char, Node*>` | O(1) avg | only used edges | ❌ |

![Trie holding hello, help(×2), hell, world](images/dsa-24-trie.svg)


## Implementation (P183–P187)
```cpp
#include <map>
#include <memory>
#include <string>
#include <vector>

class Trie {
    struct Node {
        int freq = 0;                                  // > 0 → a word ends here
        std::map<char, std::unique_ptr<Node>> child;   // ordered → sorted output
    };
public:
    // P183: add a word (count repeats)
    void add(const std::string& word) {
        Node* cur = &root_;
        for (char c : word) {
            auto& next = cur->child[c];
            if (!next) next = std::make_unique<Node>();
            cur = next.get();
        }
        ++cur->freq;
    }

    // P184: how many times was this exact word added?
    int query(const std::string& word) const {
        const Node* n = find(word);
        return n ? n->freq : 0;
    }

    // P185: every word in lexicographic order (pre-order traversal)
    std::vector<std::string> sortedWords() const {
        std::vector<std::string> out;
        std::string path;
        collect(&root_, path, out);
        return out;
    }

    // P186: all words that start with a prefix — autocomplete
    std::vector<std::string> withPrefix(const std::string& prefix) const {
        std::vector<std::string> out;
        const Node* n = find(prefix);
        if (!n) return out;
        std::string path = prefix;
        collect(n, path, out);
        return out;
    }

    // P187: remove a word; prune nodes that no longer lead to any word
    void remove(const std::string& word) { removeRec(&root_, word, 0); }

private:
    const Node* find(const std::string& s) const {
        const Node* cur = &root_;
        for (char c : s) {
            auto it = cur->child.find(c);
            if (it == cur->child.end()) return nullptr;
            cur = it->second.get();
        }
        return cur;
    }
    static void collect(const Node* n, std::string& path, std::vector<std::string>& out) {
        if (n->freq > 0) out.push_back(path);
        for (const auto& [c, ch] : n->child) {
            path.push_back(c);
            collect(ch.get(), path, out);
            path.pop_back();
        }
    }
    // returns true if this node can be deleted by its parent
    static bool removeRec(Node* n, const std::string& w, size_t i) {
        if (i == w.size()) {
            if (n->freq == 0) return false;            // word not present
            n->freq = 0;
            return n->child.empty();
        }
        auto it = n->child.find(w[i]);
        if (it == n->child.end()) return false;
        if (removeRec(it->second.get(), w, i + 1))
            n->child.erase(it);                        // unique_ptr frees the child
        return n->freq == 0 && n->child.empty();
    }

    Node root_;
};
```
Example:
```cpp
// Trie t; for (auto w : {"hello", "help", "hell", "world", "help"}) t.add(w);
// t.query("help")       → 2
// t.withPrefix("hel")   → {"hell", "hello", "help"}
// t.remove("hell");     → "hello" survives because its nodes are still needed
```

**Pitfalls**
- When removing, only delete nodes that are **neither a word end nor on another word's path**.
- `unique_ptr` children avoid manual recursive `delete`, but a trie built from one huge word can
  still overflow the stack in its destructor.
- For counting top-k words in big files, Trie + heap is a classic combination (see [12 Big-data dedup, bitmap, Bloom filter, top-k](topic.html?c=ds&t=big-data)).

</div>

<div class="lang-zh">

# 24 — Trie 字典樹（前綴樹）（P182–P187）

← [23 BF 與 KMP 字串比對](topic.html?c=ds&t=string-matching) · 下一篇：[25 跳躍串列](topic.html?c=ds&t=skip-list)

## 概念（P182）
**每條邊代表一個字元** 的樹。從根出發的路徑組成一個前綴，節點標記單字在此結束（並記錄每個單字被加入的次數）。
- add/query/remove 皆為 **O(L)**（L = 單字長度），與儲存的單字數量無關。
- 共享前綴的單字 **共用節點** → 前綴重疊多時節省記憶體。
- 子節點有序時，**前序走訪會依字典序拜訪單字**。

用途：自動完成、拼字檢查、IP 路由（最長前綴匹配）、詞頻統計、Aho–Corasick 多樣式比對、「Word Search II」類型的題目。

**子節點的儲存方式：**
| 選項 | 查找 | 記憶體 | 有序？ |
|---|---|---|---|
| `Node* child[26]` | O(1) | 每節點 26 個指標 | ✅ |
| `std::map<char, Node*>` | O(log σ) | 只存用到的邊 | ✅ |
| `std::unordered_map<char, Node*>` | 平均 O(1) | 只存用到的邊 | ❌ |

![存有 hello、help(×2)、hell、world 的字典樹](images/dsa-24-trie.svg)


## 實作（P183–P187）
```cpp
#include <map>
#include <memory>
#include <string>
#include <vector>

class Trie {
    struct Node {
        int freq = 0;                                  // > 0 → 有單字在此結束
        std::map<char, std::unique_ptr<Node>> child;   // 有序 → 排序輸出
    };
public:
    // P183：加入單字（重複會累計次數）
    void add(const std::string& word) {
        Node* cur = &root_;
        for (char c : word) {
            auto& next = cur->child[c];
            if (!next) next = std::make_unique<Node>();
            cur = next.get();
        }
        ++cur->freq;
    }

    // P184：這個單字被加入了幾次？
    int query(const std::string& word) const {
        const Node* n = find(word);
        return n ? n->freq : 0;
    }

    // P185：依字典序列出所有單字（前序走訪）
    std::vector<std::string> sortedWords() const {
        std::vector<std::string> out;
        std::string path;
        collect(&root_, path, out);
        return out;
    }

    // P186：所有以某前綴開頭的單字 — 自動完成
    std::vector<std::string> withPrefix(const std::string& prefix) const {
        std::vector<std::string> out;
        const Node* n = find(prefix);
        if (!n) return out;
        std::string path = prefix;
        collect(n, path, out);
        return out;
    }

    // P187：刪除單字；剪掉不再通往任何單字的節點
    void remove(const std::string& word) { removeRec(&root_, word, 0); }

private:
    const Node* find(const std::string& s) const {
        const Node* cur = &root_;
        for (char c : s) {
            auto it = cur->child.find(c);
            if (it == cur->child.end()) return nullptr;
            cur = it->second.get();
        }
        return cur;
    }
    static void collect(const Node* n, std::string& path, std::vector<std::string>& out) {
        if (n->freq > 0) out.push_back(path);
        for (const auto& [c, ch] : n->child) {
            path.push_back(c);
            collect(ch.get(), path, out);
            path.pop_back();
        }
    }
    // 回傳 true 代表父節點可以刪除此節點
    static bool removeRec(Node* n, const std::string& w, size_t i) {
        if (i == w.size()) {
            if (n->freq == 0) return false;            // 單字不存在
            n->freq = 0;
            return n->child.empty();
        }
        auto it = n->child.find(w[i]);
        if (it == n->child.end()) return false;
        if (removeRec(it->second.get(), w, i + 1))
            n->child.erase(it);                        // unique_ptr 會釋放子節點
        return n->freq == 0 && n->child.empty();
    }

    Node root_;
};
```
範例：
```cpp
// Trie t; for (auto w : {"hello", "help", "hell", "world", "help"}) t.add(w);
// t.query("help")       → 2
// t.withPrefix("hel")   → {"hell", "hello", "help"}
// t.remove("hell");     → "hello" 仍保留，因為它的節點還需要用到
```

**易錯點**
- 刪除時只能刪掉 **既不是單字結尾、也不在其他單字路徑上** 的節點。
- 使用 `unique_ptr` 子節點可以免去手動遞迴 `delete`，但由單一超長單字建成的 trie 在解構時仍可能堆疊溢位。
- 在大檔案中統計 top-k 單字時，Trie + 堆積是經典組合（見 [12 大數據查重、位圖、布隆過濾器、top-k](topic.html?c=ds&t=big-data)）。

</div>
