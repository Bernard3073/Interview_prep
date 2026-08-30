# Heaps & Priority Queues — always pull the extreme next

> A **priority queue** hands you the smallest (or largest) element next, no matter the insertion
> order. The usual implementation is a **binary heap**: a complete binary tree stored in a plain
> array, with O(log n) insert/remove and O(1) peek.

---

![Min-heap as a tree and its array layout, plus the top-k trick](images/lc-heap.svg)

## The mental model — a tournament, not a sorted list

A **min-heap** maintains exactly one invariant, the **heap property**:

> every node is **≤ both of its children** (a max-heap flips the comparison).

That's much weaker than sorted order — it says nothing about siblings, or about two nodes in
different subtrees — and that weakness is the whole point: less order to maintain means cheaper
updates. What it *does* buy you is that the minimum can't hide anywhere: it has no smaller parent,
so it must sit at the **root**.

```text
valid min-heap                    NOT a heap                  also a valid min-heap
        2                             2                            2
      /   \                         /   \                        /   \
     5     4        siblings       5     4                      4     5
    / \   /         unordered     / \   /                      / \   /
   9   7 6          (fine!)      9   1 6   ← 1 < parent 5     6   9 7
```

Two consequences interviewers like to hear:

- **Finding the min is O(1); finding the max is O(n).** In a min-heap the maximum can be any leaf,
  and half the nodes are leaves. `heap[1]` is *not* necessarily the second smallest either — but the
  second smallest *is* one of `heap[1]`, `heap[2]`, because it must be a child of the root.
- **Iterating a heap gives you garbage order.** A heap is not sorted; printing the backing array
  shows level order, not ascending order.

The second structural rule is shape: the tree is **complete** — every level full except possibly the
last, which fills left to right. That forces height = ⌊log₂ n⌋ (no degenerate chains like an
unbalanced BST) and, more importantly, means it packs into an array with **no gaps and no pointers**.

---

## Tree ⇄ array — the index arithmetic

![Complete tree and its array layout with parent/child index formulas](images/ds-heap-array-index.svg)

Store the nodes in **level order** and the tree structure becomes pure arithmetic:

```text
node at index i (0-indexed):
    parent(i)      = (i - 1) // 2
    left(i)        = 2*i + 1
    right(i)       = 2*i + 2

    valid child?   index < len(heap)
    leaves         indices n//2 … n-1   (they have no children)
    last parent    index n//2 - 1
```

Worked example on `[1, 4, 3, 8, 5, 7, 6]`: node `i = 1` holds `4`; its parent is `(1-1)//2 = 0`
(value `1`, and indeed `1 ≤ 4`); its children are `3` and `4` (values `8` and `5`, both ≥ 4). ✔

Why this matters in an interview:

- **No node objects, no pointers** — one contiguous array, so it is cache-friendly and allocation-free.
- Completeness is what makes the mapping gap-free. If the tree could have holes, index `2i+1` might
  point at a missing node, and the whole scheme collapses.
- Some textbooks (and `heapq`'s C code internally, and CLRS) use **1-indexed** arrays, where the
  formulas prettify to `parent = i//2`, `left = 2i`, `right = 2i+1`. Say which convention you're
  using and stay consistent.

---

## Push — append, then sift up

![Push sifting a new element up the tree, step by step](images/ds-heap-siftup.svg)

Put the new element in the **only slot that keeps the shape complete** (the end of the array), then
repair the heap property upward: while the node is smaller than its parent, swap.

```text
push(x):
    heap.append(x)                                 # shape is still complete
    i = len(heap) - 1
    while i > 0 and heap[parent(i)] > heap[i]:     # sift up
        swap(i, parent(i))
        i = parent(i)
```

Why this is correct and cheap: the only violated relation is between the new node and its parent.
Swapping fixes it locally, and can only break the same relation one level higher — so the damage
travels up a **single root-to-leaf path**, never sideways. At most ⌊log₂ n⌋ swaps → **O(log n)**,
and O(1) amortized extra space (the array grows in place).

---

## Pop — swap the last leaf in, then sift down

![Pop moving the last leaf to the root and sifting it down](images/ds-heap-siftdown.svg)

You want the root out, but you can't just delete it — that would leave a hole. Move the **last leaf**
into the root (shape stays complete), shrink by one, then push that value back down.

```text
pop():
    swap(0, last); m = heap.pop()                  # take the old root out
    i = 0
    while True:                                    # sift down
        s = i
        if left(i)  < n and heap[left(i)]  < heap[s]: s = left(i)
        if right(i) < n and heap[right(i)] < heap[s]: s = right(i)
        if s == i: break                           # both children are ≥ me
        swap(i, s); i = s
    return m
```

> **Swap with the *smaller* child, always.** Swapping with the larger one puts a big value above a
> small one and re-breaks the invariant immediately. This off-by-one-child bug is the classic
> hand-rolled-heap mistake — each step needs **two** comparisons, not one.

Cost: one root-to-leaf path again, **O(log n)** — but note pop does ~2 comparisons per level while
push does 1, which is why heavy-pop workloads are measurably slower than heavy-push ones.

**Peek** is just `heap[0]` — O(1), no mutation.

---

## Build — `heapify` is O(n), not O(n log n)

![Heapify walking backwards from the last parent, with the cost breakdown](images/ds-heap-heapify.svg)

Each frame below is one real comparison or swap of that walk — watch the small values bubble toward
the root while the leaf row is never touched:

![Animated heapify building a min-heap step by step](images/ds-heap-build-min.gif)

Given n items up front, don't push them one at a time. Every index from `n//2` onward is a **leaf**,
and a lone leaf is already a valid heap — so start at the last parent and sift **down**, walking
backwards to the root:

```text
heapify(a):
    for i from n//2 - 1 down to 0:
        sift_down(a, i)        # children are already valid heaps when we get here
```

The bound is the classic one worth being able to derive: sift-down from a node costs its **height**
(distance to the leaves), not the tree's depth. There are n/2 nodes of height 0, n/4 of height 1,
n/8 of height 2… so total work is

```text
Σ (n / 2^(h+1)) · h  =  n · Σ h/2^(h+1)  ≤  n · Σ h/2^h  =  2n   →  O(n)
```

Building by repeated **push** really is O(n log n), because sift-**up** pays the full depth for
exactly the nodes there are the most of — the leaves. Same tree, opposite direction, different bound.

| Batch build | Cost |
|---|---|
| `heapq.heapify(lst)` / `std::make_heap` | **O(n)** |
| n × `heappush` | O(n log n) |
| sorting the list instead | O(n log n) — and a sorted array *is* a valid heap, just an overpaid one |

---

## Max-heap — the same machine, one flipped comparison

![Heapify building a max-heap from the same array, frame by frame](images/ds-heap-build-max.gif)

Everything above holds with the comparison reversed. The invariant becomes **every parent ≥ both of
its children**, so the **maximum** is pinned at the root and the minimum is off in some leaf. Shape,
index arithmetic, the sift-up/sift-down code and every cost are identical — only the direction of
one comparison changes.

Worth noticing in the two animations: the same input needs **one** swap to become a max-heap and
**four** to become a min-heap. Heapify's cost depends on how the data already sits, not on n alone.

```text
[9, 4, 7, 1, 8, 3, 6] heapified two ways

     min-heap                        max-heap
          1                               9
        /   \                           /   \
       4     3                         8     7
      / \   / \                       / \   / \
     9   8 7   6                     1   4 3   6

  [1, 4, 3, 9, 8, 7, 6]           [9, 8, 7, 1, 4, 3, 6]
  root = the minimum              root = the maximum
  finding the max costs O(n)      finding the min costs O(n)
```

| | min-heap | max-heap |
|---|---|---|
| Invariant | parent ≤ both children | parent ≥ both children |
| `heap[0]` / `top()` | the minimum | the maximum |
| Sift-down swaps with | the **smaller** child | the **larger** child |
| Sift-up while | smaller than the parent | larger than the parent |
| Python | `heapq`, straight out of the box | negate the keys, or the `_max` helpers |
| C++ | `priority_queue<T, vector<T>, greater<T>>` | `priority_queue<T>` — the default |
| A size-k heap then answers | the **k largest** | the **k smallest** |
| Heapsort built on it | descending | **ascending**, in place |

### Getting one in each language

:::solution Four ways to get a max-heap
```python
import heapq

nums   = [9, 4, 7, 1, 8, 3, 6]
counts = {"pear": 5, "fig": 2, "plum": 9}

# 1. negate the keys — the standard interview move (numbers only)
neg = [-x for x in nums]
heapq.heapify(neg)                      # O(n)
largest = -heapq.heappop(neg)           # 9

# 2. negate just the ordering field of a tuple
pq = [(-c, name) for name, c in counts.items()]
heapq.heapify(pq)                       # pops the biggest count first
c, name = heapq.heappop(pq)             # (-9, 'plum')

# 3. wrap it when the key can't be negated (strings, objects, dates)
class Desc:
    __slots__ = ("k", "payload")
    def __init__(self, k, payload=None): self.k, self.payload = k, payload
    def __lt__(self, other): return self.k > other.k      # reversed → max-heap

# 4. heapq's private max helpers — undocumented, fine for a scratch script.
#    _heapify_max / _heappop_max / _heapreplace_max exist; there was no
#    _heappush_max before 3.13, which is exactly why nobody relies on these.
heapq._heapify_max(nums)                # nums[0] is now the maximum
biggest = heapq._heappop_max(nums)      # 9
```
```cpp
#include <queue>
#include <vector>
#include <algorithm>

std::vector<int> nums{9, 4, 7, 1, 8, 3, 6};

// 1. the default already IS a max-heap
std::priority_queue<int> pq(nums.begin(), nums.end());     // O(n) build
int biggest = pq.top(); pq.pop();                          // 9

// 2. custom order — the comparator reads "a has LOWER priority than b"
struct Item { int cost; std::string name; };
auto by_cost = [](const Item& a, const Item& b) { return a.cost < b.cost; };
std::priority_queue<Item, std::vector<Item>, decltype(by_cost)> costliest(by_cost);

// 3. straight on a vector, no wrapper object
std::make_heap(nums.begin(), nums.end());                  // max-heap, O(n)
std::pop_heap(nums.begin(), nums.end());                   // max moved to the BACK
nums.pop_back();                                           // ...now it is really gone

// 4. the min-heap is the one that needs the explicit flip
std::priority_queue<int, std::vector<int>, std::greater<int>> mins;
```
:::

> **Negation flips the whole tuple, not just the field you meant.** `(-count, name)` gives counts
> descending but breaks ties by name **ascending**, and it can't express "ties by name descending"
> at all, because you can't negate a string. That's when you write the `__lt__` wrapper.

### When the max-heap is the one you want

- **k smallest / k closest** — the mirror of top-k: a size-k **max**-heap whose root is the worst
  survivor, evicted as soon as something smaller arrives.
- **"Handle the biggest / most frequent first"** — Task Scheduler, Reorganize String, greedy
  bin-packing, bandwidth allocation. (Huffman coding is the opposite: it always merges the two
  *smallest* weights, so it wants a min-heap.)
- **Last Stone Weight** — repeatedly smash the two heaviest stones.
- **The lower half of the streaming median** — that's the max-heap in the two-heap solution above.
- **Heapsort, ascending, in place** — this is why the max-heap is the sorting one:

```text
heapsort(a):                     # ascending, in place, O(n log n)
    build a max-heap of a        # O(n)
    for end = n-1 down to 1:
        swap(a[0], a[end])       # the largest value lands in its final slot
        sift_down(a, 0, end)     # heap shrinks by one, sorted tail grows
```

:::solution K smallest — size-k max-heap (mirror of the top-k pattern)
```python
import heapq

def k_smallest(nums, k):
    heap = [-x for x in nums[:k]]       # max-heap by negation
    heapq.heapify(heap)                 # O(k)
    for x in nums[k:]:
        if x < -heap[0]:                # smaller than the worst one we kept?
            heapq.heapreplace(heap, -x) # evict that worst one — O(log k)
    return [-x for x in heap]           # the k smallest, unsorted
```
```cpp
vector<int> kSmallest(vector<int>& nums, int k) {
    priority_queue<int> heap;                   // max-heap — the default
    for (int x : nums) {
        heap.push(x);
        if ((int)heap.size() > k) heap.pop();   // drop the largest
    }
    vector<int> out;
    while (!heap.empty()) { out.push_back(heap.top()); heap.pop(); }
    return out;                                 // descending order
}
```
:::

---

## Operation costs

| Operation | Cost | How |
|---|---|---|
| peek min | O(1) | it's `heap[0]` |
| push | O(log n) | append, then **sift up** |
| pop min | O(log n) | last leaf → root, then **sift down** |
| push-then-pop (`heappushpop`) | O(log n) | one sift-down; skips work entirely if `x <= heap[0]` |
| pop-then-push (`heapreplace`) | O(log n) | one sift-down — **half the constant** of pop + push |
| build from n items (`heapify`) | **O(n)** | bottom-up sift-downs |
| search for an arbitrary value | **O(n)** | a heap is not sorted — no better than a scan |
| delete / update an arbitrary node | O(n) to find, O(log n) to fix | needs a position map, or lazy deletion |
| merge two heaps of size n, m | O(n + m) | concatenate + heapify (binary heaps don't merge cheaply) |
| heapsort (`n` pops) | O(n log n), in place | not stable, poor cache locality vs. quicksort |

> **The heap's blind spot is lookup.** If the question also needs "does x exist", "the value just
> above x", or "delete this specific item", reach for a balanced BST / ordered set instead
> (`std::set`, `SortedList`) and pay O(log n) for everything rather than O(1) peek + O(n) search.

---

## Library types (mind the default direction)

| | Python `heapq` | C++ `std::priority_queue` |
|---|---|---|
| Default | **min**-heap | **max**-heap |
| Peek | `heap[0]` | `pq.top()` |
| Push / pop | `heappush`, `heappop` | `push` / `emplace`, `pop` (returns void!) |
| Flip direction | push **negated** values, or `(-key, item)` | `priority_queue<int, vector<int>, greater<int>>` |
| Build in O(n) | `heapify(list)` | construct from iterators, or `make_heap` |
| Combined ops | `heappushpop`, `heapreplace` | — (do it by hand) |
| Top-k helpers | `nlargest(k, it)`, `nsmallest(k, it)` | `partial_sort`, `nth_element` |
| Merge sorted streams | `heapq.merge(*iterables)` | — |
| Raw array version | — | `make_heap` / `push_heap` / `pop_heap` on a `vector` |

Two gotchas that bite in real interviews:

- **`std::priority_queue::pop()` returns nothing.** Read `top()` first, then `pop()`.
- **`pop_heap(v.begin(), v.end())` doesn't shrink the vector** — it moves the max to the back; you
  still need `v.pop_back()`.

```python
# Python: sort by a key with a tuple; keep a tiebreak so payloads are never compared
import heapq, itertools
counter = itertools.count()                      # unique, always comparable
heapq.heappush(pq, (priority, next(counter), task))
```

```cpp
// C++: custom order via a comparator — note it reads "is lower priority than"
struct Task { int prio; std::string name; };
auto cmp = [](const Task& a, const Task& b) { return a.prio > b.prio; };   // min-heap by prio
std::priority_queue<Task, std::vector<Task>, decltype(cmp)> pq(cmp);
```

> **The C++ comparator is inverted from what you expect.** `priority_queue` puts the element that
> compares "greatest" on top, so `greater<>` gives you a **min**-heap. Say it out loud when you write
> it; interviewers see this reversed constantly.

---

## What heaps are *for*

- **Top-k / k-th largest / k closest / k most frequent** — keep a size-k heap: O(n log k), O(k) memory.
- **Streaming median** — a max-heap of the low half + a min-heap of the high half.
- **Merge k sorted lists / streams** — a heap of the k current heads.
- **Dijkstra / Prim / A\*** — always expand the closest frontier node.
- **Scheduling & simulation** — run the highest-priority or earliest-deadline event next
  (meeting rooms, task cooldowns, CPU scheduling).
- **Sweep lines** — a heap of "active intervals, ordered by end time".

### Pattern 1 — top-k with a size-k heap

![Streaming top-k through a size-k min-heap](images/ds-heap-topk.svg)

The direction trips everyone up, so anchor it: for the **k largest**, keep a **min**-heap of size k.
Its root is the weakest survivor, so it acts as the admission gate — beat the root and you're in,
which evicts the root; lose to it and you're discarded in O(1).

:::solution K-th largest — size-k min-heap, O(n log k)
```python
import heapq

def kth_largest(nums, k):
    heap = nums[:k]
    heapq.heapify(heap)                 # O(k)
    for x in nums[k:]:
        if x > heap[0]:                 # bigger than the current k-th largest?
            heapq.heapreplace(heap, x)  # pop min, push x — O(log k), one sift-down
    return heap[0]                      # root = k-th largest
```
```cpp
int kthLargest(vector<int>& nums, int k) {
    priority_queue<int, vector<int>, greater<int>> heap;   // min-heap, size k
    for (int x : nums) {
        heap.push(x);
        if ((int)heap.size() > k) heap.pop();              // drop the smallest
    }
    return heap.top();
}
```
:::

:::solution Top-k frequent elements — count, then a size-k heap
```python
import heapq
from collections import Counter

def top_k_frequent(nums, k):
    freq = Counter(nums)                                    # O(n)
    return heapq.nlargest(k, freq, key=freq.get)            # O(m log k)
    # by hand: heap of (count, value), pop when len > k
```
```cpp
vector<int> topKFrequent(vector<int>& nums, int k) {
    unordered_map<int,int> freq;
    for (int x : nums) freq[x]++;
    using P = pair<int,int>;                                 // (count, value)
    priority_queue<P, vector<P>, greater<P>> heap;           // min-heap on count
    for (auto& [val, c] : freq) {
        heap.push({c, val});
        if ((int)heap.size() > k) heap.pop();                // evict the rarest
    }
    vector<int> out;
    while (!heap.empty()) { out.push_back(heap.top().second); heap.pop(); }
    return out;                                              // ascending by count
}
```
:::

### Pattern 2 — streaming median with two heaps

![Two heaps facing each other around the median](images/ds-heap-two-heaps.svg)

Split the data at the median: a **max**-heap holds the lower half (its top is the biggest small
value), a **min**-heap holds the upper half (its top is the smallest big value). The median is
sitting on one or both tops. Keep the sizes within one of each other and both invariants hold after
every insert.

:::solution Streaming median — two heaps
```python
import heapq

class MedianFinder:
    def __init__(self):
        self.lo = []    # max-heap (store negatives): smaller half
        self.hi = []    # min-heap: larger half

    def add(self, x):
        heapq.heappush(self.lo, -x)
        heapq.heappush(self.hi, -heapq.heappop(self.lo))    # balance top across
        if len(self.hi) > len(self.lo):                     # keep lo >= hi in size
            heapq.heappush(self.lo, -heapq.heappop(self.hi))

    def median(self):
        if len(self.lo) > len(self.hi):
            return -self.lo[0]
        return (-self.lo[0] + self.hi[0]) / 2
```
```cpp
class MedianFinder {
    priority_queue<int> lo;                                  // max-heap: lower half
    priority_queue<int, vector<int>, greater<int>> hi;       // min-heap: upper half
public:
    void add(int x) {
        lo.push(x);
        hi.push(lo.top()); lo.pop();                         // balance across
        if (hi.size() > lo.size()) { lo.push(hi.top()); hi.pop(); }
    }
    double median() {
        if (lo.size() > hi.size()) return lo.top();
        return (lo.top() + hi.top()) / 2.0;
    }
};
```
:::

> The push-across-then-rebalance trick is what makes it correct without any comparisons: pushing to
> `lo` first and immediately moving `lo`'s top to `hi` guarantees the new value lands on the right
> side no matter its magnitude.

### Pattern 3 — merge k sorted lists

Only the k **current heads** can be the next smallest, so a heap of exactly k entries suffices:
O(N log k) total for N elements, versus O(N log N) for dumping everything into one heap.

:::solution Merge k sorted lists — heap of the k heads
```python
import heapq

def merge_k(lists):
    heap = [(lst[0], i, 0) for i, lst in enumerate(lists) if lst]   # (value, list#, index)
    heapq.heapify(heap)                                             # O(k)
    out = []
    while heap:
        val, li, idx = heapq.heappop(heap)
        out.append(val)
        if idx + 1 < len(lists[li]):                                # refill from that list
            heapq.heappush(heap, (lists[li][idx + 1], li, idx + 1))
    return out
```
```cpp
vector<int> mergeK(vector<vector<int>>& lists) {
    using T = tuple<int,int,int>;                     // (value, list#, index)
    priority_queue<T, vector<T>, greater<T>> heap;
    for (int i = 0; i < (int)lists.size(); ++i)
        if (!lists[i].empty()) heap.push({lists[i][0], i, 0});
    vector<int> out;
    while (!heap.empty()) {
        auto [val, li, idx] = heap.top(); heap.pop();
        out.push_back(val);
        if (idx + 1 < (int)lists[li].size()) heap.push({lists[li][idx + 1], li, idx + 1});
    }
    return out;
}
```
:::

---

## Variants and neighbours

| Structure | Why you'd reach for it |
|---|---|
| **Binary heap** | The default. O(log n) push/pop, O(1) peek, flat array, tiny constants. |
| **d-ary heap** (4 children) | Shallower tree → cheaper push, pricier pop. Better cache behaviour; used in tuned Dijkstra. |
| **Indexed / position-mapped heap** | Adds `decrease_key` in O(log n) via a `value → index` map. The textbook Dijkstra heap. |
| **Fibonacci / pairing heap** | O(1) amortized decrease-key — great asymptotics, constants so bad it's mostly theory. |
| **Balanced BST / ordered set** | When you also need search, predecessor/successor, or ordered iteration. |
| **Bucket / counting** | Bounded integer keys: top-k frequent in O(n) with buckets, beating O(n log k). |
| **Quickselect** | One-shot k-th element in O(n) average, in place — but O(n²) worst case and needs the whole array. |

---

## Common bugs and gotchas

- **Wrong direction.** k largest → *min*-heap; k smallest → *max*-heap. Sanity-check by asking "what
  do I want to be able to evict cheaply?"
- **Negation with objects.** `(-count, name)` flips the count *and* the name's tiebreak order in
  Python. Negate only the field you meant to flip.
- **Unorderable payloads.** `(priority, dict)` explodes when priorities tie. Insert a monotone
  counter as the second field.
- **Mutating a key that's already in the heap** silently corrupts the invariant — the heap has no way
  to notice. Push a new entry and lazily skip stale ones instead.
- **Assuming `heap[1]` is second smallest.** It's a candidate, not the answer.
- **Forgetting `heapify` costs O(n)** and building with n pushes when the data is already in hand.
- **C++: `pop()` returns void; `greater<>` yields a min-heap; `pop_heap` doesn't shrink the vector.**

---

## Interview checklist

1. **"k largest / smallest / closest / most frequent"** → size-k heap, O(n log k). State the direction.
2. **"Running / streaming median"** → two heaps, balanced by size.
3. **"Merge k sorted …"** → heap of the k heads, O(N log k).
4. **"Shortest path / cheapest next"** → Dijkstra-style heap with lazy deletion.
5. **Name the direction before you code**: k largest → *min*-heap, k smallest → *max*-heap,
   "biggest/most frequent first" → *max*-heap.
6. State the **library gotcha**: `heapq` is min, `priority_queue` is max — negate or pass `greater<>`.
7. Build from a batch with **`heapify` (O(n))**, not n pushes.
8. Be ready to defend heap vs. **sorting** vs. **quickselect** in one sentence each.

??? Top-k with a heap is O(n log k). When is sorting (O(n log n)) or quickselect (O(n)) better?
Sort when you also need the elements **in order**, or k is close to n. **Quickselect** finds the
k-th element (and partitions around it) in **O(n) average** with O(1) extra space — best when you
want the k-th value or an unordered top-k in one shot and can tolerate O(n²) worst case. The heap
wins for **streaming** (you can't sort data you haven't seen) and small k with bounded memory.

??? Why is `heapify` O(n) when it looks like n sift-downs of O(log n) each?
Sift-down cost is proportional to a node's **height**, and most nodes are near the leaves with tiny
height. Summing height over all nodes, ∑ h · (nodes at height h), telescopes to O(n) — the many
shallow nodes dominate the count, and the few tall ones are rare. Building by repeated **push**
(sift-up) really is O(n log n) because the deep leaves are the majority and sift-up cost grows with
depth.

??? Why swap with the smaller child during sift-down, and why does push need only one comparison?
Sift-down must place a value **above both children**, so it has to move past the smaller one —
promoting the larger child would leave it sitting above the smaller sibling and break the invariant
again. That's 2 comparisons per level. Sift-up compares against a **single** parent, so it's 1 per
level — which is why `heapreplace`/`heappushpop` (one sift-down) is cheaper than a separate pop plus
push (a sift-down *and* a sift-up).

??? How do you delete or update an arbitrary element in a heap (e.g. Dijkstra's decrease-key)?
A binary heap can't find an arbitrary element in O(log n). Two standard fixes: **lazy deletion** —
push the updated entry and skip stale ones when popped (mark-and-ignore); or keep a **position map**
(value → index) and sift after an in-place change. Interviews almost always accept lazy deletion;
mention that it costs extra memory and that the heap can hold up to O(E) stale entries in Dijkstra.

??? You have a min-heap and now you need the maximum — what are your options?
There's no shortcut inside the existing heap: a min-heap tells you nothing about where the max is,
beyond that it's one of the ⌈n/2⌉ leaves, so scanning is O(n). Real options: **re-heapify with the
flipped comparator** in O(n); **negate every key** and re-heapify (O(n), numbers only); keep **two
heaps** over the same data with lazy deletion when you need both ends; or use a structure that
serves both — a **min-max heap** / interval heap (both ends in O(log n)) or an ordered set. If the
requirement was known up front, just build the right heap in the first place.

??? Is a sorted array a heap? Is a heap ever sorted?
Every ascending sorted array **is** a valid min-heap (each parent precedes its children), so
`heapify` on sorted input does nothing. The converse fails: `[1, 5, 2, 9, 7, 6, 4]` is a perfectly
good heap and is not sorted. This is exactly why heap search is O(n) — you can't binary-search the
backing array.

??? Heapsort is O(n log n) in place — why isn't it the default sort?
It heapifies in O(n), then pops n times (each O(log n)), writing the popped max to the end of the
same array — no extra memory, guaranteed worst case. But it's **not stable**, and sift-down jumps
across the array (indices i, 2i+1, 4i+3 …), which thrashes the cache. Quicksort's sequential access
wins in practice; libraries use introsort — quicksort that falls back to heapsort when recursion
runs too deep, to keep the O(n log n) guarantee.

??? Two heaps of size n and m — how fast can you merge them?
For binary heaps, O(n + m): concatenate the arrays and `heapify`. There's no better trick, because
the shapes don't compose. If merging is a core operation, that's the signal to use a **mergeable
heap** — leftist, skew, pairing, or Fibonacci heaps merge in O(log n) or O(1) amortized.

??? How much memory does a heap actually use compared with a BST-based priority queue?
A binary heap is one contiguous array: n elements plus slack from geometric growth, and **zero**
pointer overhead. A `std::set`/red-black tree pays 3 pointers + a colour bit per node plus a separate
allocation each, typically 4–5× the footprint and far worse locality. That memory/cache argument is
usually the real reason to pick a heap when you don't need search.
