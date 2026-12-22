---
title: "23 BF & KMP String Matching"
num: "23"
label_en: "BF & KMP string matching"
label_zh: "BF 與 KMP 字串比對"
episodes: "P176–P181"
source: "Obsidian: C++ DSA Course/23-string-matching.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 23 — BF & KMP string matching (P176–P181)

← [22 Branch and bound](topic.html?c=ds&t=branch-and-bound) · next: [24 Trie (prefix tree)](topic.html?c=ds&t=trie)

Find the first index where pattern `p` (length m) occurs in text `s` (length n).

## Brute force (P176–P177)
Try every start position; on a mismatch, move the text pointer **back** to `start + 1`.
```cpp
#include <string>

int bf(const std::string& s, const std::string& p) {
    int n = static_cast<int>(s.size()), m = static_cast<int>(p.size());
    int i = 0, j = 0;
    while (i < n && j < m) {
        if (s[i] == p[j]) { ++i; ++j; }
        else { i = i - j + 1; j = 0; }        // text pointer backtracks
    }
    return j == m ? i - j : -1;
}
```
Worst case **O(n·m)**: `s = "aaaa…ab"`, `p = "aaab"` re-reads almost all of `p` at every position.
**The flaw:** after a partial match, we already know what those text characters are, but BF throws
that information away.

## KMP idea (P178)
On a mismatch at `p[j]`, the text pointer `i` **never moves back**. Instead, slide the pattern
using what we already matched: `p[0..j)` matched the text, so jump `j` to the length of the
longest **proper prefix of `p[0..j)` that is also a suffix** of it. Those characters are guaranteed
to match already.

![KMP: on a mismatch, slide the pattern by next[j]; the text pointer never moves back](images/dsa-23-kmp.svg)


## The `next` array (P179)
`next[j]` = length of the longest proper prefix that is also a suffix of `p[0..j)` (with
`next[0] = -1` as a "shift the whole pattern" signal).

Example `p = "abcabd"`:
| j | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| p[j] | a | b | c | a | b | d |
| next[j] | -1 | 0 | 0 | 0 | 1 | 2 |

`next[5] = 2` because `p[0..5) = "abcab"` has prefix `"ab"` == suffix `"ab"`.

**Building it is KMP matching the pattern against itself:** `k` = length of the current matching
prefix. If `p[k] == p[j]`, then `next[j+1] = k + 1`; otherwise fall back `k = next[k]` and try again.

## Implementation (P180)
```cpp
#include <string>
#include <vector>

static std::vector<int> buildNext(const std::string& p) {
    int m = static_cast<int>(p.size());
    std::vector<int> next(m);
    next[0] = -1;
    int j = 0, k = -1;
    while (j < m - 1) {
        if (k == -1 || p[j] == p[k]) {
            ++j; ++k;
            next[j] = k;
        } else {
            k = next[k];                       // fall back to a shorter border
        }
    }
    return next;
}

int kmp(const std::string& s, const std::string& p) {
    if (p.empty()) return 0;
    std::vector<int> next = buildNext(p);
    int n = static_cast<int>(s.size()), m = static_cast<int>(p.size());
    int i = 0, j = 0;
    while (i < n && j < m) {
        if (j == -1 || s[i] == p[j]) { ++i; ++j; }
        else j = next[j];                      // i stays put
    }
    return j == m ? i - j : -1;
}
```

## Optimization & complexity (P181)
**Optimized `next` (nextval):** if `p[j] == p[next[j]]`, falling back to `next[j]` will fail on the
same text character again, so skip straight to `next[next[j]]`:
```cpp
// inside buildNext, replace `next[j] = k;` with:
//     next[j] = (p[j] == p[k]) ? next[k] : k;
```
For `p = "aaaab"` this turns `next = [-1,0,1,2,3]` into `[-1,-1,-1,-1,3]`.

**Complexity:** building `next` is O(m) and matching is O(n). `i` only moves forward, and each
fallback of `j` is paid for by an earlier increment → **O(n + m)** total, O(m) space.

**In practice:** `std::string::find` is usually fast enough. `std::search` with
`std::boyer_moore_searcher` (C++17) is often quicker than KMP on long natural-language patterns.
For many patterns at once, use Aho–Corasick (KMP + Trie).

</div>

<div class="lang-zh">

# 23 — BF 與 KMP 字串比對（P176–P181）

← [22 分支限界法](topic.html?c=ds&t=branch-and-bound) · 下一篇：[24 Trie 字典樹（前綴樹）](topic.html?c=ds&t=trie)

在文字 `s`（長度 n）中找出樣式 `p`（長度 m）第一次出現的索引。

## 暴力法（P176–P177）
嘗試每一個起點；不相符時，文字指標 **退回** `start + 1`。
```cpp
#include <string>

int bf(const std::string& s, const std::string& p) {
    int n = static_cast<int>(s.size()), m = static_cast<int>(p.size());
    int i = 0, j = 0;
    while (i < n && j < m) {
        if (s[i] == p[j]) { ++i; ++j; }
        else { i = i - j + 1; j = 0; }        // 文字指標回溯
    }
    return j == m ? i - j : -1;
}
```
最壞 **O(n·m)**：`s = "aaaa…ab"`、`p = "aaab"` 在每個位置都要重讀幾乎整個 `p`。
**缺陷：** 部分相符後，我們其實已經知道那些文字字元是什麼，但 BF 把這些資訊丟掉了。

## KMP 概念（P178）
在 `p[j]` 不相符時，文字指標 `i` **永遠不後退**。改為利用已比對的資訊滑動樣式：`p[0..j)` 已經與文字相符，
所以把 `j` 跳到 `p[0..j)` 中 **同時是後綴的最長真前綴** 的長度。這些字元保證已經相符。

![KMP：不相符時依 next[j] 滑動樣式，文字指標永不後退](images/dsa-23-kmp.svg)


## `next` 陣列（P179）
`next[j]` = `p[0..j)` 中同時是後綴的最長真前綴長度（`next[0] = -1` 代表「整個樣式右移」）。

例：`p = "abcabd"`：
| j | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| p[j] | a | b | c | a | b | d |
| next[j] | -1 | 0 | 0 | 0 | 1 | 2 |

`next[5] = 2`，因為 `p[0..5) = "abcab"` 的前綴 `"ab"` == 後綴 `"ab"`。

**建立 next 就是讓樣式與自己做 KMP 比對：** `k` = 目前相符前綴的長度。若 `p[k] == p[j]`，則 `next[j+1] = k + 1`；
否則退回 `k = next[k]` 再試。

## 實作（P180）
```cpp
#include <string>
#include <vector>

static std::vector<int> buildNext(const std::string& p) {
    int m = static_cast<int>(p.size());
    std::vector<int> next(m);
    next[0] = -1;
    int j = 0, k = -1;
    while (j < m - 1) {
        if (k == -1 || p[j] == p[k]) {
            ++j; ++k;
            next[j] = k;
        } else {
            k = next[k];                       // 退回較短的前後綴
        }
    }
    return next;
}

int kmp(const std::string& s, const std::string& p) {
    if (p.empty()) return 0;
    std::vector<int> next = buildNext(p);
    int n = static_cast<int>(s.size()), m = static_cast<int>(p.size());
    int i = 0, j = 0;
    while (i < n && j < m) {
        if (j == -1 || s[i] == p[j]) { ++i; ++j; }
        else j = next[j];                      // i 不動
    }
    return j == m ? i - j : -1;
}
```

## 優化與複雜度（P181）
**優化的 `next`（nextval）：** 若 `p[j] == p[next[j]]`，退回 `next[j]` 後對同一個文字字元必定再次失敗，
因此直接跳到 `next[next[j]]`：
```cpp
// 在 buildNext 中把 `next[j] = k;` 改成：
//     next[j] = (p[j] == p[k]) ? next[k] : k;
```
對 `p = "aaaab"`，`next = [-1,0,1,2,3]` 會變成 `[-1,-1,-1,-1,3]`。

**複雜度：** 建立 `next` 為 O(m)，比對為 O(n)。`i` 只會前進，`j` 的每次退回都由之前的遞增「付費」→ 總共 **O(n + m)**，O(m) 空間。

**實務上：** `std::string::find` 通常就夠快。對於長的自然語言樣式，C++17 的 `std::search` 搭配
`std::boyer_moore_searcher` 往往比 KMP 快。要同時比對多個樣式時，使用 Aho–Corasick（KMP + Trie）。

</div>
