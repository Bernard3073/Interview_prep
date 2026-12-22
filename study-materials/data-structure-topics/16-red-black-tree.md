---
title: "16 Red-Black Tree"
num: "16"
label_en: "Red-black tree"
label_zh: "紅黑樹"
episodes: "P123–P130"
source: "Obsidian: C++ DSA Course/16-red-black-tree.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 16 — Red-black tree (P123–P130)

← [15 AVL tree](topic.html?c=ds&t=avl-tree) · next: [17 B-tree & B+ tree](topic.html?c=ds&t=b-tree)

## Properties (P123)
1. Every node is **red** or **black**.
2. The **root** is black.
3. Every leaf (`nullptr`, NIL) is black.
4. A red node's children are **black** (no two reds in a row).
5. Every path from a node down to its NIL leaves has the **same number of black nodes** (black height).

⇒ The longest path ≤ 2 × the shortest path, so height ≤ 2 log₂(n+1) → **O(log n)**.

![A valid red-black tree and its five properties](images/dsa-16-rb-example.svg)


## AVL vs. red-black
| | AVL | Red-black |
|---|---|---|
| Balance | strict (heights differ ≤ 1) | loose (longest ≤ 2× shortest) |
| Lookup | slightly faster (shorter tree) | slightly slower |
| Rotations on insert | ≤ 2 | ≤ 2 |
| Rotations on delete | up to O(log n) | **≤ 3** |
| Best for | read-heavy | write-heavy / general |

Used by `std::map`/`set`/`multimap`, Java `TreeMap`, the Linux CFS scheduler, epoll, nginx timers.

## Insert (P124–P126)
New nodes are **red** (this never breaks property 5). Only property 4 can break, when the parent
is red. Let `p` = parent, `g` = grandparent, `u` = uncle:

| Case | Condition | Fix |
|---|---|---|
| 1 | uncle **red** | recolor: `p`, `u` → black, `g` → red; continue from `g` |
| 2 | uncle black, node is an **inner** child (zig-zag) | rotate at `p` to make it case 3 |
| 3 | uncle black, node is an **outer** child (straight line) | `p` → black, `g` → red, rotate at `g` |

Finally make the root black.

![Red-black insert fix-up cases](images/dsa-16-rb-insert.svg)


## Delete (P127–P130)
Reduce to deleting a node with **at most one child** (swap in the predecessor's value if it has
two). Then:
- Node is **red** → just remove it.
- Node is black with a (necessarily red) child → replace it with the child and color it black.
- Node is a **black leaf** → its path loses one black ("double black"), so fix up with sibling `w`:

| Case | Sibling `w` | Fix |
|---|---|---|
| 1 | **red** | `w` → black, parent → red, rotate parent toward x; becomes case 2/3/4 |
| 2 | black, both children black | `w` → red; move the problem up to the parent |
| 3 | black, **near** child red, far child black | rotate at `w` so the red child is far; becomes case 4 |
| 4 | black, **far** child red | `w` takes parent's color, parent → black, far child → black, rotate parent; done |

## Implementation
```cpp
#include <iostream>

class RBTree {
    enum Color { RED, BLACK };
    struct Node {
        int val; Color color;
        Node *left, *right, *parent;
        Node(int v, Node* p) : val(v), color(RED), left(nullptr), right(nullptr), parent(p) {}
    };
public:
    ~RBTree() { destroy(root_); }
    void insert(int v);
    void remove(int v);
    void inorder() const { inorder(root_); std::cout << '\n'; }

private:
    static Color color(Node* n) { return n ? n->color : BLACK; }   // NIL is black

    void rotateLeft(Node* x) {
        Node* y = x->right;
        x->right = y->left;
        if (y->left) y->left->parent = x;
        replaceInParent(x, y);
        y->left = x;
        x->parent = y;
    }
    void rotateRight(Node* x) {
        Node* y = x->left;
        x->left = y->right;
        if (y->right) y->right->parent = x;
        replaceInParent(x, y);
        y->right = x;
        x->parent = y;
    }
    void replaceInParent(Node* oldN, Node* newN) {        // newN takes oldN's place
        if (newN) newN->parent = oldN->parent;
        if (!oldN->parent)                   root_ = newN;
        else if (oldN == oldN->parent->left) oldN->parent->left = newN;
        else                                 oldN->parent->right = newN;
    }

    void fixInsert(Node* z) {
        while (color(z->parent) == RED) {
            Node* p = z->parent;
            Node* g = p->parent;                           // exists: a red parent is never the root
            if (p == g->left) {
                Node* u = g->right;
                if (color(u) == RED) {                     // case 1
                    p->color = BLACK; u->color = BLACK; g->color = RED;
                    z = g;
                } else {
                    if (z == p->right) { rotateLeft(p); z = p; p = z->parent; }   // case 2
                    p->color = BLACK; g->color = RED;      // case 3
                    rotateRight(g);
                }
            } else {                                       // mirror image
                Node* u = g->left;
                if (color(u) == RED) {
                    p->color = BLACK; u->color = BLACK; g->color = RED;
                    z = g;
                } else {
                    if (z == p->left) { rotateRight(p); z = p; p = z->parent; }
                    p->color = BLACK; g->color = RED;
                    rotateLeft(g);
                }
            }
        }
        root_->color = BLACK;
    }

    // x is a black node still in the tree whose path is one black short
    void fixRemove(Node* x) {
        while (x != root_ && color(x) == BLACK) {
            Node* p = x->parent;
            if (x == p->left) {
                Node* w = p->right;
                if (color(w) == RED) {                     // case 1
                    w->color = BLACK; p->color = RED;
                    rotateLeft(p);
                    w = p->right;
                }
                if (color(w->left) == BLACK && color(w->right) == BLACK) {   // case 2
                    w->color = RED;
                    x = p;
                } else {
                    if (color(w->right) == BLACK) {        // case 3
                        w->left->color = BLACK; w->color = RED;
                        rotateRight(w);
                        w = p->right;
                    }
                    w->color = p->color;                   // case 4
                    p->color = BLACK;
                    w->right->color = BLACK;
                    rotateLeft(p);
                    x = root_;
                }
            } else {                                       // mirror image
                Node* w = p->left;
                if (color(w) == RED) {
                    w->color = BLACK; p->color = RED;
                    rotateRight(p);
                    w = p->left;
                }
                if (color(w->left) == BLACK && color(w->right) == BLACK) {
                    w->color = RED;
                    x = p;
                } else {
                    if (color(w->left) == BLACK) {
                        w->right->color = BLACK; w->color = RED;
                        rotateLeft(w);
                        w = p->left;
                    }
                    w->color = p->color;
                    p->color = BLACK;
                    w->left->color = BLACK;
                    rotateRight(p);
                    x = root_;
                }
            }
        }
        x->color = BLACK;
    }

    static void destroy(Node* n) { if (!n) return; destroy(n->left); destroy(n->right); delete n; }
    static void inorder(Node* n) { if (!n) return; inorder(n->left); std::cout << n->val << ' '; inorder(n->right); }

    Node* root_ = nullptr;
};

void RBTree::insert(int v) {
    Node* parent = nullptr;
    Node* cur = root_;
    while (cur) {
        if (v == cur->val) return;
        parent = cur;
        cur = (v < cur->val) ? cur->left : cur->right;
    }
    Node* z = new Node(v, parent);
    if (!parent)              root_ = z;
    else if (v < parent->val) parent->left = z;
    else                      parent->right = z;
    fixInsert(z);
}

void RBTree::remove(int v) {
    Node* z = root_;
    while (z && z->val != v) z = (v < z->val) ? z->left : z->right;
    if (!z) return;

    if (z->left && z->right) {                 // reduce to ≤ 1 child
        Node* pre = z->left;
        while (pre->right) pre = pre->right;
        z->val = pre->val;
        z = pre;
    }
    Node* child = z->left ? z->left : z->right;
    if (child) {                               // z is black, child is red
        replaceInParent(z, child);
        child->color = BLACK;
    } else {
        if (z->color == BLACK) fixRemove(z);   // fix while z still holds its place
        replaceInParent(z, nullptr);
    }
    delete z;
}
```
**Testing tip:** after random inserts and deletes, check that (a) the in-order output is sorted,
(b) no red node has a red child, and (c) every root-to-NIL path has the same black count.

</div>

<div class="lang-zh">

# 16 — 紅黑樹（P123–P130）

← [15 AVL 樹](topic.html?c=ds&t=avl-tree) · 下一篇：[17 B 樹與 B+ 樹](topic.html?c=ds&t=b-tree)

## 性質（P123）
1. 每個節點是 **紅色** 或 **黑色**。
2. **根** 是黑色。
3. 每個葉節點（`nullptr`，NIL）是黑色。
4. 紅色節點的子節點是 **黑色**（不能連續兩個紅色）。
5. 從任一節點到其所有 NIL 葉的路徑上，**黑色節點數相同**（黑高）。

⇒ 最長路徑 ≤ 2 × 最短路徑，所以高度 ≤ 2 log₂(n+1) → **O(log n)**。

![合法的紅黑樹與其五條性質](images/dsa-16-rb-example.svg)


## AVL vs. 紅黑樹
| | AVL | 紅黑樹 |
|---|---|---|
| 平衡程度 | 嚴格（高度差 ≤ 1） | 寬鬆（最長 ≤ 2× 最短） |
| 查找 | 稍快（樹較矮） | 稍慢 |
| 插入旋轉次數 | ≤ 2 | ≤ 2 |
| 刪除旋轉次數 | 最多 O(log n) | **≤ 3** |
| 適用 | 讀多 | 寫多／一般用途 |

應用：`std::map`/`set`/`multimap`、Java `TreeMap`、Linux CFS 排程器、epoll、nginx 計時器。

## 插入（P124–P126）
新節點為 **紅色**（不會破壞性質 5）。只有在父節點是紅色時會破壞性質 4。設 `p` = 父、`g` = 祖父、`u` = 叔叔：

| 情況 | 條件 | 修正 |
|---|---|---|
| 1 | 叔叔 **紅** | 變色：`p`、`u` → 黑，`g` → 紅；從 `g` 繼續 |
| 2 | 叔叔黑，節點是 **內側** 子節點（之字形） | 在 `p` 旋轉，轉成情況 3 |
| 3 | 叔叔黑，節點是 **外側** 子節點（直線） | `p` → 黑，`g` → 紅，在 `g` 旋轉 |

最後把根設為黑色。

![紅黑樹插入後的調整情況](images/dsa-16-rb-insert.svg)


## 刪除（P127–P130）
先轉換成刪除 **最多一個子節點** 的節點（有兩個子節點時換入前驅的值）。接著：
- 節點是 **紅色** → 直接移除。
- 節點是黑色且有一個（必為紅色的）子節點 → 用子節點取代並塗黑。
- 節點是 **黑色葉節點** → 此路徑少一個黑色（「雙黑」），依兄弟節點 `w` 修正：

| 情況 | 兄弟 `w` | 修正 |
|---|---|---|
| 1 | **紅** | `w` → 黑，父 → 紅，父節點朝 x 方向旋轉；轉成情況 2/3/4 |
| 2 | 黑，兩個子節點皆黑 | `w` → 紅；問題上移到父節點 |
| 3 | 黑，**近側** 子紅、遠側子黑 | 在 `w` 旋轉使紅子變成遠側；轉成情況 4 |
| 4 | 黑，**遠側** 子紅 | `w` 取父的顏色，父 → 黑，遠側子 → 黑，旋轉父節點；結束 |

## 實作
```cpp
#include <iostream>

class RBTree {
    enum Color { RED, BLACK };
    struct Node {
        int val; Color color;
        Node *left, *right, *parent;
        Node(int v, Node* p) : val(v), color(RED), left(nullptr), right(nullptr), parent(p) {}
    };
public:
    ~RBTree() { destroy(root_); }
    void insert(int v);
    void remove(int v);
    void inorder() const { inorder(root_); std::cout << '\n'; }

private:
    static Color color(Node* n) { return n ? n->color : BLACK; }   // NIL 為黑

    void rotateLeft(Node* x) {
        Node* y = x->right;
        x->right = y->left;
        if (y->left) y->left->parent = x;
        replaceInParent(x, y);
        y->left = x;
        x->parent = y;
    }
    void rotateRight(Node* x) {
        Node* y = x->left;
        x->left = y->right;
        if (y->right) y->right->parent = x;
        replaceInParent(x, y);
        y->right = x;
        x->parent = y;
    }
    void replaceInParent(Node* oldN, Node* newN) {        // newN 取代 oldN 的位置
        if (newN) newN->parent = oldN->parent;
        if (!oldN->parent)                   root_ = newN;
        else if (oldN == oldN->parent->left) oldN->parent->left = newN;
        else                                 oldN->parent->right = newN;
    }

    void fixInsert(Node* z) {
        while (color(z->parent) == RED) {
            Node* p = z->parent;
            Node* g = p->parent;                           // 必定存在：紅色父節點不會是根
            if (p == g->left) {
                Node* u = g->right;
                if (color(u) == RED) {                     // 情況 1
                    p->color = BLACK; u->color = BLACK; g->color = RED;
                    z = g;
                } else {
                    if (z == p->right) { rotateLeft(p); z = p; p = z->parent; }   // 情況 2
                    p->color = BLACK; g->color = RED;      // 情況 3
                    rotateRight(g);
                }
            } else {                                       // 鏡像
                Node* u = g->left;
                if (color(u) == RED) {
                    p->color = BLACK; u->color = BLACK; g->color = RED;
                    z = g;
                } else {
                    if (z == p->left) { rotateRight(p); z = p; p = z->parent; }
                    p->color = BLACK; g->color = RED;
                    rotateLeft(g);
                }
            }
        }
        root_->color = BLACK;
    }

    // x 是仍在樹中的黑色節點，其路徑少一個黑色
    void fixRemove(Node* x) {
        while (x != root_ && color(x) == BLACK) {
            Node* p = x->parent;
            if (x == p->left) {
                Node* w = p->right;
                if (color(w) == RED) {                     // 情況 1
                    w->color = BLACK; p->color = RED;
                    rotateLeft(p);
                    w = p->right;
                }
                if (color(w->left) == BLACK && color(w->right) == BLACK) {   // 情況 2
                    w->color = RED;
                    x = p;
                } else {
                    if (color(w->right) == BLACK) {        // 情況 3
                        w->left->color = BLACK; w->color = RED;
                        rotateRight(w);
                        w = p->right;
                    }
                    w->color = p->color;                   // 情況 4
                    p->color = BLACK;
                    w->right->color = BLACK;
                    rotateLeft(p);
                    x = root_;
                }
            } else {                                       // 鏡像
                Node* w = p->left;
                if (color(w) == RED) {
                    w->color = BLACK; p->color = RED;
                    rotateRight(p);
                    w = p->left;
                }
                if (color(w->left) == BLACK && color(w->right) == BLACK) {
                    w->color = RED;
                    x = p;
                } else {
                    if (color(w->left) == BLACK) {
                        w->right->color = BLACK; w->color = RED;
                        rotateLeft(w);
                        w = p->left;
                    }
                    w->color = p->color;
                    p->color = BLACK;
                    w->left->color = BLACK;
                    rotateRight(p);
                    x = root_;
                }
            }
        }
        x->color = BLACK;
    }

    static void destroy(Node* n) { if (!n) return; destroy(n->left); destroy(n->right); delete n; }
    static void inorder(Node* n) { if (!n) return; inorder(n->left); std::cout << n->val << ' '; inorder(n->right); }

    Node* root_ = nullptr;
};

void RBTree::insert(int v) {
    Node* parent = nullptr;
    Node* cur = root_;
    while (cur) {
        if (v == cur->val) return;
        parent = cur;
        cur = (v < cur->val) ? cur->left : cur->right;
    }
    Node* z = new Node(v, parent);
    if (!parent)              root_ = z;
    else if (v < parent->val) parent->left = z;
    else                      parent->right = z;
    fixInsert(z);
}

void RBTree::remove(int v) {
    Node* z = root_;
    while (z && z->val != v) z = (v < z->val) ? z->left : z->right;
    if (!z) return;

    if (z->left && z->right) {                 // 轉成最多一個子節點
        Node* pre = z->left;
        while (pre->right) pre = pre->right;
        z->val = pre->val;
        z = pre;
    }
    Node* child = z->left ? z->left : z->right;
    if (child) {                               // z 為黑，child 為紅
        replaceInParent(z, child);
        child->color = BLACK;
    } else {
        if (z->color == BLACK) fixRemove(z);   // 趁 z 還在原位時修正
        replaceInParent(z, nullptr);
    }
    delete z;
}
```
**測試技巧：** 隨機插入與刪除後檢查 (a) 中序輸出已排序、(b) 沒有紅色節點有紅色子節點、(c) 每條根到 NIL 的路徑黑色數相同。

</div>
