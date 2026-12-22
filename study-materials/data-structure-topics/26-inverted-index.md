---
title: "26 Inverted Index & Local Search Engine"
num: "26"
label_en: "Inverted index & local search engine"
label_zh: "倒排索引與本地搜尋引擎"
episodes: "P192–P198"
source: "Obsidian: C++ DSA Course/26-inverted-index.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 26 — Inverted index & local search engine (P192–P198)

← [25 Skip list](topic.html?c=ds&t=skip-list) · next: [27 Union-find / disjoint set union](topic.html?c=ds&t=union-find)

## Forward vs. inverted index (P192–P193)
- **Forward index:** document → the words it contains. Natural to build, but answering "which
  documents contain *X*?" means scanning every document.
- **Inverted index:** word → its **posting list**, the documents containing it (often with term
  frequency and positions). A query becomes a hash lookup plus list operations.

![Forward index vs inverted index](images/dsa-26-inverted-index.svg)


```
doc1: "the quick brown fox"       quick → [(doc1, tf=1, pos=[1])]
doc2: "the lazy brown dog"   ⇒    brown → [(doc1, 1, [2]), (doc2, 1, [2])]
                                  lazy  → [(doc2, 1, [1])]
```
Build pipeline: **read files → tokenize → normalize** (lower-case, strip punctuation, optionally
drop stop words and stem) → **add postings**.

Query operations on posting lists **sorted by doc id**:
- **AND** = intersection, **OR** = union, **NOT** = difference — each a linear two-pointer merge.
- **Phrase query** `"brown fox"`: intersect, then check that the positions are consecutive.
- **Ranking:** TF-IDF, `tf(t, d) · log(N / df(t))` — rare words count for more. Production
  engines use BM25.

This is the core of Lucene, Elasticsearch and every web search engine.

## Local document search engine (P194–P198)
A small engine that indexes the text files under a directory and answers multi-word queries.
```cpp
#include <algorithm>
#include <cctype>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>

namespace fs = std::filesystem;

struct Posting {
    int docId;
    std::vector<int> positions;                      // word offsets within the document
};

class SearchEngine {
public:
    // P194: walk a directory and index each text file
    void indexDirectory(const fs::path& dir) {
        for (const auto& e : fs::recursive_directory_iterator(dir)) {
            if (!e.is_regular_file()) continue;
            auto ext = e.path().extension().string();
            if (ext != ".txt" && ext != ".md" && ext != ".cpp" && ext != ".h") continue;
            indexFile(e.path());
        }
    }

    // P195: tokenize one file and append its postings
    void indexFile(const fs::path& file) {
        std::ifstream in(file);
        if (!in) return;
        std::stringstream buf; buf << in.rdbuf();
        int docId = static_cast<int>(docs_.size());
        docs_.push_back(file.string());

        std::vector<std::string> words = tokenize(buf.str());
        docLen_.push_back(static_cast<int>(words.size()));
        for (int pos = 0; pos < static_cast<int>(words.size()); ++pos) {
            auto& plist = index_[words[pos]];
            if (plist.empty() || plist.back().docId != docId)
                plist.push_back({docId, {}});        // doc ids arrive in increasing order
            plist.back().positions.push_back(pos);
        }
    }

    // P196–P197: AND query, ranked by TF-IDF
    std::vector<std::pair<std::string, double>> search(const std::string& query, size_t topK = 10) const {
        std::vector<std::string> terms = tokenize(query);
        if (terms.empty()) return {};

        std::vector<const std::vector<Posting>*> lists;
        for (const auto& t : terms) {
            auto it = index_.find(t);
            if (it == index_.end()) return {};       // AND: any missing term → no results
            lists.push_back(&it->second);
        }
        std::sort(lists.begin(), lists.end(),        // intersect shortest lists first
                  [](auto* a, auto* b) { return a->size() < b->size(); });

        std::vector<int> docs;
        for (const auto& p : *lists[0]) docs.push_back(p.docId);
        for (size_t k = 1; k < lists.size() && !docs.empty(); ++k)
            docs = intersect(docs, *lists[k]);

        const double N = static_cast<double>(docs_.size());
        std::vector<std::pair<std::string, double>> results;
        for (int d : docs) {
            double score = 0;
            for (auto* pl : lists) {
                auto it = std::lower_bound(pl->begin(), pl->end(), d,
                                           [](const Posting& p, int id) { return p.docId < id; });
                double tf = static_cast<double>(it->positions.size()) / std::max(1, docLen_[d]);
                double idf = std::log(N / pl->size()) + 1.0;
                score += tf * idf;
            }
            results.push_back({docs_[d], score});
        }
        // P198: top-k by score
        size_t k = std::min(topK, results.size());
        std::partial_sort(results.begin(), results.begin() + k, results.end(),
                          [](const auto& a, const auto& b) { return a.second > b.second; });
        results.resize(k);
        return results;
    }

private:
    static std::vector<std::string> tokenize(const std::string& text) {
        std::vector<std::string> out;
        std::string cur;
        for (unsigned char c : text) {
            if (std::isalnum(c) || c == '_') cur += static_cast<char>(std::tolower(c));
            else if (!cur.empty()) { out.push_back(cur); cur.clear(); }
        }
        if (!cur.empty()) out.push_back(cur);
        return out;
    }
    static std::vector<int> intersect(const std::vector<int>& a, const std::vector<Posting>& b) {
        std::vector<int> out;
        size_t i = 0, j = 0;
        while (i < a.size() && j < b.size()) {       // two-pointer merge on sorted ids
            if (a[i] == b[j].docId) { out.push_back(a[i]); ++i; ++j; }
            else if (a[i] < b[j].docId) ++i;
            else ++j;
        }
        return out;
    }

    std::vector<std::string> docs_;                  // docId → path
    std::vector<int> docLen_;                        // docId → word count
    std::unordered_map<std::string, std::vector<Posting>> index_;
};

// Usage:
// SearchEngine se; se.indexDirectory("./notes");
// for (auto& [path, score] : se.search("red black tree")) std::cout << score << "  " << path << '\n';
```

**Extensions**
- **Chinese text** has no spaces → needs a word segmenter (e.g. cppjieba) or character n-grams.
- **Persist the index** to disk; compress posting lists with delta + varint encoding.
- **Incremental updates:** write new documents to a small in-memory index and merge it into the
  main one periodically (the same idea as an LSM tree).
- **Phrase search:** after intersecting, check `pos(term₂) == pos(term₁) + 1` within each document.
- Speed up intersection with **skip pointers** on long posting lists — the [25 Skip list](topic.html?c=ds&t=skip-list) idea again.

</div>

<div class="lang-zh">

# 26 — 倒排索引與本地搜尋引擎（P192–P198）

← [25 跳躍串列](topic.html?c=ds&t=skip-list) · 下一篇：[27 併查集](topic.html?c=ds&t=union-find)

## 正排索引 vs. 倒排索引（P192–P193）
- **正排索引：** 文件 → 其包含的單字。建立起來很自然，但要回答「哪些文件包含 *X*？」就得掃描所有文件。
- **倒排索引：** 單字 → 其 **倒排串列**，也就是包含它的文件（通常附帶詞頻與位置）。查詢變成一次雜湊查找加上串列運算。

![正排索引與倒排索引](images/dsa-26-inverted-index.svg)


```
doc1: "the quick brown fox"       quick → [(doc1, tf=1, pos=[1])]
doc2: "the lazy brown dog"   ⇒    brown → [(doc1, 1, [2]), (doc2, 1, [2])]
                                  lazy  → [(doc2, 1, [1])]
```
建立流程：**讀取檔案 → 斷詞 → 正規化**（轉小寫、去除標點，可選擇移除停用詞與詞幹化）→ **加入倒排項目**。

在 **依文件 id 排序** 的倒排串列上的查詢運算：
- **AND** = 交集、**OR** = 聯集、**NOT** = 差集，皆為線性的雙指標合併。
- **片語查詢** `"brown fox"`：先取交集，再檢查位置是否連續。
- **排序：** TF-IDF，`tf(t, d) · log(N / df(t))` — 越罕見的字權重越高。正式的搜尋引擎使用 BM25。

這是 Lucene、Elasticsearch 以及所有網頁搜尋引擎的核心。

## 本地文件搜尋引擎（P194–P198）
一個小型引擎，為目錄下的文字檔建立索引並回答多字查詢。
```cpp
#include <algorithm>
#include <cctype>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>

namespace fs = std::filesystem;

struct Posting {
    int docId;
    std::vector<int> positions;                      // 單字在文件中的位置
};

class SearchEngine {
public:
    // P194：走訪目錄並為每個文字檔建立索引
    void indexDirectory(const fs::path& dir) {
        for (const auto& e : fs::recursive_directory_iterator(dir)) {
            if (!e.is_regular_file()) continue;
            auto ext = e.path().extension().string();
            if (ext != ".txt" && ext != ".md" && ext != ".cpp" && ext != ".h") continue;
            indexFile(e.path());
        }
    }

    // P195：對單一檔案斷詞並加入倒排項目
    void indexFile(const fs::path& file) {
        std::ifstream in(file);
        if (!in) return;
        std::stringstream buf; buf << in.rdbuf();
        int docId = static_cast<int>(docs_.size());
        docs_.push_back(file.string());

        std::vector<std::string> words = tokenize(buf.str());
        docLen_.push_back(static_cast<int>(words.size()));
        for (int pos = 0; pos < static_cast<int>(words.size()); ++pos) {
            auto& plist = index_[words[pos]];
            if (plist.empty() || plist.back().docId != docId)
                plist.push_back({docId, {}});        // 文件 id 依遞增順序加入
            plist.back().positions.push_back(pos);
        }
    }

    // P196–P197：AND 查詢，依 TF-IDF 排序
    std::vector<std::pair<std::string, double>> search(const std::string& query, size_t topK = 10) const {
        std::vector<std::string> terms = tokenize(query);
        if (terms.empty()) return {};

        std::vector<const std::vector<Posting>*> lists;
        for (const auto& t : terms) {
            auto it = index_.find(t);
            if (it == index_.end()) return {};       // AND：任一詞不存在 → 無結果
            lists.push_back(&it->second);
        }
        std::sort(lists.begin(), lists.end(),        // 先交集最短的串列
                  [](auto* a, auto* b) { return a->size() < b->size(); });

        std::vector<int> docs;
        for (const auto& p : *lists[0]) docs.push_back(p.docId);
        for (size_t k = 1; k < lists.size() && !docs.empty(); ++k)
            docs = intersect(docs, *lists[k]);

        const double N = static_cast<double>(docs_.size());
        std::vector<std::pair<std::string, double>> results;
        for (int d : docs) {
            double score = 0;
            for (auto* pl : lists) {
                auto it = std::lower_bound(pl->begin(), pl->end(), d,
                                           [](const Posting& p, int id) { return p.docId < id; });
                double tf = static_cast<double>(it->positions.size()) / std::max(1, docLen_[d]);
                double idf = std::log(N / pl->size()) + 1.0;
                score += tf * idf;
            }
            results.push_back({docs_[d], score});
        }
        // P198：依分數取 top-k
        size_t k = std::min(topK, results.size());
        std::partial_sort(results.begin(), results.begin() + k, results.end(),
                          [](const auto& a, const auto& b) { return a.second > b.second; });
        results.resize(k);
        return results;
    }

private:
    static std::vector<std::string> tokenize(const std::string& text) {
        std::vector<std::string> out;
        std::string cur;
        for (unsigned char c : text) {
            if (std::isalnum(c) || c == '_') cur += static_cast<char>(std::tolower(c));
            else if (!cur.empty()) { out.push_back(cur); cur.clear(); }
        }
        if (!cur.empty()) out.push_back(cur);
        return out;
    }
    static std::vector<int> intersect(const std::vector<int>& a, const std::vector<Posting>& b) {
        std::vector<int> out;
        size_t i = 0, j = 0;
        while (i < a.size() && j < b.size()) {       // 在有序 id 上做雙指標合併
            if (a[i] == b[j].docId) { out.push_back(a[i]); ++i; ++j; }
            else if (a[i] < b[j].docId) ++i;
            else ++j;
        }
        return out;
    }

    std::vector<std::string> docs_;                  // docId → 路徑
    std::vector<int> docLen_;                        // docId → 單字數
    std::unordered_map<std::string, std::vector<Posting>> index_;
};

// 用法：
// SearchEngine se; se.indexDirectory("./notes");
// for (auto& [path, score] : se.search("red black tree")) std::cout << score << "  " << path << '\n';
```

**延伸**
- **中文** 沒有空格 → 需要斷詞器（例如 cppjieba）或字元 n-gram。
- 把 **索引存到磁碟**；用差值 + varint 編碼壓縮倒排串列。
- **增量更新：** 新文件寫入記憶體中的小索引，定期合併到主索引（與 LSM 樹的概念相同）。
- **片語搜尋：** 交集後在每份文件中檢查 `pos(term₂) == pos(term₁) + 1`。
- 在很長的倒排串列上加入 **跳躍指標** 以加速交集 — 又是 [25 跳躍串列](topic.html?c=ds&t=skip-list) 的概念。

</div>
