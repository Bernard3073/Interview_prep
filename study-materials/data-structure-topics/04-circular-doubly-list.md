---
title: "04 Circular & Doubly Linked Lists"
num: "04"
label_en: "Circular & doubly linked lists, Josephus"
label_zh: "循環與雙向鏈結串列、約瑟夫環"
episodes: "P24–P29"
source: "Obsidian: C++ DSA Course/04-circular-doubly-list.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 04 — Circular & doubly linked lists, Josephus (P24–P29)

← [03 Singly linked list & classic problems](topic.html?c=ds&t=singly-linked-list) · next: [05 Stack & expression problems](topic.html?c=ds&t=stack)

## Singly circular list (P24–P25)
The last node points back to the head (or sentinel) instead of `nullptr`.
- Loop termination changes: `while (p != head)` instead of `while (p != nullptr)`.
- Keeping a **tail pointer** makes tail insertion O(1); `tail->next` is the head.

```cpp
#include <iostream>

class CircleLink {
    struct Node { int data; Node* next; explicit Node(int d = 0) : data(d), next(nullptr) {} };
public:
    CircleLink() : head_(new Node()), tail_(head_) { head_->next = head_; }
    ~CircleLink() {
        Node* p = head_->next;
        while (p != head_) { Node* n = p->next; delete p; p = n; }
        delete head_;
    }
    CircleLink(const CircleLink&) = delete;
    CircleLink& operator=(const CircleLink&) = delete;

    void insertTail(int v) {                   // O(1) thanks to tail_
        Node* n = new Node(v);
        n->next = head_;
        tail_->next = n;
        tail_ = n;
    }
    void insertHead(int v) {
        Node* n = new Node(v);
        n->next = head_->next;
        head_->next = n;
        if (tail_ == head_) tail_ = n;         // list was empty
    }
    void remove(int v) {
        Node* q = head_;
        Node* p = head_->next;
        while (p != head_) {
            if (p->data == v) {
                q->next = p->next;
                if (p == tail_) tail_ = q;     // keep tail_ correct
                delete p;
                return;
            }
            q = p; p = p->next;
        }
    }
    void show() const {
        for (Node* p = head_->next; p != head_; p = p->next) std::cout << p->data << ' ';
        std::cout << '\n';
    }
private:
    Node* head_;
    Node* tail_;
};
```
**Pitfall:** forgetting to update `tail_` when deleting the last node.

## Josephus problem (P26)
`n` people in a circle; starting from person `k`, count to `m`; the m-th person leaves; continue
from the next person. Output the elimination order.

Simulation on a circular list without a sentinel — O(n·m):

![Josephus on a circular list (n=7, k=1, m=3)](images/dsa-04-josephus.svg)

```cpp
#include <iostream>

struct JNode { int val; JNode* next; explicit JNode(int v) : val(v), next(nullptr) {} };

void josephus(int n, int k, int m) {           // 1-based positions
    JNode* head = new JNode(1);
    JNode* tail = head;
    for (int i = 2; i <= n; ++i) { tail->next = new JNode(i); tail = tail->next; }
    tail->next = head;

    JNode* q = tail;                           // predecessor of current
    JNode* p = head;
    for (int i = 1; i < k; ++i) { q = p; p = p->next; }

    while (true) {
        for (int i = 1; i < m; ++i) { q = p; p = p->next; }
        std::cout << p->val << ' ';
        if (p == q) { delete p; break; }       // last person
        q->next = p->next;
        delete p;
        p = q->next;
    }
    std::cout << '\n';
}
```
**Only the survivor?** Use the recurrence (0-based, starting at 0):
`f(1) = 0`, `f(n) = (f(n-1) + m) % n` → O(n).

## Doubly linked list (P27–P29)
Each node has `pre` and `next`, so a node can delete **itself** in O(1) and the list can be
walked both ways. Cost: one extra pointer per node.

![Doubly linked list insert after p: four pointer updates](images/dsa-04-doubly.svg)


```cpp
#include <iostream>

class DoubleLink {
    struct Node {
        int data; Node* pre; Node* next;
        explicit Node(int d = 0) : data(d), pre(nullptr), next(nullptr) {}
    };
public:
    DoubleLink() : head_(new Node()) {}
    ~DoubleLink() {
        Node* p = head_;
        while (p) { Node* n = p->next; delete p; p = n; }
    }
    DoubleLink(const DoubleLink&) = delete;
    DoubleLink& operator=(const DoubleLink&) = delete;

    void insertHead(int v) {
        Node* n = new Node(v);
        n->next = head_->next;
        n->pre = head_;
        if (head_->next) head_->next->pre = n;
        head_->next = n;
    }
    void insertTail(int v) {
        Node* p = head_;
        while (p->next) p = p->next;
        Node* n = new Node(v);
        n->pre = p;
        p->next = n;
    }
    void remove(int v) {
        for (Node* p = head_->next; p; p = p->next) {
            if (p->data == v) {
                p->pre->next = p->next;
                if (p->next) p->next->pre = p->pre;
                delete p;
                return;
            }
        }
    }
    void show() const {
        for (Node* p = head_->next; p; p = p->next) std::cout << p->data << ' ';
        std::cout << '\n';
    }
private:
    Node* head_;
};
```

### Doubly circular list
Sentinel's `pre` = last node, last node's `next` = sentinel. Then tail insert is O(1)
(`head_->pre` is the tail) and **no null checks** are needed: every node always has a real
`pre` and `next`. This is how `std::list` is typically implemented.
```cpp
// insert n before the sentinel == append at tail
// n->pre = head->pre; n->next = head; head->pre->next = n; head->pre = n;
```

</div>

<div class="lang-zh">

# 04 — 循環與雙向鏈結串列、約瑟夫環（P24–P29）

← [03 單向鏈結串列與經典題](topic.html?c=ds&t=singly-linked-list) · 下一篇：[05 堆疊與運算式問題](topic.html?c=ds&t=stack)

## 單向循環串列（P24–P25）
最後一個節點指回頭節點（或哨兵），而不是 `nullptr`。
- 迴圈終止條件改變：`while (p != head)` 取代 `while (p != nullptr)`。
- 維護 **尾指標** 可讓尾插變成 O(1)；`tail->next` 就是頭。

```cpp
#include <iostream>

class CircleLink {
    struct Node { int data; Node* next; explicit Node(int d = 0) : data(d), next(nullptr) {} };
public:
    CircleLink() : head_(new Node()), tail_(head_) { head_->next = head_; }
    ~CircleLink() {
        Node* p = head_->next;
        while (p != head_) { Node* n = p->next; delete p; p = n; }
        delete head_;
    }
    CircleLink(const CircleLink&) = delete;
    CircleLink& operator=(const CircleLink&) = delete;

    void insertTail(int v) {                   // 有 tail_ 所以 O(1)
        Node* n = new Node(v);
        n->next = head_;
        tail_->next = n;
        tail_ = n;
    }
    void insertHead(int v) {
        Node* n = new Node(v);
        n->next = head_->next;
        head_->next = n;
        if (tail_ == head_) tail_ = n;         // 原本是空串列
    }
    void remove(int v) {
        Node* q = head_;
        Node* p = head_->next;
        while (p != head_) {
            if (p->data == v) {
                q->next = p->next;
                if (p == tail_) tail_ = q;     // 保持 tail_ 正確
                delete p;
                return;
            }
            q = p; p = p->next;
        }
    }
    void show() const {
        for (Node* p = head_->next; p != head_; p = p->next) std::cout << p->data << ' ';
        std::cout << '\n';
    }
private:
    Node* head_;
    Node* tail_;
};
```
**易錯點：** 刪除最後一個節點時忘記更新 `tail_`。

## 約瑟夫環（P26）
`n` 個人圍成一圈；從第 `k` 個人開始報數，數到 `m` 的人出列；從下一個人繼續。輸出出列順序。

用沒有哨兵的循環串列模擬，O(n·m)：

![以環狀串列模擬約瑟夫問題（n=7, k=1, m=3）](images/dsa-04-josephus.svg)

```cpp
#include <iostream>

struct JNode { int val; JNode* next; explicit JNode(int v) : val(v), next(nullptr) {} };

void josephus(int n, int k, int m) {           // 位置從 1 開始
    JNode* head = new JNode(1);
    JNode* tail = head;
    for (int i = 2; i <= n; ++i) { tail->next = new JNode(i); tail = tail->next; }
    tail->next = head;

    JNode* q = tail;                           // 目前節點的前驅
    JNode* p = head;
    for (int i = 1; i < k; ++i) { q = p; p = p->next; }

    while (true) {
        for (int i = 1; i < m; ++i) { q = p; p = p->next; }
        std::cout << p->val << ' ';
        if (p == q) { delete p; break; }       // 最後一人
        q->next = p->next;
        delete p;
        p = q->next;
    }
    std::cout << '\n';
}
```
**只要求最後存活者？** 用遞推式（從 0 開始編號）：`f(1) = 0`、`f(n) = (f(n-1) + m) % n` → O(n)。

## 雙向鏈結串列（P27–P29）
每個節點有 `pre` 與 `next`，因此節點能在 O(1) 內刪除 **自己**，也能雙向走訪。代價是每節點多一個指標。

![雙向鏈結串列在 p 之後插入：四個指標更新](images/dsa-04-doubly.svg)


```cpp
#include <iostream>

class DoubleLink {
    struct Node {
        int data; Node* pre; Node* next;
        explicit Node(int d = 0) : data(d), pre(nullptr), next(nullptr) {}
    };
public:
    DoubleLink() : head_(new Node()) {}
    ~DoubleLink() {
        Node* p = head_;
        while (p) { Node* n = p->next; delete p; p = n; }
    }
    DoubleLink(const DoubleLink&) = delete;
    DoubleLink& operator=(const DoubleLink&) = delete;

    void insertHead(int v) {
        Node* n = new Node(v);
        n->next = head_->next;
        n->pre = head_;
        if (head_->next) head_->next->pre = n;
        head_->next = n;
    }
    void insertTail(int v) {
        Node* p = head_;
        while (p->next) p = p->next;
        Node* n = new Node(v);
        n->pre = p;
        p->next = n;
    }
    void remove(int v) {
        for (Node* p = head_->next; p; p = p->next) {
            if (p->data == v) {
                p->pre->next = p->next;
                if (p->next) p->next->pre = p->pre;
                delete p;
                return;
            }
        }
    }
    void show() const {
        for (Node* p = head_->next; p; p = p->next) std::cout << p->data << ' ';
        std::cout << '\n';
    }
private:
    Node* head_;
};
```

### 雙向循環串列
哨兵的 `pre` = 最後一個節點，最後一個節點的 `next` = 哨兵。如此尾插為 O(1)（`head_->pre` 就是尾端），
而且 **不需要判斷空指標**：每個節點都一定有真實的 `pre` 與 `next`。`std::list` 通常就是這樣實作。
```cpp
// 在哨兵前插入 n == 尾端插入
// n->pre = head->pre; n->next = head; head->pre->next = n; head->pre = n;
```

</div>
