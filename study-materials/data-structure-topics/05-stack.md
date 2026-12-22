---
title: "05 Stack"
num: "05"
label_en: "Stack & expression problems"
label_zh: "堆疊與運算式問題"
episodes: "P30–P36"
source: "Obsidian: C++ DSA Course/05-stack.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 05 — Stack & expression problems (P30–P36)

← [04 Circular & doubly linked lists, Josephus](topic.html?c=ds&t=circular-doubly-list) · next: [06 Queue](topic.html?c=ds&t=queue) · see also [Stack & Monotonic Stack (LeetCode)](topic.html?t=stack)

## Concept
**LIFO** (last in, first out). Only the top is accessible: `push`, `pop`, `top`, `empty` — all O(1).
Used for function calls, undo, bracket matching, expression evaluation, DFS, and monotonic-stack problems.

## Array-based stack (P31)

![Array stack push/pop and RPN evaluation trace](images/dsa-05-stack.svg)

```cpp
#include <stdexcept>

class SeqStack {
public:
    explicit SeqStack(int cap = 10) : s_(new int[cap]), top_(0), cap_(cap) {}
    ~SeqStack() { delete[] s_; }
    SeqStack(const SeqStack&) = delete;
    SeqStack& operator=(const SeqStack&) = delete;

    void push(int v) {
        if (top_ == cap_) expand(2 * cap_);
        s_[top_++] = v;
    }
    void pop() {
        if (top_ == 0) throw std::runtime_error("stack empty");
        --top_;
    }
    int top() const {
        if (top_ == 0) throw std::runtime_error("stack empty");
        return s_[top_ - 1];
    }
    bool empty() const { return top_ == 0; }
    int size() const { return top_; }
private:
    void expand(int n) {
        int* p = new int[n];
        for (int i = 0; i < top_; ++i) p[i] = s_[i];
        delete[] s_;
        s_ = p;
        cap_ = n;
    }
    int* s_;
    int top_;    // index of next free slot == size
    int cap_;
};
```

## Linked stack (P32)
Push and pop at the **head** of a list (with a sentinel) — both O(1), no capacity limit.
```cpp
#include <stdexcept>

class LinkStack {
    struct Node { int data; Node* next; Node(int d, Node* n) : data(d), next(n) {} };
public:
    LinkStack() : head_(new Node(0, nullptr)), size_(0) {}
    ~LinkStack() { while (head_) { Node* n = head_->next; delete head_; head_ = n; } }
    LinkStack(const LinkStack&) = delete;
    LinkStack& operator=(const LinkStack&) = delete;

    void push(int v) { head_->next = new Node(v, head_->next); ++size_; }
    void pop() {
        Node* p = head_->next;
        if (!p) throw std::runtime_error("stack empty");
        head_->next = p->next;
        delete p;
        --size_;
    }
    int top() const {
        if (!head_->next) throw std::runtime_error("stack empty");
        return head_->next->data;
    }
    bool empty() const { return head_->next == nullptr; }
    int size() const { return size_; }
private:
    Node* head_;
    int size_;
};
```

## Bracket matching (P33, LeetCode 20)
Push opening brackets; on a closing bracket, the top must be its partner.
Full solution (Python + C++): [1. Valid Parentheses](topic.html?t=stack#1-valid-parentheses).

## Evaluate Reverse Polish Notation (P34, LeetCode 150)
Operand → push. Operator → pop **right** then **left**, compute `left op right`, push result.
```cpp
#include <stack>
#include <string>
#include <vector>

int evalRPN(const std::vector<std::string>& tokens) {
    std::stack<long long> st;
    for (const auto& t : tokens) {
        if (t.size() == 1 && std::string("+-*/").find(t[0]) != std::string::npos) {
            long long r = st.top(); st.pop();
            long long l = st.top(); st.pop();
            switch (t[0]) {
                case '+': st.push(l + r); break;
                case '-': st.push(l - r); break;
                case '*': st.push(l * r); break;
                case '/': st.push(l / r); break;
            }
        } else {
            st.push(std::stoll(t));
        }
    }
    return static_cast<int>(st.top());
}
```

## Infix → postfix (P35–P36) — shunting-yard
Scan left to right:
1. **Number** → output.
2. **`(`** → push.
3. **`)`** → pop to output until `(`; discard the `(`.
4. **Operator `op`** → while the top is an operator with priority **≥** `op` (and not `(`), pop
   it to output; then push `op`. (`≥` gives left-associativity.)
5. At the end, pop everything to output.

Example: `(1+2)*(3+4)` → `1 2 + 3 4 + *`.

![Shunting-yard trace for a+b*(c-d)](images/dsa-05-shunting-yard.svg)

```cpp
#include <cctype>
#include <stack>
#include <string>

static int prio(char op) { return (op == '*' || op == '/') ? 2 : (op == '+' || op == '-') ? 1 : 0; }

std::string toPostfix(const std::string& expr) {    // single-digit operands for brevity
    std::string out;
    std::stack<char> ops;
    for (char c : expr) {
        if (std::isdigit(static_cast<unsigned char>(c))) { out += c; out += ' '; }
        else if (c == '(') ops.push(c);
        else if (c == ')') {
            while (ops.top() != '(') { out += ops.top(); out += ' '; ops.pop(); }
            ops.pop();
        } else if (prio(c) > 0) {
            while (!ops.empty() && ops.top() != '(' && prio(ops.top()) >= prio(c)) {
                out += ops.top(); out += ' '; ops.pop();
            }
            ops.push(c);
        }
    }
    while (!ops.empty()) { out += ops.top(); out += ' '; ops.pop(); }
    return out;
}
```
Infix → postfix → evaluate with RPN = a full calculator in O(n).

</div>

<div class="lang-zh">

# 05 — 堆疊與運算式問題（P30–P36）

← [04 循環與雙向鏈結串列、約瑟夫環](topic.html?c=ds&t=circular-doubly-list) · 下一篇：[06 佇列](topic.html?c=ds&t=queue) · 另見 [Stack & Monotonic Stack (LeetCode)](topic.html?t=stack)

## 概念
**LIFO**（後進先出）。只能存取頂端：`push`、`pop`、`top`、`empty`，皆為 O(1)。
用於函式呼叫、復原（undo）、括號匹配、運算式求值、DFS、單調堆疊題。

## 順序堆疊（P31）

![陣列堆疊的 push/pop 與後綴運算式求值過程](images/dsa-05-stack.svg)

```cpp
#include <stdexcept>

class SeqStack {
public:
    explicit SeqStack(int cap = 10) : s_(new int[cap]), top_(0), cap_(cap) {}
    ~SeqStack() { delete[] s_; }
    SeqStack(const SeqStack&) = delete;
    SeqStack& operator=(const SeqStack&) = delete;

    void push(int v) {
        if (top_ == cap_) expand(2 * cap_);
        s_[top_++] = v;
    }
    void pop() {
        if (top_ == 0) throw std::runtime_error("stack empty");
        --top_;
    }
    int top() const {
        if (top_ == 0) throw std::runtime_error("stack empty");
        return s_[top_ - 1];
    }
    bool empty() const { return top_ == 0; }
    int size() const { return top_; }
private:
    void expand(int n) {
        int* p = new int[n];
        for (int i = 0; i < top_; ++i) p[i] = s_[i];
        delete[] s_;
        s_ = p;
        cap_ = n;
    }
    int* s_;
    int top_;    // 下一個空位的索引 == 元素數
    int cap_;
};
```

## 鏈式堆疊（P32）
在串列的 **頭部**（有哨兵）push 與 pop，皆為 O(1)，沒有容量限制。
```cpp
#include <stdexcept>

class LinkStack {
    struct Node { int data; Node* next; Node(int d, Node* n) : data(d), next(n) {} };
public:
    LinkStack() : head_(new Node(0, nullptr)), size_(0) {}
    ~LinkStack() { while (head_) { Node* n = head_->next; delete head_; head_ = n; } }
    LinkStack(const LinkStack&) = delete;
    LinkStack& operator=(const LinkStack&) = delete;

    void push(int v) { head_->next = new Node(v, head_->next); ++size_; }
    void pop() {
        Node* p = head_->next;
        if (!p) throw std::runtime_error("stack empty");
        head_->next = p->next;
        delete p;
        --size_;
    }
    int top() const {
        if (!head_->next) throw std::runtime_error("stack empty");
        return head_->next->data;
    }
    bool empty() const { return head_->next == nullptr; }
    int size() const { return size_; }
private:
    Node* head_;
    int size_;
};
```

## 括號匹配（P33，LeetCode 20）
左括號入堆疊；遇到右括號時，頂端必須是對應的左括號。
完整解法（Python + C++）：[1. Valid Parentheses](topic.html?t=stack#1-valid-parentheses)。

## 逆波蘭表示式求值（P34，LeetCode 150）
運算元 → 入堆疊。運算子 → 先彈出 **右** 再彈出 **左**，計算 `left op right` 後把結果入堆疊。
```cpp
#include <stack>
#include <string>
#include <vector>

int evalRPN(const std::vector<std::string>& tokens) {
    std::stack<long long> st;
    for (const auto& t : tokens) {
        if (t.size() == 1 && std::string("+-*/").find(t[0]) != std::string::npos) {
            long long r = st.top(); st.pop();
            long long l = st.top(); st.pop();
            switch (t[0]) {
                case '+': st.push(l + r); break;
                case '-': st.push(l - r); break;
                case '*': st.push(l * r); break;
                case '/': st.push(l / r); break;
            }
        } else {
            st.push(std::stoll(t));
        }
    }
    return static_cast<int>(st.top());
}
```

## 中序轉後序（P35–P36）— 調度場演算法
由左到右掃描：
1. **數字** → 輸出。
2. **`(`** → 入堆疊。
3. **`)`** → 彈出到輸出直到遇見 `(`，丟棄 `(`。
4. **運算子 `op`** → 當頂端是優先權 **≥** `op` 的運算子（且不是 `(`）時持續彈出到輸出；再把 `op` 入堆疊。（用 `≥` 才是左結合。）
5. 結束時把剩下的全部彈出到輸出。

例：`(1+2)*(3+4)` → `1 2 + 3 4 + *`。

![調度場演算法轉換 a+b*(c-d) 的過程](images/dsa-05-shunting-yard.svg)

```cpp
#include <cctype>
#include <stack>
#include <string>

static int prio(char op) { return (op == '*' || op == '/') ? 2 : (op == '+' || op == '-') ? 1 : 0; }

std::string toPostfix(const std::string& expr) {    // 為簡潔只處理個位數
    std::string out;
    std::stack<char> ops;
    for (char c : expr) {
        if (std::isdigit(static_cast<unsigned char>(c))) { out += c; out += ' '; }
        else if (c == '(') ops.push(c);
        else if (c == ')') {
            while (ops.top() != '(') { out += ops.top(); out += ' '; ops.pop(); }
            ops.pop();
        } else if (prio(c) > 0) {
            while (!ops.empty() && ops.top() != '(' && prio(ops.top()) >= prio(c)) {
                out += ops.top(); out += ' '; ops.pop();
            }
            ops.push(c);
        }
    }
    while (!ops.empty()) { out += ops.top(); out += ' '; ops.pop(); }
    return out;
}
```
中序 → 後序 → 用 RPN 求值，就是一個 O(n) 的完整計算機。

</div>
