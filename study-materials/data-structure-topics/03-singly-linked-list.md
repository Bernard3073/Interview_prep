---
title: "03 Singly Linked List"
num: "03"
label_en: "Singly linked list & classic problems"
label_zh: "單向鏈結串列與經典題"
episodes: "P10–P23"
source: "Obsidian: C++ DSA Course/03-singly-linked-list.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 03 — Singly linked list & classic problems (P10–P23)

← [02 Arrays](topic.html?c=ds&t=array) · next: [04 Circular & doubly linked lists, Josephus](topic.html?c=ds&t=circular-doubly-list) · see also [Recursion (LeetCode)](topic.html?t=recursion), [Two Pointers (LeetCode)](topic.html?t=two-pointers)

## Concept
- Nodes scattered in memory; each holds `data` and `next`. No contiguous block needed.
- Insert/delete at a **known** node is O(1); finding a node is O(n). No random access.
- A **sentinel head node** (dummy, holds no data) removes special cases for an empty list and
  for operations at the front.

| | Array | Linked list |
|---|---|---|
| Random access | O(1) | O(n) |
| Insert/delete (position known) | O(n) | O(1) |
| Memory | contiguous, compact | scattered, +1 pointer per node |
| Cache | friendly | poor |

## Implementation (P11–P15)

![Sentinel-headed singly linked list: insert and delete](images/dsa-03-list-ops.svg)

```cpp
#include <iostream>

struct Node {
    int data;
    Node* next;
    explicit Node(int d = 0) : data(d), next(nullptr) {}
};

class Clink {
public:
    Clink() : head_(new Node()) {}           // sentinel
    ~Clink() {
        Node* p = head_;
        while (p) { Node* n = p->next; delete p; p = n; }
    }
    Clink(const Clink&) = delete;
    Clink& operator=(const Clink&) = delete;

    void insertTail(int val) {                // O(n) — walk to the end
        Node* p = head_;
        while (p->next) p = p->next;
        p->next = new Node(val);
    }
    void insertHead(int val) {                // O(1)
        Node* n = new Node(val);
        n->next = head_->next;
        head_->next = n;
    }
    void remove(int val) {                    // delete first match
        Node* q = head_;
        Node* p = head_->next;
        while (p) {
            if (p->data == val) { q->next = p->next; delete p; return; }
            q = p; p = p->next;
        }
    }
    void removeAll(int val) {                 // delete every match
        Node* q = head_;
        Node* p = head_->next;
        while (p) {
            if (p->data == val) { q->next = p->next; delete p; p = q->next; }
            else { q = p; p = p->next; }
        }
    }
    bool find(int val) const {
        for (Node* p = head_->next; p; p = p->next) if (p->data == val) return true;
        return false;
    }
    void show() const {
        for (Node* p = head_->next; p; p = p->next) std::cout << p->data << ' ';
        std::cout << '\n';
    }
    Node* head() const { return head_; }
private:
    Node* head_;
};
```
**Key idea for deletion:** keep a trailing pointer `q` (the predecessor), because a singly linked
node cannot reach its own predecessor. In `removeAll`, do **not** advance `q` after a delete.

## Classic problems (P16–P23)
All examples below use plain lists without a sentinel (LeetCode style).

![Reverse a list in place, and Floyd's cycle detection](images/dsa-03-classic.svg)


```cpp
struct ListNode { int val; ListNode* next; ListNode(int v) : val(v), next(nullptr) {} };
```

### Reverse a list (LeetCode 206) — head insertion idea
```cpp
ListNode* reverseList(ListNode* head) {
    ListNode* prev = nullptr;
    while (head) {
        ListNode* nxt = head->next;
        head->next = prev;
        prev = head;
        head = nxt;
    }
    return prev;
}
```

### k-th node from the end — fast/slow pointers
Move `fast` k steps first, then move both until `fast` is null; `slow` is the answer.
```cpp
ListNode* kthFromEnd(ListNode* head, int k) {
    ListNode* fast = head;
    for (int i = 0; i < k; ++i) { if (!fast) return nullptr; fast = fast->next; }
    ListNode* slow = head;
    while (fast) { fast = fast->next; slow = slow->next; }
    return slow;
}
```
**Remove N-th node from end (LeetCode 19):** same idea, but start from a dummy node so `slow`
stops at the **predecessor** of the target.

### Merge two sorted lists (LeetCode 21)
```cpp
ListNode* mergeTwoLists(ListNode* a, ListNode* b) {
    ListNode dummy(0);
    ListNode* t = &dummy;
    while (a && b) {
        if (a->val <= b->val) { t->next = a; a = a->next; }
        else                  { t->next = b; b = b->next; }
        t = t->next;
    }
    t->next = a ? a : b;
    return dummy.next;
}
```

### Cycle detection and entry node (LeetCode 141/142) — Floyd
`slow` moves 1, `fast` moves 2. If they meet, there is a cycle. Then reset one pointer to `head`
and move both 1 step at a time; they meet at the **entry**.

*Why:* let `a` = head→entry, `b` = entry→meeting point, `c` = rest of cycle. At meeting:
`2(a+b) = a + b + k(b+c)` ⇒ `a = (k-1)(b+c) + c`. Walking `a` from head equals walking `c`
(plus whole loops) from the meeting point.
```cpp
ListNode* detectCycle(ListNode* head) {
    ListNode *slow = head, *fast = head;
    while (fast && fast->next) {
        slow = slow->next;
        fast = fast->next->next;
        if (slow == fast) {
            ListNode* p = head;
            while (p != slow) { p = p->next; slow = slow->next; }
            return p;
        }
    }
    return nullptr;
}
```

### Do two lists intersect? (LeetCode 160)
Either (a) compute both lengths, advance the longer one by the difference, then walk together;
or (b) the pointer-swap trick: each pointer, on reaching the end, jumps to the other head. Both
walk `lenA + lenB` and meet at the intersection (or both reach `nullptr`).
```cpp
ListNode* getIntersectionNode(ListNode* a, ListNode* b) {
    ListNode *p = a, *q = b;
    while (p != q) {
        p = p ? p->next : b;
        q = q ? q->next : a;
    }
    return p;
}
```

### Rotate list right by k (LeetCode 61)
Find length `n` and tail; connect tail→head to form a ring; the new tail is at index
`n - k % n - 1`; break the ring after it.
```cpp
ListNode* rotateRight(ListNode* head, int k) {
    if (!head || !head->next || k == 0) return head;
    int n = 1;
    ListNode* tail = head;
    while (tail->next) { tail = tail->next; ++n; }
    k %= n;
    if (k == 0) return head;
    tail->next = head;                         // make a ring
    ListNode* newTail = head;
    for (int i = 0; i < n - k - 1; ++i) newTail = newTail->next;
    ListNode* newHead = newTail->next;
    newTail->next = nullptr;
    return newHead;
}
```

</div>

<div class="lang-zh">

# 03 — 單向鏈結串列與經典題（P10–P23）

← [02 陣列](topic.html?c=ds&t=array) · 下一篇：[04 循環與雙向鏈結串列、約瑟夫環](topic.html?c=ds&t=circular-doubly-list) · 另見 [Recursion (LeetCode)](topic.html?t=recursion)、[Two Pointers (LeetCode)](topic.html?t=two-pointers)

## 概念
- 節點散布在記憶體中，每個節點有 `data` 與 `next`，不需要連續空間。
- 在 **已知** 節點插入／刪除是 O(1)；尋找節點是 O(n)；無法隨機存取。
- **哨兵頭節點**（dummy，不存資料）可以消除空串列與頭部操作的特殊情況。

| | 陣列 | 鏈結串列 |
|---|---|---|
| 隨機存取 | O(1) | O(n) |
| 插入／刪除（已知位置） | O(n) | O(1) |
| 記憶體 | 連續、緊密 | 分散、每節點多一個指標 |
| 快取 | 友善 | 差 |

## 實作（P11–P15）

![帶頭節點的單向鏈結串列：插入與刪除](images/dsa-03-list-ops.svg)

```cpp
#include <iostream>

struct Node {
    int data;
    Node* next;
    explicit Node(int d = 0) : data(d), next(nullptr) {}
};

class Clink {
public:
    Clink() : head_(new Node()) {}           // 哨兵
    ~Clink() {
        Node* p = head_;
        while (p) { Node* n = p->next; delete p; p = n; }
    }
    Clink(const Clink&) = delete;
    Clink& operator=(const Clink&) = delete;

    void insertTail(int val) {                // O(n)，需走到尾端
        Node* p = head_;
        while (p->next) p = p->next;
        p->next = new Node(val);
    }
    void insertHead(int val) {                // O(1)
        Node* n = new Node(val);
        n->next = head_->next;
        head_->next = n;
    }
    void remove(int val) {                    // 刪除第一個符合者
        Node* q = head_;
        Node* p = head_->next;
        while (p) {
            if (p->data == val) { q->next = p->next; delete p; return; }
            q = p; p = p->next;
        }
    }
    void removeAll(int val) {                 // 刪除所有符合者
        Node* q = head_;
        Node* p = head_->next;
        while (p) {
            if (p->data == val) { q->next = p->next; delete p; p = q->next; }
            else { q = p; p = p->next; }
        }
    }
    bool find(int val) const {
        for (Node* p = head_->next; p; p = p->next) if (p->data == val) return true;
        return false;
    }
    void show() const {
        for (Node* p = head_->next; p; p = p->next) std::cout << p->data << ' ';
        std::cout << '\n';
    }
    Node* head() const { return head_; }
private:
    Node* head_;
};
```
**刪除的關鍵：** 保留一個跟在後面的指標 `q`（前驅），因為單向節點無法回頭找到前驅。
`removeAll` 刪除後 **不要** 移動 `q`。

## 經典題（P16–P23）
以下範例使用沒有哨兵的串列（LeetCode 風格）。

![原地反轉串列與 Floyd 判環](images/dsa-03-classic.svg)


```cpp
struct ListNode { int val; ListNode* next; ListNode(int v) : val(v), next(nullptr) {} };
```

### 反轉串列（LeetCode 206）— 頭插法的概念
```cpp
ListNode* reverseList(ListNode* head) {
    ListNode* prev = nullptr;
    while (head) {
        ListNode* nxt = head->next;
        head->next = prev;
        prev = head;
        head = nxt;
    }
    return prev;
}
```

### 倒數第 k 個節點 — 快慢指標
`fast` 先走 k 步，接著兩者一起走到 `fast` 為空，`slow` 即為答案。
```cpp
ListNode* kthFromEnd(ListNode* head, int k) {
    ListNode* fast = head;
    for (int i = 0; i < k; ++i) { if (!fast) return nullptr; fast = fast->next; }
    ListNode* slow = head;
    while (fast) { fast = fast->next; slow = slow->next; }
    return slow;
}
```
**刪除倒數第 N 個節點（LeetCode 19）：** 同樣做法，但從 dummy 節點出發，讓 `slow` 停在目標的 **前驅**。

### 合併兩個有序串列（LeetCode 21）
```cpp
ListNode* mergeTwoLists(ListNode* a, ListNode* b) {
    ListNode dummy(0);
    ListNode* t = &dummy;
    while (a && b) {
        if (a->val <= b->val) { t->next = a; a = a->next; }
        else                  { t->next = b; b = b->next; }
        t = t->next;
    }
    t->next = a ? a : b;
    return dummy.next;
}
```

### 判斷環與入口節點（LeetCode 141/142）— Floyd
`slow` 走 1 步、`fast` 走 2 步，相遇代表有環。接著把一個指標放回 `head`，兩者各走 1 步，相遇處即 **入口**。

*原因：* 設 `a` = head→入口、`b` = 入口→相遇點、`c` = 環的其餘部分。相遇時
`2(a+b) = a + b + k(b+c)` ⇒ `a = (k-1)(b+c) + c`。從 head 走 `a` 步，等於從相遇點走 `c` 步（加上整圈）。
```cpp
ListNode* detectCycle(ListNode* head) {
    ListNode *slow = head, *fast = head;
    while (fast && fast->next) {
        slow = slow->next;
        fast = fast->next->next;
        if (slow == fast) {
            ListNode* p = head;
            while (p != slow) { p = p->next; slow = slow->next; }
            return p;
        }
    }
    return nullptr;
}
```

### 兩串列是否相交（LeetCode 160）
(a) 算出兩者長度，長的先走差值步再一起走；或 (b) 指標交換技巧：走到尾端就跳到另一條的頭。
兩者都走 `lenA + lenB` 步，會在交點相遇（或同時到 `nullptr`）。
```cpp
ListNode* getIntersectionNode(ListNode* a, ListNode* b) {
    ListNode *p = a, *q = b;
    while (p != q) {
        p = p ? p->next : b;
        q = q ? q->next : a;
    }
    return p;
}
```

### 向右旋轉 k 位（LeetCode 61）
求出長度 `n` 與尾端；尾接頭形成環；新尾端在索引 `n - k % n - 1`；在它之後斷開。
```cpp
ListNode* rotateRight(ListNode* head, int k) {
    if (!head || !head->next || k == 0) return head;
    int n = 1;
    ListNode* tail = head;
    while (tail->next) { tail = tail->next; ++n; }
    k %= n;
    if (k == 0) return head;
    tail->next = head;                         // 形成環
    ListNode* newTail = head;
    for (int i = 0; i < n - k - 1; ++i) newTail = newTail->next;
    ListNode* newHead = newTail->next;
    newTail->next = nullptr;
    return newHead;
}
```

</div>
