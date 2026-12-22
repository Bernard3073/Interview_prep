---
title: "06 Queue"
num: "06"
label_en: "Queue"
label_zh: "佇列"
episodes: "P37–P41"
source: "Obsidian: C++ DSA Course/06-queue.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 06 — Queue (P37–P41)

← [05 Stack & expression problems](topic.html?c=ds&t=stack) · next: [07 Binary search & recursion](topic.html?c=ds&t=binary-search) · see also [BFS (LeetCode)](topic.html?t=bfs)

## Concept
**FIFO** (first in, first out). `push` at the rear, `pop` at the front — both O(1).
Used for BFS, task scheduling, buffering, and producer–consumer pipelines.

## Circular queue (P37–P38)
A plain array queue wastes the space in front of `front` after pops. A **ring buffer** wraps
indices with `% cap`.
- Empty: `front == rear`
- Full: `(rear + 1) % cap == front` — **one slot is left unused** so full and empty can be told apart
  (the alternative is to keep a separate `size` counter).

![Circular queue with front/rear indices](images/dsa-06-circular-queue.svg)


```cpp
#include <stdexcept>

class CircularQueue {
public:
    explicit CircularQueue(int cap = 10) : q_(new int[cap]), cap_(cap), front_(0), rear_(0) {}
    ~CircularQueue() { delete[] q_; }
    CircularQueue(const CircularQueue&) = delete;
    CircularQueue& operator=(const CircularQueue&) = delete;

    void push(int v) {
        if ((rear_ + 1) % cap_ == front_) expand();
        q_[rear_] = v;
        rear_ = (rear_ + 1) % cap_;
    }
    void pop() {
        if (empty()) throw std::runtime_error("queue empty");
        front_ = (front_ + 1) % cap_;
    }
    int front() const { if (empty()) throw std::runtime_error("queue empty"); return q_[front_]; }
    int back()  const { if (empty()) throw std::runtime_error("queue empty"); return q_[(rear_ - 1 + cap_) % cap_]; }
    bool empty() const { return front_ == rear_; }
    int size() const { return (rear_ - front_ + cap_) % cap_; }
private:
    void expand() {                     // copy in logical order — a plain memcpy would be wrong
        int* p = new int[2 * cap_];
        int n = 0;
        for (int i = front_; i != rear_; i = (i + 1) % cap_) p[n++] = q_[i];
        delete[] q_;
        q_ = p;
        cap_ *= 2;
        front_ = 0;
        rear_ = n;
    }
    int* q_;
    int cap_, front_, rear_;
};
```
**Pitfall:** `back()` must use `(rear - 1 + cap) % cap` — `rear - 1` alone is −1 when `rear == 0`.

## Linked queue (P39)
Use a **doubly circular list** with a sentinel (or a singly list with head and tail pointers):
push at the tail, pop at the head, both O(1).
```cpp
#include <stdexcept>

class LinkQueue {
    struct Node { int data; Node* pre; Node* next; explicit Node(int d = 0) : data(d), pre(this), next(this) {} };
public:
    LinkQueue() : head_(new Node()) {}
    ~LinkQueue() {
        Node* p = head_->next;
        while (p != head_) { Node* n = p->next; delete p; p = n; }
        delete head_;
    }
    LinkQueue(const LinkQueue&) = delete;
    LinkQueue& operator=(const LinkQueue&) = delete;

    void push(int v) {                  // insert before sentinel = tail
        Node* n = new Node(v);
        n->pre = head_->pre;
        n->next = head_;
        head_->pre->next = n;
        head_->pre = n;
    }
    void pop() {
        Node* p = head_->next;
        if (p == head_) throw std::runtime_error("queue empty");
        head_->next = p->next;
        p->next->pre = head_;
        delete p;
    }
    int front() const { if (empty()) throw std::runtime_error("queue empty"); return head_->next->data; }
    int back()  const { if (empty()) throw std::runtime_error("queue empty"); return head_->pre->data; }
    bool empty() const { return head_->next == head_; }
private:
    Node* head_;
};
```

## Queue from two stacks (P40, LeetCode 232)
`in` receives pushes. For pop/peek, if `out` is empty, move **all** of `in` into `out` (reversing
the order). Each element moves at most once → **amortized O(1)**.

![Queue built from two stacks](images/dsa-06-two-stacks.svg)

```cpp
#include <stack>

class MyQueue {
public:
    void push(int x) { in_.push(x); }
    int pop() { int v = peek(); out_.pop(); return v; }
    int peek() {
        if (out_.empty()) while (!in_.empty()) { out_.push(in_.top()); in_.pop(); }
        return out_.top();
    }
    bool empty() const { return in_.empty() && out_.empty(); }
private:
    std::stack<int> in_, out_;
};
```

## Stack from two queues (P41, LeetCode 225)
On push, put `x` into the empty queue `q2`, move all of `q1` behind it, then swap `q1`/`q2`.
`q1`'s front is always the top. Push O(n), pop/top O(1). (A single queue also works: push, then
rotate the previous `n-1` elements to the back.)
```cpp
#include <queue>
#include <utility>

class MyStack {
public:
    void push(int x) {
        q2_.push(x);
        while (!q1_.empty()) { q2_.push(q1_.front()); q1_.pop(); }
        std::swap(q1_, q2_);
    }
    int pop() { int v = q1_.front(); q1_.pop(); return v; }
    int top() const { return q1_.front(); }
    bool empty() const { return q1_.empty(); }
private:
    std::queue<int> q1_, q2_;
};
```

</div>

<div class="lang-zh">

# 06 — 佇列（P37–P41）

← [05 堆疊與運算式問題](topic.html?c=ds&t=stack) · 下一篇：[07 二分搜尋與遞迴](topic.html?c=ds&t=binary-search) · 另見 [BFS (LeetCode)](topic.html?t=bfs)

## 概念
**FIFO**（先進先出）。尾端 `push`、前端 `pop`，皆為 O(1)。
用於 BFS、工作排程、緩衝區、生產者–消費者流程。

## 環形佇列（P37–P38）
一般陣列佇列 pop 後，`front` 前面的空間會被浪費。**環形緩衝區** 用 `% cap` 讓索引繞回。
- 空：`front == rear`
- 滿：`(rear + 1) % cap == front`，**刻意空出一格** 來區分滿與空（另一種做法是額外維護 `size`）。

![以 front/rear 索引實作的環狀佇列](images/dsa-06-circular-queue.svg)


```cpp
#include <stdexcept>

class CircularQueue {
public:
    explicit CircularQueue(int cap = 10) : q_(new int[cap]), cap_(cap), front_(0), rear_(0) {}
    ~CircularQueue() { delete[] q_; }
    CircularQueue(const CircularQueue&) = delete;
    CircularQueue& operator=(const CircularQueue&) = delete;

    void push(int v) {
        if ((rear_ + 1) % cap_ == front_) expand();
        q_[rear_] = v;
        rear_ = (rear_ + 1) % cap_;
    }
    void pop() {
        if (empty()) throw std::runtime_error("queue empty");
        front_ = (front_ + 1) % cap_;
    }
    int front() const { if (empty()) throw std::runtime_error("queue empty"); return q_[front_]; }
    int back()  const { if (empty()) throw std::runtime_error("queue empty"); return q_[(rear_ - 1 + cap_) % cap_]; }
    bool empty() const { return front_ == rear_; }
    int size() const { return (rear_ - front_ + cap_) % cap_; }
private:
    void expand() {                     // 依邏輯順序複製，直接 memcpy 是錯的
        int* p = new int[2 * cap_];
        int n = 0;
        for (int i = front_; i != rear_; i = (i + 1) % cap_) p[n++] = q_[i];
        delete[] q_;
        q_ = p;
        cap_ *= 2;
        front_ = 0;
        rear_ = n;
    }
    int* q_;
    int cap_, front_, rear_;
};
```
**易錯點：** `back()` 必須用 `(rear - 1 + cap) % cap`，`rear == 0` 時只寫 `rear - 1` 會得到 −1。

## 鏈式佇列（P39）
用帶哨兵的 **雙向循環串列**（或有頭尾指標的單向串列）：尾端 push、頭端 pop，皆為 O(1)。
```cpp
#include <stdexcept>

class LinkQueue {
    struct Node { int data; Node* pre; Node* next; explicit Node(int d = 0) : data(d), pre(this), next(this) {} };
public:
    LinkQueue() : head_(new Node()) {}
    ~LinkQueue() {
        Node* p = head_->next;
        while (p != head_) { Node* n = p->next; delete p; p = n; }
        delete head_;
    }
    LinkQueue(const LinkQueue&) = delete;
    LinkQueue& operator=(const LinkQueue&) = delete;

    void push(int v) {                  // 插在哨兵前 = 尾端
        Node* n = new Node(v);
        n->pre = head_->pre;
        n->next = head_;
        head_->pre->next = n;
        head_->pre = n;
    }
    void pop() {
        Node* p = head_->next;
        if (p == head_) throw std::runtime_error("queue empty");
        head_->next = p->next;
        p->next->pre = head_;
        delete p;
    }
    int front() const { if (empty()) throw std::runtime_error("queue empty"); return head_->next->data; }
    int back()  const { if (empty()) throw std::runtime_error("queue empty"); return head_->pre->data; }
    bool empty() const { return head_->next == head_; }
private:
    Node* head_;
};
```

## 兩個堆疊實作佇列（P40，LeetCode 232）
`in` 負責接收 push。pop/peek 時若 `out` 為空，就把 `in` **全部** 搬到 `out`（順序反轉）。
每個元素最多搬一次 → **攤銷 O(1)**。

![用兩個堆疊實作佇列](images/dsa-06-two-stacks.svg)

```cpp
#include <stack>

class MyQueue {
public:
    void push(int x) { in_.push(x); }
    int pop() { int v = peek(); out_.pop(); return v; }
    int peek() {
        if (out_.empty()) while (!in_.empty()) { out_.push(in_.top()); in_.pop(); }
        return out_.top();
    }
    bool empty() const { return in_.empty() && out_.empty(); }
private:
    std::stack<int> in_, out_;
};
```

## 兩個佇列實作堆疊（P41，LeetCode 225）
push 時把 `x` 放進空的 `q2`，把 `q1` 全部搬到它後面，再交換 `q1`/`q2`。`q1` 的前端永遠是頂端。
push O(n)、pop/top O(1)。（單一佇列也可以：push 後把前面 `n-1` 個元素輪轉到尾端。）
```cpp
#include <queue>
#include <utility>

class MyStack {
public:
    void push(int x) {
        q2_.push(x);
        while (!q1_.empty()) { q2_.push(q1_.front()); q1_.pop(); }
        std::swap(q1_, q2_);
    }
    int pop() { int v = q1_.front(); q1_.pop(); return v; }
    int top() const { return q1_.front(); }
    bool empty() const { return q1_.empty(); }
private:
    std::queue<int> q1_, q2_;
};
```

</div>
