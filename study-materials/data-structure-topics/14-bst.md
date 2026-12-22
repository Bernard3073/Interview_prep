---
title: "14 Binary Tree & BST"
num: "14"
label_en: "Binary tree & BST"
label_zh: "二元樹與 BST"
episodes: "P95–P118"
source: "Obsidian: C++ DSA Course/14-bst.md (synced by sync_dsa_from_obsidian.cjs — edit there, not here)"
---

<div class="lang-en">

# 14 — Binary tree & BST (P95–P118)

← [13 Consistent hashing & MD5](topic.html?c=ds&t=consistent-hashing) · next: [15 AVL tree](topic.html?c=ds&t=avl-tree) · see also [DFS (LeetCode)](topic.html?t=dfs), [BFS (LeetCode)](topic.html?t=bfs)

## Terms (P95)
- **Binary tree:** each node has at most two children.
- **Shapes:** perfect, complete, full — see [Binary tree shapes](#binary-tree-shapes) below.
- **Height** h: number of levels. A balanced tree has h ≈ log₂ n.
- **BST:** for every node, *all* left-subtree values < node < *all* right-subtree values.
  **In-order traversal yields sorted order.**
- Search/insert/delete are **O(h)**: O(log n) if balanced, **O(n) if skewed** (inserting sorted
  data builds a linked list). This motivates AVL and red-black trees.

![BST search path and the four traversal orders](images/dsa-14-bst.svg)


```cpp
struct TreeNode {
    int val;
    TreeNode* left;
    TreeNode* right;
    explicit TreeNode(int v) : val(v), left(nullptr), right(nullptr) {}
};
```

## Binary tree shapes
- **Perfect:** every level is completely filled. With h levels, n = 2ʰ − 1 nodes.
  Chinese textbooks call this **滿二元樹**.
- **Complete:** every level is full except possibly the last, and the last level is filled
  **from the left with no gaps**. Every perfect tree is complete.
- **Full** (the usual English meaning): every node has **0 or 2** children. This is *not* the
  same as 滿二元樹, and a full tree need not be complete.

![Perfect, complete, full and non-complete binary trees with their array layouts](images/dsa-14-tree-shapes.svg)

**Why "complete" matters:** number the nodes level by level, left to right, and store node `i`
at `arr[i]`. For a complete tree the array has **no holes**, so no pointers are needed:
- children of `i` → `2i + 1`, `2i + 2`; parent → `(i − 1) / 2`
- A non-complete tree stored this way wastes slots. A skewed tree with n nodes needs about 2ⁿ slots.

This is exactly how a binary heap is stored ([10 Heap, priority queue, heap sort, radix sort](topic.html?c=ds&t=heap-sort-radix)).

**Facts for a complete tree with n nodes (0-based indices):**
- Number of levels = ⌊log₂ n⌋ + 1, so heap push/pop are O(log n).
- Leaves are indices ⌊n/2⌋ … n − 1, and the last internal node is ⌊n/2⌋ − 1. That is where
  bottom-up heapify starts, and the build costs O(n) in total.
- Level d holds at most 2ᵈ nodes.

## Iterative insert / search / delete (P96–P99)

![BST delete: leaf, one child, two children](images/dsa-14-bst-delete.svg)

```cpp
bool bstSearch(TreeNode* root, int v) {
    while (root) {
        if (v == root->val) return true;
        root = (v < root->val) ? root->left : root->right;
    }
    return false;
}

void bstInsert(TreeNode*& root, int v) {
    if (!root) { root = new TreeNode(v); return; }
    TreeNode* parent = nullptr;
    TreeNode* cur = root;
    while (cur) {
        if (v == cur->val) return;                 // no duplicates
        parent = cur;
        cur = (v < cur->val) ? cur->left : cur->right;
    }
    (v < parent->val ? parent->left : parent->right) = new TreeNode(v);
}
```
**Delete — three cases:**
1. **Leaf** → just remove it.
2. **One child** → link the child to the parent.
3. **Two children** → copy the **in-order predecessor** (max of the left subtree) or successor
   into the node, then delete that predecessor, which has at most one child → case 1 or 2.
```cpp
void bstRemove(TreeNode*& root, int v) {
    TreeNode* parent = nullptr;
    TreeNode* cur = root;
    while (cur && cur->val != v) {
        parent = cur;
        cur = (v < cur->val) ? cur->left : cur->right;
    }
    if (!cur) return;                               // not found

    if (cur->left && cur->right) {                  // case 3 → reduce to case 1/2
        parent = cur;
        TreeNode* pre = cur->left;
        while (pre->right) { parent = pre; pre = pre->right; }
        cur->val = pre->val;
        cur = pre;
    }
    TreeNode* child = cur->left ? cur->left : cur->right;   // case 1/2
    if (!parent)                    root = child;
    else if (parent->left == cur)   parent->left = child;
    else                            parent->right = child;
    delete cur;
}
```

## Traversals (P100–P102)
| Order | Visit | Use |
|---|---|---|
| Pre-order | N L R | copy/serialize a tree |
| In-order | L N R | sorted output of a BST |
| Post-order | L R N | free a tree, compute subtree sizes/heights |
| Level-order | by depth (BFS) | shortest depth, print by level |

```cpp
#include <iostream>
#include <queue>

void preorder(TreeNode* n)  { if (!n) return; std::cout << n->val << ' '; preorder(n->left); preorder(n->right); }
void inorder(TreeNode* n)   { if (!n) return; inorder(n->left); std::cout << n->val << ' '; inorder(n->right); }
void postorder(TreeNode* n) { if (!n) return; postorder(n->left); postorder(n->right); std::cout << n->val << ' '; }

int height(TreeNode* n) { return n ? 1 + std::max(height(n->left), height(n->right)) : 0; }
int countNodes(TreeNode* n) { return n ? 1 + countNodes(n->left) + countNodes(n->right) : 0; }

// recursive level-order: print each depth 0..h-1
void printLevel(TreeNode* n, int depth) {
    if (!n) return;
    if (depth == 0) { std::cout << n->val << ' '; return; }
    printLevel(n->left, depth - 1);
    printLevel(n->right, depth - 1);
}
void levelOrderRec(TreeNode* root) {
    for (int d = 0, h = height(root); d < h; ++d) printLevel(root, d);   // O(n·h)
}
```

## Recursive insert / search / delete (P103–P104)
Each recursive call **returns the (possibly new) subtree root**; the parent re-links it. This
removes all the parent-pointer bookkeeping.
```cpp
TreeNode* insertRec(TreeNode* n, int v) {
    if (!n) return new TreeNode(v);
    if (v < n->val)      n->left  = insertRec(n->left, v);
    else if (v > n->val) n->right = insertRec(n->right, v);
    return n;
}

TreeNode* removeRec(TreeNode* n, int v) {
    if (!n) return nullptr;
    if (v < n->val)      n->left  = removeRec(n->left, v);
    else if (v > n->val) n->right = removeRec(n->right, v);
    else {
        if (n->left && n->right) {
            TreeNode* pre = n->left;
            while (pre->right) pre = pre->right;
            n->val = pre->val;
            n->left = removeRec(n->left, pre->val);   // delete the predecessor
        } else {
            TreeNode* child = n->left ? n->left : n->right;
            delete n;
            return child;
        }
    }
    return n;
}
```

## Iterative traversals (P105–P108)
```cpp
#include <iostream>
#include <queue>
#include <stack>

void preorderIter(TreeNode* root) {
    if (!root) return;
    std::stack<TreeNode*> st; st.push(root);
    while (!st.empty()) {
        TreeNode* n = st.top(); st.pop();
        std::cout << n->val << ' ';
        if (n->right) st.push(n->right);        // right first so left pops first
        if (n->left)  st.push(n->left);
    }
}

void inorderIter(TreeNode* root) {
    std::stack<TreeNode*> st;
    TreeNode* cur = root;
    while (cur || !st.empty()) {
        while (cur) { st.push(cur); cur = cur->left; }   // go all the way left
        cur = st.top(); st.pop();
        std::cout << cur->val << ' ';
        cur = cur->right;
    }
}

// post-order = reverse of (N R L): do a modified pre-order into a second stack
void postorderIter(TreeNode* root) {
    if (!root) return;
    std::stack<TreeNode*> s1, s2; s1.push(root);
    while (!s1.empty()) {
        TreeNode* n = s1.top(); s1.pop();
        s2.push(n);
        if (n->left)  s1.push(n->left);
        if (n->right) s1.push(n->right);
    }
    while (!s2.empty()) { std::cout << s2.top()->val << ' '; s2.pop(); }
}

void levelOrder(TreeNode* root) {
    if (!root) return;
    std::queue<TreeNode*> q; q.push(root);
    while (!q.empty()) {
        TreeNode* n = q.front(); q.pop();
        std::cout << n->val << ' ';
        if (n->left)  q.push(n->left);
        if (n->right) q.push(n->right);
    }
}
```

## Classic problems (P109–P117)

### Range search [lo, hi] — in-order with pruning
```cpp
#include <vector>
void rangeSearch(TreeNode* n, int lo, int hi, std::vector<int>& out) {
    if (!n) return;
    if (n->val > lo) rangeSearch(n->left, lo, hi, out);      // left may still have values ≥ lo
    if (n->val >= lo && n->val <= hi) out.push_back(n->val);
    if (n->val < hi) rangeSearch(n->right, lo, hi, out);
}
```

### Is it a valid BST? (LeetCode 98)
Checking only `left < node < right` is **wrong**: a deep left node can still exceed an ancestor.
Pass down bounds, or check that the in-order sequence is strictly increasing.
```cpp
#include <climits>
bool isBST(TreeNode* n, long long lo = LLONG_MIN, long long hi = LLONG_MAX) {
    if (!n) return true;
    if (n->val <= lo || n->val >= hi) return false;
    return isBST(n->left, lo, n->val) && isBST(n->right, n->val, hi);
}
```

### Is `sub` a subtree of `root`? (LeetCode 572)
```cpp
bool sameTree(TreeNode* a, TreeNode* b) {
    if (!a || !b) return a == b;
    return a->val == b->val && sameTree(a->left, b->left) && sameTree(a->right, b->right);
}
bool isSubtree(TreeNode* root, TreeNode* sub) {
    if (!root) return !sub;
    return sameTree(root, sub) || isSubtree(root->left, sub) || isSubtree(root->right, sub);
}
```

### Lowest common ancestor
- **BST (LeetCode 235):** walk from the root; if both values are smaller go left, both larger go
  right, otherwise the current node is the LCA. O(h).
- **General binary tree (LeetCode 236):** post-order; return the node if it is `p` or `q`; if both
  sides return non-null, the current node is the LCA.
```cpp
TreeNode* lcaBST(TreeNode* n, int p, int q) {
    while (n) {
        if (p < n->val && q < n->val)      n = n->left;
        else if (p > n->val && q > n->val) n = n->right;
        else return n;
    }
    return nullptr;
}
TreeNode* lcaTree(TreeNode* n, TreeNode* p, TreeNode* q) {
    if (!n || n == p || n == q) return n;
    TreeNode* l = lcaTree(n->left, p, q);
    TreeNode* r = lcaTree(n->right, p, q);
    return (l && r) ? n : (l ? l : r);
}
```

### Mirror (invert) a tree / check symmetry (LeetCode 226 / 101)
```cpp
#include <utility>
TreeNode* mirror(TreeNode* n) {
    if (!n) return nullptr;
    std::swap(n->left, n->right);
    mirror(n->left);
    mirror(n->right);
    return n;
}
bool isMirror(TreeNode* a, TreeNode* b) {
    if (!a || !b) return a == b;
    return a->val == b->val && isMirror(a->left, b->right) && isMirror(a->right, b->left);
}
bool isSymmetric(TreeNode* root) { return !root || isMirror(root->left, root->right); }
```

### Rebuild from pre-order + in-order (LeetCode 105)
`pre[0]` is the root; find it in `in` at index `k`. The left subtree has `k - inL` nodes. Use a
hash map from value to in-order index → O(n).
```cpp
#include <unordered_map>
#include <vector>

static TreeNode* build(const std::vector<int>& pre, int pL, int pR,
                       int inL, std::unordered_map<int, int>& pos) {
    if (pL > pR) return nullptr;
    TreeNode* n = new TreeNode(pre[pL]);
    int k = pos[pre[pL]];
    int leftSize = k - inL;
    n->left  = build(pre, pL + 1, pL + leftSize, inL, pos);
    n->right = build(pre, pL + leftSize + 1, pR, k + 1, pos);
    return n;
}
TreeNode* buildTree(const std::vector<int>& pre, const std::vector<int>& in) {
    std::unordered_map<int, int> pos;
    for (int i = 0; i < static_cast<int>(in.size()); ++i) pos[in[i]] = i;
    return build(pre, 0, static_cast<int>(pre.size()) - 1, 0, pos);
}
```

### Is it height-balanced? (LeetCode 110)
Post-order returning height, or −1 as soon as any subtree is unbalanced → O(n). Calling
`height()` at every node instead would be O(n²).
```cpp
#include <cstdlib>
int balancedHeight(TreeNode* n) {
    if (!n) return 0;
    int l = balancedHeight(n->left);  if (l < 0) return -1;
    int r = balancedHeight(n->right); if (r < 0) return -1;
    if (std::abs(l - r) > 1) return -1;
    return 1 + std::max(l, r);
}
bool isBalanced(TreeNode* root) { return balancedHeight(root) >= 0; }
```

### k-th largest in a BST (reverse in-order, "k-th from the end of in-order")
Visit **R N L** and count down.
```cpp
void kthLargest(TreeNode* n, int& k, int& ans) {
    if (!n || k <= 0) return;
    kthLargest(n->right, k, ans);
    if (--k == 0) { ans = n->val; return; }
    kthLargest(n->left, k, ans);
}
```

## Construction & destruction (P118)
The destructor must free nodes in **post-order** (children before parent). Recursion on a skewed
tree of 10⁶ nodes can overflow the stack → use an iterative level-order delete.
```cpp
#include <queue>
void destroy(TreeNode* root) {
    if (!root) return;
    std::queue<TreeNode*> q; q.push(root);
    while (!q.empty()) {
        TreeNode* n = q.front(); q.pop();
        if (n->left)  q.push(n->left);
        if (n->right) q.push(n->right);
        delete n;                         // children already queued
    }
}
```
A `BSTree` class should wrap the root, call `destroy` in its destructor, and delete or
deep-copy its copy operations (rule of three/five).

</div>

<div class="lang-zh">

# 14 — 二元樹與 BST（P95–P118）

← [13 一致性雜湊與 MD5](topic.html?c=ds&t=consistent-hashing) · 下一篇：[15 AVL 樹](topic.html?c=ds&t=avl-tree) · 另見 [DFS (LeetCode)](topic.html?t=dfs)、[BFS (LeetCode)](topic.html?t=bfs)

## 名詞（P95）
- **二元樹：** 每個節點最多兩個子節點。
- **形狀：** 完美（滿）、完全、full — 見下方 [二元樹的形狀](#zh-二元樹的形狀)。
- **高度** h：層數。平衡樹的 h ≈ log₂ n。
- **BST：** 對每個節點，左子樹 *所有* 值 < 節點 < 右子樹 *所有* 值。**中序走訪即為排序結果。**
- 搜尋／插入／刪除皆為 **O(h)**：平衡時 O(log n)，**退化時 O(n)**（插入已排序資料會變成鏈結串列）。這就是 AVL 與紅黑樹的動機。

![BST 搜尋路徑與四種走訪順序](images/dsa-14-bst.svg)


```cpp
struct TreeNode {
    int val;
    TreeNode* left;
    TreeNode* right;
    explicit TreeNode(int v) : val(v), left(nullptr), right(nullptr) {}
};
```

## 二元樹的形狀
- **完美二元樹**（中文教材的 **滿二元樹**）：每一層都完全填滿。h 層時共有 n = 2ʰ − 1 個節點。
- **完全二元樹：** 除了最後一層之外每層都是滿的，且最後一層 **從左邊開始連續填入、沒有空缺**。完美二元樹一定是完全二元樹。
- **Full binary tree**（英文常見定義）：每個節點有 **0 或 2 個** 子節點。這 *不* 等於中文的「滿二元樹」，而且 full tree 不一定是完全二元樹。

![完美、完全、full 與非完全二元樹及其陣列配置](images/dsa-14-tree-shapes.svg)

**為什麼「完全」很重要：** 依層序（由上到下、由左到右）編號，把節點 `i` 存在 `arr[i]`。完全二元樹的陣列 **沒有空洞**，因此不需要指標：
- `i` 的子節點 → `2i + 1`、`2i + 2`；父節點 → `(i − 1) / 2`
- 非完全的樹用這種方式儲存會浪費空間。有 n 個節點的退化樹大約需要 2ⁿ 個位置。

二元堆積正是用這種方式儲存（[10 堆積、優先佇列、堆積排序、基數排序](topic.html?c=ds&t=heap-sort-radix)）。

**n 個節點的完全二元樹（索引從 0 開始）：**
- 層數 = ⌊log₂ n⌋ + 1，所以堆積的 push/pop 是 O(log n)。
- 葉節點是索引 ⌊n/2⌋ … n − 1，最後一個內部節點是 ⌊n/2⌋ − 1。由下而上建堆（heapify）從這裡開始，總成本 O(n)。
- 第 d 層最多有 2ᵈ 個節點。

## 非遞迴插入／搜尋／刪除（P96–P99）

![BST 刪除：葉節點、一個子節點、兩個子節點](images/dsa-14-bst-delete.svg)

```cpp
bool bstSearch(TreeNode* root, int v) {
    while (root) {
        if (v == root->val) return true;
        root = (v < root->val) ? root->left : root->right;
    }
    return false;
}

void bstInsert(TreeNode*& root, int v) {
    if (!root) { root = new TreeNode(v); return; }
    TreeNode* parent = nullptr;
    TreeNode* cur = root;
    while (cur) {
        if (v == cur->val) return;                 // 不允許重複
        parent = cur;
        cur = (v < cur->val) ? cur->left : cur->right;
    }
    (v < parent->val ? parent->left : parent->right) = new TreeNode(v);
}
```
**刪除 — 三種情況：**
1. **葉節點** → 直接移除。
2. **一個子節點** → 把子節點接到父節點。
3. **兩個子節點** → 把 **中序前驅**（左子樹最大值）或後繼複製到此節點，再刪除該前驅；前驅最多只有一個子節點 → 變成情況 1 或 2。
```cpp
void bstRemove(TreeNode*& root, int v) {
    TreeNode* parent = nullptr;
    TreeNode* cur = root;
    while (cur && cur->val != v) {
        parent = cur;
        cur = (v < cur->val) ? cur->left : cur->right;
    }
    if (!cur) return;                               // 找不到

    if (cur->left && cur->right) {                  // 情況 3 → 轉成情況 1/2
        parent = cur;
        TreeNode* pre = cur->left;
        while (pre->right) { parent = pre; pre = pre->right; }
        cur->val = pre->val;
        cur = pre;
    }
    TreeNode* child = cur->left ? cur->left : cur->right;   // 情況 1/2
    if (!parent)                    root = child;
    else if (parent->left == cur)   parent->left = child;
    else                            parent->right = child;
    delete cur;
}
```

## 走訪（P100–P102）
| 順序 | 存取 | 用途 |
|---|---|---|
| 前序 | 根 左 右 | 複製／序列化樹 |
| 中序 | 左 根 右 | BST 的排序輸出 |
| 後序 | 左 右 根 | 釋放樹、計算子樹大小／高度 |
| 層序 | 依深度（BFS） | 最淺深度、逐層列印 |

```cpp
#include <iostream>
#include <queue>

void preorder(TreeNode* n)  { if (!n) return; std::cout << n->val << ' '; preorder(n->left); preorder(n->right); }
void inorder(TreeNode* n)   { if (!n) return; inorder(n->left); std::cout << n->val << ' '; inorder(n->right); }
void postorder(TreeNode* n) { if (!n) return; postorder(n->left); postorder(n->right); std::cout << n->val << ' '; }

int height(TreeNode* n) { return n ? 1 + std::max(height(n->left), height(n->right)) : 0; }
int countNodes(TreeNode* n) { return n ? 1 + countNodes(n->left) + countNodes(n->right) : 0; }

// 遞迴層序：依序列印深度 0..h-1
void printLevel(TreeNode* n, int depth) {
    if (!n) return;
    if (depth == 0) { std::cout << n->val << ' '; return; }
    printLevel(n->left, depth - 1);
    printLevel(n->right, depth - 1);
}
void levelOrderRec(TreeNode* root) {
    for (int d = 0, h = height(root); d < h; ++d) printLevel(root, d);   // O(n·h)
}
```

## 遞迴插入／搜尋／刪除（P103–P104）
每次遞迴呼叫 **回傳（可能是新的）子樹根**，由父節點重新接上。這樣就不需要維護父指標。
```cpp
TreeNode* insertRec(TreeNode* n, int v) {
    if (!n) return new TreeNode(v);
    if (v < n->val)      n->left  = insertRec(n->left, v);
    else if (v > n->val) n->right = insertRec(n->right, v);
    return n;
}

TreeNode* removeRec(TreeNode* n, int v) {
    if (!n) return nullptr;
    if (v < n->val)      n->left  = removeRec(n->left, v);
    else if (v > n->val) n->right = removeRec(n->right, v);
    else {
        if (n->left && n->right) {
            TreeNode* pre = n->left;
            while (pre->right) pre = pre->right;
            n->val = pre->val;
            n->left = removeRec(n->left, pre->val);   // 刪除前驅
        } else {
            TreeNode* child = n->left ? n->left : n->right;
            delete n;
            return child;
        }
    }
    return n;
}
```

## 非遞迴走訪（P105–P108）
```cpp
#include <iostream>
#include <queue>
#include <stack>

void preorderIter(TreeNode* root) {
    if (!root) return;
    std::stack<TreeNode*> st; st.push(root);
    while (!st.empty()) {
        TreeNode* n = st.top(); st.pop();
        std::cout << n->val << ' ';
        if (n->right) st.push(n->right);        // 先放右，才會先彈出左
        if (n->left)  st.push(n->left);
    }
}

void inorderIter(TreeNode* root) {
    std::stack<TreeNode*> st;
    TreeNode* cur = root;
    while (cur || !st.empty()) {
        while (cur) { st.push(cur); cur = cur->left; }   // 一路往左
        cur = st.top(); st.pop();
        std::cout << cur->val << ' ';
        cur = cur->right;
    }
}

// 後序 = (根 右 左) 的反轉：用改良的前序放進第二個堆疊
void postorderIter(TreeNode* root) {
    if (!root) return;
    std::stack<TreeNode*> s1, s2; s1.push(root);
    while (!s1.empty()) {
        TreeNode* n = s1.top(); s1.pop();
        s2.push(n);
        if (n->left)  s1.push(n->left);
        if (n->right) s1.push(n->right);
    }
    while (!s2.empty()) { std::cout << s2.top()->val << ' '; s2.pop(); }
}

void levelOrder(TreeNode* root) {
    if (!root) return;
    std::queue<TreeNode*> q; q.push(root);
    while (!q.empty()) {
        TreeNode* n = q.front(); q.pop();
        std::cout << n->val << ' ';
        if (n->left)  q.push(n->left);
        if (n->right) q.push(n->right);
    }
}
```

## 經典題（P109–P117）

### 區間搜尋 [lo, hi] — 帶剪枝的中序
```cpp
#include <vector>
void rangeSearch(TreeNode* n, int lo, int hi, std::vector<int>& out) {
    if (!n) return;
    if (n->val > lo) rangeSearch(n->left, lo, hi, out);      // 左邊仍可能有 ≥ lo 的值
    if (n->val >= lo && n->val <= hi) out.push_back(n->val);
    if (n->val < hi) rangeSearch(n->right, lo, hi, out);
}
```

### 是否為合法 BST？（LeetCode 98）
只檢查 `左 < 節點 < 右` 是 **錯的**：較深的左節點仍可能大於某個祖先。應往下傳遞上下界，或檢查中序序列是否嚴格遞增。
```cpp
#include <climits>
bool isBST(TreeNode* n, long long lo = LLONG_MIN, long long hi = LLONG_MAX) {
    if (!n) return true;
    if (n->val <= lo || n->val >= hi) return false;
    return isBST(n->left, lo, n->val) && isBST(n->right, n->val, hi);
}
```

### `sub` 是否為 `root` 的子樹？（LeetCode 572）
```cpp
bool sameTree(TreeNode* a, TreeNode* b) {
    if (!a || !b) return a == b;
    return a->val == b->val && sameTree(a->left, b->left) && sameTree(a->right, b->right);
}
bool isSubtree(TreeNode* root, TreeNode* sub) {
    if (!root) return !sub;
    return sameTree(root, sub) || isSubtree(root->left, sub) || isSubtree(root->right, sub);
}
```

### 最近公共祖先
- **BST（LeetCode 235）：** 從根往下走；兩值都較小就往左、都較大就往右，否則目前節點就是 LCA。O(h)。
- **一般二元樹（LeetCode 236）：** 後序；節點是 `p` 或 `q` 就回傳它；若左右兩側都回傳非空，目前節點就是 LCA。
```cpp
TreeNode* lcaBST(TreeNode* n, int p, int q) {
    while (n) {
        if (p < n->val && q < n->val)      n = n->left;
        else if (p > n->val && q > n->val) n = n->right;
        else return n;
    }
    return nullptr;
}
TreeNode* lcaTree(TreeNode* n, TreeNode* p, TreeNode* q) {
    if (!n || n == p || n == q) return n;
    TreeNode* l = lcaTree(n->left, p, q);
    TreeNode* r = lcaTree(n->right, p, q);
    return (l && r) ? n : (l ? l : r);
}
```

### 鏡像翻轉／判斷對稱（LeetCode 226／101）
```cpp
#include <utility>
TreeNode* mirror(TreeNode* n) {
    if (!n) return nullptr;
    std::swap(n->left, n->right);
    mirror(n->left);
    mirror(n->right);
    return n;
}
bool isMirror(TreeNode* a, TreeNode* b) {
    if (!a || !b) return a == b;
    return a->val == b->val && isMirror(a->left, b->right) && isMirror(a->right, b->left);
}
bool isSymmetric(TreeNode* root) { return !root || isMirror(root->left, root->right); }
```

### 由前序 + 中序重建（LeetCode 105）
`pre[0]` 是根；在 `in` 中找到它的索引 `k`。左子樹有 `k - inL` 個節點。用雜湊表記錄值 → 中序索引，總共 O(n)。
```cpp
#include <unordered_map>
#include <vector>

static TreeNode* build(const std::vector<int>& pre, int pL, int pR,
                       int inL, std::unordered_map<int, int>& pos) {
    if (pL > pR) return nullptr;
    TreeNode* n = new TreeNode(pre[pL]);
    int k = pos[pre[pL]];
    int leftSize = k - inL;
    n->left  = build(pre, pL + 1, pL + leftSize, inL, pos);
    n->right = build(pre, pL + leftSize + 1, pR, k + 1, pos);
    return n;
}
TreeNode* buildTree(const std::vector<int>& pre, const std::vector<int>& in) {
    std::unordered_map<int, int> pos;
    for (int i = 0; i < static_cast<int>(in.size()); ++i) pos[in[i]] = i;
    return build(pre, 0, static_cast<int>(pre.size()) - 1, 0, pos);
}
```

### 是否高度平衡？（LeetCode 110）
後序回傳高度，任何子樹不平衡就立即回傳 −1 → O(n)。若在每個節點都呼叫 `height()` 會變成 O(n²)。
```cpp
#include <cstdlib>
int balancedHeight(TreeNode* n) {
    if (!n) return 0;
    int l = balancedHeight(n->left);  if (l < 0) return -1;
    int r = balancedHeight(n->right); if (r < 0) return -1;
    if (std::abs(l - r) > 1) return -1;
    return 1 + std::max(l, r);
}
bool isBalanced(TreeNode* root) { return balancedHeight(root) >= 0; }
```

### BST 第 k 大（反向中序，即「中序倒數第 k 個」）
以 **右 根 左** 的順序走訪並倒數。
```cpp
void kthLargest(TreeNode* n, int& k, int& ans) {
    if (!n || k <= 0) return;
    kthLargest(n->right, k, ans);
    if (--k == 0) { ans = n->val; return; }
    kthLargest(n->left, k, ans);
}
```

## 建構與解構（P118）
解構時必須以 **後序** 釋放節點（先子後父）。在 10⁶ 個節點的退化樹上遞迴可能會堆疊溢位 → 改用非遞迴的層序刪除。
```cpp
#include <queue>
void destroy(TreeNode* root) {
    if (!root) return;
    std::queue<TreeNode*> q; q.push(root);
    while (!q.empty()) {
        TreeNode* n = q.front(); q.pop();
        if (n->left)  q.push(n->left);
        if (n->right) q.push(n->right);
        delete n;                         // 子節點已放入佇列
    }
}
```
`BSTree` 類別應包住根節點、在解構子中呼叫 `destroy`，並刪除或深拷貝其複製操作（三／五法則）。

</div>
