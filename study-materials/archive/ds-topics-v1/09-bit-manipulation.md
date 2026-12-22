# Bit Manipulation — the fixed-width integer as a data structure

> An integer is an **array of bits** you can read, set and clear in one instruction. Interviewers
> use bit problems to check two things: that you know the handful of identities (`n & (n-1)`,
> XOR's self-cancellation, masks), and that you keep the **width** straight — 32-bit two's
> complement, not Python's unbounded integers.

---

## The operators

| Operator | Meaning | Typical use |
|---|---|---|
| `a & b` | AND | test/clear bits, mask off a field |
| `a \| b` | OR | set bits, merge flags |
| `a ^ b` | XOR | toggle bits, cancel pairs, swap |
| `~a` | NOT | invert every bit (two's complement: `~a == -a - 1`) |
| `a << k` | shift left | multiply by 2ᵏ, build a mask |
| `a >> k` | shift right | divide by 2ᵏ (arithmetic on signed values) |

The three identities worth memorizing:

```text
x ^ x = 0          x ^ 0 = x          XOR is commutative and associative
n & (n - 1)        clears the lowest set bit
n & -n             isolates the lowest set bit
```

`n - 1` flips the lowest set bit to 0 and turns every bit below it into 1, so ANDing the two
erases exactly that one bit — which is why a "count the 1 bits" loop runs **once per set bit**
instead of 32 times.

---

## The bit toolkit

| Task | Expression |
|---|---|
| Read bit i | `(n >> i) & 1` |
| Set bit i | `n \| (1 << i)` |
| Clear bit i | `n & ~(1 << i)` |
| Toggle bit i | `n ^ (1 << i)` |
| Is it a power of two? | `n > 0 and (n & (n - 1)) == 0` |
| Lowest set bit | `n & -n` |
| Low k bits mask | `(1 << k) - 1` |

A **bitmask** is a small set stored in one integer: bit i means "element i is present." Union is
`|`, intersection is `&`, difference is `a & ~b`, and subset enumeration is a loop — this is the
representation behind bitmask DP (travelling salesman, assignment problems).

---

## Width: the part that actually trips people

C++ integers are **fixed width**; Python integers are **arbitrary precision** with an infinite
sign extension. That difference decides how you write these solutions:

- In Python, a "32-bit" answer needs an explicit mask: `x &= 0xFFFFFFFF` after every step.
- To turn a 32-bit unsigned pattern back into a signed value in Python:
  `x if x <= 0x7FFFFFFF else ~(x ^ 0xFFFFFFFF)`.
- In C++, shifting a **signed** negative value or shifting by ≥ the type's width is undefined
  behavior — do bit surgery on `unsigned` (or `uint32_t`) and convert at the end.
- `>>` on a signed C++ value is an *arithmetic* shift (sign bits fill in); on `unsigned` it is a
  *logical* shift (zeros fill in). Reversing or counting bits wants the logical one.

:::solution Number of 1 Bits — clear the lowest set bit, repeat
```python
def hamming_weight(n: int) -> int:
    count = 0
    while n:
        n &= n - 1          # erase the lowest set bit
        count += 1
    return count
```
```cpp
int hammingWeight(uint32_t n) {
    int count = 0;
    while (n) { n &= n - 1; ++count; }   // one iteration per set bit
    return count;
}
```
:::

:::solution Reverse Bits — 32 fixed iterations, logical shifts
```python
def reverse_bits(n: int) -> int:
    r = 0
    for _ in range(32):             # the width is part of the problem
        r = (r << 1) | (n & 1)
        n >>= 1
    return r
```
```cpp
uint32_t reverseBits(uint32_t n) {
    uint32_t r = 0;
    for (int i = 0; i < 32; ++i) {  // unsigned: >> fills with zeros
        r = (r << 1) | (n & 1);
        n >>= 1;
    }
    return r;
}
```
:::

---

## XOR: the pairing trick

XOR cancels equal values (`x ^ x = 0`) and ignores zeros (`x ^ 0 = x`), and it does not care about
order. So XOR-ing a collection where every value appears twice except one leaves exactly the
loner — an O(n)-time, O(1)-space answer where a hash set would cost O(n) memory.

The same trick finds a **missing** value: XOR every index together with every element, and each
present number cancels its own index, leaving the absent one.

```text
missing = n                          # the index that has no slot
for i, x in enumerate(nums):
    missing ^= i ^ x                 # pairs cancel; the gap survives
```

> Summing (`n(n+1)/2 - sum`) solves Missing Number too, and is easier to explain — but it can
> **overflow** a fixed-width accumulator, while XOR never does. Say that out loud in an interview.

:::solution Sum of Two Integers — addition with no + or -
```python
def get_sum(a: int, b: int) -> int:
    MASK = 0xFFFFFFFF
    x, y = a & MASK, b & MASK
    while y:                        # y holds the pending carries
        carry = (x & y) << 1        # bits where both are 1 carry left
        x = (x ^ y) & MASK          # sum without carries
        y = carry & MASK
    return x if x <= 0x7FFFFFFF else ~(x ^ MASK)   # back to signed
```
```cpp
int getSum(int a, int b) {
    while (b) {
        unsigned carry = (unsigned)(a & b) << 1;   // shift on unsigned
        a = a ^ b;
        b = (int)carry;
    }
    return a;
}
```
:::

---

## Bits as a DP dimension

`Counting Bits` asks for the popcount of every value in `0..n`. Calling the O(32) routine n times
is fine, but the O(n) recurrence shows the real insight: `i >> 1` is `i` with its last bit dropped,
so its popcount is already known — add back the bit you dropped.

```text
bits[0] = 0
for i in 1..n:
    bits[i] = bits[i >> 1] + (i & 1)
```

That is dynamic programming where the **state transition is a shift**: every value's subproblem is
strictly smaller, so one pass fills the table.

---

## Interview checklist

1. **"Without extra memory" / "O(1) space" on duplicates or a missing value** → XOR.
2. **Counting / testing individual bits** → `n & (n-1)`, `n & -n`, `(n >> i) & 1`.
3. **A set of ≤ ~20 items inside a DP state** → bitmask, not a hash set.
4. State the **width** you are working in, and mask in Python / use `unsigned` in C++.
5. Powers of two, low-bit masks, and multiply/divide by 2ᵏ are shifts — say so, then move on.

??? Why does `n & (n - 1)` clear the lowest set bit?
Subtracting 1 flips the lowest set bit from 1 to 0 and turns every bit *below* it from 0 to 1;
every bit above is untouched. ANDing keeps only bits set in both, so the bits above survive, the
flipped bit disappears, and the borrowed lower bits are 0 in `n`. The result is `n` minus exactly
that one bit — which makes a popcount loop run once per set bit, O(popcount) instead of O(width).

??? Two's complement: why is `~x == -x - 1`, and what is `n & -n`?
Two's complement stores `-x` as `~x + 1`, so `~x = -x - 1`. That also means `-n` is `n` with every
bit above the lowest set bit inverted and the lowest set bit unchanged, so `n & -n` keeps exactly
that one bit — the standard "isolate the lowest set bit" idiom (and the step in a Fenwick tree).

??? Why do Python bit solutions need `& 0xFFFFFFFF` when C++ ones don't?
C++ `int`/`uint32_t` wrap at 32 bits for free. Python integers are unbounded and negatives behave
as if infinitely sign-extended, so a carry loop never terminates and shifts grow without limit
unless you mask to the intended width after each step — then convert the final unsigned pattern
back to a signed value yourself.
