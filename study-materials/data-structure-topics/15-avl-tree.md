---
title: "15 AVL Tree"
num: "15"
label_en: "AVL tree"
label_zh: "AVL 樹"
episodes: "P119–P122"
source: "Obsidian: C++ DSA Course/15-avl-tree.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 15 — AVL tree (P119–P122)

← [14 Binary tree & BST](topic.html?c=ds&t=bst) · next: [16 Red-black tree](topic.html?c=ds&t=red-black-tree)

## Idea (P119)
A BST where every node satisfies `|height(left) - height(right)| ≤ 1`. Height stays ≤ ~1.44 log₂ n,
so search/insert/delete are **O(log n)** in the worst case. Each node stores its height; after an
insert/delete, walk back up and **rotate** any node whose balance factor reaches ±2.

## The four imbalance cases
Let `n` be the lowest unbalanced node.

| Case | Shape | Fix |
|---|---|---|
| **LL** | left child's **left** subtree too tall | **right rotation** at `n` |
| **RR** | right child's **right** subtree too tall | **left rotation** at `n` |
| **LR** | left child's **right** subtree too tall | left-rotate `n->left`, then right-rotate `n` |
| **RL** | right child's **left** subtree too tall | right-rotate `n->right`, then left-rotate `n` |

![AVL rotations: LL needs a right rotation, LR needs left then right](images/dsa-15-avl-rotations.svg)


```
Right rotation (LL):          Left rotation (RR):
      n            c            n                c
     / \          / \          / \              / \
    c   T3  →   T1   n        T1  c      →     n   T3
   / \              / \          / \          / \
  T1  T2          T2  T3        T2  T3       T1  T2
```

## Implementation (P120–P122)
```cpp
#include <algorithm>

struct AVLNode {
    int val, height;
    AVLNode *left, *right;
    explicit AVLNode(int v) : val(v), height(1), left(nullptr), right(nullptr) {}
};

class AVLTree {
public:
    ~AVLTree() { destroy(root_); }
    void insert(int v) { root_ = insert(root_, v); }
    void remove(int v) { root_ = remove(root_, v); }
    AVLNode* root() const { return root_; }

private:
    static int h(AVLNode* n) { return n ? n->height : 0; }
    static void update(AVLNode* n) { n->height = 1 + std::max(h(n->left), h(n->right)); }

    static AVLNode* rightRotate(AVLNode* n) {     // LL
        AVLNode* c = n->left;
        n->left = c->right;
        c->right = n;
        update(n);                                // n is now lower: update it first
        update(c);
        return c;
    }
    static AVLNode* leftRotate(AVLNode* n) {      // RR
        AVLNode* c = n->right;
        n->right = c->left;
        c->left = n;
        update(n);
        update(c);
        return c;
    }
    static AVLNode* leftRightRotate(AVLNode* n) { n->left = leftRotate(n->left);   return rightRotate(n); }
    static AVLNode* rightLeftRotate(AVLNode* n) { n->right = rightRotate(n->right); return leftRotate(n); }

    static AVLNode* balance(AVLNode* n) {
        update(n);
        int bf = h(n->left) - h(n->right);
        if (bf > 1)                                // left heavy
            return h(n->left->left) >= h(n->left->right) ? rightRotate(n) : leftRightRotate(n);
        if (bf < -1)                               // right heavy
            return h(n->right->right) >= h(n->right->left) ? leftRotate(n) : rightLeftRotate(n);
        return n;
    }

    static AVLNode* insert(AVLNode* n, int v) {
        if (!n) return new AVLNode(v);
        if (v < n->val)      n->left  = insert(n->left, v);
        else if (v > n->val) n->right = insert(n->right, v);
        else return n;                             // duplicate
        return balance(n);                         // rebalance on the way back up
    }

    static AVLNode* remove(AVLNode* n, int v) {
        if (!n) return nullptr;
        if (v < n->val)      n->left  = remove(n->left, v);
        else if (v > n->val) n->right = remove(n->right, v);
        else {
            if (n->left && n->right) {
                // replace from the taller side to reduce rotations
                if (h(n->left) >= h(n->right)) {
                    AVLNode* pre = n->left;
                    while (pre->right) pre = pre->right;
                    n->val = pre->val;
                    n->left = remove(n->left, pre->val);
                } else {
                    AVLNode* suc = n->right;
                    while (suc->left) suc = suc->left;
                    n->val = suc->val;
                    n->right = remove(n->right, suc->val);
                }
            } else {
                AVLNode* child = n->left ? n->left : n->right;
                delete n;
                return child;
            }
        }
        return balance(n);
    }

    static void destroy(AVLNode* n) { if (!n) return; destroy(n->left); destroy(n->right); delete n; }

    AVLNode* root_ = nullptr;
};
```
**Notes**
- Insert needs **at most one** (single or double) rotation; delete may rotate at every level up
  to the root (O(log n) rotations).
- The `>=` in `balance` matters for delete: when the child's two subtrees are equally tall, a
  single rotation is correct and a double rotation would break balance.
- Test: insert 1..10 in order → a plain BST becomes a list of height 10, while the AVL tree has
  height 4.

</div>

<div class="lang-zh">

# 15 — AVL 樹（P119–P122）

← [14 二元樹與 BST](topic.html?c=ds&t=bst) · 下一篇：[16 紅黑樹](topic.html?c=ds&t=red-black-tree)

## 概念（P119）
每個節點都滿足 `|height(left) - height(right)| ≤ 1` 的 BST。高度維持在約 1.44 log₂ n 以下，
所以搜尋／插入／刪除在最壞情況下都是 **O(log n)**。每個節點記錄自己的高度；插入／刪除後往上回溯，
對平衡因子達到 ±2 的節點進行 **旋轉**。

## 四種失衡情況
設 `n` 為最低的失衡節點。

| 情況 | 形狀 | 修正 |
|---|---|---|
| **LL** | 左子的 **左** 子樹太高 | 在 `n` **右旋** |
| **RR** | 右子的 **右** 子樹太高 | 在 `n` **左旋** |
| **LR** | 左子的 **右** 子樹太高 | 先左旋 `n->left`，再右旋 `n` |
| **RL** | 右子的 **左** 子樹太高 | 先右旋 `n->right`，再左旋 `n` |

![AVL 旋轉：LL 右旋；LR 先左旋再右旋](images/dsa-15-avl-rotations.svg)


```
右旋（LL）：                  左旋（RR）：
      n            c            n                c
     / \          / \          / \              / \
    c   T3  →   T1   n        T1  c      →     n   T3
   / \              / \          / \          / \
  T1  T2          T2  T3        T2  T3       T1  T2
```

## 實作（P120–P122）
```cpp
#include <algorithm>

struct AVLNode {
    int val, height;
    AVLNode *left, *right;
    explicit AVLNode(int v) : val(v), height(1), left(nullptr), right(nullptr) {}
};

class AVLTree {
public:
    ~AVLTree() { destroy(root_); }
    void insert(int v) { root_ = insert(root_, v); }
    void remove(int v) { root_ = remove(root_, v); }
    AVLNode* root() const { return root_; }

private:
    static int h(AVLNode* n) { return n ? n->height : 0; }
    static void update(AVLNode* n) { n->height = 1 + std::max(h(n->left), h(n->right)); }

    static AVLNode* rightRotate(AVLNode* n) {     // LL
        AVLNode* c = n->left;
        n->left = c->right;
        c->right = n;
        update(n);                                // n 變成較低的節點，要先更新
        update(c);
        return c;
    }
    static AVLNode* leftRotate(AVLNode* n) {      // RR
        AVLNode* c = n->right;
        n->right = c->left;
        c->left = n;
        update(n);
        update(c);
        return c;
    }
    static AVLNode* leftRightRotate(AVLNode* n) { n->left = leftRotate(n->left);   return rightRotate(n); }
    static AVLNode* rightLeftRotate(AVLNode* n) { n->right = rightRotate(n->right); return leftRotate(n); }

    static AVLNode* balance(AVLNode* n) {
        update(n);
        int bf = h(n->left) - h(n->right);
        if (bf > 1)                                // 左邊太重
            return h(n->left->left) >= h(n->left->right) ? rightRotate(n) : leftRightRotate(n);
        if (bf < -1)                               // 右邊太重
            return h(n->right->right) >= h(n->right->left) ? leftRotate(n) : rightLeftRotate(n);
        return n;
    }

    static AVLNode* insert(AVLNode* n, int v) {
        if (!n) return new AVLNode(v);
        if (v < n->val)      n->left  = insert(n->left, v);
        else if (v > n->val) n->right = insert(n->right, v);
        else return n;                             // 重複
        return balance(n);                         // 回溯時重新平衡
    }

    static AVLNode* remove(AVLNode* n, int v) {
        if (!n) return nullptr;
        if (v < n->val)      n->left  = remove(n->left, v);
        else if (v > n->val) n->right = remove(n->right, v);
        else {
            if (n->left && n->right) {
                // 從較高的一側取代，減少旋轉
                if (h(n->left) >= h(n->right)) {
                    AVLNode* pre = n->left;
                    while (pre->right) pre = pre->right;
                    n->val = pre->val;
                    n->left = remove(n->left, pre->val);
                } else {
                    AVLNode* suc = n->right;
                    while (suc->left) suc = suc->left;
                    n->val = suc->val;
                    n->right = remove(n->right, suc->val);
                }
            } else {
                AVLNode* child = n->left ? n->left : n->right;
                delete n;
                return child;
            }
        }
        return balance(n);
    }

    static void destroy(AVLNode* n) { if (!n) return; destroy(n->left); destroy(n->right); delete n; }

    AVLNode* root_ = nullptr;
};
```
**備註**
- 插入 **最多只需一次**（單或雙）旋轉；刪除可能一路旋轉到根（O(log n) 次）。
- `balance` 中的 `>=` 對刪除很重要：當子節點的兩棵子樹一樣高時，單旋轉才正確，雙旋轉會破壞平衡。
- 測試：依序插入 1..10 → 普通 BST 退化成高度 10 的串列，AVL 樹高度只有 4。

</div>
