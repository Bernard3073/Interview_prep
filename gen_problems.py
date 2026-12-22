#!/usr/bin/env python3
"""Generate problems.js for the in-site LeetCode practice page.

Each problem is an stdin->stdout task so one judge works for both Python and C++.
Reference solutions here produce the *expected* outputs (run locally so the test
cases are guaranteed correct). C++ starters are compile-checked with g++.

Run:  python3 gen_problems.py
"""
import io, json, subprocess, sys, tempfile, os, contextlib, re, shutil

PROBLEMS = []

def add(**kw):
    PROBLEMS.append(kw)

def run_ref(fn, inp):
    """Run a reference fn that reads stdin and writes stdout; return output text."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        old = sys.stdin
        sys.stdin = io.StringIO(inp)
        try:
            fn()
        finally:
            sys.stdin = old
    return out.getvalue()

# ----------------------------------------------------------------------------
# Reference solutions (read stdin, print stdout)
# ----------------------------------------------------------------------------
def ref_two_sum():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); arr = list(map(int, d[1:1+n])); target = int(d[1+n])
    seen = {}
    for i, x in enumerate(arr):
        if target - x in seen:
            print(seen[target-x], i); return
        seen[x] = i

def ref_max_subarray():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); arr = list(map(int, d[1:1+n]))
    best = cur = arr[0]
    for x in arr[1:]:
        cur = max(x, cur + x); best = max(best, cur)
    print(best)

def ref_product_except_self():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); a = list(map(int, d[1:1+n]))
    res = [1]*n
    p = 1
    for i in range(n):
        res[i] = p; p *= a[i]
    p = 1
    for i in range(n-1, -1, -1):
        res[i] *= p; p *= a[i]
    print(*res)

def ref_rotate_image():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); vals = list(map(int, d[1:1+n*n]))
    m = [vals[i*n:(i+1)*n] for i in range(n)]
    r = [[m[n-1-j][i] for j in range(n)] for i in range(n)]
    for row in r: print(*row)

def ref_spiral():
    import sys
    d = sys.stdin.read().split()
    rows = int(d[0]); cols = int(d[1]); vals = list(map(int, d[2:2+rows*cols]))
    m = [vals[i*cols:(i+1)*cols] for i in range(rows)]
    res = []
    top, bot, left, right = 0, rows-1, 0, cols-1
    while top <= bot and left <= right:
        for c in range(left, right+1): res.append(m[top][c])
        top += 1
        for r in range(top, bot+1): res.append(m[r][right])
        right -= 1
        if top <= bot:
            for c in range(right, left-1, -1): res.append(m[bot][c])
            bot -= 1
        if left <= right:
            for r in range(bot, top-1, -1): res.append(m[r][left])
            left += 1
    print(*res)

def ref_num_islands():
    import sys
    lines = sys.stdin.read().split('\n')
    rows, cols = map(int, lines[0].split())
    g = [list(lines[1+i].strip()) for i in range(rows)]
    cnt = 0
    def dfs(r, c):
        stack = [(r, c)]
        while stack:
            x, y = stack.pop()
            if 0 <= x < rows and 0 <= y < cols and g[x][y] == '1':
                g[x][y] = '0'
                stack += [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]
    for i in range(rows):
        for j in range(cols):
            if g[i][j] == '1':
                cnt += 1; dfs(i, j)
    print(cnt)

def ref_shortest_path_binary_matrix():
    import sys
    from collections import deque
    lines = sys.stdin.read().split('\n')
    n = int(lines[0].strip())
    g = [lines[1+i].strip() for i in range(n)]
    if g[0][0] != '0' or g[n-1][n-1] != '0':
        print(-1); return
    seen = [[False]*n for _ in range(n)]
    seen[0][0] = True
    q = deque([(0, 0, 1)])
    while q:
        r, c, d = q.popleft()
        if r == n-1 and c == n-1:
            print(d); return
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = r+dr, c+dc
                if 0 <= nr < n and 0 <= nc < n and not seen[nr][nc] and g[nr][nc] == '0':
                    seen[nr][nc] = True
                    q.append((nr, nc, d+1))
    print(-1)

def ref_path_minimum_effort():
    import sys, heapq
    data = sys.stdin.read().split()
    rows = int(data[0]); cols = int(data[1])
    vals = list(map(int, data[2:2+rows*cols]))
    h = [vals[i*cols:(i+1)*cols] for i in range(rows)]
    dist = [[float('inf')]*cols for _ in range(rows)]
    dist[0][0] = 0
    pq = [(0, 0, 0)]  # (effort so far, r, c)
    while pq:
        d, r, c = heapq.heappop(pq)
        if r == rows-1 and c == cols-1:
            print(d); return
        if d > dist[r][c]:
            continue
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r+dr, c+dc
            if 0 <= nr < rows and 0 <= nc < cols:
                nd = max(d, abs(h[nr][nc] - h[r][c]))
                if nd < dist[nr][nc]:
                    dist[nr][nc] = nd
                    heapq.heappush(pq, (nd, nr, nc))
    print(dist[rows-1][cols-1])

def ref_image_smoother():
    import sys
    d = sys.stdin.read().split()
    rows = int(d[0]); cols = int(d[1]); vals = list(map(int, d[2:2+rows*cols]))
    m = [vals[i*cols:(i+1)*cols] for i in range(rows)]
    out = []
    for i in range(rows):
        row = []
        for j in range(cols):
            s = c = 0
            for x in (i-1, i, i+1):
                for y in (j-1, j, j+1):
                    if 0 <= x < rows and 0 <= y < cols:
                        s += m[x][y]; c += 1
            row.append(s // c)
        out.append(row)
    for row in out: print(*row)

def ref_k_closest():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); pts = []
    idx = 1
    for _ in range(n):
        x = int(d[idx]); y = int(d[idx+1]); idx += 2; pts.append((x, y))
    k = int(d[idx])
    pts.sort(key=lambda p: (p[0]**2 + p[1]**2, p[0], p[1]))
    for x, y in pts[:k]: print(x, y)

def ref_max_points():
    import sys
    from math import gcd
    d = sys.stdin.read().split()
    n = int(d[0]); pts = []
    idx = 1
    for _ in range(n):
        pts.append((int(d[idx]), int(d[idx+1]))); idx += 2
    if n <= 2:
        print(n); return
    best = 1
    for i in range(n):
        slopes = {}
        for j in range(n):
            if i == j: continue
            dx = pts[j][0]-pts[i][0]; dy = pts[j][1]-pts[i][1]
            g = gcd(dx, dy) or 1
            dx //= g; dy //= g
            if dx < 0 or (dx == 0 and dy < 0): dx, dy = -dx, -dy
            slopes[(dx, dy)] = slopes.get((dx, dy), 1) + 1
            best = max(best, slopes[(dx, dy)])
    print(best)

def ref_moving_average():
    import sys
    from collections import deque
    d = sys.stdin.read().split()
    size = int(d[0]); m = int(d[1]); vals = list(map(int, d[2:2+m]))
    q = deque(); s = 0
    for v in vals:
        q.append(v); s += v
        if len(q) > size: s -= q.popleft()
        print("%.5f" % (s/len(q)))

def ref_sliding_window_max():
    import sys
    from collections import deque
    d = sys.stdin.read().split()
    n = int(d[0]); a = list(map(int, d[1:1+n])); k = int(d[1+n])
    dq = deque(); res = []
    for i, x in enumerate(a):
        while dq and a[dq[-1]] <= x: dq.pop()
        dq.append(i)
        if dq[0] <= i-k: dq.popleft()
        if i >= k-1: res.append(a[dq[0]])
    print(*res)

def ref_course_schedule():
    import sys
    from collections import deque
    d = sys.stdin.read().split()
    n = int(d[0]); e = int(d[1])
    adj = [[] for _ in range(n)]; indeg = [0]*n
    idx = 2
    for _ in range(e):
        a = int(d[idx]); b = int(d[idx+1]); idx += 2
        adj[b].append(a); indeg[a] += 1
    q = deque([i for i in range(n) if indeg[i] == 0]); seen = 0
    while q:
        u = q.popleft(); seen += 1
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0: q.append(v)
    print("true" if seen == n else "false")

def ref_network_delay():
    import sys, heapq
    d = sys.stdin.read().split()
    n = int(d[0]); m = int(d[1]); k = int(d[2])
    adj = [[] for _ in range(n+1)]
    idx = 3
    for _ in range(m):
        u = int(d[idx]); v = int(d[idx+1]); w = int(d[idx+2]); idx += 3
        adj[u].append((v, w))
    dist = [float('inf')]*(n+1); dist[k] = 0
    pq = [(0, k)]
    while pq:
        dd, u = heapq.heappop(pq)
        if dd > dist[u]: continue
        for v, w in adj[u]:
            if dd + w < dist[v]:
                dist[v] = dd + w; heapq.heappush(pq, (dist[v], v))
    ans = max(dist[1:n+1])
    print(ans if ans != float('inf') else -1)

def ref_maximal_square():
    import sys
    lines = sys.stdin.read().split('\n')
    rows, cols = map(int, lines[0].split())
    g = [lines[1+i].strip() for i in range(rows)]
    dp = [[0]*(cols+1) for _ in range(rows+1)]
    best = 0
    for i in range(1, rows+1):
        for j in range(1, cols+1):
            if g[i-1][j-1] == '1':
                dp[i][j] = min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1]) + 1
                best = max(best, dp[i][j])
    print(best*best)

def ref_word_ladder():
    import sys
    from collections import deque, defaultdict
    lines = [l for l in sys.stdin.read().split('\n')]
    begin = lines[0].strip(); end = lines[1].strip()
    cnt = int(lines[2]); words = set(lines[3+i].strip() for i in range(cnt))
    if end not in words:
        print(0); return
    q = deque([(begin, 1)]); words.discard(begin)
    while q:
        w, steps = q.popleft()
        if w == end:
            print(steps); return
        for i in range(len(w)):
            for c in "abcdefghijklmnopqrstuvwxyz":
                nw = w[:i] + c + w[i+1:]
                if nw in words:
                    words.discard(nw); q.append((nw, steps+1))
    print(0)

def ref_merge_intervals():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); iv = []
    idx = 1
    for _ in range(n):
        iv.append((int(d[idx]), int(d[idx+1]))); idx += 2
    iv.sort()
    res = []
    for s, e in iv:
        if res and s <= res[-1][1]:
            res[-1][1] = max(res[-1][1], e)
        else:
            res.append([s, e])
    for s, e in res: print(s, e)

def ref_set_matrix_zeroes():
    import sys
    d = sys.stdin.read().split()
    rows = int(d[0]); cols = int(d[1]); vals = list(map(int, d[2:2+rows*cols]))
    m = [vals[i*cols:(i+1)*cols] for i in range(rows)]
    zr, zc = set(), set()
    for i in range(rows):
        for j in range(cols):
            if m[i][j] == 0: zr.add(i); zc.add(j)
    for i in range(rows):
        for j in range(cols):
            if i in zr or j in zc: m[i][j] = 0
    for row in m: print(*row)

def ref_pacific_atlantic():
    import sys
    from collections import deque
    d = sys.stdin.read().split()
    m = int(d[0]); n = int(d[1]); vals = list(map(int, d[2:2+m*n]))
    h = [vals[i*n:(i+1)*n] for i in range(m)]
    def bfs(starts):
        seen = set(starts); dq = deque(starts)
        while dq:
            r, c = dq.popleft()
            for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
                nr, nc = r+dr, c+dc
                if 0 <= nr < m and 0 <= nc < n and (nr,nc) not in seen and h[nr][nc] >= h[r][c]:
                    seen.add((nr,nc)); dq.append((nr,nc))
        return seen
    pac = [(r,0) for r in range(m)] + [(0,c) for c in range(n)]
    atl = [(r,n-1) for r in range(m)] + [(m-1,c) for c in range(n)]
    for r, c in sorted(bfs(pac) & bfs(atl)):
        print(r, c)

def ref_find_k_closest():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); a = list(map(int, d[1:1+n])); k = int(d[1+n]); x = int(d[2+n])
    lo, hi = 0, n - k
    while lo < hi:
        mid = (lo + hi) // 2
        if x - a[mid] > a[mid+k] - x:
            lo = mid + 1
        else:
            hi = mid
    print(*a[lo:lo+k])

def ref_find_median():
    import sys, heapq
    d = sys.stdin.read().split()
    idx = 0; q = int(d[idx]); idx += 1
    lo, hi = [], []   # lo: max-heap (negated), hi: min-heap
    out = []
    for _ in range(q):
        cmd = d[idx]; idx += 1
        if cmd == "add":
            x = int(d[idx]); idx += 1
            heapq.heappush(lo, -x)
            heapq.heappush(hi, -heapq.heappop(lo))
            if len(hi) > len(lo):
                heapq.heappush(lo, -heapq.heappop(hi))
        else:
            med = -lo[0] if len(lo) > len(hi) else (-lo[0] + hi[0]) / 2
            out.append("%.1f" % med)
    print("\n".join(out))

def ref_graph_valid_tree():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); m = int(d[1])
    parent = list(range(n))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    idx = 2; ok = True; edges = 0
    for _ in range(m):
        u = int(d[idx]); v = int(d[idx+1]); idx += 2
        ru, rv = find(u), find(v)
        if ru == rv: ok = False
        else: parent[ru] = rv
        edges += 1
    roots = len({find(i) for i in range(n)})
    print("true" if (ok and edges == n-1 and roots == 1) else "false")

def ref_lru_cache():
    import sys
    from collections import OrderedDict
    d = sys.stdin.read().split()
    idx = 0; cap = int(d[idx]); idx += 1; q = int(d[idx]); idx += 1
    cache = OrderedDict(); out = []
    for _ in range(q):
        cmd = d[idx]; idx += 1
        if cmd == "put":
            kk = int(d[idx]); vv = int(d[idx+1]); idx += 2
            if kk in cache: cache.move_to_end(kk)
            cache[kk] = vv
            if len(cache) > cap: cache.popitem(last=False)
        else:
            kk = int(d[idx]); idx += 1
            if kk in cache:
                cache.move_to_end(kk); out.append(str(cache[kk]))
            else:
                out.append("-1")
    print("\n".join(out))

def ref_circular_queue():
    import sys
    d = sys.stdin.read().split()
    idx = 0; k = int(d[idx]); idx += 1; q = int(d[idx]); idx += 1
    buf = [0]*k; head = 0; count = 0; out = []
    for _ in range(q):
        cmd = d[idx]; idx += 1
        if cmd == "enQueue":
            x = int(d[idx]); idx += 1
            if count == k: out.append("false")
            else: buf[(head+count) % k] = x; count += 1; out.append("true")
        elif cmd == "deQueue":
            if count == 0: out.append("false")
            else: head = (head+1) % k; count -= 1; out.append("true")
        elif cmd == "Front":
            out.append(str(buf[head]) if count else "-1")
        elif cmd == "Rear":
            out.append(str(buf[(head+count-1) % k]) if count else "-1")
        elif cmd == "isEmpty":
            out.append("true" if count == 0 else "false")
        elif cmd == "isFull":
            out.append("true" if count == k else "false")
    print("\n".join(out))

def ref_time_map():
    import sys, bisect
    d = sys.stdin.read().split()
    idx = 0; q = int(d[idx]); idx += 1
    store = {}; out = []
    for _ in range(q):
        cmd = d[idx]; idx += 1
        if cmd == "set":
            key = d[idx]; val = d[idx+1]; ts = int(d[idx+2]); idx += 3
            store.setdefault(key, ([], []))
            store[key][0].append(ts); store[key][1].append(val)
        else:
            key = d[idx]; ts = int(d[idx+1]); idx += 2
            if key in store:
                pos = bisect.bisect_right(store[key][0], ts) - 1
                out.append(store[key][1][pos] if pos >= 0 else "")
            else:
                out.append("")
    print("\n".join(out))

# ----------------------------------------------------------------------------
# Robotics / perception reference solutions (pure Python — no numpy)
# ----------------------------------------------------------------------------
def _gauss_solve(H, c):
    """Solve H x = c (dense, small) via Gauss-Jordan with partial pivoting."""
    n = len(c)
    M = [H[k][:] + [c[k]] for k in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        for r in range(n):
            if r != col and abs(M[r][col]) > 1e-18:
                f = M[r][col] / pv
                for cc in range(col, n + 1):
                    M[r][cc] -= f * M[col][cc]
    return [M[k][n] / M[k][k] for k in range(n)]

def _iou(a, b):
    ix1 = max(a[0], b[0]); iy1 = max(a[1], b[1]); ix2 = min(a[2], b[2]); iy2 = min(a[3], b[3])
    iw = max(0.0, ix2 - ix1); ih = max(0.0, iy2 - iy1); inter = iw * ih
    aa = (a[2]-a[0])*(a[3]-a[1]); bb = (b[2]-b[0])*(b[3]-b[1])
    u = aa + bb - inter
    return inter / u if u > 0 else 0.0

def ref_rob_least_squares():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); xs = []; ys = []; idx = 1
    for _ in range(n):
        xs.append(float(d[idx])); ys.append(float(d[idx+1])); idx += 2
    sx = sum(xs); sy = sum(ys); sxx = sum(x*x for x in xs); sxy = sum(x*y for x, y in zip(xs, ys))
    m = (n*sxy - sx*sy) / (n*sxx - sx*sx)
    b = (sy - m*sx) / n
    print("%.4f %.4f" % (m, b))

def ref_rob_covariance():
    import sys, math
    d = sys.stdin.read().split()
    n = int(d[0]); xs = []; ys = []; idx = 1
    for _ in range(n):
        xs.append(float(d[idx])); ys.append(float(d[idx+1])); idx += 2
    qx = float(d[idx]); qy = float(d[idx+1])
    mx = sum(xs)/n; my = sum(ys)/n
    c00 = sum((x-mx)**2 for x in xs)/(n-1)
    c11 = sum((y-my)**2 for y in ys)/(n-1)
    c01 = sum((x-mx)*(y-my) for x, y in zip(xs, ys))/(n-1)
    det = c00*c11 - c01*c01
    i00 = c11/det; i11 = c00/det; i01 = -c01/det
    dx = qx-mx; dy = qy-my
    d2 = dx*(i00*dx + i01*dy) + dy*(i01*dx + i11*dy)
    print("%.4f %.4f %.4f %.4f" % (c00, c01, c01, c11))
    print("%.4f" % math.sqrt(d2))

def ref_rob_quat_rotate():
    import sys, math
    d = list(map(float, sys.stdin.read().split()))
    w, x, y, z = d[0:4]; vx, vy, vz = d[4:7]
    nrm = math.sqrt(w*w + x*x + y*y + z*z)
    w, x, y, z = w/nrm, x/nrm, y/nrm, z/nrm
    r00 = 1-2*(y*y+z*z); r01 = 2*(x*y-w*z); r02 = 2*(x*z+w*y)
    r10 = 2*(x*y+w*z); r11 = 1-2*(x*x+z*z); r12 = 2*(y*z-w*x)
    r20 = 2*(x*z-w*y); r21 = 2*(y*z+w*x); r22 = 1-2*(x*x+y*y)
    print("%.4f %.4f %.4f" % (r00*vx+r01*vy+r02*vz, r10*vx+r11*vy+r12*vz, r20*vx+r21*vy+r22*vz))

def ref_rob_transform():
    import sys
    d = list(map(float, sys.stdin.read().split()))
    R1 = d[0:9]; t1 = d[9:12]; R2 = d[12:21]; t2 = d[21:24]; p = d[24:27]
    def mv(R, v):
        return [R[0]*v[0]+R[1]*v[1]+R[2]*v[2], R[3]*v[0]+R[4]*v[1]+R[5]*v[2], R[6]*v[0]+R[7]*v[1]+R[8]*v[2]]
    a = mv(R2, p); a = [a[i]+t2[i] for i in range(3)]
    b = mv(R1, a); b = [b[i]+t1[i] for i in range(3)]
    print("%.4f %.4f %.4f" % (b[0], b[1], b[2]))

def ref_rob_convolution():
    import sys
    d = sys.stdin.read().split()
    H = int(d[0]); W = int(d[1]); idx = 2
    img = []
    for _ in range(H):
        img.append([int(d[idx+j]) for j in range(W)]); idx += W
    ker = []
    for _ in range(3):
        ker.append([int(d[idx+j]) for j in range(3)]); idx += 3
    for i in range(H):
        row = []
        for j in range(W):
            s = 0
            for ki in range(3):
                for kj in range(3):
                    ii = i+ki-1; jj = j+kj-1
                    if 0 <= ii < H and 0 <= jj < W:
                        s += ker[ki][kj]*img[ii][jj]
            row.append(s)
        print(*row)

def ref_rob_project():
    import sys
    d = list(map(float, sys.stdin.read().split()))
    fx, fy, cx, cy = d[0:4]; R = d[4:13]; t = d[13:16]; X = d[16:19]
    Xc = [R[0]*X[0]+R[1]*X[1]+R[2]*X[2]+t[0], R[3]*X[0]+R[4]*X[1]+R[5]*X[2]+t[1], R[6]*X[0]+R[7]*X[1]+R[8]*X[2]+t[2]]
    print("%.4f %.4f" % (fx*Xc[0]/Xc[2]+cx, fy*Xc[1]/Xc[2]+cy))

def ref_rob_ransac():
    import sys, math
    d = sys.stdin.read().split()
    n = int(d[0]); pts = []; idx = 1
    for _ in range(n):
        pts.append((float(d[idx]), float(d[idx+1]))); idx += 2
    thresh = float(d[idx])
    best = 0
    for i in range(n):
        for j in range(i+1, n):
            x1, y1 = pts[i]; x2, y2 = pts[j]
            dx = x2-x1; dy = y2-y1; L = math.hypot(dx, dy)
            if L < 1e-12: continue
            a = -dy/L; b = dx/L; c = -(a*x1 + b*y1)
            cnt = sum(1 for (px, py) in pts if abs(a*px + b*py + c) <= thresh + 1e-9)
            best = max(best, cnt)
    print(best)

def _kabsch2d(A, B):
    import math
    n = len(A)
    cax = sum(p[0] for p in A)/n; cay = sum(p[1] for p in A)/n
    cbx = sum(p[0] for p in B)/n; cby = sum(p[1] for p in B)/n
    num = den = 0.0
    for (ax, ay), (bx, by) in zip(A, B):
        ax -= cax; ay -= cay; bx -= cbx; by -= cby
        num += ax*by - ay*bx; den += ax*bx + ay*by
    theta = math.atan2(num, den)
    ct = math.cos(theta); st = math.sin(theta)
    tx = cbx - (ct*cax - st*cay); ty = cby - (st*cax + ct*cay)
    return theta, tx, ty

def ref_rob_rigid_align():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); A = []; B = []; idx = 1
    for _ in range(n):
        A.append((float(d[idx]), float(d[idx+1]))); B.append((float(d[idx+2]), float(d[idx+3]))); idx += 4
    theta, tx, ty = _kabsch2d(A, B)
    print("%.4f %.4f %.4f" % (theta, tx, ty))

def ref_rob_kalman_scalar():
    import sys
    d = sys.stdin.read().split()
    q = float(d[0]); r = float(d[1]); n = int(d[2])
    zs = [float(d[3+i]) for i in range(n)]
    x = 0.0; P = 1.0; out = []
    for z in zs:
        P = P + q
        K = P / (P + r)
        x = x + K*(z - x)
        P = (1 - K)*P
        out.append("%.4f" % x)
    print("\n".join(out))

def ref_rob_fusion():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); idx = 1; si = 0.0; sm = 0.0
    for _ in range(n):
        m = float(d[idx]); v = float(d[idx+1]); idx += 2
        si += 1.0/v; sm += m/v
    print("%.4f %.4f" % (sm/si, 1.0/si))

def ref_rob_icp_step():
    import sys
    d = sys.stdin.read().split()
    ns = int(d[0]); idx = 1; S = []
    for _ in range(ns):
        S.append((float(d[idx]), float(d[idx+1]))); idx += 2
    nt = int(d[idx]); idx += 1; T = []
    for _ in range(nt):
        T.append((float(d[idx]), float(d[idx+1]))); idx += 2
    A = []; B = []
    for (sx, sy) in S:
        bi = -1; bd = 1e18
        for k, (tx, ty) in enumerate(T):
            dd = (sx-tx)**2 + (sy-ty)**2
            if dd < bd - 1e-12: bd = dd; bi = k
        A.append((sx, sy)); B.append(T[bi])
    theta, tx, ty = _kabsch2d(A, B)
    print("%.4f %.4f %.4f" % (theta, tx, ty))

def ref_rob_pose_graph():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); m = int(d[1]); anchor = int(d[2]); idx = 3
    H = [[0.0]*n for _ in range(n)]; c = [0.0]*n
    for _ in range(m):
        i = int(d[idx]); j = int(d[idx+1]); meas = float(d[idx+2]); w = float(d[idx+3]); idx += 4
        H[i][i] += w; H[j][j] += w; H[i][j] -= w; H[j][i] -= w
        c[i] += -w*meas; c[j] += w*meas
    for k in range(n):
        H[anchor][k] = 0.0; H[k][anchor] = 0.0
    H[anchor][anchor] = 1.0; c[anchor] = 0.0
    x = _gauss_solve(H, c)
    print(" ".join("%.4f" % v for v in x))

def ref_rob_iou_nms():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); boxes = []; scores = []; idx = 1
    for _ in range(n):
        boxes.append((float(d[idx]), float(d[idx+1]), float(d[idx+2]), float(d[idx+3])))
        scores.append(float(d[idx+4])); idx += 5
    thr = float(d[idx])
    order = sorted(range(n), key=lambda k: (-scores[k], k))
    keep = []; sup = [False]*n
    for k in order:
        if sup[k]: continue
        keep.append(k)
        for k2 in order:
            if k2 != k and not sup[k2] and _iou(boxes[k], boxes[k2]) > thr:
                sup[k2] = True
    print(*keep)

def ref_rob_avg_precision():
    import sys
    d = sys.stdin.read().split()
    nd = int(d[0]); ng = int(d[1]); idx = 2
    dets = []
    for _ in range(nd):
        dets.append(((float(d[idx]), float(d[idx+1]), float(d[idx+2]), float(d[idx+3])), float(d[idx+4]))); idx += 5
    gts = []
    for _ in range(ng):
        gts.append((float(d[idx]), float(d[idx+1]), float(d[idx+2]), float(d[idx+3]))); idx += 4
    thr = float(d[idx])
    dets.sort(key=lambda x: -x[1])
    matched = [False]*ng; tp = [0]*nd; fp = [0]*nd
    for k, (b, s) in enumerate(dets):
        best = 0.0; bj = -1
        for j, g in enumerate(gts):
            iv = _iou(b, g)
            if iv > best: best = iv; bj = j
        if best >= thr and bj >= 0 and not matched[bj]:
            tp[k] = 1; matched[bj] = True
        else:
            fp[k] = 1
    ctp = cfp = 0; rec = []; prec = []
    for k in range(nd):
        ctp += tp[k]; cfp += fp[k]
        rec.append(ctp/ng if ng else 0.0)
        prec.append(ctp/(ctp+cfp) if (ctp+cfp) else 0.0)
    mrec = [0.0]+rec+[1.0]; mpre = [0.0]+prec+[0.0]
    for i in range(len(mpre)-2, -1, -1):
        mpre[i] = max(mpre[i], mpre[i+1])
    ap = sum((mrec[i]-mrec[i-1])*mpre[i] for i in range(1, len(mrec)) if mrec[i] != mrec[i-1])
    print("%.4f" % ap)

def ref_rob_ring_buffer():
    import sys
    d = sys.stdin.read().split()
    idx = 0; cap = int(d[idx]); idx += 1; q = int(d[idx]); idx += 1
    buf = []; out = []
    for _ in range(q):
        cmd = d[idx]; idx += 1
        if cmd == "push":
            x = d[idx]; idx += 1
            buf.append(x)
            if len(buf) > cap: buf.pop(0)
        elif cmd == "latest":
            out.append(buf[-1] if buf else "empty")
        elif cmd == "size":
            out.append(str(len(buf)))
    print("\n".join(out))

def ref_rob_time_sync():
    import sys
    d = sys.stdin.read().split()
    idx = 0; na = int(d[idx]); idx += 1
    A = [float(d[idx+i]) for i in range(na)]; idx += na
    nb = int(d[idx]); idx += 1
    B = [float(d[idx+i]) for i in range(nb)]; idx += nb
    mdt = float(d[idx])
    out = []; j = 0
    for i in range(na):
        while j+1 < nb and abs(B[j+1]-A[i]) <= abs(B[j]-A[i]): j += 1
        if nb > 0 and abs(B[j]-A[i]) <= mdt:
            out.append("%d %d" % (i, j))
    print("\n".join(out))

def ref_rob_frame_ingest():
    import sys
    d = sys.stdin.read().split()
    idx = 0; cap = int(d[idx]); idx += 1; q = int(d[idx]); idx += 1
    buf = [0]*cap; head = 0; count = 0; dropped = 0; out = []
    for _ in range(q):
        cmd = d[idx]; idx += 1
        if cmd == "push":
            x = int(d[idx]); idx += 1
            if count == cap:                 # full -> keep-latest: drop oldest
                head = (head + 1) % cap; count -= 1; dropped += 1
            buf[(head + count) % cap] = x; count += 1
        elif cmd == "pop":
            if count == 0:
                out.append("none")
            else:
                out.append(str(buf[head])); head = (head + 1) % cap; count -= 1
        elif cmd == "latest":
            out.append(str(buf[(head + count - 1) % cap]) if count else "none")
        elif cmd == "dropped":
            out.append(str(dropped))
        elif cmd == "size":
            out.append(str(count))
    print("\n".join(out))

def ref_rob_bev_splat():
    import sys, math
    data = sys.stdin.read().split()
    x_min = float(data[0]); x_max = float(data[1])
    y_min = float(data[2]); y_max = float(data[3]); cell = float(data[4])
    n = int(data[5]); idx = 6
    W = round((x_max - x_min) / cell)
    H = round((y_max - y_min) / cell)
    grid = [[0.0] * W for _ in range(H)]
    for _ in range(n):
        x = float(data[idx]); y = float(data[idx+1]); f = float(data[idx+2]); idx += 3
        col = int(math.floor((x - x_min) / cell))
        row = int(math.floor((y - y_min) / cell))
        if 0 <= col < W and 0 <= row < H:
            grid[row][col] += f
    print("\n".join(" ".join("%.1f" % v for v in r) for r in grid))

def ref_rob_bev_project():
    import sys
    data = sys.stdin.read().split()
    W = int(data[0]); H = int(data[1]); idx = 2
    P = [float(data[idx + i]) for i in range(12)]; idx += 12
    n = int(data[idx]); idx += 1
    out = []
    for i in range(n):
        X = float(data[idx]); Y = float(data[idx+1]); Z = float(data[idx+2]); idx += 3
        h0 = P[0]*X + P[1]*Y + P[2]*Z + P[3]
        h1 = P[4]*X + P[5]*Y + P[6]*Z + P[7]
        depth = P[8]*X + P[9]*Y + P[10]*Z + P[11]
        if depth > 0:
            u = h0 / depth; v = h1 / depth
            if 0 <= u < W and 0 <= v < H:
                out.append("%d %.2f %.2f" % (i, u, v))
    print("\n".join(out))

# ----------------------------------------------------------------------------
# Problem definitions
# ----------------------------------------------------------------------------
def P(id, title, diff, pattern, week, statement, infmt, outfmt, ref, tests, py, cpp,
      category="leetcode", checker="exact", tol=0.0):
    samples = [{"input": t[0], "expected": run_ref(ref, t[0]), "sample": t[1]} for t in tests]
    add(id=id, title=title, diff=diff, pattern=pattern, week=week, statement=statement,
        inputFormat=infmt, outputFormat=outfmt, tests=samples, category=category,
        checker=checker, tol=tol, starter={"python": py, "cpp": cpp})

PY_HEAD = "import sys\n\ndef main():\n    data = sys.stdin.read().split()\n"
CPP_HEAD = "#include <bits/stdc++.h>\nusing namespace std;\n\nint main() {\n    ios::sync_with_stdio(false); cin.tie(nullptr);\n"

P("two-sum", "Two Sum", "Easy", "Arrays / Hashing", 1,
  "<p>Given an array of integers and a target, return the <b>indices</b> (0-based) of the two numbers that add up to the target. Exactly one solution exists; return the indices in ascending order.</p>",
  "Line 1: n. Line 2: n integers. Line 3: target.",
  "The two indices, space-separated, ascending.",
  ref_two_sum,
  [("4\n2 7 11 15\n9\n", True), ("3\n3 2 4\n6\n", True), ("2\n3 3\n6\n", False), ("5\n-1 -2 -3 -4 -5\n-8\n", False)],
  PY_HEAD + "    n = int(data[0])\n    arr = list(map(int, data[1:1+n]))\n    target = int(data[1+n])\n    # TODO: print the two indices\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> a(n);\n    for (auto& x : a) cin >> x;\n    int target; cin >> target;\n    // TODO: print the two indices\n    return 0;\n}\n"),

P("maximum-subarray", "Maximum Subarray", "Medium", "DP / Kadane", 2,
  "<p>Find the contiguous subarray with the largest sum and return that sum.</p>",
  "Line 1: n. Line 2: n integers.",
  "The maximum subarray sum.",
  ref_max_subarray,
  [("9\n-2 1 -3 4 -1 2 1 -5 4\n", True), ("1\n1\n", True), ("5\n5 4 -1 7 8\n", False), ("4\n-3 -2 -5 -1\n", False)],
  PY_HEAD + "    n = int(data[0])\n    arr = list(map(int, data[1:1+n]))\n    # TODO: print the maximum subarray sum\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<long long> a(n);\n    for (auto& x : a) cin >> x;\n    // TODO: print the maximum subarray sum\n    return 0;\n}\n"),

P("product-except-self", "Product of Array Except Self", "Medium", "Arrays / Prefix", 1,
  "<p>Return an array where each element is the product of all the others, <b>without using division</b>. O(n) time.</p>",
  "Line 1: n. Line 2: n integers.",
  "n integers (the answer), space-separated.",
  ref_product_except_self,
  [("4\n1 2 3 4\n", True), ("5\n-1 1 0 -3 3\n", True), ("2\n2 3\n", False)],
  PY_HEAD + "    n = int(data[0])\n    arr = list(map(int, data[1:1+n]))\n    # TODO: print the result array\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<long long> a(n);\n    for (auto& x : a) cin >> x;\n    // TODO: print the result array\n    return 0;\n}\n"),

P("rotate-image", "Rotate Image", "Medium", "Matrix", 1,
  "<p>Rotate an n×n matrix by 90° <b>clockwise</b> and print the result.</p>",
  "Line 1: n. Next n lines: n integers each.",
  "The rotated matrix, n lines of n integers.",
  ref_rotate_image,
  [("3\n1 2 3\n4 5 6\n7 8 9\n", True), ("2\n1 2\n3 4\n", True), ("1\n7\n", False)],
  PY_HEAD + "    n = int(data[0])\n    vals = list(map(int, data[1:1+n*n]))\n    m = [vals[i*n:(i+1)*n] for i in range(n)]\n    # TODO: rotate 90 deg clockwise and print\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<vector<int>> m(n, vector<int>(n));\n    for (auto& r : m) for (auto& x : r) cin >> x;\n    // TODO: rotate 90 deg clockwise and print\n    return 0;\n}\n"),

P("spiral-matrix", "Spiral Matrix", "Medium", "Matrix", 1,
  "<p>Return all elements of the matrix in <b>spiral order</b> (clockwise from top-left).</p>",
  "Line 1: rows cols. Next rows lines: cols integers each.",
  "All elements in spiral order, space-separated on one line.",
  ref_spiral,
  [("3 3\n1 2 3\n4 5 6\n7 8 9\n", True), ("3 4\n1 2 3 4\n5 6 7 8\n9 10 11 12\n", True), ("1 1\n5\n", False)],
  PY_HEAD + "    rows = int(data[0]); cols = int(data[1])\n    vals = list(map(int, data[2:2+rows*cols]))\n    m = [vals[i*cols:(i+1)*cols] for i in range(rows)]\n    # TODO: print spiral order\n\nmain()\n",
  CPP_HEAD + "    int rows, cols; cin >> rows >> cols;\n    vector<vector<int>> m(rows, vector<int>(cols));\n    for (auto& r : m) for (auto& x : r) cin >> x;\n    // TODO: print spiral order\n    return 0;\n}\n"),

P("number-of-islands", "Number of Islands", "Medium", "Grid BFS/DFS", 2,
  "<p>Count the islands in a grid of <code>'1'</code> (land) and <code>'0'</code> (water). Cells connect 4-directionally.</p>",
  "Line 1: rows cols. Next rows lines: a string of cols characters ('0'/'1').",
  "The number of islands.",
  ref_num_islands,
  [("4 5\n11110\n11010\n11000\n00000\n", True), ("3 3\n101\n010\n101\n", True), ("1 1\n0\n", False)],
  PY_HEAD.replace("split()", "split('\\n')") + "    rows, cols = map(int, data[0].split())\n    grid = [list(data[1+i].strip()) for i in range(rows)]\n    # TODO: print the island count\n\nmain()\n",
  CPP_HEAD + "    int rows, cols; cin >> rows >> cols;\n    vector<string> g(rows);\n    for (auto& s : g) cin >> s;\n    // TODO: print the island count\n    return 0;\n}\n"),

P("path-with-minimum-effort", "Path With Minimum Effort", "Medium", "Grid Dijkstra", 13,
  "<p>Given a <code>rows x cols</code> grid of integer heights, find a path from the top-left to the bottom-right cell moving <b>4-directionally</b>. A path's <b>effort</b> is the maximum absolute height difference between any two consecutive cells on it. Return the minimum possible effort.</p>",
  "Line 1: rows cols. Next rows lines: cols integers each.",
  "The minimum effort (an integer).",
  ref_path_minimum_effort,
  [("3 3\n1 2 2\n3 8 2\n5 3 5\n", True), ("3 3\n1 2 3\n3 8 4\n5 3 5\n", True),
   ("5 5\n1 2 1 1 1\n1 2 1 2 1\n1 2 1 2 1\n1 2 1 2 1\n1 1 1 2 1\n", False), ("1 1\n42\n", False)],
  PY_HEAD + "    rows = int(data[0]); cols = int(data[1])\n    vals = list(map(int, data[2:2+rows*cols]))\n    h = [vals[i*cols:(i+1)*cols] for i in range(rows)]\n    # TODO: print the minimum effort\n\nmain()\n",
  CPP_HEAD + "    int rows, cols; cin >> rows >> cols;\n    vector<vector<int>> h(rows, vector<int>(cols));\n    for (auto& r : h) for (auto& x : r) cin >> x;\n    // TODO: print the minimum effort\n    return 0;\n}\n"),

P("shortest-path-in-binary-matrix", "Shortest Path in Binary Matrix", "Medium", "Grid BFS/A*", 13,
  "<p>In an <code>n x n</code> grid of <code>'0'</code> (clear) and <code>'1'</code> (blocked), find the length of the shortest <b>clear path</b> from the top-left to the bottom-right cell, moving <b>8-directionally</b> between clear cells. Path length is the number of visited cells. Return <code>-1</code> if no path exists.</p>",
  "Line 1: n. Next n lines: a string of n characters ('0'/'1').",
  "The shortest clear-path length (number of cells), or -1.",
  ref_shortest_path_binary_matrix,
  [("2\n00\n00\n", True), ("3\n000\n110\n110\n", True), ("3\n000\n111\n000\n", False), ("1\n0\n", False)],
  PY_HEAD.replace("split()", "split('\\n')") + "    n = int(data[0].strip())\n    grid = [data[1+i].strip() for i in range(n)]\n    # TODO: print the shortest clear-path length, or -1\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<string> g(n);\n    for (auto& s : g) cin >> s;\n    // TODO: print the shortest clear-path length, or -1\n    return 0;\n}\n"),

P("image-smoother", "Image Smoother", "Easy", "Matrix / Convolution", 6,
  "<p>For each cell output the floor of the average of itself and its (up to 8) neighbors — a 3×3 box filter.</p>",
  "Line 1: rows cols. Next rows lines: cols integers each.",
  "The smoothed matrix, rows lines of cols integers.",
  ref_image_smoother,
  [("3 3\n1 1 1\n1 0 1\n1 1 1\n", True), ("2 2\n100 200\n100 200\n", True), ("1 3\n2 4 6\n", False)],
  PY_HEAD + "    rows = int(data[0]); cols = int(data[1])\n    vals = list(map(int, data[2:2+rows*cols]))\n    m = [vals[i*cols:(i+1)*cols] for i in range(rows)]\n    # TODO: print the smoothed matrix\n\nmain()\n",
  CPP_HEAD + "    int rows, cols; cin >> rows >> cols;\n    vector<vector<int>> m(rows, vector<int>(cols));\n    for (auto& r : m) for (auto& x : r) cin >> x;\n    // TODO: print the smoothed matrix\n    return 0;\n}\n"),

P("k-closest-points", "K Closest Points to Origin", "Medium", "Heap / Sorting", 7,
  "<p>Return the k points closest to the origin (Euclidean). Break ties by x then y so the answer is deterministic; print sorted by (distance, x, y).</p>",
  "Line 1: n. Next n lines: x y. Last line: k.",
  "k lines, each 'x y', ordered by distance then x then y.",
  ref_k_closest,
  [("3\n1 3\n-2 2\n5 8\n2\n", True), ("2\n3 3\n5 -1\n1\n", True), ("4\n0 1\n1 0\n2 2\n-1 -1\n3\n", False)],
  PY_HEAD + "    n = int(data[0])\n    pts = []\n    idx = 1\n    for _ in range(n):\n        pts.append((int(data[idx]), int(data[idx+1]))); idx += 2\n    k = int(data[idx])\n    # TODO: print the k closest points\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<pair<int,int>> p(n);\n    for (auto& q : p) cin >> q.first >> q.second;\n    int k; cin >> k;\n    // TODO: print the k closest points\n    return 0;\n}\n"),

P("max-points-on-a-line", "Max Points on a Line", "Hard", "Geometry", 7,
  "<p>Given n points on a plane, return the maximum number of points that lie on the same straight line.</p>",
  "Line 1: n. Next n lines: x y.",
  "The maximum number of collinear points.",
  ref_max_points,
  [("6\n1 1\n2 2\n3 3\n1 4\n2 5\n3 6\n", True), ("3\n1 1\n3 2\n5 3\n", True), ("1\n0 0\n", False), ("4\n0 0\n1 1\n2 2\n3 3\n", False)],
  PY_HEAD + "    n = int(data[0])\n    pts = []\n    idx = 1\n    for _ in range(n):\n        pts.append((int(data[idx]), int(data[idx+1]))); idx += 2\n    # TODO: print max points on a line\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<pair<int,int>> p(n);\n    for (auto& q : p) cin >> q.first >> q.second;\n    // TODO: print max points on a line\n    return 0;\n}\n"),

P("moving-average", "Moving Average from Data Stream", "Easy", "Stream / Sliding Window", 8,
  "<p>Maintain a moving average over a sliding window of the given size. For each incoming value, print the current average (5 decimals).</p>",
  "Line 1: window size. Line 2: m (count). Line 3: m integers (the stream).",
  "m lines, each the moving average formatted to 5 decimals.",
  ref_moving_average,
  [("3\n5\n1 10 3 5 20\n", True), ("1\n3\n4 0 8\n", True), ("2\n4\n2 2 2 2\n", False)],
  PY_HEAD + "    size = int(data[0]); m = int(data[1])\n    vals = list(map(int, data[2:2+m]))\n    # TODO: print each moving average with '%.5f' % avg\n\nmain()\n",
  CPP_HEAD + "    int size, m; cin >> size >> m;\n    vector<int> v(m);\n    for (auto& x : v) cin >> x;\n    cout << fixed << setprecision(5);\n    // TODO: print each moving average\n    return 0;\n}\n"),

P("sliding-window-maximum", "Sliding Window Maximum", "Hard", "Monotonic Deque", 8,
  "<p>Given an array and window size k, output the maximum of each contiguous window.</p>",
  "Line 1: n. Line 2: n integers. Line 3: k.",
  "The window maxima, space-separated.",
  ref_sliding_window_max,
  [("8\n1 3 -1 -3 5 3 6 7\n3\n", True), ("1\n1\n1\n", True), ("6\n9 8 7 6 5 4\n2\n", False)],
  PY_HEAD + "    n = int(data[0])\n    a = list(map(int, data[1:1+n]))\n    k = int(data[1+n])\n    # TODO: print the window maxima\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> a(n);\n    for (auto& x : a) cin >> x;\n    int k; cin >> k;\n    // TODO: print the window maxima\n    return 0;\n}\n"),

P("course-schedule", "Course Schedule", "Medium", "Graph / Topo Sort", 2,
  "<p>There are numCourses courses. Each edge 'a b' means course a depends on course b. Determine if all courses can be finished (no cycle).</p>",
  "Line 1: numCourses. Line 2: e (edges). Next e lines: a b.",
  "'true' or 'false'.",
  ref_course_schedule,
  [("2\n1\n1 0\n", True), ("2\n2\n1 0\n0 1\n", True), ("4\n3\n1 0\n2 1\n3 2\n", False)],
  PY_HEAD + "    n = int(data[0]); e = int(data[1])\n    edges = []\n    idx = 2\n    for _ in range(e):\n        edges.append((int(data[idx]), int(data[idx+1]))); idx += 2\n    # TODO: print 'true' or 'false'\n\nmain()\n",
  CPP_HEAD + "    int n, e; cin >> n >> e;\n    vector<pair<int,int>> edges(e);\n    for (auto& p : edges) cin >> p.first >> p.second;\n    // TODO: print \"true\" or \"false\"\n    return 0;\n}\n"),

P("network-delay-time", "Network Delay Time", "Medium", "Dijkstra", 9,
  "<p>A signal starts at node k in a network of n nodes (1-indexed). Each directed edge 'u v w' has travel time w. Return the time for all nodes to receive the signal, or -1 if impossible.</p>",
  "Line 1: n m k. Next m lines: u v w.",
  "The delay time, or -1.",
  ref_network_delay,
  [("4 4 2\n2 1 1\n2 3 1\n3 4 1\n1 4 5\n", True), ("2 1 1\n1 2 1\n", True), ("2 1 2\n1 2 1\n", False)],
  PY_HEAD + "    n = int(data[0]); m = int(data[1]); k = int(data[2])\n    edges = []\n    idx = 3\n    for _ in range(m):\n        edges.append((int(data[idx]), int(data[idx+1]), int(data[idx+2]))); idx += 3\n    # TODO: print the delay time or -1\n\nmain()\n",
  CPP_HEAD + "    int n, m, k; cin >> n >> m >> k;\n    vector<array<int,3>> edges(m);\n    for (auto& e : edges) cin >> e[0] >> e[1] >> e[2];\n    // TODO: print the delay time or -1\n    return 0;\n}\n"),

P("maximal-square", "Maximal Square", "Medium", "DP / Grid", 10,
  "<p>In a binary grid, find the largest square containing only 1s and return its <b>area</b>.</p>",
  "Line 1: rows cols. Next rows lines: a string of cols characters ('0'/'1').",
  "The area of the largest all-ones square.",
  ref_maximal_square,
  [("4 5\n10100\n10111\n11111\n10010\n", True), ("2 2\n01\n10\n", True), ("1 1\n0\n", False)],
  PY_HEAD.replace("split()", "split('\\n')") + "    rows, cols = map(int, data[0].split())\n    grid = [data[1+i].strip() for i in range(rows)]\n    # TODO: print the maximal square area\n\nmain()\n",
  CPP_HEAD + "    int rows, cols; cin >> rows >> cols;\n    vector<string> g(rows);\n    for (auto& s : g) cin >> s;\n    // TODO: print the maximal square area\n    return 0;\n}\n"),

P("word-ladder", "Word Ladder", "Hard", "BFS", 10,
  "<p>Return the number of words in the shortest transformation sequence from beginWord to endWord, changing one letter at a time, where each intermediate word must be in the word list. Return 0 if impossible. (Length counts both endpoints.)</p>",
  "Line 1: beginWord. Line 2: endWord. Line 3: count. Next count lines: the word list.",
  "The length of the shortest sequence, or 0.",
  ref_word_ladder,
  [("hit\ncog\n6\nhot\ndot\ndog\nlot\nlog\ncog\n", True), ("hit\ncog\n5\nhot\ndot\ndog\nlot\nlog\n", True), ("a\nc\n2\nb\nc\n", False)],
  "import sys\n\ndef main():\n    lines = sys.stdin.read().split('\\n')\n    begin = lines[0].strip(); end = lines[1].strip()\n    cnt = int(lines[2])\n    words = [lines[3+i].strip() for i in range(cnt)]\n    # TODO: print shortest ladder length or 0\n\nmain()\n",
  CPP_HEAD + "    string begin, end; cin >> begin >> end;\n    int cnt; cin >> cnt;\n    vector<string> words(cnt);\n    for (auto& w : words) cin >> w;\n    // TODO: print shortest ladder length or 0\n    return 0;\n}\n"),

P("merge-intervals", "Merge Intervals", "Medium", "Intervals", 2,
  "<p>Merge all overlapping intervals and print them sorted by start.</p>",
  "Line 1: n. Next n lines: start end.",
  "The merged intervals, one 'start end' per line, sorted by start.",
  ref_merge_intervals,
  [("4\n1 3\n2 6\n8 10\n15 18\n", True), ("2\n1 4\n4 5\n", True), ("3\n1 4\n0 4\n2 3\n", False)],
  PY_HEAD + "    n = int(data[0])\n    iv = []\n    idx = 1\n    for _ in range(n):\n        iv.append((int(data[idx]), int(data[idx+1]))); idx += 2\n    # TODO: print merged intervals\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<pair<int,int>> iv(n);\n    for (auto& p : iv) cin >> p.first >> p.second;\n    // TODO: print merged intervals\n    return 0;\n}\n"),

P("set-matrix-zeroes", "Set Matrix Zeroes", "Medium", "Matrix", 1,
  "<p>If an element is 0, set its entire row and column to 0 — and print the result. (Classic follow-up: do it in O(1) extra space.)</p>",
  "Line 1: rows cols. Next rows lines: cols integers each.",
  "The modified matrix, rows lines of cols integers.",
  ref_set_matrix_zeroes,
  [("3 3\n1 1 1\n1 0 1\n1 1 1\n", True), ("3 4\n0 1 2 0\n3 4 5 2\n1 3 1 5\n", True), ("1 1\n5\n", False)],
  PY_HEAD + "    rows = int(data[0]); cols = int(data[1])\n    vals = list(map(int, data[2:2+rows*cols]))\n    m = [vals[i*cols:(i+1)*cols] for i in range(rows)]\n    # TODO: zero out rows/cols and print the matrix\n\nmain()\n",
  CPP_HEAD + "    int rows, cols; cin >> rows >> cols;\n    vector<vector<int>> m(rows, vector<int>(cols));\n    for (auto& r : m) for (auto& x : r) cin >> x;\n    // TODO: zero out rows/cols and print the matrix\n    return 0;\n}\n"),

P("pacific-atlantic", "Pacific Atlantic Water Flow", "Medium", "Grid DFS/BFS", 2,
  "<p>Water flows from a cell to a 4-neighbor with height <b>less than or equal</b> to it. The Pacific touches the top and left edges; the Atlantic touches the bottom and right edges. Print all cells from which water can reach <b>both</b> oceans.</p>",
  "Line 1: m n. Next m lines: n integers (heights).",
  "Each qualifying cell as 'row col' (0-indexed), one per line, sorted by row then col.",
  ref_pacific_atlantic,
  [("5 5\n1 2 2 3 5\n3 2 3 4 4\n2 4 5 3 1\n6 7 1 4 5\n5 1 1 2 4\n", True), ("1 1\n1\n", True), ("3 3\n1 2 3\n8 9 4\n7 6 5\n", False)],
  PY_HEAD + "    m = int(data[0]); n = int(data[1])\n    vals = list(map(int, data[2:2+m*n]))\n    h = [vals[i*n:(i+1)*n] for i in range(m)]\n    # TODO: print cells (row col) that reach both oceans, sorted\n\nmain()\n",
  CPP_HEAD + "    int m, n; cin >> m >> n;\n    vector<vector<int>> h(m, vector<int>(n));\n    for (auto& r : h) for (auto& x : r) cin >> x;\n    // TODO: print cells (row col) that reach both oceans, sorted\n    return 0;\n}\n"),

P("find-k-closest-elements", "Find K Closest Elements", "Medium", "Binary Search", 20,
  "<p>Given a <b>sorted</b> array, return the k elements closest to x, in ascending order. Closeness is |a-x|; ties prefer the smaller value.</p>",
  "Line 1: n. Line 2: n integers (ascending). Line 3: k x.",
  "The k closest elements, ascending, space-separated.",
  ref_find_k_closest,
  [("5\n1 2 3 4 5\n4 3\n", True), ("5\n1 2 3 4 5\n4 -1\n", True), ("6\n1 1 1 10 10 10\n1 9\n", False)],
  PY_HEAD + "    n = int(data[0])\n    a = list(map(int, data[1:1+n]))\n    k = int(data[1+n]); x = int(data[2+n])\n    # TODO: print the k closest elements (ascending)\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n; vector<int> a(n);\n    for (auto& v : a) cin >> v;\n    int k, x; cin >> k >> x;\n    // TODO: print the k closest elements (ascending)\n    return 0;\n}\n"),

P("find-median-from-data-stream", "Find Median from Data Stream", "Hard", "Two Heaps", 1,
  "<p>Process a stream of operations. <code>add x</code> inserts a number; <code>median</code> queries the current median. For each <code>median</code>, print the median formatted to <b>one decimal</b> (e.g. <code>2.0</code>, <code>2.5</code>).</p>",
  "Line 1: q (operations). Next q lines: 'add x' or 'median'.",
  "One line per 'median' query: the median to 1 decimal.",
  ref_find_median,
  [("5\nadd 1\nadd 2\nmedian\nadd 3\nmedian\n", True), ("4\nadd 5\nmedian\nadd 1\nmedian\n", True), ("3\nadd 2\nadd 2\nmedian\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split()\n    idx = 0\n    q = int(data[idx]); idx += 1\n    out = []\n    # TODO: maintain a structure (e.g. two heaps)\n    for _ in range(q):\n        cmd = data[idx]; idx += 1\n        if cmd == \"add\":\n            x = int(data[idx]); idx += 1\n            pass  # TODO: add x\n        else:\n            pass  # TODO: out.append('%.1f' % median)\n    print(\"\\n\".join(out))\n\nmain()\n",
  CPP_HEAD + "    int q; cin >> q;\n    cout << fixed << setprecision(1);\n    string cmd;\n    // TODO: maintain a structure (e.g. two heaps)\n    for (int i = 0; i < q; i++) {\n        cin >> cmd;\n        if (cmd == \"add\") { long long x; cin >> x; /* TODO */ }\n        else { /* TODO: print median */ }\n    }\n    return 0;\n}\n"),

P("graph-valid-tree", "Graph Valid Tree", "Medium", "Union-Find", 2,
  "<p>Given n nodes (0..n-1) and an undirected edge list, decide whether the graph forms a <b>valid tree</b> (fully connected and acyclic).</p>",
  "Line 1: n m. Next m lines: u v.",
  "'true' or 'false'.",
  ref_graph_valid_tree,
  [("5\n4\n0 1\n0 2\n0 3\n1 4\n", True), ("5\n5\n0 1\n1 2\n2 3\n1 3\n1 4\n", True), ("4\n2\n0 1\n2 3\n", False)],
  PY_HEAD + "    n = int(data[0]); m = int(data[1])\n    edges = []\n    idx = 2\n    for _ in range(m):\n        edges.append((int(data[idx]), int(data[idx+1]))); idx += 2\n    # TODO: print 'true' if it is a valid tree else 'false'\n\nmain()\n",
  CPP_HEAD + "    int n, m; cin >> n >> m;\n    vector<pair<int,int>> edges(m);\n    for (auto& e : edges) cin >> e.first >> e.second;\n    // TODO: print \"true\" or \"false\"\n    return 0;\n}\n"),

P("lru-cache", "LRU Cache", "Medium", "Design / Hash + List", 1,
  "<p>Implement an LRU cache with the given capacity. <code>put k v</code> inserts/updates; <code>get k</code> returns the value or -1 and marks it most-recently-used. Evict the least-recently-used item when over capacity. Print the result of every <code>get</code>.</p>",
  "Line 1: capacity. Line 2: q. Next q lines: 'put k v' or 'get k'.",
  "One line per 'get': the value, or -1.",
  ref_lru_cache,
  [("2\n6\nput 1 1\nput 2 2\nget 1\nput 3 3\nget 2\nget 3\n", True), ("1\n4\nput 1 10\nget 1\nput 2 20\nget 1\n", True), ("2\n3\nget 5\nput 5 5\nget 5\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split()\n    idx = 0\n    cap = int(data[idx]); idx += 1\n    q = int(data[idx]); idx += 1\n    out = []\n    # TODO: build the LRU cache (capacity = cap)\n    for _ in range(q):\n        cmd = data[idx]; idx += 1\n        if cmd == \"put\":\n            k = int(data[idx]); v = int(data[idx+1]); idx += 2\n            pass  # TODO: put k, v\n        else:\n            k = int(data[idx]); idx += 1\n            pass  # TODO: out.append(str(get(k)))\n    print(\"\\n\".join(out))\n\nmain()\n",
  CPP_HEAD + "    int cap, q; cin >> cap >> q;\n    string cmd;\n    // TODO: build the LRU cache (capacity = cap)\n    for (int i = 0; i < q; i++) {\n        cin >> cmd;\n        if (cmd == \"put\") { int k, v; cin >> k >> v; /* TODO */ }\n        else { int k; cin >> k; /* TODO: print get(k) */ }\n    }\n    return 0;\n}\n"),

P("design-circular-queue", "Design Circular Queue", "Medium", "Design / Ring Buffer", 11,
  "<p>Implement a circular queue of capacity k. Operations: <code>enQueue x</code>, <code>deQueue</code>, <code>Front</code>, <code>Rear</code>, <code>isEmpty</code>, <code>isFull</code>. enQueue/deQueue print <code>true</code>/<code>false</code>; Front/Rear print the value or -1; isEmpty/isFull print <code>true</code>/<code>false</code>. Print the result of every operation.</p>",
  "Line 1: k (capacity). Line 2: q. Next q lines: an operation (with an arg for enQueue).",
  "One line per operation: its return value.",
  ref_circular_queue,
  [("3\n7\nenQueue 1\nenQueue 2\nenQueue 3\nenQueue 4\nRear\nisFull\ndeQueue\n", True), ("2\n4\nisEmpty\nenQueue 5\nFront\ndeQueue\n", True), ("1\n3\nenQueue 9\nRear\ndeQueue\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split()\n    idx = 0\n    k = int(data[idx]); idx += 1\n    q = int(data[idx]); idx += 1\n    out = []\n    # TODO: build the circular queue (capacity = k)\n    for _ in range(q):\n        cmd = data[idx]; idx += 1\n        if cmd == \"enQueue\":\n            x = int(data[idx]); idx += 1\n            pass  # TODO: out.append('true'/'false')\n        else:\n            pass  # TODO: handle deQueue/Front/Rear/isEmpty/isFull\n    print(\"\\n\".join(out))\n\nmain()\n",
  CPP_HEAD + "    int k, q; cin >> k >> q;\n    string cmd;\n    // TODO: build the circular queue (capacity = k)\n    for (int i = 0; i < q; i++) {\n        cin >> cmd;\n        if (cmd == \"enQueue\") { int x; cin >> x; /* TODO */ }\n        else { /* TODO: deQueue/Front/Rear/isEmpty/isFull */ }\n    }\n    return 0;\n}\n"),

P("time-based-key-value-store", "Time-Based Key-Value Store", "Medium", "Design / Binary Search", 11,
  "<p>Implement a store where <code>set key value ts</code> stores a value at timestamp ts (timestamps strictly increase per key), and <code>get key ts</code> returns the value with the largest timestamp ≤ ts, or an empty string if none. Print every <code>get</code> result.</p>",
  "Line 1: q. Next q lines: 'set key value ts' or 'get key ts'. (key/value are single tokens.)",
  "One line per 'get': the value, or an empty line if none.",
  ref_time_map,
  [("5\nset foo bar 1\nget foo 1\nget foo 3\nset foo baz 4\nget foo 4\n", True), ("3\nget x 1\nset x a 5\nget x 10\n", True), ("4\nset k v1 1\nset k v2 2\nget k 1\nget k 2\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split()\n    idx = 0\n    q = int(data[idx]); idx += 1\n    out = []\n    # TODO: build the time-based store\n    for _ in range(q):\n        cmd = data[idx]; idx += 1\n        if cmd == \"set\":\n            key = data[idx]; val = data[idx+1]; ts = int(data[idx+2]); idx += 3\n            pass  # TODO: set\n        else:\n            key = data[idx]; ts = int(data[idx+1]); idx += 2\n            pass  # TODO: out.append(get(key, ts))\n    print(\"\\n\".join(out))\n\nmain()\n",
  CPP_HEAD + "    int q; cin >> q;\n    string cmd;\n    // TODO: build the time-based store\n    for (int i = 0; i < q; i++) {\n        cin >> cmd;\n        if (cmd == \"set\") { string key, val; int ts; cin >> key >> val >> ts; /* TODO */ }\n        else { string key; int ts; cin >> key >> ts; /* TODO: print get */ }\n    }\n    return 0;\n}\n"),

# ----------------------------------------------------------------------------
# Robotics / perception problems (numpy-free; float-tolerant judging)
# ----------------------------------------------------------------------------
ROB = dict(category="robotics", checker="float", tol=1e-3)
ROB_EXACT = dict(category="robotics", checker="exact")
CPP_F = CPP_HEAD + "    cout << fixed << setprecision(6);\n"

P("rob-least-squares-line", "Least-Squares Line Fit", "Easy", "Linear Algebra", 4,
  "<p>Fit the best line <code>y = m·x + b</code> to noisy points by ordinary least squares (closed-form normal equations). Print the slope and intercept.</p>",
  "Line 1: n. Next n lines: x y (floats).",
  "'m b' (slope, intercept) to ~4 decimals.",
  ref_rob_least_squares,
  [("4\n0 1\n1 3\n2 5\n3 7\n", True), ("5\n0 1.1\n1 0.9\n2 3.2\n3 2.8\n4 5.1\n", True), ("3\n1 2\n2 4\n3 6\n", False)],
  PY_HEAD + "    n = int(data[0])\n    pts = [(float(data[1+2*i]), float(data[2+2*i])) for i in range(n)]\n    # TODO: print 'm b' via least squares\n\nmain()\n",
  CPP_F + "    int n; cin >> n;\n    vector<double> x(n), y(n);\n    for (int i = 0; i < n; i++) cin >> x[i] >> y[i];\n    // TODO: print 'm b' via least squares\n    return 0;\n}\n", **ROB),

P("rob-covariance-mahalanobis", "Covariance & Mahalanobis Distance", "Medium", "Probability", 4,
  "<p>From a set of 2D points compute the (sample, divided by n-1) covariance matrix, then the Mahalanobis distance of a query point to the mean.</p>",
  "Line 1: n. Next n lines: x y. Last line: qx qy (the query point).",
  "Line 1: covariance 'c00 c01 c10 c11'. Line 2: Mahalanobis distance.",
  ref_rob_covariance,
  [("4\n0 0\n2 0\n0 2\n2 2\n3 3\n", True), ("5\n1 2\n2 1\n3 5\n4 3\n5 6\n3 4\n", True), ("3\n0 0\n2 1\n1 3\n4 4\n", False)],
  PY_HEAD + "    n = int(data[0])\n    pts = [(float(data[1+2*i]), float(data[2+2*i])) for i in range(n)]\n    qx = float(data[1+2*n]); qy = float(data[2+2*n])\n    # TODO: print covariance (4 nums) then Mahalanobis distance\n\nmain()\n",
  CPP_F + "    int n; cin >> n;\n    vector<double> x(n), y(n);\n    for (int i = 0; i < n; i++) cin >> x[i] >> y[i];\n    double qx, qy; cin >> qx >> qy;\n    // TODO: print covariance then Mahalanobis distance\n    return 0;\n}\n", **ROB),

P("rob-quaternion-rotate", "Rotate a Vector by a Quaternion", "Easy", "3D Geometry", 5,
  "<p>Given a (possibly unnormalized) quaternion [w x y z] and a 3D vector, return the rotated vector. Normalize the quaternion first.</p>",
  "Line 1: w x y z. Line 2: vx vy vz.",
  "The rotated vector 'rx ry rz'.",
  ref_rob_quat_rotate,
  [("0.7071068 0 0 0.7071068\n1 0 0\n", True), ("1 0 0 0\n3 -2 5\n", True), ("0.5 0.5 0.5 0.5\n1 0 0\n", False)],
  "import sys\n\ndef main():\n    d = list(map(float, sys.stdin.read().split()))\n    w, x, y, z = d[0:4]\n    vx, vy, vz = d[4:7]\n    # TODO: normalize q and print the rotated vector\n\nmain()\n",
  CPP_F + "    double w, x, y, z, vx, vy, vz;\n    cin >> w >> x >> y >> z >> vx >> vy >> vz;\n    // TODO: normalize q and print the rotated vector\n    return 0;\n}\n", **ROB),

P("rob-transform-point", "Compose SE(3) and Transform a Point", "Medium", "3D Geometry", 5,
  "<p>Given two rigid transforms T1=(R1,t1) and T2=(R2,t2) (rotations are 3×3 row-major), apply the composition <code>T1 ∘ T2</code> to a point p, i.e. compute <code>R1·(R2·p + t2) + t1</code>.</p>",
  "Line 1: R1 (9 numbers, row-major). Line 2: t1 (3). Line 3: R2 (9). Line 4: t2 (3). Line 5: p (3).",
  "The transformed point 'x y z'.",
  ref_rob_transform,
  [("1 0 0 0 1 0 0 0 1\n5 2 0\n0 -1 0 1 0 0 0 0 1\n0 0 0\n1 0 0\n", True), ("1 0 0 0 1 0 0 0 1\n0 0 0\n1 0 0 0 1 0 0 0 1\n1 2 3\n0 0 0\n", True), ("0 -1 0 1 0 0 0 0 1\n1 1 1\n1 0 0 0 1 0 0 0 1\n0 0 0\n2 0 0\n", False)],
  "import sys\n\ndef main():\n    d = list(map(float, sys.stdin.read().split()))\n    R1 = d[0:9]; t1 = d[9:12]; R2 = d[12:21]; t2 = d[21:24]; p = d[24:27]\n    # TODO: print R1*(R2*p + t2) + t1\n\nmain()\n",
  CPP_F + "    vector<double> d(27);\n    for (auto& v : d) cin >> v;\n    // d[0:9]=R1, d[9:12]=t1, d[12:21]=R2, d[21:24]=t2, d[24:27]=p\n    // TODO: print R1*(R2*p + t2) + t1\n    return 0;\n}\n", **ROB),

P("rob-convolution-2d", "2D Cross-Correlation", "Easy", "Image Processing", 6,
  "<p>Apply a 3×3 kernel to an image by <b>cross-correlation</b> (slide the kernel as-is, no flip) with zero padding. Output the result (same size). Integer arithmetic — e.g. feed a Sobel kernel to get edges.</p>",
  "Line 1: H W. Next H lines: W integers (image). Next 3 lines: 3 integers each (kernel).",
  "The H×W result, integers.",
  ref_rob_convolution,
  [("3 3\n0 0 0\n0 1 0\n0 0 0\n1 2 1\n2 4 2\n1 2 1\n", True), ("3 4\n10 10 10 10\n10 10 10 10\n10 10 10 10\n-1 0 1\n-2 0 2\n-1 0 1\n", True), ("1 3\n1 2 3\n0 0 0\n0 1 0\n0 0 0\n", False)],
  PY_HEAD + "    H = int(data[0]); W = int(data[1]); idx = 2\n    img = [[int(data[idx + i*W + j]) for j in range(W)] for i in range(H)]; idx += H*W\n    ker = [[int(data[idx + i*3 + j]) for j in range(3)] for i in range(3)]\n    # TODO: print the cross-correlated image (zero padding)\n\nmain()\n",
  CPP_HEAD + "    int H, W; cin >> H >> W;\n    vector<vector<int>> img(H, vector<int>(W));\n    for (auto& r : img) for (auto& v : r) cin >> v;\n    vector<vector<int>> ker(3, vector<int>(3));\n    for (auto& r : ker) for (auto& v : r) cin >> v;\n    // TODO: print the cross-correlated image (zero padding)\n    return 0;\n}\n", **ROB_EXACT),

P("rob-project-point", "Project a 3D Point to a Pixel", "Easy", "Camera Model", 6,
  "<p>Project a world point to pixel coordinates with the pinhole model: transform to the camera frame with (R,t), then apply intrinsics. <code>u = fx·X/Z + cx</code>, <code>v = fy·Y/Z + cy</code>.</p>",
  "Line 1: fx fy cx cy. Line 2: R (9, row-major). Line 3: t (3). Line 4: world point (3).",
  "The pixel 'u v'.",
  ref_rob_project,
  [("800 800 320 240\n1 0 0 0 1 0 0 0 1\n0 0 0\n0 0 5\n", True), ("800 800 320 240\n1 0 0 0 1 0 0 0 1\n0 0 0\n1 0.5 5\n", True), ("500 500 100 100\n1 0 0 0 1 0 0 0 1\n0 0 2\n1 -1 3\n", False)],
  "import sys\n\ndef main():\n    d = list(map(float, sys.stdin.read().split()))\n    fx, fy, cx, cy = d[0:4]; R = d[4:13]; t = d[13:16]; X = d[16:19]\n    # TODO: print the pixel 'u v'\n\nmain()\n",
  CPP_F + "    double fx, fy, cx, cy; cin >> fx >> fy >> cx >> cy;\n    vector<double> R(9); for (auto& v : R) cin >> v;\n    vector<double> t(3); for (auto& v : t) cin >> v;\n    vector<double> X(3); for (auto& v : X) cin >> v;\n    // TODO: print the pixel 'u v'\n    return 0;\n}\n", **ROB),

P("rob-ransac-line-inliers", "RANSAC Line — Max Inliers", "Medium", "Robust Fitting", 7,
  "<p>Find the line (through some pair of the given points) that has the most inliers, where a point is an inlier if its perpendicular distance to the line is ≤ threshold. Print the maximum inlier count. (Deterministic version of RANSAC's scoring — try every pair.)</p>",
  "Line 1: n. Next n lines: x y. Last line: threshold (float).",
  "The maximum number of inliers (an integer).",
  ref_rob_ransac,
  [("5\n0 0\n1 1\n2 2\n3 3\n0 5\n0.1\n", True), ("6\n0 0\n1 0\n2 0\n0 1\n1 1\n2 1\n0.1\n", True), ("4\n0 0\n1 1\n2 2\n5 0\n0.5\n", False)],
  PY_HEAD + "    n = int(data[0])\n    pts = [(float(data[1+2*i]), float(data[2+2*i])) for i in range(n)]\n    thresh = float(data[1+2*n])\n    # TODO: print the max inlier count over all candidate lines\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<double> x(n), y(n);\n    for (int i = 0; i < n; i++) cin >> x[i] >> y[i];\n    double thresh; cin >> thresh;\n    // TODO: print the max inlier count over all candidate lines\n    return 0;\n}\n", **ROB_EXACT),

P("rob-rigid-align-2d", "2D Rigid Point-Set Alignment (Kabsch)", "Medium", "Registration", 7,
  "<p>Given corresponding 2D point pairs (a_i ↔ b_i), find the rotation θ and translation (tx,ty) that best maps A onto B in the least-squares sense (closed-form 2D Kabsch). Print θ (radians), tx, ty.</p>",
  "Line 1: n. Next n lines: ax ay bx by.",
  "'theta tx ty' (theta in radians).",
  ref_rob_rigid_align,
  [("3\n0 0 1 1\n1 0 1 2\n0 1 0 2\n", True), ("3\n0 0 0 0\n1 0 0 1\n2 0 0 2\n", True), ("4\n0 0 5 5\n1 0 6 5\n1 1 6 6\n0 1 5 6\n", False)],
  PY_HEAD + "    n = int(data[0])\n    A = [(float(data[1+4*i]), float(data[2+4*i])) for i in range(n)]\n    B = [(float(data[3+4*i]), float(data[4+4*i])) for i in range(n)]\n    # TODO: print 'theta tx ty' (2D Kabsch)\n\nmain()\n",
  CPP_F + "    int n; cin >> n;\n    vector<double> ax(n), ay(n), bx(n), by(n);\n    for (int i = 0; i < n; i++) cin >> ax[i] >> ay[i] >> bx[i] >> by[i];\n    // TODO: print 'theta tx ty' (2D Kabsch)\n    return 0;\n}\n", **ROB),

P("rob-kalman-1d", "1D Kalman Filter (scalar)", "Medium", "State Estimation", 8,
  "<p>Filter a noisy 1D signal with a scalar (random-walk) Kalman filter. Use <b>x₀ = 0, P₀ = 1</b>; per step: predict <code>P += q</code>; update <code>K = P/(P+r)</code>, <code>x += K·(z−x)</code>, <code>P = (1−K)·P</code>. Print the estimate after each measurement.</p>",
  "Line 1: q r (process var, measurement var). Line 2: n. Line 3: n measurements.",
  "n lines: the filtered estimate after each measurement.",
  ref_rob_kalman_scalar,
  [("0.01 1.0\n5\n1 1 1 1 1\n", True), ("0.5 0.5\n4\n0 10 0 10\n", True), ("0.1 2.0\n3\n5 5 5\n", False)],
  PY_HEAD + "    q = float(data[0]); r = float(data[1]); n = int(data[2])\n    z = list(map(float, data[3:3+n]))\n    # TODO: run the scalar Kalman filter; print each estimate\n\nmain()\n",
  CPP_F + "    double q, r; int n; cin >> q >> r >> n;\n    vector<double> z(n); for (auto& v : z) cin >> v;\n    // TODO: run the scalar Kalman filter; print each estimate\n    return 0;\n}\n", **ROB),

P("rob-measurement-fusion", "Inverse-Variance Sensor Fusion", "Easy", "Sensor Fusion", 8,
  "<p>Fuse N independent Gaussian measurements of the same quantity into one estimate by inverse-variance weighting: <code>1/σ² = Σ 1/σᵢ²</code>, <code>μ = (Σ μᵢ/σᵢ²)·σ²</code>. Print the fused mean and variance.</p>",
  "Line 1: n. Next n lines: mean variance.",
  "'mean variance' (fused).",
  ref_rob_fusion,
  [("2\n10 1\n12 1\n", True), ("3\n5 0.5\n5.5 2\n4.8 1\n", True), ("2\n0 4\n10 1\n", False)],
  PY_HEAD + "    n = int(data[0])\n    obs = [(float(data[1+2*i]), float(data[2+2*i])) for i in range(n)]\n    # TODO: print fused 'mean variance'\n\nmain()\n",
  CPP_F + "    int n; cin >> n;\n    vector<double> m(n), v(n);\n    for (int i = 0; i < n; i++) cin >> m[i] >> v[i];\n    // TODO: print fused 'mean variance'\n    return 0;\n}\n", **ROB),

P("rob-icp-2d-step", "ICP — One Iteration (2D)", "Hard", "SLAM / Registration", 9,
  "<p>Perform one ICP iteration: for each source point find its nearest target point (Euclidean; ties → smallest index), then solve the best rigid transform over those correspondences (2D Kabsch). Print θ, tx, ty.</p>",
  "Line 1: ns. Next ns lines: x y (source). Then nt. Next nt lines: x y (target).",
  "'theta tx ty' for the one-step alignment.",
  ref_rob_icp_step,
  [("3\n0 0\n1 0\n0 1\n3\n5 5\n6 5\n5 6\n", True), ("2\n0 0\n2 0\n3\n0 1\n1 1\n2 1\n", True), ("3\n0 0\n1 1\n2 2\n3\n1 0\n2 1\n3 2\n", False)],
  PY_HEAD + "    ns = int(data[0])\n    S = [(float(data[1+2*i]), float(data[2+2*i])) for i in range(ns)]\n    o = 1 + 2*ns\n    nt = int(data[o]); o += 1\n    T = [(float(data[o+2*i]), float(data[o+1+2*i])) for i in range(nt)]\n    # TODO: nearest-neighbor correspondences + Kabsch; print 'theta tx ty'\n\nmain()\n",
  CPP_F + "    int ns; cin >> ns;\n    vector<double> sx(ns), sy(ns);\n    for (int i = 0; i < ns; i++) cin >> sx[i] >> sy[i];\n    int nt; cin >> nt;\n    vector<double> tx(nt), ty(nt);\n    for (int i = 0; i < nt; i++) cin >> tx[i] >> ty[i];\n    // TODO: nearest-neighbor correspondences + Kabsch; print 'theta tx ty'\n    return 0;\n}\n", **ROB),

P("rob-pose-graph-1d", "1D Pose-Graph Optimization", "Hard", "SLAM / Optimization", 9,
  "<p>Optimize 1D poses given relative measurements. Each edge (i, j, d, w) says x_j − x_i ≈ d with weight w. Minimize Σ w·((x_j−x_i)−d)² with the anchor pose fixed to 0. Print the optimized poses x₀…x₍ₙ₋₁₎.</p>",
  "Line 1: n m anchor. Next m lines: i j d w (the edges).",
  "n optimized poses, space-separated.",
  ref_rob_pose_graph,
  [("4 4 0\n0 1 1 1\n1 2 1 1\n2 3 1 1\n0 3 3 5\n", True), ("3 2 0\n0 1 1.1 1\n1 2 0.9 1\n", True), ("5 5 0\n0 1 1 1\n1 2 1 1\n2 3 1 1\n3 4 1 1\n0 4 4 10\n", False)],
  PY_HEAD + "    n = int(data[0]); m = int(data[1]); anchor = int(data[2])\n    edges = [(int(data[3+4*i]), int(data[4+4*i]), float(data[5+4*i]), float(data[6+4*i])) for i in range(m)]\n    # TODO: solve the linear system (anchor fixed to 0); print the poses\n\nmain()\n",
  CPP_F + "    int n, m, anchor; cin >> n >> m >> anchor;\n    vector<array<double,4>> e(m);\n    for (auto& a : e) cin >> a[0] >> a[1] >> a[2] >> a[3];\n    // TODO: solve the linear system (anchor fixed to 0); print the poses\n    return 0;\n}\n", **ROB),

P("rob-iou-nms", "IoU + Non-Max Suppression", "Medium", "Detection", 10,
  "<p>Run greedy NMS on detection boxes. Sort by score descending (ties → smaller index); repeatedly keep the top box and suppress any remaining box whose IoU with it exceeds the threshold. Print the kept indices in the order kept.</p>",
  "Line 1: n. Next n lines: x1 y1 x2 y2 score. Last line: iou_threshold.",
  "The kept original indices, space-separated, in NMS order.",
  ref_rob_iou_nms,
  [("5\n10 10 50 50 0.9\n12 11 52 49 0.85\n11 9 48 51 0.8\n100 100 140 140 0.95\n102 98 138 142 0.7\n0.5\n", True), ("3\n0 0 10 10 0.5\n1 1 11 11 0.9\n20 20 30 30 0.8\n0.4\n", True), ("2\n0 0 4 4 0.6\n5 5 9 9 0.7\n0.5\n", False)],
  PY_HEAD + "    n = int(data[0])\n    boxes = [tuple(map(float, data[1+5*i:5+5*i])) for i in range(n)]\n    scores = [float(data[5+5*i]) for i in range(n)]\n    thr = float(data[1+5*n])\n    # TODO: print kept indices after NMS\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<array<double,4>> b(n); vector<double> s(n);\n    for (int i = 0; i < n; i++) { cin >> b[i][0] >> b[i][1] >> b[i][2] >> b[i][3] >> s[i]; }\n    double thr; cin >> thr;\n    // TODO: print kept indices after NMS\n    return 0;\n}\n", **ROB_EXACT),

P("rob-average-precision", "Average Precision (detection)", "Hard", "Detection Metrics", 10,
  "<p>Compute Average Precision for one class. Match detections (high score first) to ground-truth boxes by IoU ≥ threshold (each GT once); build the precision–recall curve and return the all-points AP (area under the monotonic-interpolated curve).</p>",
  "Line 1: nd ng. Next nd lines: x1 y1 x2 y2 score. Next ng lines: x1 y1 x2 y2. Last line: iou_threshold.",
  "The AP value.",
  ref_rob_avg_precision,
  [("3 2\n10 10 50 50 0.9\n100 100 140 140 0.8\n60 60 90 90 0.7\n11 9 49 51\n101 102 139 138\n0.5\n", True), ("2 2\n0 0 10 10 0.9\n0 0 10 10 0.8\n0 0 10 10\n100 100 110 110\n0.5\n", True), ("1 1\n0 0 10 10 0.9\n0 0 10 10\n0.5\n", False)],
  PY_HEAD + "    nd = int(data[0]); ng = int(data[1]); idx = 2\n    dets = []\n    for _ in range(nd):\n        dets.append((tuple(map(float, data[idx:idx+4])), float(data[idx+4]))); idx += 5\n    gts = []\n    for _ in range(ng):\n        gts.append(tuple(map(float, data[idx:idx+4]))); idx += 4\n    thr = float(data[idx])\n    # TODO: print the AP\n\nmain()\n",
  CPP_F + "    int nd, ng; cin >> nd >> ng;\n    vector<array<double,4>> det(nd); vector<double> score(nd);\n    for (int i = 0; i < nd; i++) { cin >> det[i][0] >> det[i][1] >> det[i][2] >> det[i][3] >> score[i]; }\n    vector<array<double,4>> gt(ng);\n    for (auto& g : gt) cin >> g[0] >> g[1] >> g[2] >> g[3];\n    double thr; cin >> thr;\n    // TODO: print the AP\n    return 0;\n}\n", **ROB),

P("rob-ring-buffer", "Sensor Ring Buffer", "Easy", "Systems / Design", 11,
  "<p>Implement a fixed-capacity ring buffer for sensor messages. <code>push x</code> appends (dropping the oldest when full); <code>latest</code> prints the most recent value (or <code>empty</code>); <code>size</code> prints the current count.</p>",
  "Line 1: capacity. Line 2: q. Next q lines: 'push x', 'latest', or 'size'.",
  "One line per 'latest' / 'size' query.",
  ref_rob_ring_buffer,
  [("3\n6\npush 1\npush 2\npush 3\npush 4\nlatest\nsize\n", True), ("2\n4\nlatest\npush 9\nsize\nlatest\n", True), ("1\n3\npush 5\npush 6\nlatest\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split()\n    idx = 0\n    cap = int(data[idx]); idx += 1\n    q = int(data[idx]); idx += 1\n    out = []\n    # TODO: maintain a ring buffer of capacity cap\n    for _ in range(q):\n        cmd = data[idx]; idx += 1\n        if cmd == \"push\":\n            x = data[idx]; idx += 1\n            pass  # TODO\n        elif cmd == \"latest\":\n            pass  # TODO: out.append(latest or 'empty')\n        else:\n            pass  # TODO: out.append(str(size))\n    print(\"\\n\".join(out))\n\nmain()\n",
  CPP_HEAD + "    int cap, q; cin >> cap >> q;\n    string cmd;\n    // TODO: maintain a ring buffer of capacity cap\n    for (int i = 0; i < q; i++) {\n        cin >> cmd;\n        if (cmd == \"push\") { long long x; cin >> x; /* TODO */ }\n        else if (cmd == \"latest\") { /* TODO: print latest or 'empty' */ }\n        else { /* TODO: print size */ }\n    }\n    return 0;\n}\n", **ROB_EXACT),

P("rob-time-sync", "Nearest-Timestamp Sensor Sync", "Medium", "Systems / Sync", 11,
  "<p>Two sensors publish timestamps (ascending). For each timestamp in stream A, find the nearest timestamp in stream B; if it's within max_dt, output the matched pair of indices. Use an O(n+m) two-pointer sweep.</p>",
  "Line 1: na. Line 2: na floats (A). Line 3: nb. Line 4: nb floats (B). Line 5: max_dt.",
  "One 'i j' per matched A index (0-based), in A order.",
  ref_rob_time_sync,
  [("7\n0.0 0.033 0.066 0.10 0.133 0.166 0.20\n3\n0.005 0.105 0.205\n0.02\n", True), ("3\n0 1 2\n2\n0.1 5\n0.5\n", True), ("2\n0 10\n2\n0.1 9.9\n0.2\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split()\n    idx = 0\n    na = int(data[idx]); idx += 1\n    A = [float(data[idx+i]) for i in range(na)]; idx += na\n    nb = int(data[idx]); idx += 1\n    B = [float(data[idx+i]) for i in range(nb)]; idx += nb\n    max_dt = float(data[idx])\n    # TODO: print matched 'i j' pairs within max_dt\n\nmain()\n",
  CPP_HEAD + "    int na; cin >> na; vector<double> A(na);\n    for (auto& v : A) cin >> v;\n    int nb; cin >> nb; vector<double> B(nb);\n    for (auto& v : B) cin >> v;\n    double max_dt; cin >> max_dt;\n    // TODO: print matched 'i j' pairs within max_dt\n    return 0;\n}\n", **ROB_EXACT),

P("rob-frame-ingest", "Real-Time Frame Ingest Buffer", "Medium", "Systems / Real-Time", 12,
  "<p>On a drone, a camera callback ingests frames at 30&nbsp;Hz while a slower perception model consumes them asynchronously. Implement the <b>fixed-capacity ring buffer</b> between them: bounded memory (no growth in flight) with a <b>keep-latest</b> policy — when full, a <code>push</code> drops the <i>oldest</i> frame so the freshest data survives and latency stays bounded.</p>"
  "<p>Support: <code>push x</code> (ingest frame id x; if full, drop the oldest and count it), <code>pop</code> (consumer takes the oldest buffered frame — print its id or <code>none</code>), <code>latest</code> (newest buffered id or <code>none</code>), <code>dropped</code> (how many were dropped on overflow), <code>size</code> (current count).</p>",
  "Line 1: capacity. Line 2: q. Next q lines: 'push x', 'pop', 'latest', 'dropped', or 'size'.",
  "One line per pop / latest / dropped / size query.",
  ref_rob_frame_ingest,
  [("3\n8\npush 1\npush 2\npush 3\npush 4\npop\nlatest\ndropped\nsize\n", True),
   ("2\n5\npush 10\npop\npop\nlatest\nsize\n", True),
   ("2\n6\npush 5\npush 6\npush 7\nsize\nlatest\ndropped\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split()\n    idx = 0\n    cap = int(data[idx]); idx += 1\n    q = int(data[idx]); idx += 1\n    out = []\n    # TODO: fixed-capacity ring buffer; keep-latest (drop oldest) when full\n    for _ in range(q):\n        cmd = data[idx]; idx += 1\n        if cmd == \"push\":\n            x = int(data[idx]); idx += 1\n            pass  # TODO\n        elif cmd == \"pop\":\n            pass  # TODO: out.append(oldest id or 'none')\n        elif cmd == \"latest\":\n            pass  # TODO\n        elif cmd == \"dropped\":\n            pass  # TODO\n        else:  # size\n            pass  # TODO\n    print(\"\\n\".join(out))\n\nmain()\n",
  CPP_HEAD + "    int cap, q; cin >> cap >> q;\n    string cmd;\n    // TODO: fixed-capacity ring buffer (no dynamic growth); keep-latest on overflow\n    for (int i = 0; i < q; i++) {\n        cin >> cmd;\n        if (cmd == \"push\") { long long x; cin >> x; /* TODO */ }\n        else if (cmd == \"pop\") { /* TODO: print oldest id or \"none\" */ }\n        else if (cmd == \"latest\") { /* TODO */ }\n        else if (cmd == \"dropped\") { /* TODO */ }\n        else { /* size: TODO */ }\n    }\n    return 0;\n}\n", **ROB_EXACT),

P("rob-bev-splat", "Lift-Splat BEV Pooling", "Medium", "BEV / 3D Perception", 15,
  "<p>The “splat” step of Lift-Splat-Shoot: scatter lifted 3D points into a top-down BEV grid by <strong>sum-pooling</strong> their features. The grid spans <code>[x_min,x_max) x [y_min,y_max)</code> in cells of side <code>cell</code> (so <code>W=(x_max-x_min)/cell</code> columns, <code>H=(y_max-y_min)/cell</code> rows). Point (x,y) lands in column <code>floor((x-x_min)/cell)</code>, row <code>floor((y-y_min)/cell)</code>; add its feature to that cell. Drop points outside the grid.</p>",
  "Line 1: x_min x_max y_min y_max cell. Line 2: n. Next n lines: x y f.",
  "H rows (row 0 = lowest y first), each W summed features formatted to one decimal, space-separated.",
  ref_rob_bev_splat,
  [("0 4 0 4 2\n5\n0.5 0.5 1.0\n3.0 0.5 2.0\n1.0 3.0 3.0\n3.5 3.5 0.5\n5.0 1.0 9.0\n", True),
   ("0 2 0 2 1\n4\n0.1 0.1 1.0\n0.9 0.2 2.0\n1.5 1.5 4.0\n-1.0 0.0 5.0\n", True),
   ("0 2 0 2 2\n1\n1.0 1.0 7.5\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split()\n    x_min = float(data[0]); x_max = float(data[1])\n    y_min = float(data[2]); y_max = float(data[3]); cell = float(data[4])\n    n = int(data[5]); idx = 6\n    W = round((x_max - x_min) / cell)\n    H = round((y_max - y_min) / cell)\n    grid = [[0.0] * W for _ in range(H)]\n    for _ in range(n):\n        x = float(data[idx]); y = float(data[idx+1]); f = float(data[idx+2]); idx += 3\n        # TODO: col,row = cell of (x,y); drop if out of [0,W)x[0,H), else grid[row][col] += f\n    # TODO: print H rows (row 0 = lowest y first), each W sums formatted with one decimal\n\nmain()\n",
  "#include <bits/stdc++.h>\nusing namespace std;\n\nint main() {\n    ios::sync_with_stdio(false); cin.tie(nullptr);\n    double xmin, xmax, ymin, ymax, cell;\n    cin >> xmin >> xmax >> ymin >> ymax >> cell;\n    int n; cin >> n;\n    int W = (int)llround((xmax - xmin) / cell);\n    int H = (int)llround((ymax - ymin) / cell);\n    vector<vector<double>> grid(H, vector<double>(W, 0.0));\n    for (int i = 0; i < n; i++) {\n        double x, y, f; cin >> x >> y >> f;\n        // TODO: col,row = cell of (x,y); drop if out of bounds, else grid[row][col] += f\n    }\n    // TODO: print H rows (row 0 first), each W sums via printf(\"%.1f\")\n    return 0;\n}\n", **ROB_EXACT),

P("rob-bev-project", "Project 3D Points to Camera", "Medium", "BEV / 3D Perception", 15,
  "<p>The backward-projection core of BEVFormer/DETR3D: sample image features by projecting 3D reference points into a camera. Given a 3x4 projection matrix <code>P</code> (row-major), compute <code>h = P*[X,Y,Z,1]</code>. The point is <strong>visible</strong> only if its camera depth <code>h[2] &gt; 0</code> and the pixel <code>(u,v) = (h[0]/h[2], h[1]/h[2])</code> lies inside the image (<code>0 &lt;= u &lt; W</code>, <code>0 &lt;= v &lt; H</code>). Print the visible points in input order.</p>",
  "Line 1: W H. Line 2: 12 floats = P row-major (3 rows of 4). Line 3: n. Next n lines: X Y Z.",
  "For each visible point: '<index> <u> <v>' with u,v to two decimals, one per line.",
  ref_rob_bev_project,
  [("100 100\n100 0 50 0 0 100 50 0 0 0 1 0\n4\n0 0 10\n1 0 10\n0 0 -5\n10 0 10\n", True),
   ("100 100\n100 0 50 0 0 100 50 0 0 0 1 0\n2\n0 0 1\n0 0 0\n", True),
   ("200 200\n100 0 100 0 0 100 100 0 0 0 1 0\n1\n0 0 2\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split()\n    W = int(data[0]); H = int(data[1]); idx = 2\n    P = [float(data[idx + i]) for i in range(12)]; idx += 12\n    n = int(data[idx]); idx += 1\n    out = []\n    for i in range(n):\n        X = float(data[idx]); Y = float(data[idx+1]); Z = float(data[idx+2]); idx += 3\n        # h = P @ [X, Y, Z, 1]; depth = h[2]\n        # TODO: if depth > 0 and 0 <= u < W and 0 <= v < H:\n        #           out.append(f\"{i} {u:.2f} {v:.2f}\")\n    print(\"\\n\".join(out))\n\nmain()\n",
  "#include <bits/stdc++.h>\nusing namespace std;\n\nint main() {\n    ios::sync_with_stdio(false); cin.tie(nullptr);\n    int W, H; cin >> W >> H;\n    double P[12];\n    for (int i = 0; i < 12; i++) cin >> P[i];\n    int n; cin >> n;\n    for (int i = 0; i < n; i++) {\n        double X, Y, Z; cin >> X >> Y >> Z;\n        // h0 = P0*X+P1*Y+P2*Z+P3; h1 = ...; depth = P8*X+P9*Y+P10*Z+P11\n        // TODO: if depth > 0 and pixel inside image, printf(\"%d %.2f %.2f\\n\", i, u, v);\n    }\n    return 0;\n}\n", category="robotics", checker="float", tol=0.01),

# ----------------------------------------------------------------------------
# Week 13 — LeetCode patterns: one canonical, most-asked problem per technique
# ----------------------------------------------------------------------------
def ref_three_sum():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); a = sorted(map(int, d[1:1+n]))
    res = []
    for i in range(n):
        if i > 0 and a[i] == a[i-1]:
            continue
        l, r = i+1, n-1
        while l < r:
            s = a[i] + a[l] + a[r]
            if s < 0:
                l += 1
            elif s > 0:
                r -= 1
            else:
                res.append((a[i], a[l], a[r])); l += 1; r -= 1
                while l < r and a[l] == a[l-1]: l += 1
                while l < r and a[r] == a[r+1]: r -= 1
    print("\n".join("%d %d %d" % t for t in res))

def ref_longest_substring():
    import sys
    d = sys.stdin.read().split()
    s = d[0]
    seen = {}; left = best = 0
    for r, c in enumerate(s):
        if c in seen and seen[c] >= left:
            left = seen[c] + 1
        seen[c] = r
        best = max(best, r - left + 1)
    print(best)

def ref_rotting_oranges():
    import sys
    from collections import deque
    d = sys.stdin.read().split()
    rows = int(d[0]); cols = int(d[1]); vals = list(map(int, d[2:2+rows*cols]))
    g = [vals[i*cols:(i+1)*cols] for i in range(rows)]
    q = deque(); fresh = 0
    for r in range(rows):
        for c in range(cols):
            if g[r][c] == 2: q.append((r, c, 0))
            elif g[r][c] == 1: fresh += 1
    t = 0
    while q:
        r, c, tt = q.popleft(); t = max(t, tt)
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            nr, nc = r+dr, c+dc
            if 0 <= nr < rows and 0 <= nc < cols and g[nr][nc] == 1:
                g[nr][nc] = 2; fresh -= 1; q.append((nr, nc, tt+1))
    print(-1 if fresh > 0 else t)

def ref_course_schedule_ii():
    import sys, heapq
    d = sys.stdin.read().split()
    n = int(d[0]); m = int(d[1]); idx = 2
    adj = [[] for _ in range(n)]; indeg = [0]*n
    for _ in range(m):
        a = int(d[idx]); b = int(d[idx+1]); idx += 2
        adj[b].append(a); indeg[a] += 1
    h = [i for i in range(n) if indeg[i] == 0]; heapq.heapify(h)
    order = []
    while h:
        u = heapq.heappop(h); order.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0: heapq.heappush(h, v)
    print(" ".join(map(str, order)) if len(order) == n else -1)

def ref_search_rotated():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); a = list(map(int, d[1:1+n])); target = int(d[1+n])
    lo, hi = 0, n-1
    while lo <= hi:
        mid = (lo + hi) // 2
        if a[mid] == target:
            print(mid); return
        if a[lo] <= a[mid]:
            if a[lo] <= target < a[mid]: hi = mid - 1
            else: lo = mid + 1
        else:
            if a[mid] < target <= a[hi]: lo = mid + 1
            else: hi = mid - 1
    print(-1)

def ref_merge_k_lists():
    import sys
    d = sys.stdin.read().split()
    k = int(d[0]); idx = 1; res = []
    for _ in range(k):
        L = int(d[idx]); idx += 1
        res.extend(int(d[idx+j]) for j in range(L)); idx += L
    res.sort()
    print(" ".join(map(str, res)))

def ref_coin_change():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); coins = list(map(int, d[1:1+n])); amount = int(d[1+n])
    INF = amount + 1
    dp = [0] + [INF]*amount
    for x in range(1, amount+1):
        for c in coins:
            if c <= x:
                dp[x] = min(dp[x], dp[x-c] + 1)
    print(dp[amount] if dp[amount] != INF else -1)

def ref_subsets():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); a = list(map(int, d[1:1+n]))
    subs = []
    for mask in range(1 << n):
        subs.append(sorted(a[i] for i in range(n) if mask >> i & 1))
    subs.sort(key=lambda s: (len(s), s))
    print("\n".join(" ".join(map(str, s)) for s in subs))

def ref_top_k_frequent():
    import sys
    from collections import Counter
    d = sys.stdin.read().split()
    n = int(d[0]); k = int(d[1]); a = list(map(int, d[2:2+n]))
    cnt = Counter(a)
    order = sorted(cnt, key=lambda v: (-cnt[v], v))
    print(" ".join(map(str, order[:k])))

def ref_number_of_provinces():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); vals = list(map(int, d[1:1+n*n]))
    M = [vals[i*n:(i+1)*n] for i in range(n)]
    p = list(range(n))
    def find(x):
        while p[x] != x: p[x] = p[p[x]]; x = p[x]
        return x
    for i in range(n):
        for j in range(i+1, n):
            if M[i][j] == 1:
                ri, rj = find(i), find(j)
                if ri != rj: p[ri] = rj
    print(len({find(i) for i in range(n)}))

def ref_jump_game():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); a = list(map(int, d[1:1+n]))
    reach = 0
    for i in range(n):
        if i > reach:
            print("false"); return
        reach = max(reach, i + a[i])
    print("true")

P("3sum", "3Sum", "Medium", "Two Pointers", 2,
  "<p>Given an integer array, return <b>all unique triplets</b> <code>(a, b, c)</code> with <code>a + b + c = 0</code>. Print each triplet on its own line with its values in <b>non-decreasing order</b>, and order the triplets in ascending (lexicographic) order. Print nothing if there are none.</p>",
  "Line 1: n. Line 2: n integers.",
  "Each triplet 'a b c' (a<=b<=c) on its own line, triplets sorted ascending.",
  ref_three_sum,
  [("6\n-1 0 1 2 -1 -4\n", True), ("3\n0 0 0\n", True), ("3\n1 2 -1\n", False),
   ("5\n-2 0 1 1 2\n", False), ("4\n1 2 3 4\n", False)],
  PY_HEAD + "    n = int(data[0])\n    a = list(map(int, data[1:1+n]))\n    # TODO: print each unique triplet summing to 0 (see statement for ordering)\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> a(n);\n    for (auto& x : a) cin >> x;\n    // TODO: print each unique triplet summing to 0 (see statement for ordering)\n    return 0;\n}\n"),

P("longest-substring-no-repeat", "Longest Substring Without Repeating Characters", "Medium", "Sliding Window", 2,
  "<p>Given a string (no spaces), return the <b>length</b> of the longest substring without repeating characters.</p>",
  "Line 1: the string s (no spaces, length >= 1).",
  "The length (an integer).",
  ref_longest_substring,
  [("abcabcbb\n", True), ("bbbbb\n", True), ("pwwkew\n", True), ("dvdf\n", False), ("abba\n", False)],
  PY_HEAD + "    s = data[0]\n    # TODO: print the length of the longest substring without repeats\n\nmain()\n",
  CPP_HEAD + "    string s; cin >> s;\n    // TODO: print the length of the longest substring without repeats\n    return 0;\n}\n"),

P("rotting-oranges", "Rotting Oranges", "Medium", "BFS (multi-source)", 2,
  "<p>In a grid, <code>0</code> = empty, <code>1</code> = fresh orange, <code>2</code> = rotten. Each minute, every fresh orange 4-directionally adjacent to a rotten one becomes rotten. Return the minutes until no fresh orange remains, or <code>-1</code> if some can never rot.</p>",
  "Line 1: rows cols. Next rows lines: cols integers (0/1/2).",
  "The number of minutes, or -1.",
  ref_rotting_oranges,
  [("3 3\n2 1 1\n1 1 0\n0 1 1\n", True), ("3 3\n2 1 1\n0 1 1\n1 0 1\n", True),
   ("1 2\n0 2\n", True), ("1 1\n1\n", False), ("2 2\n2 2\n2 2\n", False)],
  PY_HEAD + "    rows = int(data[0]); cols = int(data[1])\n    vals = list(map(int, data[2:2+rows*cols]))\n    g = [vals[i*cols:(i+1)*cols] for i in range(rows)]\n    # TODO: multi-source BFS; print minutes or -1\n\nmain()\n",
  CPP_HEAD + "    int rows, cols; cin >> rows >> cols;\n    vector<vector<int>> g(rows, vector<int>(cols));\n    for (auto& r : g) for (auto& x : r) cin >> x;\n    // TODO: multi-source BFS; print minutes or -1\n    return 0;\n}\n"),

P("course-schedule-ii", "Course Schedule II", "Medium", "DFS / Topological Sort", 9,
  "<p>There are <code>n</code> courses (0..n-1). Each prerequisite pair <code>a b</code> means course <code>b</code> must be taken before course <code>a</code>. Return a valid order to finish all courses; if several exist, return the <b>lexicographically smallest</b> (always take the available course with the smallest index next). Print <code>-1</code> if it is impossible (a cycle).</p>",
  "Line 1: n m (courses, number of prerequisite pairs). Next m lines: 'a b' (take b before a).",
  "The order on one line (space-separated), or -1.",
  ref_course_schedule_ii,
  [("2 1\n1 0\n", True), ("4 4\n1 0\n2 0\n3 1\n3 2\n", True), ("2 2\n1 0\n0 1\n", True),
   ("3 0\n", False), ("1 0\n", False)],
  PY_HEAD + "    n = int(data[0]); m = int(data[1]); idx = 2\n    edges = []\n    for _ in range(m):\n        a = int(data[idx]); b = int(data[idx+1]); idx += 2\n        edges.append((a, b))  # take b before a\n    # TODO: lexicographically smallest topological order, or -1\n\nmain()\n",
  CPP_HEAD + "    int n, m; cin >> n >> m;\n    vector<vector<int>> adj(n);\n    vector<int> indeg(n, 0);\n    for (int i = 0; i < m; i++) {\n        int a, b; cin >> a >> b; // take b before a\n        adj[b].push_back(a); indeg[a]++;\n    }\n    // TODO: lexicographically smallest topological order, or -1\n    return 0;\n}\n"),

P("search-in-rotated-sorted-array", "Search in Rotated Sorted Array", "Medium", "Binary Search", 2,
  "<p>An ascending array of <b>distinct</b> integers was rotated at an unknown pivot. Given a target, return its <b>index</b>, or <code>-1</code> if absent. Aim for O(log n).</p>",
  "Line 1: n. Line 2: n integers (rotated sorted). Line 3: target.",
  "The index of target, or -1.",
  ref_search_rotated,
  [("7\n4 5 6 7 0 1 2\n0\n", True), ("7\n4 5 6 7 0 1 2\n3\n", True), ("5\n3 4 5 1 2\n1\n", True),
   ("1\n5\n5\n", False), ("1\n5\n6\n", False)],
  PY_HEAD + "    n = int(data[0])\n    a = list(map(int, data[1:1+n]))\n    target = int(data[1+n])\n    # TODO: binary search the rotated array; print index or -1\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> a(n);\n    for (auto& x : a) cin >> x;\n    int target; cin >> target;\n    // TODO: binary search the rotated array; print index or -1\n    return 0;\n}\n"),

P("merge-k-sorted-lists", "Merge k Sorted Lists", "Hard", "Divide & Conquer / Heap", 1,
  "<p>Merge <code>k</code> ascending-sorted lists into one ascending-sorted sequence. Print the merged values on one line; print nothing if every list is empty.</p>",
  "Line 1: k. Next k lines: 'L v1 v2 ... vL' (length then L sorted integers).",
  "The merged sorted values, space-separated on one line.",
  ref_merge_k_lists,
  [("3\n3 1 4 5\n3 1 3 4\n2 2 6\n", True), ("1\n3 -5 0 7\n", True), ("0\n", True),
   ("2\n0\n0\n", False), ("2\n2 1 2\n3 1 3 5\n", False)],
  PY_HEAD + "    k = int(data[0]); idx = 1; lists = []\n    for _ in range(k):\n        L = int(data[idx]); idx += 1\n        lists.append(list(map(int, data[idx:idx+L]))); idx += L\n    # TODO: merge all lists in sorted order; print on one line\n\nmain()\n",
  CPP_HEAD + "    int k; cin >> k;\n    vector<int> all;\n    for (int i = 0; i < k; i++) {\n        int L; cin >> L;\n        for (int j = 0; j < L; j++) { int v; cin >> v; all.push_back(v); }\n    }\n    // TODO: output all values in sorted (merged) order on one line\n    return 0;\n}\n"),

P("coin-change", "Coin Change", "Medium", "Dynamic Programming", 2,
  "<p>Given coin denominations and a target <code>amount</code>, return the <b>fewest coins</b> that sum to it (each coin usable unlimited times), or <code>-1</code> if it cannot be made.</p>",
  "Line 1: n. Line 2: n coin values. Line 3: amount.",
  "The minimum number of coins, or -1.",
  ref_coin_change,
  [("3\n1 2 5\n11\n", True), ("1\n2\n3\n", True), ("1\n1\n0\n", True),
   ("4\n2 5 10 1\n27\n", False), ("2\n3 7\n5\n", False)],
  PY_HEAD + "    n = int(data[0])\n    coins = list(map(int, data[1:1+n]))\n    amount = int(data[1+n])\n    # TODO: DP for fewest coins; print count or -1\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> coins(n);\n    for (auto& x : coins) cin >> x;\n    int amount; cin >> amount;\n    // TODO: DP for fewest coins; print count or -1\n    return 0;\n}\n"),

P("subsets", "Subsets", "Medium", "Backtracking", 2,
  "<p>Given an array of <b>distinct</b> integers, print <b>all</b> subsets (the power set). Print each subset's values in ascending order, space-separated, on its own line; print the empty subset as an empty line. Order the lines by subset <b>size ascending</b>, breaking ties by ascending values (so the empty subset comes first).</p>",
  "Line 1: n. Line 2: n distinct integers.",
  "All 2^n subsets, one per line (see statement for ordering).",
  ref_subsets,
  [("3\n1 2 3\n", True), ("1\n5\n", True), ("2\n3 1\n", True), ("0\n", False)],
  PY_HEAD + "    n = int(data[0])\n    a = list(map(int, data[1:1+n]))\n    # TODO: print every subset (see statement for ordering)\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> a(n);\n    for (auto& x : a) cin >> x;\n    // TODO: print every subset (see statement for ordering)\n    return 0;\n}\n"),

P("top-k-frequent", "Top K Frequent Elements", "Medium", "Heap / Top-K", 1,
  "<p>Given an integer array and <code>k</code>, return the <code>k</code> most frequent values. Break frequency ties by the <b>smaller value</b> first, and print the result in order of <b>decreasing frequency</b>, then increasing value.</p>",
  "Line 1: n k. Line 2: n integers.",
  "The k values, space-separated on one line.",
  ref_top_k_frequent,
  [("6 2\n1 1 1 2 2 3\n", True), ("1 1\n1\n", True), ("6 2\n4 4 5 5 6 6\n", True),
   ("7 3\n5 3 1 1 1 3 3\n", False)],
  PY_HEAD + "    n = int(data[0]); k = int(data[1])\n    a = list(map(int, data[2:2+n]))\n    # TODO: print the k most frequent values (see statement for tie-breaking/order)\n\nmain()\n",
  CPP_HEAD + "    int n, k; cin >> n >> k;\n    vector<int> a(n);\n    for (auto& x : a) cin >> x;\n    // TODO: print the k most frequent values (see statement for tie-breaking/order)\n    return 0;\n}\n"),

P("number-of-provinces", "Number of Provinces", "Medium", "Union-Find", 2,
  "<p>An <code>n x n</code> matrix <code>M</code> has <code>M[i][j] = 1</code> if cities <code>i</code> and <code>j</code> are directly connected. A <b>province</b> is a connected group of cities. Return the number of provinces.</p>",
  "Line 1: n. Next n lines: n integers (0/1), the isConnected matrix.",
  "The number of provinces.",
  ref_number_of_provinces,
  [("3\n1 1 0\n1 1 0\n0 0 1\n", True), ("3\n1 0 0\n0 1 0\n0 0 1\n", True), ("1\n1\n", True),
   ("4\n1 1 0 0\n1 1 0 0\n0 0 1 1\n0 0 1 1\n", False)],
  PY_HEAD + "    n = int(data[0])\n    vals = list(map(int, data[1:1+n*n]))\n    M = [vals[i*n:(i+1)*n] for i in range(n)]\n    # TODO: count connected components (union-find or DFS)\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<vector<int>> M(n, vector<int>(n));\n    for (auto& r : M) for (auto& x : r) cin >> x;\n    // TODO: count connected components (union-find or DFS)\n    return 0;\n}\n"),

P("jump-game", "Jump Game", "Medium", "Greedy", 2,
  "<p>Each element is the maximum jump length from that index. Starting at index 0, return <code>true</code> if you can reach the last index, else <code>false</code>.</p>",
  "Line 1: n. Line 2: n non-negative integers.",
  "'true' or 'false'.",
  ref_jump_game,
  [("5\n2 3 1 1 4\n", True), ("5\n3 2 1 0 4\n", True), ("1\n0\n", True),
   ("3\n0 1 2\n", False), ("2\n1 0\n", False)],
  PY_HEAD + "    n = int(data[0])\n    a = list(map(int, data[1:1+n]))\n    # TODO: greedily track the farthest reachable index; print 'true'/'false'\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> a(n);\n    for (auto& x : a) cin >> x;\n    // TODO: greedily track the farthest reachable index; print true/false\n    return 0;\n}\n"),

# ----------------------------------------------------------------------------
# Applied Intuition company set (week 18). Sourced from interviewsolver.com.
# stdin->stdout, exact-judge friendly. A few LeetCode originals are adapted to a
# deterministic variant (noted in the statement) so a single exact judge works.
# ----------------------------------------------------------------------------
class _TN:
    __slots__ = ("v", "l", "r")
    def __init__(self, v): self.v = v; self.l = None; self.r = None

def _build_tree(tokens):
    """LeetCode level-order serialization with 'null' for missing children."""
    from collections import deque
    if not tokens or tokens[0] == "null":
        return None
    root = _TN(int(tokens[0])); q = deque([root]); i = 1
    while q and i < len(tokens):
        node = q.popleft()
        if i < len(tokens):
            t = tokens[i]; i += 1
            if t != "null": node.l = _TN(int(t)); q.append(node.l)
        if i < len(tokens):
            t = tokens[i]; i += 1
            if t != "null": node.r = _TN(int(t)); q.append(node.r)
    return root

def ref_all_nodes_distance_k():
    import sys
    from collections import deque, defaultdict
    lines = sys.stdin.read().split("\n")
    root = _build_tree(lines[0].split())
    target = int(lines[1]); k = int(lines[2])
    graph = defaultdict(list)
    def dfs(node, par):
        if not node: return
        if par is not None:
            graph[node.v].append(par.v); graph[par.v].append(node.v)
        dfs(node.l, node); dfs(node.r, node)
    dfs(root, None)
    seen = {target}; q = deque([(target, 0)]); res = []
    while q:
        v, d = q.popleft()
        if d == k: res.append(v); continue
        for nb in graph[v]:
            if nb not in seen: seen.add(nb); q.append((nb, d + 1))
    print(" ".join(map(str, sorted(res))))

P("all-nodes-distance-k", "All Nodes Distance K in Binary Tree", "Medium", "Tree / BFS", 19,
  "<p>Given the root of a binary tree (values are unique), a <code>target</code> value, and an integer <code>k</code>, return all node values that are distance <code>k</code> from the target node, in <b>ascending order</b>.</p>",
  "Line 1: level-order tree, space-separated, 'null' for missing. Line 2: target value. Line 3: k.",
  "The values at distance k, ascending and space-separated (blank line if none).",
  ref_all_nodes_distance_k,
  [("3 5 1 6 2 0 8 null null 7 4\n5\n2\n", True), ("3 5 1 6 2 0 8 null null 7 4\n5\n0\n", True),
   ("1\n1\n1\n", False), ("0 1 null 3 2\n2\n1\n", False)],
  "import sys\n\ndef main():\n    lines = sys.stdin.read().split('\\n')\n    tokens = lines[0].split()\n    target = int(lines[1]); k = int(lines[2])\n    # TODO: build tree, add parent links, BFS k steps; print values ascending\n\nmain()\n",
  CPP_HEAD + "    string line; getline(cin, line);\n    long long target, k; cin >> target >> k;\n    // TODO: parse the level-order tokens in `line`, BFS k steps; print ascending\n    return 0;\n}\n"),

def ref_diameter():
    import sys
    root = _build_tree(sys.stdin.read().split("\n")[0].split())
    best = [0]
    def depth(node):
        if not node: return 0
        l = depth(node.l); r = depth(node.r)
        best[0] = max(best[0], l + r)
        return 1 + max(l, r)
    depth(root)
    print(best[0])

P("diameter-of-binary-tree", "Diameter of Binary Tree", "Easy", "Tree / DFS", 19,
  "<p>Return the length of the <b>diameter</b> of a binary tree: the number of edges on the longest path between any two nodes (it need not pass through the root).</p>",
  "Line 1: level-order tree, space-separated, 'null' for missing.",
  "The diameter (edge count).",
  ref_diameter,
  [("1 2 3 4 5\n", True), ("1 2\n", True), ("1\n", False), ("1 2 3 4 null null 5 6 null null 7\n", False)],
  "import sys\n\ndef main():\n    tokens = sys.stdin.read().split('\\n')[0].split()\n    # TODO: build tree; DFS returning depth while tracking max(l+r)\n\nmain()\n",
  CPP_HEAD + "    string line; getline(cin, line);\n    // TODO: parse the level-order tokens; DFS depth while tracking max(l+r)\n    return 0;\n}\n"),

def ref_combination_sum():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); cand = sorted(map(int, d[1:1 + n])); target = int(d[1 + n])
    res = []
    def bt(start, remain, path):
        if remain == 0: res.append(list(path)); return
        for i in range(start, len(cand)):
            if cand[i] > remain: break
            path.append(cand[i]); bt(i, remain - cand[i], path); path.pop()
    bt(0, target, [])
    res.sort()
    print("\n".join(" ".join(map(str, c)) for c in res))

P("combination-sum", "Combination Sum", "Medium", "Backtracking", 19,
  "<p>Given distinct positive integers and a target, return every combination (each number may be reused unlimited times) that sums to the target. Print each combination in non-decreasing order, one per line, with combinations sorted lexicographically.</p>",
  "Line 1: n. Line 2: n distinct integers. Line 3: target.",
  "Each combination on its own line, numbers ascending, combinations sorted (blank if none).",
  ref_combination_sum,
  [("4\n2 3 6 7\n7\n", True), ("3\n2 3 5\n8\n", True), ("1\n2\n1\n", False), ("2\n3 5\n8\n", False)],
  PY_HEAD + "    n = int(data[0])\n    cand = list(map(int, data[1:1+n]))\n    target = int(data[1+n])\n    # TODO: backtrack (reuse allowed); print each combination sorted, combos sorted\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> cand(n);\n    for (auto& x : cand) cin >> x;\n    int target; cin >> target;\n    // TODO: backtrack (reuse allowed); print combinations\n    return 0;\n}\n"),

def ref_randomized_collection():
    import sys
    from collections import Counter
    data = sys.stdin.read().split("\n")
    q = int(data[0].strip()); cnt = Counter(); out = []
    for i in range(1, q + 1):
        parts = data[i].split(); op = parts[0]; x = int(parts[1])
        if op == "insert":
            out.append("1" if cnt[x] == 0 else "0"); cnt[x] += 1
        elif op == "remove":
            if cnt[x] > 0: cnt[x] -= 1; out.append("1")
            else: out.append("0")
        else:  # count
            out.append(str(cnt[x]))
    print("\n".join(out))

P("insert-delete-getrandom-duplicates", "Insert Delete GetRandom O(1) - Duplicates Allowed", "Hard", "Hash Table / Design", 19,
  "<p>Design a multiset supporting O(1) <code>insert</code>, <code>remove</code>, and membership counts. <i>Adapted for deterministic judging:</i> the random draw is replaced by a <code>count</code> query, so only the O(1) bookkeeping is tested.</p><p>Process each op: <code>insert x</code> prints 1 if x was newly added (absent before) else 0, and always inserts one copy; <code>remove x</code> prints 1 if a copy was present (and removes one) else 0; <code>count x</code> prints x's current multiplicity.</p>",
  "Line 1: q. Next q lines: 'insert x', 'remove x', or 'count x'.",
  "One line per op (the value described above).",
  ref_randomized_collection,
  [("7\ninsert 1\ninsert 1\ninsert 2\ncount 1\nremove 1\ncount 1\nremove 3\n", True),
   ("4\ninsert 5\nremove 5\nremove 5\ncount 5\n", True),
   ("3\ninsert 9\ninsert 9\ncount 9\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split('\\n')\n    q = int(data[0])\n    # TODO: keep a multiset; print per-op results\n\nmain()\n",
  CPP_HEAD + "    int q; cin >> q;\n    // TODO: keep a multiset (unordered_map<int,int>); print per-op results\n    return 0;\n}\n"),

def ref_check_swap():
    import sys
    lines = sys.stdin.read().split("\n")
    s1 = lines[0].strip(); s2 = lines[1].strip()
    if len(s1) != len(s2): print("false"); return
    diff = [(a, b) for a, b in zip(s1, s2) if a != b]
    if len(diff) == 0: print("true")
    elif len(diff) == 2 and diff[0] == diff[1][::-1]: print("true")
    else: print("false")

P("check-string-swap", "Check if One String Swap Can Make Strings Equal", "Easy", "Hash Table / String", 19,
  "<p>Two equal-length strings. Return <code>true</code> if you can make them equal with <b>at most one</b> swap of two characters within a single string, else <code>false</code>.</p>",
  "Line 1: s1. Line 2: s2.",
  "'true' or 'false'.",
  ref_check_swap,
  [("bank\nkanb\n", True), ("attack\ndefend\n", True), ("kelb\nkelb\n", False), ("abcd\nabdc\n", False)],
  "import sys\n\ndef main():\n    lines = sys.stdin.read().split('\\n')\n    s1 = lines[0].strip(); s2 = lines[1].strip()\n    # TODO: count mismatched positions; print 'true'/'false'\n\nmain()\n",
  CPP_HEAD + "    string s1, s2; cin >> s1 >> s2;\n    // TODO: count mismatched positions; print true/false\n    return 0;\n}\n"),

def ref_unique_paths_ii():
    import sys
    d = sys.stdin.read().split()
    rows = int(d[0]); cols = int(d[1]); vals = list(map(int, d[2:2 + rows * cols]))
    g = [vals[i * cols:(i + 1) * cols] for i in range(rows)]
    dp = [[0] * cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            if g[r][c] == 1: dp[r][c] = 0
            elif r == 0 and c == 0: dp[r][c] = 1
            else: dp[r][c] = (dp[r - 1][c] if r > 0 else 0) + (dp[r][c - 1] if c > 0 else 0)
    print(dp[rows - 1][cols - 1])

P("unique-paths-ii", "Unique Paths II", "Medium", "Dynamic Programming", 19,
  "<p>Count paths from the top-left to the bottom-right of a grid, moving only <b>right</b> or <b>down</b>. Cells marked <code>1</code> are obstacles and cannot be entered.</p>",
  "Line 1: rows cols. Next rows lines: cols integers (0 = open, 1 = obstacle).",
  "The number of unique paths.",
  ref_unique_paths_ii,
  [("3 3\n0 0 0\n0 1 0\n0 0 0\n", True), ("2 2\n0 1\n0 0\n", True), ("1 1\n0\n", False), ("2 2\n1 0\n0 0\n", False)],
  PY_HEAD + "    rows = int(data[0]); cols = int(data[1])\n    vals = list(map(int, data[2:2+rows*cols]))\n    g = [vals[i*cols:(i+1)*cols] for i in range(rows)]\n    # TODO: DP over the grid, obstacles contribute 0; print paths\n\nmain()\n",
  CPP_HEAD + "    int rows, cols; cin >> rows >> cols;\n    vector<vector<int>> g(rows, vector<int>(cols));\n    for (auto& r : g) for (auto& x : r) cin >> x;\n    // TODO: DP over the grid; print number of paths\n    return 0;\n}\n"),

def ref_nested_weight_ii():
    import sys, json
    data = json.loads(sys.stdin.read().strip())
    def maxdepth(x):
        best = 1
        for e in x:
            if isinstance(e, list): best = max(best, 1 + maxdepth(e))
        return best
    md = maxdepth(data); total = 0
    def dfs(x, depth):
        nonlocal total
        for e in x:
            if isinstance(e, int): total += e * (md - depth + 1)
            else: dfs(e, depth + 1)
    dfs(data, 1)
    print(total)

P("nested-list-weight-sum-ii", "Nested List Weight Sum II", "Medium", "DFS / Stack", 19,
  "<p>Each integer in a nested list has a weight based on its depth, but <b>reversed</b>: leaf-level integers weigh the least. Weight = <code>maxDepth - depth + 1</code>. Return the sum of each integer times its weight.</p>",
  "Line 1: a nested list in JSON bracket notation, e.g. [1,[4,[6]]].",
  "The weighted sum.",
  ref_nested_weight_ii,
  [("[1,[4,[6]]]\n", True), ("[[1,1],2,[1,1]]\n", True), ("[5]\n", False), ("[[3,[2,[1]]]]\n", False)],
  "import sys, json\n\ndef main():\n    data = json.loads(sys.stdin.read().strip())\n    # TODO: find max depth, then sum value*(maxDepth-depth+1)\n\nmain()\n",
  CPP_HEAD + "    string s; getline(cin, s);\n    // TODO: parse the bracket string; weight = maxDepth - depth + 1\n    return 0;\n}\n"),

def ref_string_compression():
    import sys
    s = sys.stdin.read().split("\n")[0]
    out = []; i = 0; n = len(s)
    while i < n:
        j = i
        while j < n and s[j] == s[i]: j += 1
        cnt = j - i
        out.append(s[i] + (str(cnt) if cnt > 1 else "")); i = j
    print("".join(out))

P("string-compression", "String Compression", "Medium", "Two Pointers / String", 19,
  "<p>Run-length compress a string: each maximal run of a repeated character becomes the character followed by the run length (length omitted when it is 1). Print the compressed string. E.g. <code>aabbbcccc</code> &rarr; <code>a2b3c4</code>.</p>",
  "Line 1: the string (no spaces).",
  "The compressed string.",
  ref_string_compression,
  [("aabbbcccc\n", True), ("abc\n", True), ("aaaaaa\n", False), ("aabbccdd\n", False)],
  "import sys\n\ndef main():\n    s = sys.stdin.read().split('\\n')[0]\n    # TODO: walk runs with two pointers; append char + count(if>1)\n\nmain()\n",
  CPP_HEAD + "    string s; getline(cin, s);\n    // TODO: walk runs; append char + count(if>1)\n    return 0;\n}\n"),

def ref_min_abs_diff():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); a = sorted(map(int, d[1:1 + n]))
    best = min(a[i + 1] - a[i] for i in range(n - 1))
    res = [(a[i], a[i + 1]) for i in range(n - 1) if a[i + 1] - a[i] == best]
    print("\n".join(f"{x} {y}" for x, y in res))

P("minimum-absolute-difference", "Minimum Absolute Difference", "Easy", "Array / Sorting", 19,
  "<p>Given an array of distinct integers, find every pair (a, b) with a &lt; b whose absolute difference equals the <b>minimum</b> absolute difference of any pair. Print pairs in ascending order of the smaller element.</p>",
  "Line 1: n. Line 2: n distinct integers.",
  "Each qualifying pair 'a b' on its own line, ascending.",
  ref_min_abs_diff,
  [("4\n4 2 1 3\n", True), ("3\n1 3 6\n", True), ("5\n3 8 -10 23 19\n", False)],
  PY_HEAD + "    n = int(data[0])\n    a = sorted(map(int, data[1:1+n]))\n    # TODO: min adjacent gap after sort; print all pairs with that gap\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> a(n);\n    for (auto& x : a) cin >> x;\n    // TODO: sort, find min adjacent gap, print all such pairs\n    return 0;\n}\n"),

def ref_search_insert():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); a = list(map(int, d[1:1 + n])); target = int(d[1 + n])
    lo, hi = 0, n
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < target: lo = mid + 1
        else: hi = mid
    print(lo)

P("search-insert-position", "Search Insert Position", "Easy", "Binary Search", 19,
  "<p>Given a sorted array of distinct integers and a target, return the index where it is found, or the index where it would be inserted to keep the array sorted. O(log n).</p>",
  "Line 1: n. Line 2: n sorted distinct integers. Line 3: target.",
  "The index (0-based).",
  ref_search_insert,
  [("4\n1 3 5 6\n5\n", True), ("4\n1 3 5 6\n2\n", True), ("4\n1 3 5 6\n7\n", False), ("1\n1\n0\n", False)],
  PY_HEAD + "    n = int(data[0])\n    a = list(map(int, data[1:1+n]))\n    target = int(data[1+n])\n    # TODO: lower-bound binary search; print the index\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> a(n);\n    for (auto& x : a) cin >> x;\n    int target; cin >> target;\n    // TODO: lower-bound binary search; print index\n    return 0;\n}\n"),

def ref_snake_game():
    import sys
    from collections import deque
    data = sys.stdin.read().split("\n")
    w, h = map(int, data[0].split())
    F = int(data[1].strip()); idx = 2; food = []
    for _ in range(F):
        r, c = map(int, data[idx].split()); idx += 1; food.append((r, c))
    M = int(data[idx].strip()); idx += 1
    moves = [data[idx + i].strip() for i in range(M)]
    body = deque([(0, 0)]); occ = {(0, 0)}
    score = 0; fi = 0; out = []
    dirs = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
    for mv in moves:
        dr, dc = dirs[mv]; hr, hc = body[-1]; nr, nc = hr + dr, hc + dc
        if nr < 0 or nr >= h or nc < 0 or nc >= w:
            out.append(-1); break
        eat = fi < len(food) and (nr, nc) == food[fi]
        if not eat:
            tail = body.popleft(); occ.discard(tail)
        if (nr, nc) in occ:
            out.append(-1); break
        body.append((nr, nc)); occ.add((nr, nc))
        if eat: score += 1; fi += 1
        out.append(score)
    print(" ".join(map(str, out)))

P("design-snake-game", "Design Snake Game", "Medium", "Array / Queue / Design", 19,
  "<p>Simulate the Snake game on a <code>width x height</code> board. The snake starts length 1 at cell (0,0). Food appears at given cells <b>in order</b>; eating one grows the snake and scores a point. Moving into a wall or into the snake's own body ends the game. Print the score after each move; on game over print <code>-1</code> and stop.</p>",
  "Line 1: width height. Line 2: F. Next F lines: 'r c' food cells (in order). Next line: M. Next M lines: a move (U/D/L/R).",
  "Score after each move, space-separated; ends with -1 if the game is lost.",
  ref_snake_game,
  [("3 2\n2\n1 2\n0 1\n5\nR\nD\nR\nU\nL\n", True), ("3 3\n1\n0 1\n2\nR\nR\n", True),
   ("2 2\n0\n2\nR\nD\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split('\\n')\n    w, h = map(int, data[0].split())\n    # TODO: simulate the snake with a deque body + occupancy set\n\nmain()\n",
  CPP_HEAD + "    int w, h; cin >> w >> h;\n    int F; cin >> F;\n    // TODO: read food, moves; simulate with a deque body + occupancy set\n    return 0;\n}\n"),

def ref_reorganize_feasible():
    import sys
    from collections import Counter
    s = sys.stdin.read().split("\n")[0].strip()
    n = len(s); c = Counter(s)
    print("true" if n > 0 and max(c.values()) <= (n + 1) // 2 else ("true" if n == 0 else "false"))

P("reorganize-string", "Reorganize String", "Medium", "Greedy / Heap", 19,
  "<p><i>Adapted for deterministic judging:</i> report whether the string <b>can</b> be rearranged so that no two adjacent characters are the same. (The construction is the natural follow-up; feasibility is the key insight: it is possible iff the most frequent character appears at most &lceil;n/2&rceil; times.)</p>",
  "Line 1: the string.",
  "'true' if a valid rearrangement exists, else 'false'.",
  ref_reorganize_feasible,
  [("aab\n", True), ("aaab\n", True), ("aaabc\n", False), ("aaaabbc\n", False)],
  "import sys\nfrom collections import Counter\n\ndef main():\n    s = sys.stdin.read().split('\\n')[0].strip()\n    # TODO: print 'true' iff max frequency <= (n+1)//2\n\nmain()\n",
  CPP_HEAD + "    string s; getline(cin, s);\n    // TODO: print true iff max frequency <= (n+1)/2\n    return 0;\n}\n"),

def ref_repeat_limit():
    import sys, heapq
    from collections import Counter
    lines = sys.stdin.read().split("\n")
    s = lines[0].strip(); limit = int(lines[1].strip())
    cnt = Counter(s)
    heap = [(-ord(ch), ch) for ch in cnt]
    heapq.heapify(heap); res = []
    while heap:
        negord, ch = heapq.heappop(heap)
        use = min(cnt[ch], limit)
        res.append(ch * use); cnt[ch] -= use
        if cnt[ch] > 0:
            if not heap: break
            no2, ch2 = heapq.heappop(heap)
            res.append(ch2); cnt[ch2] -= 1
            if cnt[ch2] > 0: heapq.heappush(heap, (no2, ch2))
            heapq.heappush(heap, (negord, ch))
    print("".join(res))

P("construct-string-repeat-limit", "Construct String With Repeat Limit", "Medium", "Greedy / Heap", 19,
  "<p>Using all the characters of <code>s</code>, build the <b>lexicographically largest</b> string in which no character is used more than <code>repeatLimit</code> times in a row.</p>",
  "Line 1: s. Line 2: repeatLimit.",
  "The lexicographically largest valid string.",
  ref_repeat_limit,
  [("cczazcc\n3\n", True), ("aababab\n2\n", True), ("zzzzz\n2\n", False), ("aaabbbccc\n1\n", False)],
  "import sys\nfrom collections import Counter\n\ndef main():\n    lines = sys.stdin.read().split('\\n')\n    s = lines[0].strip(); limit = int(lines[1].strip())\n    # TODO: greedily take the largest char up to `limit`, break runs with next char\n\nmain()\n",
  CPP_HEAD + "    string s; getline(cin, s);\n    int limit; cin >> limit;\n    // TODO: greedily build the largest string with runs capped at limit\n    return 0;\n}\n"),

def ref_koko():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); piles = list(map(int, d[1:1 + n])); H = int(d[1 + n])
    lo, hi = 1, max(piles)
    def hours(k): return sum((p + k - 1) // k for p in piles)
    while lo < hi:
        mid = (lo + hi) // 2
        if hours(mid) <= H: hi = mid
        else: lo = mid + 1
    print(lo)

P("koko-eating-bananas", "Koko Eating Bananas", "Medium", "Binary Search", 19,
  "<p>Koko eats at <code>k</code> bananas/hour, finishing at most one pile per hour. Given the piles and <code>h</code> total hours, return the <b>minimum</b> integer speed <code>k</code> that finishes every pile within h hours.</p>",
  "Line 1: n. Line 2: n integers (pile sizes). Line 3: h.",
  "The minimum eating speed k.",
  ref_koko,
  [("4\n3 6 7 11\n8\n", True), ("5\n30 11 23 4 20\n5\n", True), ("5\n30 11 23 4 20\n6\n", False), ("1\n1000000000\n2\n", False)],
  PY_HEAD + "    n = int(data[0])\n    piles = list(map(int, data[1:1+n]))\n    h = int(data[1+n])\n    # TODO: binary search k in [1, max(piles)]; hours(k) = sum(ceil(p/k))\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<long long> piles(n);\n    for (auto& x : piles) cin >> x;\n    long long h; cin >> h;\n    // TODO: binary search minimal k with total hours <= h\n    return 0;\n}\n"),

def ref_kth_factor():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); k = int(d[1]); cnt = 0
    for i in range(1, n + 1):
        if n % i == 0:
            cnt += 1
            if cnt == k: print(i); return
    print(-1)

P("kth-factor-of-n", "The kth Factor of n", "Medium", "Math / Number Theory", 19,
  "<p>Return the <code>k</code>-th smallest positive integer that divides <code>n</code>, or <code>-1</code> if n has fewer than k divisors.</p>",
  "Line 1: n k.",
  "The kth factor of n, or -1.",
  ref_kth_factor,
  [("12 3\n", True), ("7 2\n", True), ("4 4\n", False), ("1000 3\n", False)],
  PY_HEAD + "    n = int(data[0]); k = int(data[1])\n    # TODO: enumerate divisors 1..n; print the kth or -1\n\nmain()\n",
  CPP_HEAD + "    long long n, k; cin >> n >> k;\n    // TODO: enumerate divisors; print the kth or -1\n    return 0;\n}\n"),

def ref_fraction():
    import sys
    d = sys.stdin.read().split()
    num = int(d[0]); den = int(d[1])
    if num == 0: print("0"); return
    res = []
    if (num < 0) != (den < 0): res.append("-")
    num = abs(num); den = abs(den)
    res.append(str(num // den)); rem = num % den
    if rem == 0: print("".join(res)); return
    res.append("."); seen = {}; frac = []
    while rem != 0:
        if rem in seen:
            frac.insert(seen[rem], "("); frac.append(")"); break
        seen[rem] = len(frac); rem *= 10
        frac.append(str(rem // den)); rem %= den
    res.append("".join(frac)); print("".join(res))

P("fraction-to-recurring-decimal", "Fraction to Recurring Decimal", "Medium", "Hash Table / Math", 19,
  "<p>Given the numerator and denominator of a fraction, return the value as a string. If the fractional part repeats, enclose the repeating block in parentheses. E.g. <code>4/333</code> &rarr; <code>0.(012)</code>.</p>",
  "Line 1: numerator denominator.",
  "The decimal string.",
  ref_fraction,
  [("1 2\n", True), ("4 333\n", True), ("2 1\n", False), ("-50 8\n", False)],
  PY_HEAD + "    num = int(data[0]); den = int(data[1])\n    # TODO: long division; remember remainders to detect the repeating cycle\n\nmain()\n",
  CPP_HEAD + "    long long num, den; cin >> num >> den;\n    // TODO: long division; track remainders to find the repeating cycle\n    return 0;\n}\n"),

def ref_kth_smallest_matrix():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); vals = list(map(int, d[1:1 + n * n])); k = int(d[1 + n * n])
    m = [vals[i * n:(i + 1) * n] for i in range(n)]
    lo, hi = m[0][0], m[n - 1][n - 1]
    def count_le(x):
        cnt = 0; r = n - 1; c = 0
        while r >= 0 and c < n:
            if m[r][c] <= x: cnt += r + 1; c += 1
            else: r -= 1
        return cnt
    while lo < hi:
        mid = (lo + hi) // 2
        if count_le(mid) < k: lo = mid + 1
        else: hi = mid
    print(lo)

P("kth-smallest-in-sorted-matrix", "Kth Smallest Element in a Sorted Matrix", "Medium", "Binary Search / Heap", 19,
  "<p>Given an <code>n x n</code> matrix whose rows and columns are each sorted ascending, return the <code>k</code>-th smallest element (in overall sorted order, counting duplicates).</p>",
  "Line 1: n. Next n lines: n integers each. Last line: k.",
  "The kth smallest element.",
  ref_kth_smallest_matrix,
  [("3\n1 5 9\n10 11 13\n12 13 15\n8\n", True), ("2\n-5 -4\n-5 -4\n2\n", True), ("1\n7\n1\n", False), ("3\n1 2 3\n4 5 6\n7 8 9\n5\n", False)],
  PY_HEAD + "    n = int(data[0])\n    vals = list(map(int, data[1:1+n*n]))\n    m = [vals[i*n:(i+1)*n] for i in range(n)]\n    k = int(data[1+n*n])\n    # TODO: binary search on value; count elements <= mid by walking bottom-left\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<vector<int>> m(n, vector<int>(n));\n    for (auto& r : m) for (auto& x : r) cin >> x;\n    int k; cin >> k;\n    // TODO: binary search on value; count <= mid via bottom-left walk\n    return 0;\n}\n"),

def ref_rank_teams():
    import sys
    data = sys.stdin.read().split("\n")
    V = int(data[0].strip())
    votes = [data[1 + i].strip() for i in range(V)]
    teams = votes[0]; m = len(teams)
    score = {t: [0] * m for t in teams}
    for v in votes:
        for pos, t in enumerate(v):
            score[t][pos] += 1
    ranked = sorted(teams, key=lambda t: ([-x for x in score[t]], t))
    print("".join(ranked))

P("rank-teams-by-votes", "Rank Teams by Votes", "Medium", "Array / Hash Table / Sorting", 19,
  "<p>Each voter ranks all teams (letters) in order of preference. Rank the teams by number of first-place votes, breaking ties by second-place votes, and so on; if still tied, order alphabetically. Return the final ranking.</p>",
  "Line 1: V (number of votes). Next V lines: a ranking string (a permutation of the team letters).",
  "The final team ranking as a string.",
  ref_rank_teams,
  [("5\nABC\nACB\nABC\nACB\nACB\n", True), ("2\nWXYZ\nXYZW\n", True), ("1\nZMK\n", False), ("3\nBCA\nCAB\nABC\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split('\\n')\n    V = int(data[0])\n    votes = [data[1+i].strip() for i in range(V)]\n    # TODO: per-team position counts; sort by counts desc, then alphabetically\n\nmain()\n",
  CPP_HEAD + "    int V; cin >> V;\n    vector<string> votes(V);\n    for (auto& s : votes) cin >> s;\n    // TODO: per-team position counts; sort desc, tie-break alphabetically\n    return 0;\n}\n"),

# ----------------------------------------------------------------------------
# Aurora company set (week 20). Sourced from interviewsolver.com.
# stdin->stdout, exact-judge friendly. A few LeetCode originals are adapted to a
# deterministic variant (noted in the statement) so a single exact judge works.
# ----------------------------------------------------------------------------
def ref_largest_rectangle():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); h = list(map(int, d[1:1+n]))
    st = []; best = 0
    for i in range(n + 1):
        cur = h[i] if i < n else 0
        while st and h[st[-1]] >= cur:
            top = st.pop()
            width = i if not st else i - st[-1] - 1
            best = max(best, h[top] * width)
        st.append(i)
    print(best)

P("largest-rectangle-histogram", "Largest Rectangle in Histogram", "Hard", "Monotonic Stack", 20,
  "<p>Given the bar heights of a histogram (each bar width 1), return the area of the largest rectangle that fits entirely under the bars.</p>",
  "Line 1: n. Line 2: n non-negative integers (bar heights).",
  "The maximum rectangle area.",
  ref_largest_rectangle,
  [("6\n2 1 5 6 2 3\n", True), ("2\n2 4\n", True), ("1\n5\n", False),
   ("5\n1 1 1 1 1\n", False), ("6\n6 2 5 4 5 1\n", False)],
  PY_HEAD + "    n = int(data[0])\n    h = list(map(int, data[1:1+n]))\n    # TODO: monotonic increasing stack of indices; pop when a shorter bar arrives\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<long long> h(n);\n    for (auto& x : h) cin >> x;\n    // TODO: monotonic stack; area = height * width when popping\n    return 0;\n}\n"),

def ref_n_queens():
    import sys
    n = int(sys.stdin.read().split()[0])
    cols = set(); d1 = set(); d2 = set(); cnt = [0]
    def bt(r):
        if r == n: cnt[0] += 1; return
        for c in range(n):
            if c in cols or (r - c) in d1 or (r + c) in d2: continue
            cols.add(c); d1.add(r - c); d2.add(r + c)
            bt(r + 1)
            cols.discard(c); d1.discard(r - c); d2.discard(r + c)
    bt(0)
    print(cnt[0])

P("n-queens", "N-Queens", "Hard", "Backtracking", 20,
  "<p>Place <code>n</code> queens on an n&times;n board so that no two attack each other. <i>Adapted for deterministic judging:</i> instead of printing every board, print the <b>number of distinct solutions</b> (this is the N-Queens II count). The backtracking search is identical; only the return value differs.</p>",
  "Line 1: n.",
  "The number of distinct solutions.",
  ref_n_queens,
  [("4\n", True), ("1\n", True), ("8\n", False), ("6\n", False)],
  PY_HEAD + "    n = int(data[0])\n    # TODO: backtrack row by row; track used columns and both diagonals; count solutions\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    // TODO: backtrack row by row; track used columns and both diagonals; count solutions\n    return 0;\n}\n"),

def ref_word_ladder_ii():
    import sys
    from collections import defaultdict
    from string import ascii_lowercase
    data = sys.stdin.read().split("\n")
    begin, end = data[0].split()
    n = int(data[1])
    words = data[2].split() if n > 0 else []
    wordset = set(words)
    if end not in wordset:
        print(0); return
    if begin == end:
        print(1); return
    level = {begin}; ways = {begin: 1}; visited = {begin}
    while level:
        nxt = defaultdict(int)
        for w in level:
            for i in range(len(w)):
                for ch in ascii_lowercase:
                    if ch == w[i]: continue
                    nw = w[:i] + ch + w[i+1:]
                    if nw in wordset and nw not in visited:
                        nxt[nw] += ways[w]
        if not nxt: break
        for nw in nxt: visited.add(nw)
        if end in nxt:
            print(nxt[end]); return
        level = set(nxt.keys()); ways = nxt
    print(0)

P("word-ladder-ii", "Word Ladder II", "Hard", "BFS / Graph", 20,
  "<p>Given <code>beginWord</code>, <code>endWord</code>, and a dictionary, a transformation changes one letter at a time and every intermediate word must be in the dictionary. <i>Adapted for deterministic judging:</i> print the <b>number of distinct shortest transformation sequences</b> from begin to end (0 if none). The shortest-path BFS is the same; you count paths instead of listing them.</p>",
  "Line 1: beginWord endWord. Line 2: n. Line 3: n dictionary words (space-separated).",
  "The count of distinct shortest transformation sequences.",
  ref_word_ladder_ii,
  [("hit cog\n6\nhot dot dog lot log cog\n", True), ("hit cog\n5\nhot dot dog lot log\n", True),
   ("a c\n2\nb c\n", False), ("hot dog\n2\nhot dog\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split('\\n')\n    begin, end = data[0].split()\n    n = int(data[1]); words = data[2].split() if n > 0 else []\n    # TODO: layered BFS from begin; accumulate path counts; print count reaching end\n\nmain()\n",
  CPP_HEAD + "    string begin, end; cin >> begin >> end;\n    int n; cin >> n;\n    vector<string> words(n);\n    for (auto& w : words) cin >> w;\n    // TODO: layered BFS; accumulate path counts; print count reaching end\n    return 0;\n}\n"),

def ref_max_stack():
    import sys
    data = sys.stdin.read().split("\n")
    q = int(data[0].strip()); st = []; out = []
    for i in range(1, q + 1):
        parts = data[i].split(); op = parts[0]
        if op == "push":
            st.append(int(parts[1]))
        elif op == "top":
            out.append(str(st[-1]))
        elif op == "pop":
            out.append(str(st.pop()))
        elif op == "peekMax":
            out.append(str(max(st)))
        elif op == "popMax":
            m = max(st)
            for j in range(len(st) - 1, -1, -1):
                if st[j] == m: del st[j]; break
            out.append(str(m))
    print("\n".join(out))

P("max-stack", "Max Stack", "Hard", "Stack / Design", 20,
  "<p>Design a stack supporting <code>push x</code>, <code>top</code>, <code>pop</code>, <code>peekMax</code> (max element), and <code>popMax</code> (remove and return the max; if the max ties, remove the one closest to the top). Print the return value of every query op.</p>",
  "Line 1: q. Next q lines: 'push x', 'top', 'pop', 'peekMax', or 'popMax'.",
  "One line per query op (top / pop / peekMax / popMax).",
  ref_max_stack,
  [("9\npush 5\npush 1\npush 5\ntop\npopMax\ntop\npeekMax\npop\ntop\n", True),
   ("4\npush 3\npush 3\npopMax\ntop\n", True),
   ("6\npush 2\npush 9\npush 4\npeekMax\npopMax\ntop\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split('\\n')\n    q = int(data[0])\n    # TODO: maintain a stack; popMax removes the top-most maximum\n\nmain()\n",
  CPP_HEAD + "    int q; cin >> q;\n    // TODO: maintain a stack; popMax removes the top-most maximum\n    return 0;\n}\n"),

def ref_k_inverse_pairs():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); k = int(d[1]); MOD = 10**9 + 7
    dp = [0] * (k + 1); dp[0] = 1
    for i in range(1, n + 1):
        pref = [0] * (k + 2)
        for j in range(k + 1):
            pref[j + 1] = (pref[j] + dp[j]) % MOD
        ndp = [0] * (k + 1)
        for j in range(k + 1):
            lo = max(0, j - i + 1)
            ndp[j] = (pref[j + 1] - pref[lo]) % MOD
        dp = ndp
    print(dp[k] % MOD)

P("k-inverse-pairs", "K Inverse Pairs Array", "Hard", "Dynamic Programming", 20,
  "<p>Count the arrays that are permutations of 1..n with exactly <code>k</code> inverse pairs (index pairs i&lt;j with a[i]&gt;a[j]). Return the count modulo 1e9+7.</p>",
  "Line 1: n k.",
  "The count modulo 1000000007.",
  ref_k_inverse_pairs,
  [("3 0\n", True), ("3 1\n", True), ("1000 0\n", False), ("5 4\n", False)],
  PY_HEAD + "    n = int(data[0]); k = int(data[1])\n    # TODO: DP over prefix sums; dp[i][j] from dp[i-1][j-i+1 .. j]; mod 1e9+7\n\nmain()\n",
  CPP_HEAD + "    long long n, k; cin >> n >> k;\n    // TODO: DP with a sliding prefix-sum window; mod 1e9+7\n    return 0;\n}\n"),

def ref_daily_temperatures():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); t = list(map(int, d[1:1+n]))
    res = [0] * n; st = []
    for i in range(n):
        while st and t[i] > t[st[-1]]:
            j = st.pop(); res[j] = i - j
        st.append(i)
    print(" ".join(map(str, res)))

P("daily-temperatures", "Daily Temperatures", "Medium", "Monotonic Stack", 20,
  "<p>For each day, output how many days you must wait for a warmer temperature (0 if none comes).</p>",
  "Line 1: n. Line 2: n integers (temperatures).",
  "n integers: days to wait for each day, space-separated.",
  ref_daily_temperatures,
  [("8\n73 74 75 71 69 72 76 73\n", True), ("3\n30 40 50\n", True), ("3\n30 60 90\n", False),
   ("4\n90 80 70 60\n", False)],
  PY_HEAD + "    n = int(data[0])\n    t = list(map(int, data[1:1+n]))\n    # TODO: monotonic decreasing stack of indices; resolve when a warmer day arrives\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> t(n);\n    for (auto& x : t) cin >> x;\n    // TODO: monotonic stack of indices; resolve on a warmer day\n    return 0;\n}\n"),

def ref_asteroid_collision():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); a = list(map(int, d[1:1+n])); st = []
    for x in a:
        alive = True
        while alive and x < 0 and st and st[-1] > 0:
            if st[-1] < -x:
                st.pop(); continue
            elif st[-1] == -x:
                st.pop()
            alive = False
        if alive: st.append(x)
    print(" ".join(map(str, st)))

P("asteroid-collision", "Asteroid Collision", "Medium", "Stack", 20,
  "<p>Each integer is an asteroid: sign is direction (positive = right, negative = left), magnitude is size. Moving asteroids collide when a right-mover meets a left-mover; the smaller explodes (both if equal). Return the state after all collisions.</p>",
  "Line 1: n. Line 2: n non-zero integers.",
  "The surviving asteroids, space-separated (blank line if none).",
  ref_asteroid_collision,
  [("2\n5 10\n", True), ("2\n8 -8\n", True), ("3\n10 2 -5\n", False), ("4\n-2 -1 1 2\n", False)],
  PY_HEAD + "    n = int(data[0])\n    a = list(map(int, data[1:1+n]))\n    # TODO: stack; a negative asteroid collides with positive ones on top\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> a(n);\n    for (auto& x : a) cin >> x;\n    // TODO: stack; resolve collisions between right- and left-movers\n    return 0;\n}\n"),

def ref_meeting_rooms_ii():
    import sys, heapq
    d = sys.stdin.read().split()
    n = int(d[0]); idx = 1; iv = []
    for _ in range(n):
        s = int(d[idx]); e = int(d[idx+1]); idx += 2
        iv.append((s, e))
    iv.sort()
    heap = []; best = 0
    for s, e in iv:
        while heap and heap[0] <= s:
            heapq.heappop(heap)
        heapq.heappush(heap, e)
        best = max(best, len(heap))
    print(best)

P("meeting-rooms-ii", "Meeting Rooms II", "Medium", "Heap / Sweep", 2,
  "<p>Given meeting intervals, return the minimum number of conference rooms required so no two overlapping meetings share a room. A meeting ending at time t frees the room for one starting at t.</p>",
  "Line 1: n. Next n lines: start end.",
  "The minimum number of rooms.",
  ref_meeting_rooms_ii,
  [("3\n0 30\n5 10\n15 20\n", True), ("2\n7 10\n2 4\n", True), ("4\n1 5\n2 6\n3 7\n4 8\n", False),
   ("1\n0 1\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split()\n    n = int(data[0])\n    # TODO: sort by start; min-heap of end times; heap size is rooms in use\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<pair<int,int>> iv(n);\n    for (auto& p : iv) cin >> p.first >> p.second;\n    // TODO: sort by start; min-heap of end times; track max heap size\n    return 0;\n}\n"),

def ref_coin_change_ii():
    import sys
    d = sys.stdin.read().split()
    amount = int(d[0]); n = int(d[1]); coins = list(map(int, d[2:2+n]))
    dp = [0] * (amount + 1); dp[0] = 1
    for c in coins:
        for a in range(c, amount + 1):
            dp[a] += dp[a - c]
    print(dp[amount])

P("coin-change-ii", "Coin Change II", "Medium", "Dynamic Programming", 20,
  "<p>Given coin denominations (unlimited supply) and a target amount, return the number of distinct combinations that make up the amount (order does not matter).</p>",
  "Line 1: amount. Line 2: n. Line 3: n coin values.",
  "The number of combinations.",
  ref_coin_change_ii,
  [("5\n3\n1 2 5\n", True), ("3\n1\n2\n", True), ("10\n1\n10\n", False), ("0\n2\n3 7\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split()\n    amount = int(data[0]); n = int(data[1])\n    coins = list(map(int, data[2:2+n]))\n    # TODO: dp[a] += dp[a-c] for each coin (coin loop outside to avoid order dupes)\n\nmain()\n",
  CPP_HEAD + "    int amount, n; cin >> amount >> n;\n    vector<int> coins(n);\n    for (auto& x : coins) cin >> x;\n    // TODO: unbounded-knapsack counting; coin loop outside the amount loop\n    return 0;\n}\n"),

def ref_subsets_ii():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); a = sorted(map(int, d[1:1+n])); res = []
    def bt(start, path):
        res.append(list(path))
        for i in range(start, n):
            if i > start and a[i] == a[i-1]: continue
            path.append(a[i]); bt(i + 1, path); path.pop()
    bt(0, [])
    res.sort(key=lambda s: (len(s), s))
    print("\n".join(" ".join(map(str, s)) for s in res))

P("subsets-ii", "Subsets II", "Medium", "Backtracking", 20,
  "<p>Given a collection that may contain duplicates, return all distinct subsets (the power set with no repeated subset). Print each subset in non-decreasing order, one per line, ordered by size then lexicographically. The empty subset is the first (blank) line.</p>",
  "Line 1: n. Line 2: n integers (may contain duplicates).",
  "Each distinct subset on its own line (empty subset is a leading blank line).",
  ref_subsets_ii,
  [("3\n1 2 2\n", True), ("2\n0 0\n", True), ("1\n5\n", False)],
  PY_HEAD + "    n = int(data[0])\n    a = sorted(map(int, data[1:1+n]))\n    # TODO: sort, backtrack, skip a[i]==a[i-1] at the same depth to dedupe\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> a(n);\n    for (auto& x : a) cin >> x;\n    sort(a.begin(), a.end());\n    // TODO: backtrack, skipping duplicates at the same recursion depth\n    return 0;\n}\n"),

def ref_atoi():
    import sys
    s = sys.stdin.readline().rstrip("\n")
    i = 0; m = len(s)
    while i < m and s[i] == ' ': i += 1
    sign = 1
    if i < m and s[i] in '+-':
        if s[i] == '-': sign = -1
        i += 1
    num = 0
    while i < m and s[i].isdigit():
        num = num * 10 + int(s[i]); i += 1
    num *= sign
    INT_MAX = 2**31 - 1; INT_MIN = -2**31
    num = max(INT_MIN, min(INT_MAX, num))
    print(num)

P("string-to-integer-atoi", "String to Integer (atoi)", "Medium", "String / Parsing", 20,
  "<p>Implement <code>atoi</code>: skip leading spaces, read an optional +/- sign, then consume digits until a non-digit, and clamp the result to the signed 32-bit range [-2^31, 2^31 - 1]. Leading spaces are significant, so the input is read as a raw line.</p>",
  "Line 1: the raw string (leading spaces significant).",
  "The parsed 32-bit integer.",
  ref_atoi,
  [("42\n", True), ("   -42\n", True), ("4193 with words\n", False),
   ("words and 987\n", False), ("-91283472332\n", False)],
  "import sys\n\ndef main():\n    s = sys.stdin.readline().rstrip('\\n')\n    # TODO: skip spaces, read sign, consume digits, clamp to 32-bit range\n\nmain()\n",
  CPP_HEAD + "    string s; getline(cin, s);\n    // TODO: skip spaces, read sign, consume digits, clamp to 32-bit range\n    return 0;\n}\n"),

def ref_reverse_words():
    import sys
    s = sys.stdin.read().rstrip("\n")
    print(" ".join(s.split()))

P("reverse-words-in-a-string", "Reverse Words in a String", "Medium", "String / Two Pointers", 20,
  "<p>Reverse the order of words in the string. Words are separated by one or more spaces; collapse extra spaces and drop leading/trailing spaces, joining the reversed words with a single space.</p>",
  "Line 1: the input string.",
  "The words in reverse order, single-spaced.",
  ref_reverse_words,
  [("the sky is blue\n", True), ("  hello world  \n", True), ("a good   example\n", False)],
  "import sys\n\ndef main():\n    s = sys.stdin.read().rstrip('\\n')\n    # TODO: split on whitespace, reverse the word list, join with single spaces\n\nmain()\n",
  CPP_HEAD + "    string s; getline(cin, s);\n    // TODO: split on whitespace, reverse words, join with single spaces\n    return 0;\n}\n"),

def ref_merge_strings_alternately():
    import sys
    data = sys.stdin.read().split("\n")
    w1 = data[0]; w2 = data[1] if len(data) > 1 else ""
    res = []; i = 0
    while i < len(w1) or i < len(w2):
        if i < len(w1): res.append(w1[i])
        if i < len(w2): res.append(w2[i])
        i += 1
    print("".join(res))

P("merge-strings-alternately", "Merge Strings Alternately", "Easy", "String / Two Pointers", 20,
  "<p>Merge two strings by adding letters in alternating order, starting with the first string. If one is longer, append its remaining letters to the end.</p>",
  "Line 1: word1. Line 2: word2.",
  "The merged string.",
  ref_merge_strings_alternately,
  [("abc\npqr\n", True), ("ab\npqrs\n", True), ("abcd\npq\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split('\\n')\n    w1 = data[0]; w2 = data[1] if len(data) > 1 else ''\n    # TODO: alternate characters, then append the tail of the longer string\n\nmain()\n",
  CPP_HEAD + "    string w1, w2; getline(cin, w1); getline(cin, w2);\n    // TODO: alternate characters, then append the tail of the longer string\n    return 0;\n}\n"),

def ref_find_celebrity():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); idx = 1
    k = [[0]*n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            k[i][j] = int(d[idx]); idx += 1
    cand = 0
    for i in range(1, n):
        if k[cand][i] == 1: cand = i
    for i in range(n):
        if i == cand: continue
        if k[cand][i] == 1 or k[i][cand] == 0:
            print(-1); return
    print(cand)

P("find-the-celebrity", "Find the Celebrity", "Medium", "Graph / Two Pointers", 20,
  "<p>Among n people, a <b>celebrity</b> is known by everyone else but knows no one. You are given the full <code>knows</code> matrix (<code>knows[i][j]=1</code> means i knows j). Return the celebrity's index, or -1 if there is none.</p>",
  "Line 1: n. Next n lines: n values (0/1) — row i is who person i knows.",
  "The celebrity index, or -1.",
  ref_find_celebrity,
  [("2\n0 1\n0 0\n", True), ("3\n0 1 0\n0 0 0\n0 1 0\n", True), ("2\n0 1\n1 0\n", False),
   ("3\n0 0 0\n1 0 1\n1 0 0\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split()\n    n = int(data[0])\n    # TODO: single-pass candidate elimination, then verify the candidate\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<vector<int>> k(n, vector<int>(n));\n    for (auto& row : k) for (auto& x : row) cin >> x;\n    // TODO: candidate elimination, then verify\n    return 0;\n}\n"),

def ref_check_completeness():
    import sys
    from collections import deque
    tokens = sys.stdin.read().split("\n")[0].split()
    root = _build_tree(tokens)
    if not root:
        print("true"); return
    q = deque([root]); seen_null = False
    while q:
        node = q.popleft()
        if node is None:
            seen_null = True
        else:
            if seen_null:
                print("false"); return
            q.append(node.l); q.append(node.r)
    print("true")

P("check-completeness-binary-tree", "Check Completeness of a Binary Tree", "Medium", "Tree / BFS", 20,
  "<p>A binary tree is <b>complete</b> if every level except possibly the last is full, and the last level's nodes are as far left as possible. Return whether the given tree is complete.</p>",
  "Line 1: level-order tree, space-separated, 'null' for missing.",
  "'true' or 'false'.",
  ref_check_completeness,
  [("1 2 3 4 5 6\n", True), ("1 2 3 4 5 null 7\n", True), ("1 2 3 null 4\n", False),
   ("1\n", False)],
  "import sys\n\ndef main():\n    tokens = sys.stdin.read().split('\\n')[0].split()\n    # TODO: BFS including nulls; once a null is seen, no real node may follow\n\nmain()\n",
  CPP_HEAD + "    string line; getline(cin, line);\n    // TODO: level-order BFS; once a gap (null) appears, no later node is allowed\n    return 0;\n}\n"),

def ref_kth_missing_positive():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); arr = list(map(int, d[1:1+n])); k = int(d[1+n])
    seen = set(arr); count = 0; num = 0
    while True:
        num += 1
        if num not in seen:
            count += 1
            if count == k:
                print(num); return

P("kth-missing-positive", "Kth Missing Positive Number", "Easy", "Binary Search / Array", 20,
  "<p>Given a strictly increasing array of positive integers and an integer k, return the kth positive integer that is <b>missing</b> from the array.</p>",
  "Line 1: n. Line 2: n strictly increasing positive integers. Line 3: k.",
  "The kth missing positive integer.",
  ref_kth_missing_positive,
  [("5\n2 3 4 7 11\n5\n", True), ("4\n1 2 3 4\n2\n", True), ("3\n1 2 3\n1\n", False)],
  PY_HEAD + "    n = int(data[0])\n    arr = list(map(int, data[1:1+n]))\n    k = int(data[1+n])\n    # TODO: count missing before each index (arr[i]-(i+1)); binary search for the kth\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> a(n);\n    for (auto& x : a) cin >> x;\n    int k; cin >> k;\n    // TODO: missing before index i is a[i]-(i+1); binary search for the kth\n    return 0;\n}\n"),

def ref_ransom_note():
    import sys
    from collections import Counter
    data = sys.stdin.read().split("\n")
    ransom = data[0]; mag = data[1] if len(data) > 1 else ""
    cnt = Counter(mag)
    for ch in ransom:
        if cnt[ch] <= 0:
            print("false"); return
        cnt[ch] -= 1
    print("true")

P("ransom-note", "Ransom Note", "Easy", "Hash Table / Counting", 20,
  "<p>Return whether the ransom note can be built using the letters of the magazine, where each magazine letter may be used at most once.</p>",
  "Line 1: ransomNote. Line 2: magazine.",
  "'true' or 'false'.",
  ref_ransom_note,
  [("aa\naab\n", True), ("a\nb\n", True), ("aab\nbaa\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split('\\n')\n    ransom = data[0]; mag = data[1] if len(data) > 1 else ''\n    # TODO: count magazine letters; decrement per ransom letter; false if any runs out\n\nmain()\n",
  CPP_HEAD + "    string ransom, mag; getline(cin, ransom); getline(cin, mag);\n    // TODO: count magazine letters; verify each ransom letter is available\n    return 0;\n}\n"),

# ----------------------------------------------------------------------------
# Core Data Structures set (week 1). One problem per structure in the lecture:
# stack, queue-from-stacks, heap, linked list, BST, trie. The design problems
# are driven by an operation script on stdin so a single exact judge works.
# (Week 1's LRU Cache reuses the week-9 `lru-cache` problem.)
# ----------------------------------------------------------------------------
def ref_valid_parentheses():
    import sys
    s = sys.stdin.readline().rstrip("\n")
    pairs = {")": "(", "]": "[", "}": "{"}
    st = []
    for c in s:
        if c in "([{":
            st.append(c)
        elif not st or st.pop() != pairs[c]:
            print("false"); return
    print("true" if not st else "false")

P("valid-parentheses", "Valid Parentheses", "Easy", "Stack", 1,
  "<p>Given a string containing only <code>()[]{}</code>, decide whether it is valid: every bracket is closed by the same type, and brackets close in the correct order. This is the canonical <b>stack</b> tell — you must match the <i>most recent</i> unclosed opener, which is exactly LIFO.</p>",
  "Line 1: the string s (length >= 1, only the six bracket characters).",
  "'true' or 'false'.",
  ref_valid_parentheses,
  [("()[]{}\n", True), ("(]\n", True), ("([)]\n", False), ("{[]}\n", False),
   ("(((\n", False), (")\n", False)],
  "import sys\n\ndef main():\n    s = sys.stdin.readline().rstrip('\\n')\n    # TODO: push openers; on a closer, pop and check it matches\n    # valid only if the stack is empty at the end\n\nmain()\n",
  CPP_HEAD + "    string s; getline(cin, s);\n    // TODO: push openers; on a closer, pop and check it matches\n    // print \"true\" only if the stack is empty at the end\n    return 0;\n}\n"),

def ref_queue_using_stacks():
    import sys
    data = sys.stdin.read().split("\n")
    q = int(data[0].strip())
    inb, outb, out = [], [], []
    def shift():
        if not outb:
            while inb:
                outb.append(inb.pop())
    for i in range(1, q + 1):
        parts = data[i].split(); op = parts[0]
        if op == "push":
            inb.append(int(parts[1]))
        elif op == "pop":
            shift(); out.append(str(outb.pop()))
        elif op == "peek":
            shift(); out.append(str(outb[-1]))
        else:  # empty
            out.append("true" if not inb and not outb else "false")
    print("\n".join(out))

P("implement-queue-using-stacks", "Implement Queue using Stacks", "Easy", "Queue / Stack / Design", 1,
  "<p>Build a FIFO queue using only stack operations (push/pop/peek/size on the end). The trick is two stacks — an <i>in</i> stack for pushes and an <i>out</i> stack for pops; you only pour <i>in</i> into <i>out</i> when <i>out</i> runs dry, which makes each element move at most twice and gives <b>amortized O(1)</b> per operation.</p><p>Process each op: <code>push x</code> enqueues; <code>pop</code> dequeues and prints the value; <code>peek</code> prints the front without removing; <code>empty</code> prints whether the queue is empty. <code>pop</code> and <code>peek</code> are never called on an empty queue.</p>",
  "Line 1: q. Next q lines: 'push x', 'pop', 'peek', or 'empty'.",
  "One line per 'pop'/'peek' (the value) and per 'empty' ('true'/'false').",
  ref_queue_using_stacks,
  [("7\npush 1\npush 2\npeek\npop\nempty\npop\nempty\n", True),
   ("4\nempty\npush 5\npeek\npop\n", True),
   ("8\npush 1\npop\npush 2\npush 3\npop\npeek\npush 4\npop\n", False),
   ("6\npush 9\npush 8\npush 7\npop\npop\npop\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split('\\n')\n    q = int(data[0])\n    # TODO: keep two stacks (in_s, out_s); pour in_s -> out_s only when out_s is empty\n\nmain()\n",
  CPP_HEAD + "    int q; cin >> q;\n    // TODO: two stacks; pour in -> out only when out is empty (amortized O(1))\n    return 0;\n}\n"),

def ref_kth_largest_stream():
    import sys, heapq
    d = sys.stdin.read().split()
    k = int(d[0]); n = int(d[1]); q = int(d[2])
    nums = list(map(int, d[3:3 + n]))
    adds = list(map(int, d[3 + n:3 + n + q]))
    h = []
    for x in nums:
        heapq.heappush(h, x)
        if len(h) > k: heapq.heappop(h)
    out = []
    for x in adds:
        heapq.heappush(h, x)
        if len(h) > k: heapq.heappop(h)
        out.append(str(h[0]))
    print("\n".join(out))

P("kth-largest-in-stream", "Kth Largest Element in a Stream", "Easy", "Heap / Top-K", 1,
  "<p>Track the kth largest value in a growing stream. After each new value, print the kth largest seen so far.</p><p>The point is <b>which</b> heap: keep a <i>min</i>-heap capped at size k, so its root is the kth largest and each add costs O(log k) instead of re-sorting everything. Guaranteed <code>n &gt;= k</code>, so an answer always exists.</p>",
  "Line 1: k, n, q. Line 2: the n initial integers. Line 3: the q integers added, in order.",
  "One line per added value: the kth largest at that point.",
  ref_kth_largest_stream,
  [("3 4 5\n4 5 8 2\n3 5 10 9 4\n", True), ("1 1 3\n7\n1 9 3\n", True),
   ("2 3 2\n1 2 3\n0 6\n", False), ("4 4 4\n-5 -1 -3 -2\n-4 0 -6 2\n", False)],
  PY_HEAD + "    k = int(data[0]); n = int(data[1]); q = int(data[2])\n    nums = list(map(int, data[3:3+n]))\n    adds = list(map(int, data[3+n:3+n+q]))\n    # TODO: min-heap capped at size k; after each add print heap[0]\n\nmain()\n",
  CPP_HEAD + "    int k, n, q; cin >> k >> n >> q;\n    // TODO: priority_queue<int, vector<int>, greater<int>> capped at size k\n    // after each add, print the top\n    return 0;\n}\n"),

def ref_reverse_linked_list():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); vals = list(map(int, d[1:1 + n]))
    print(*vals[::-1])

P("reverse-linked-list", "Reverse Linked List", "Easy", "Linked List", 1,
  "<p>Reverse a singly linked list and print its values head-to-tail. The list is given as values in order, so build the nodes yourself, then reverse by <b>relinking pointers</b> — <code>prev</code>, <code>cur</code>, <code>nxt</code>, one pass, O(1) extra space. Reversing the array is not the exercise; the pointer surgery is.</p>",
  "Line 1: n (n >= 0). Line 2: the n node values in head-to-tail order (blank when n is 0).",
  "The reversed values, space-separated (a blank line when n is 0).",
  ref_reverse_linked_list,
  [("5\n1 2 3 4 5\n", True), ("2\n1 2\n", True),
   ("0\n\n", False), ("1\n7\n", False), ("6\n-1 0 4 4 -9 3\n", False)],
  PY_HEAD + "    n = int(data[0])\n    vals = list(map(int, data[1:1+n]))\n    # TODO: build the linked list, then reverse it with prev/cur/nxt pointers\n    # print the values of the reversed list, space-separated\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> vals(n);\n    for (auto& x : vals) cin >> x;\n    // TODO: build nodes, reverse by relinking prev/cur/next, then print\n    return 0;\n}\n"),

def ref_validate_bst():
    import sys
    root = _build_tree(sys.stdin.read().split("\n")[0].split())
    def ok(node, lo, hi):
        if not node: return True
        if not (lo < node.v < hi): return False
        return ok(node.l, lo, node.v) and ok(node.r, node.v, hi)
    print("true" if ok(root, float("-inf"), float("inf")) else "false")

P("validate-bst", "Validate Binary Search Tree", "Medium", "BST / DFS", 1,
  "<p>Decide whether a binary tree is a valid BST: <i>every</i> value in the left subtree is less than the node, and every value in the right subtree is greater — not just the immediate children. That is the classic trap; carry a <code>(lo, hi)</code> range down the recursion (or check that an in-order walk is strictly increasing).</p>",
  "Line 1: level-order tree, space-separated, 'null' for a missing child.",
  "'true' or 'false'.",
  ref_validate_bst,
  [("2 1 3\n", True), ("5 1 4 null null 3 6\n", True),
   ("1\n", False), ("5 4 6 null null 3 7\n", False),
   ("10 5 15 null null 6 20\n", False), ("2 2 2\n", False)],
  "import sys\n\ndef main():\n    tokens = sys.stdin.read().split('\\n')[0].split()\n    # TODO: build the tree, then recurse carrying (lo, hi) bounds\n    # print 'true' / 'false'\n\nmain()\n",
  CPP_HEAD + "    string line; getline(cin, line);\n    // TODO: parse the level-order tokens, then recurse carrying (lo, hi) bounds\n    return 0;\n}\n"),

def ref_kth_smallest_bst():
    import sys
    lines = sys.stdin.read().split("\n")
    root = _build_tree(lines[0].split()); k = int(lines[1])
    st, cur = [], root
    while st or cur:
        while cur:
            st.append(cur); cur = cur.l
        cur = st.pop(); k -= 1
        if k == 0:
            print(cur.v); return
        cur = cur.r

P("kth-smallest-in-bst", "Kth Smallest Element in a BST", "Medium", "BST / In-order", 1,
  "<p>Return the kth smallest value (1-indexed) in a BST. The insight worth owning: an <b>in-order traversal of a BST visits values in sorted order</b>, so you just stop at the kth one. Use an explicit stack (or a generator) so you can stop early instead of materializing the whole sorted list.</p>",
  "Line 1: level-order tree, space-separated, 'null' for a missing child. Line 2: k (1 <= k <= number of nodes).",
  "The kth smallest value.",
  ref_kth_smallest_bst,
  [("3 1 4 null 2\n1\n", True), ("5 3 6 2 4 null null 1\n3\n", True),
   ("1\n1\n", False), ("2 1 3\n3\n", False), ("5 3 6 2 4 null null 1\n6\n", False)],
  "import sys\n\ndef main():\n    lines = sys.stdin.read().split('\\n')\n    tokens = lines[0].split(); k = int(lines[1])\n    # TODO: build the tree; in-order walk with an explicit stack, stop at the kth\n\nmain()\n",
  CPP_HEAD + "    string line; getline(cin, line);\n    long long k; cin >> k;\n    // TODO: parse the level-order tokens; in-order walk, stop at the kth node\n    return 0;\n}\n"),

def ref_implement_trie():
    import sys
    data = sys.stdin.read().split("\n")
    q = int(data[0].strip()); root = {}; out = []
    for i in range(1, q + 1):
        op, w = data[i].split()
        if op == "insert":
            node = root
            for c in w:
                node = node.setdefault(c, {})
            node["$"] = True
        else:
            node = root; ok = True
            for c in w:
                if c not in node:
                    ok = False; break
                node = node[c]
            if op == "search":
                ok = ok and "$" in node
            out.append("true" if ok else "false")
    print("\n".join(out))

P("implement-trie", "Implement Trie (Prefix Tree)", "Medium", "Trie / Design", 1,
  "<p>Build a prefix tree supporting <code>insert w</code>, <code>search w</code> (is <i>w</i> a stored word?) and <code>startsWith p</code> (is any stored word prefixed by <i>p</i>?). Each node holds a child map plus an end-of-word flag — that flag is the whole difference between <code>search</code> and <code>startsWith</code>. Every operation is <b>O(L)</b> in the length of the string, independent of how many words are stored.</p><p>Words are lowercase letters.</p>",
  "Line 1: q. Next q lines: 'insert w', 'search w', or 'startsWith p'.",
  "One line per 'search'/'startsWith': 'true' or 'false'.",
  ref_implement_trie,
  [("6\ninsert apple\nsearch apple\nsearch app\nstartsWith app\ninsert app\nsearch app\n", True),
   ("4\ninsert a\nsearch a\nsearch ab\nstartsWith a\n", True),
   ("5\nsearch x\nstartsWith x\ninsert xyz\nstartsWith xy\nsearch xy\n", False),
   ("7\ninsert car\ninsert card\ninsert care\nsearch car\nsearch ca\nstartsWith ca\nstartsWith cards\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split('\\n')\n    q = int(data[0])\n    # TODO: nested dicts as trie nodes; mark end-of-word so search != startsWith\n\nmain()\n",
  CPP_HEAD + "    int q; cin >> q;\n    // TODO: trie nodes with 26 children + an end-of-word flag\n    // search requires the flag; startsWith does not\n    return 0;\n}\n"),

def ref_add_search_words():
    import sys
    data = sys.stdin.read().split("\n")
    q = int(data[0].strip()); root = {}; out = []
    def find(node, w, i):
        if i == len(w):
            return "$" in node
        c = w[i]
        if c == ".":
            return any(find(ch, w, i + 1) for key, ch in node.items() if key != "$")
        return c in node and find(node[c], w, i + 1)
    for i in range(1, q + 1):
        op, w = data[i].split()
        if op == "addWord":
            node = root
            for c in w:
                node = node.setdefault(c, {})
            node["$"] = True
        else:
            out.append("true" if find(root, w, 0) else "false")
    print("\n".join(out))

P("design-add-search-words", "Design Add and Search Words Data Structure", "Medium", "Trie / Backtracking", 1,
  "<p>Same trie as the previous problem, with one twist that changes the algorithm: a search pattern may contain <code>.</code>, matching any single letter. A literal character still walks one child, but a <code>.</code> forces you to <b>branch into every child and backtrack</b> — the search becomes DFS over the trie rather than a straight walk.</p><p>Words and patterns are lowercase letters (patterns may also contain <code>.</code>).</p>",
  "Line 1: q. Next q lines: 'addWord w' or 'search p'.",
  "One line per 'search': 'true' or 'false'.",
  ref_add_search_words,
  [("7\naddWord bad\naddWord dad\naddWord mad\nsearch pad\nsearch bad\nsearch .ad\nsearch b..\n", True),
   ("4\naddWord a\nsearch .\nsearch a.\nsearch ..\n", True),
   ("5\naddWord abc\nsearch ...\nsearch ....\nsearch a.c\nsearch .b.\n", False),
   ("6\naddWord at\naddWord and\naddWord an\nsearch a.\nsearch a.d\nsearch ...\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split('\\n')\n    q = int(data[0])\n    # TODO: trie + recursive search; on '.', try every child and backtrack\n\nmain()\n",
  CPP_HEAD + "    int q; cin >> q;\n    // TODO: trie + recursive search; on '.', recurse into every child\n    return 0;\n}\n"),

def ref_min_stack():
    import sys
    data = sys.stdin.read().split("\n")
    q = int(data[0].strip()); st, mn, out = [], [], []
    for i in range(1, q + 1):
        parts = data[i].split(); op = parts[0]
        if op == "push":
            x = int(parts[1]); st.append(x)
            mn.append(x if not mn else min(x, mn[-1]))
        elif op == "pop":
            st.pop(); mn.pop()
        elif op == "top":
            out.append(str(st[-1]))
        else:  # getMin
            out.append(str(mn[-1]))
    print("\n".join(out))

P("min-stack", "Min Stack", "Medium", "Stack / Design", 1,
  "<p>A stack that also reports its minimum in <b>O(1)</b>. Scanning on every <code>getMin</code> is O(n); the trick is to store the running minimum <i>alongside</i> each pushed value (a parallel stack, or pairs), so popping restores the previous minimum for free.</p><p>Process each op: <code>push x</code>; <code>pop</code> (no output); <code>top</code> prints the top; <code>getMin</code> prints the minimum. <code>pop</code>, <code>top</code> and <code>getMin</code> are never called on an empty stack.</p>",
  "Line 1: q. Next q lines: 'push x', 'pop', 'top', or 'getMin'.",
  "One line per 'top'/'getMin'.",
  ref_min_stack,
  [("7\npush -2\npush 0\npush -3\ngetMin\npop\ntop\ngetMin\n", True),
   ("4\npush 5\ngetMin\npush 5\ngetMin\n", True),
   ("9\npush 3\npush 1\npush 4\ngetMin\npop\ngetMin\npop\ntop\ngetMin\n", False),
   ("6\npush 0\npush -1\ngetMin\npop\ngetMin\ntop\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split('\\n')\n    q = int(data[0])\n    # TODO: main stack + parallel stack of running minimums\n\nmain()\n",
  CPP_HEAD + "    int q; cin >> q;\n    // TODO: stack of values + parallel stack of running minimums\n    return 0;\n}\n"),

# ----------------------------------------------------------------------------
# Blind 75 — arrays, hashing & bit manipulation (Week 1 / Week 2)
# ----------------------------------------------------------------------------
def ref_contains_duplicate():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); a = list(map(int, d[1:1+n]))
    print("true" if len(set(a)) != n else "false")

P("contains-duplicate", "Contains Duplicate", "Easy", "Arrays / Hashing", 1,
  "<p>Decide whether any value appears at least twice. The whole point is the <b>hash set</b>: trade O(n) memory for O(n) time instead of the O(n log n) sort or the O(n&sup2;) double loop. Add as you scan and stop the moment a value is already present.</p>",
  "Line 1: n. Line 2: n integers.",
  "'true' if any value repeats, else 'false'.",
  ref_contains_duplicate,
  [("4\n1 2 3 1\n", True), ("4\n1 2 3 4\n", True),
   ("10\n1 1 1 3 3 4 3 2 4 2\n", False), ("1\n5\n", False), ("3\n-1 0 -1\n", False)],
  PY_HEAD + "    n = int(data[0])\n    a = list(map(int, data[1:1+n]))\n    # TODO: scan with a set; print 'true' on the first repeat\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> a(n);\n    for (auto& x : a) cin >> x;\n    // TODO: unordered_set; print \"true\" on the first repeat\n    return 0;\n}\n"),

def ref_best_time_stock():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); a = list(map(int, d[1:1+n]))
    best = 0; lo = a[0]
    for x in a[1:]:
        best = max(best, x - lo); lo = min(lo, x)
    print(best)

P("best-time-buy-sell-stock", "Best Time to Buy and Sell Stock", "Easy", "Arrays / Greedy", 2,
  "<p>One buy and one later sell — return the maximum profit, or 0 if no profitable trade exists. The reflex: keep the <b>minimum price seen so far</b> and, at every day, ask what selling today would earn. One pass, O(1) memory; no need to look ahead.</p>",
  "Line 1: n. Line 2: n prices.",
  "The maximum profit (0 if none).",
  ref_best_time_stock,
  [("6\n7 1 5 3 6 4\n", True), ("5\n7 6 4 3 1\n", True),
   ("1\n3\n", False), ("5\n2 4 1 7 0\n", False), ("4\n3 3 3 3\n", False)],
  PY_HEAD + "    n = int(data[0])\n    prices = list(map(int, data[1:1+n]))\n    # TODO: track the running minimum price and the best profit\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> p(n);\n    for (auto& x : p) cin >> x;\n    // TODO: track the running minimum price and the best profit\n    return 0;\n}\n"),

def ref_max_product_subarray():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); a = list(map(int, d[1:1+n]))
    best = hi = lo = a[0]
    for x in a[1:]:
        cands = (x, hi * x, lo * x)
        hi = max(cands); lo = min(cands)
        best = max(best, hi)
    print(best)

P("maximum-product-subarray", "Maximum Product Subarray", "Medium", "DP / Kadane", 2,
  "<p>Return the largest product of a contiguous subarray. Kadane's sum trick breaks here: a negative number flips a big negative into a big positive, so you must carry <b>both</b> the running maximum and the running minimum and swap roles as you go. Zeros reset both.</p>",
  "Line 1: n. Line 2: n integers.",
  "The maximum product.",
  ref_max_product_subarray,
  [("4\n2 3 -2 4\n", True), ("3\n-2 0 -1\n", True),
   ("5\n-2 3 -4 1 2\n", False), ("1\n-5\n", False), ("6\n2 -5 -2 -4 3 0\n", False)],
  PY_HEAD + "    n = int(data[0])\n    a = list(map(int, data[1:1+n]))\n    # TODO: carry running max AND running min (negatives swap them)\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<long long> a(n);\n    for (auto& x : a) cin >> x;\n    // TODO: carry running max AND running min (negatives swap them)\n    return 0;\n}\n"),

def ref_find_min_rotated():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); a = list(map(int, d[1:1+n]))
    lo, hi = 0, n - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] > a[hi]: lo = mid + 1
        else: hi = mid
    print(a[lo])

P("find-minimum-in-rotated-sorted-array", "Find Minimum in Rotated Sorted Array", "Medium", "Binary Search", 2,
  "<p>A sorted array of <b>distinct</b> values was rotated an unknown number of times; find its minimum in O(log n). Compare <code>a[mid]</code> against <code>a[hi]</code>: if it is larger, the rotation point (and the minimum) is strictly to the right; otherwise the minimum is at <code>mid</code> or left of it. That single comparison is the whole problem.</p>",
  "Line 1: n. Line 2: the n rotated values.",
  "The minimum value.",
  ref_find_min_rotated,
  [("5\n3 4 5 1 2\n", True), ("7\n4 5 6 7 0 1 2\n", True),
   ("1\n1\n", False), ("3\n1 2 3\n", False), ("2\n2 1\n", False)],
  PY_HEAD + "    n = int(data[0])\n    a = list(map(int, data[1:1+n]))\n    # TODO: binary search comparing a[mid] with a[hi]\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> a(n);\n    for (auto& x : a) cin >> x;\n    // TODO: binary search comparing a[mid] with a[hi]\n    return 0;\n}\n"),

def ref_container_water():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); h = list(map(int, d[1:1+n]))
    i, j, best = 0, n - 1, 0
    while i < j:
        best = max(best, (j - i) * min(h[i], h[j]))
        if h[i] < h[j]: i += 1
        else: j -= 1
    print(best)

P("container-with-most-water", "Container With Most Water", "Medium", "Two Pointers", 2,
  "<p>Each value is a vertical line; pick two lines so the water they hold — <code>(j - i) * min(h[i], h[j])</code> — is maximal. Start at the two ends and always move the <b>shorter</b> line inward: the width can only shrink, so keeping the shorter side can never help. O(n) instead of O(n&sup2;).</p>",
  "Line 1: n. Line 2: n heights.",
  "The maximum area.",
  ref_container_water,
  [("9\n1 8 6 2 5 4 8 3 7\n", True), ("2\n1 1\n", True),
   ("5\n4 3 2 1 4\n", False), ("3\n1 2 1\n", False), ("6\n1 2 4 3 5 2\n", False)],
  PY_HEAD + "    n = int(data[0])\n    h = list(map(int, data[1:1+n]))\n    # TODO: two pointers at the ends; always move the shorter side inward\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<long long> h(n);\n    for (auto& x : h) cin >> x;\n    // TODO: two pointers at the ends; always move the shorter side inward\n    return 0;\n}\n"),

def ref_valid_anagram():
    import sys
    from collections import Counter
    lines = sys.stdin.read().split("\n")
    s = lines[0].strip(); t = lines[1].strip()
    print("true" if Counter(s) == Counter(t) else "false")

P("valid-anagram", "Valid Anagram", "Easy", "Hashing / Counting", 1,
  "<p>Are two lowercase strings anagrams of each other? Sorting is O(n log n); a <b>count map</b> (or a 26-slot array) is O(n) — increment on the first string, decrement on the second, and every counter must land back at zero. Different lengths are an instant 'false'.</p>",
  "Line 1: s. Line 2: t. Both lowercase letters.",
  "'true' or 'false'.",
  ref_valid_anagram,
  [("anagram\nnagaram\n", True), ("rat\ncar\n", True),
   ("a\nab\n", False), ("aacc\nccac\n", False), ("z\nz\n", False)],
  "import sys\n\ndef main():\n    lines = sys.stdin.read().split('\\n')\n    s = lines[0].strip(); t = lines[1].strip()\n    # TODO: compare character counts (a 26-slot array is enough)\n\nmain()\n",
  CPP_HEAD + "    string s, t; cin >> s >> t;\n    // TODO: 26-slot counts: ++ for s, -- for t, all must end at 0\n    return 0;\n}\n"),

def ref_group_anagrams():
    import sys
    from collections import defaultdict
    d = sys.stdin.read().split()
    n = int(d[0]); words = d[1:1+n]
    g = defaultdict(list)
    for w in words:
        g["".join(sorted(w))].append(w)
    groups = sorted(sorted(v) for v in g.values())
    print("\n".join(" ".join(v) for v in groups))

P("group-anagrams", "Group Anagrams", "Medium", "Hashing", 1,
  "<p>Group words that are anagrams of one another. The move is choosing a <b>canonical key</b> for a hash map — the sorted letters (or a 26-count tuple) — so every word in a group hashes to the same bucket. O(n·k log k) with the sorted key, O(n·k) with the count key.</p><p>To make the answer unique: sort each group alphabetically, then print the groups sorted by their first word.</p>",
  "Line 1: n. Next: n lowercase words (whitespace-separated).",
  "One group per line: its words in alphabetical order, space-separated; groups sorted by first word.",
  ref_group_anagrams,
  [("6\neat tea tan ate nat bat\n", True), ("1\na\n", True),
   ("3\nab ba abc\n", False), ("4\nz z zz zzz\n", False)],
  PY_HEAD + "    n = int(data[0])\n    words = data[1:1+n]\n    # TODO: bucket by a canonical key (sorted letters), then sort for output\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<string> w(n);\n    for (auto& s : w) cin >> s;\n    // TODO: map<string(sorted), vector<string>>, then sort groups for output\n    return 0;\n}\n"),

def ref_longest_consecutive():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); a = list(map(int, d[1:1+n]))
    s = set(a); best = 0
    for x in s:
        if x - 1 in s: continue          # only start counting at a sequence head
        y = x
        while y + 1 in s: y += 1
        best = max(best, y - x + 1)
    print(best)

P("longest-consecutive-sequence", "Longest Consecutive Sequence", "Medium", "Hash Set", 1,
  "<p>Length of the longest run of consecutive integers in an unsorted array — in <b>O(n)</b>, so sorting is off the table. Put everything in a hash set and only start walking upward from a value whose predecessor is absent (a sequence <i>head</i>). Each element is visited at most twice, which is what keeps it linear.</p>",
  "Line 1: n (n >= 0). Line 2: n integers (blank when n is 0).",
  "The length of the longest consecutive run.",
  ref_longest_consecutive,
  [("6\n100 4 200 1 3 2\n", True), ("10\n0 3 7 2 5 8 4 6 0 1\n", True),
   ("0\n\n", False), ("3\n1 1 1\n", False), ("5\n-3 -2 0 -1 5\n", False)],
  PY_HEAD + "    n = int(data[0])\n    a = list(map(int, data[1:1+n]))\n    # TODO: hash set; expand only from values with no predecessor in the set\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> a(n);\n    for (auto& x : a) cin >> x;\n    // TODO: unordered_set; expand only from sequence heads (x-1 absent)\n    return 0;\n}\n"),

def ref_encode_decode_strings():
    import sys
    lines = sys.stdin.read().split("\n")
    n = int(lines[0].strip())
    parts = [lines[1 + i] for i in range(n)]
    enc = "".join(f"{len(p)}#{p}" for p in parts)
    print(enc)
    out, i = [], 0
    while i < len(enc):
        j = enc.index("#", i)
        ln = int(enc[i:j])
        out.append(enc[j+1:j+1+ln])
        i = j + 1 + ln
    print("\n".join(out))

P("encode-and-decode-strings", "Encode and Decode Strings", "Medium", "String / Design", 1,
  "<p>Serialize a list of strings into one string and parse it back. Any delimiter can appear inside the data, so the only robust scheme is a <b>length prefix</b>: write <code>len#string</code> for each part, then decode by reading digits up to the <code>#</code> and slicing exactly that many characters — the payload is never scanned for delimiters.</p><p>Use exactly that format, then print the encoded string followed by the decoded parts (one per line) to prove the round trip. Parts may be empty and may themselves contain <code>#</code> and digits.</p>",
  "Line 1: n. Next n lines: the strings (possibly empty, no spaces).",
  "Line 1: the encoded string. Then n lines: the decoded parts.",
  ref_encode_decode_strings,
  [("3\nlint\ncode\nlove\n", True), ("3\n4#hi\n\n99\n", True),
   ("1\n\n", False), ("2\n#\n##\n", False)],
  "import sys\n\ndef main():\n    lines = sys.stdin.read().split('\\n')\n    n = int(lines[0])\n    parts = [lines[1+i] for i in range(n)]\n    # TODO: encode as ''.join(f'{len(p)}#{p}'), print it, then decode and print parts\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n; cin.ignore();\n    vector<string> parts(n);\n    for (auto& s : parts) getline(cin, s);\n    // TODO: encode as len#payload, print it, then decode and print each part\n    return 0;\n}\n"),

def ref_number_of_1_bits():
    import sys
    d = sys.stdin.read().split()
    q = int(d[0])
    print("\n".join(str(bin(int(x)).count("1")) for x in d[1:1+q]))

P("number-of-1-bits", "Number of 1 Bits", "Easy", "Bit Manipulation", 1,
  "<p>Count the set bits (Hamming weight) of each unsigned 32-bit number. The loop worth knowing is <code>n &amp;= n - 1</code>, which clears the lowest set bit — so it runs once per 1-bit rather than 32 times per number.</p>",
  "Line 1: q. Line 2: q unsigned 32-bit integers.",
  "One count per line, in order.",
  ref_number_of_1_bits,
  [("3\n11 128 4294967293\n", True), ("1\n0\n", True),
   ("4\n1 2 3 4294967295\n", False), ("2\n7 8\n", False)],
  PY_HEAD + "    q = int(data[0])\n    nums = [int(x) for x in data[1:1+q]]\n    # TODO: for each n, count set bits (n &= n - 1 clears the lowest one)\n\nmain()\n",
  CPP_HEAD + "    int q; cin >> q;\n    for (int i = 0; i < q; i++) {\n        unsigned int n; cin >> n;\n        // TODO: count set bits with n &= n - 1\n    }\n    return 0;\n}\n"),

def ref_counting_bits():
    import sys
    n = int(sys.stdin.read().split()[0])
    dp = [0] * (n + 1)
    for i in range(1, n + 1):
        dp[i] = dp[i >> 1] + (i & 1)
    print(*dp)

P("counting-bits", "Counting Bits", "Easy", "DP / Bit Manipulation", 1,
  "<p>Print the number of set bits for every value from 0 to n — in O(n) total, not O(n log n). The recurrence is the lesson: <code>bits[i] = bits[i &gt;&gt; 1] + (i &amp; 1)</code>, because shifting right drops exactly the last bit, which you then add back.</p>",
  "Line 1: n (n >= 0).",
  "n+1 counts for 0..n, space-separated.",
  ref_counting_bits,
  [("2\n", True), ("5\n", True), ("0\n", False), ("16\n", False)],
  PY_HEAD + "    n = int(data[0])\n    # TODO: dp[i] = dp[i >> 1] + (i & 1)\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    // TODO: dp[i] = dp[i >> 1] + (i & 1)\n    return 0;\n}\n"),

def ref_missing_number():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); a = list(map(int, d[1:1+n]))
    print(n * (n + 1) // 2 - sum(a))

P("missing-number", "Missing Number", "Easy", "Math / Bit Manipulation", 1,
  "<p>The array holds n distinct values drawn from <code>0..n</code>; return the one that is missing. Two O(n)-time, O(1)-space answers are worth owning: subtract the sum from <code>n(n+1)/2</code>, or XOR every index together with every value — the pairs cancel and only the missing number survives (XOR never overflows).</p>",
  "Line 1: n. Line 2: the n values.",
  "The missing number.",
  ref_missing_number,
  [("3\n3 0 1\n", True), ("9\n9 6 4 2 3 5 7 0 1\n", True),
   ("1\n0\n", False), ("2\n0 1\n", False), ("5\n0 1 2 3 4\n", False)],
  PY_HEAD + "    n = int(data[0])\n    a = list(map(int, data[1:1+n]))\n    # TODO: sum formula or XOR of indices and values\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> a(n);\n    for (auto& x : a) cin >> x;\n    // TODO: sum formula or XOR of indices and values\n    return 0;\n}\n"),

def ref_reverse_bits():
    import sys
    d = sys.stdin.read().split()
    q = int(d[0]); out = []
    for tok in d[1:1+q]:
        n = int(tok); r = 0
        for _ in range(32):
            r = (r << 1) | (n & 1); n >>= 1
        out.append(str(r))
    print("\n".join(out))

P("reverse-bits", "Reverse Bits", "Easy", "Bit Manipulation", 1,
  "<p>Reverse the bit order of an unsigned <b>32-bit</b> integer and print the result as an unsigned decimal. Shift the answer left, take the input's lowest bit, then shift the input right — exactly 32 times. The trap in Python is forgetting the fixed 32-bit width; in C++ it is using a signed type.</p>",
  "Line 1: q. Line 2: q unsigned 32-bit integers.",
  "One reversed value per line, as an unsigned decimal.",
  ref_reverse_bits,
  [("2\n43261596 4294967293\n", True), ("1\n1\n", True),
   ("3\n0 4294967295 2147483648\n", False), ("1\n8\n", False)],
  PY_HEAD + "    q = int(data[0])\n    nums = [int(x) for x in data[1:1+q]]\n    # TODO: 32 iterations of: r = (r << 1) | (n & 1); n >>= 1\n\nmain()\n",
  CPP_HEAD + "    int q; cin >> q;\n    for (int i = 0; i < q; i++) {\n        unsigned int n; cin >> n;\n        // TODO: build the reversed value over exactly 32 iterations\n    }\n    return 0;\n}\n"),

def ref_sum_of_two_integers():
    import sys
    d = sys.stdin.read().split()
    q = int(d[0]); out = []
    for i in range(q):
        a = int(d[1 + 2*i]); b = int(d[2 + 2*i])
        MASK = 0xFFFFFFFF
        x, y = a & MASK, b & MASK
        while y:
            carry = (x & y) << 1
            x = (x ^ y) & MASK
            y = carry & MASK
        out.append(str(x if x <= 0x7FFFFFFF else ~(x ^ MASK)))
    print("\n".join(out))

P("sum-of-two-integers", "Sum of Two Integers", "Medium", "Bit Manipulation", 1,
  "<p>Add two 32-bit signed integers <b>without <code>+</code> or <code>-</code></b>. XOR gives the sum ignoring carries, AND-then-shift gives the carries; repeat until no carry is left. Negative numbers are two's-complement, so in Python you must mask to 32 bits each round and convert the result back to a signed value at the end.</p>",
  "Line 1: q. Next: q pairs 'a b' (32-bit signed).",
  "One sum per line.",
  ref_sum_of_two_integers,
  [("2\n1 2\n2 3\n", True), ("2\n-1 1\n-2 -3\n", True),
   ("3\n0 0\n-7 3\n2147483647 -1\n", False), ("1\n-2147483648 1\n", False)],
  PY_HEAD + "    q = int(data[0])\n    pairs = [(int(data[1+2*i]), int(data[2+2*i])) for i in range(q)]\n    # TODO: loop carry = (x & y) << 1; x = x ^ y — mask to 32 bits, then re-sign\n\nmain()\n",
  CPP_HEAD + "    int q; cin >> q;\n    for (int i = 0; i < q; i++) {\n        int a, b; cin >> a >> b;\n        // TODO: while (b) { unsigned carry = (unsigned)(a & b) << 1; a ^= b; b = carry; }\n    }\n    return 0;\n}\n"),
# ----------------------------------------------------------------------------
# Blind 75 — linked lists (Week 1)
# ----------------------------------------------------------------------------
def ref_merge_two_sorted_lists():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); a = list(map(int, d[1:1+n]))
    m = int(d[1+n]); b = list(map(int, d[2+n:2+n+m]))
    out, i, j = [], 0, 0
    while i < n and j < m:
        if a[i] <= b[j]: out.append(a[i]); i += 1
        else: out.append(b[j]); j += 1
    out += a[i:] + b[j:]
    print(*out)

P("merge-two-sorted-lists", "Merge Two Sorted Lists", "Easy", "Linked List", 1,
  "<p>Splice two sorted linked lists into one sorted list. Build the nodes and merge by <b>relinking</b>, not by copying values into an array — that pointer walk is the exercise, and a <b>dummy head</b> removes every 'is this the first node?' special case. O(n+m), O(1) extra space.</p>",
  "Line 1: n. Line 2: the n values of list 1, ascending (blank if n is 0). Line 3: m. Line 4: the m values of list 2, ascending (blank if m is 0).",
  "The merged values, space-separated (blank line if both lists are empty).",
  ref_merge_two_sorted_lists,
  [("3\n1 2 4\n3\n1 3 4\n", True), ("0\n\n0\n\n", True),
   ("1\n5\n0\n\n", False), ("3\n-9 -3 0\n2\n-5 7\n", False), ("2\n1 1\n2\n1 1\n", False)],
  PY_HEAD + "    n = int(data[0])\n    a = list(map(int, data[1:1+n]))\n    m = int(data[1+n])\n    b = list(map(int, data[2+n:2+n+m]))\n    # TODO: build both lists, merge with a dummy head, print the result\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> a(n);\n    for (auto& x : a) cin >> x;\n    int m; cin >> m;\n    vector<int> b(m);\n    for (auto& x : b) cin >> x;\n    // TODO: build both lists, merge with a dummy head, print the result\n    return 0;\n}\n"),

def ref_linked_list_cycle():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); pos = int(d[1 + n])
    print("true" if 0 <= pos < n else "false")

P("linked-list-cycle", "Linked List Cycle", "Easy", "Linked List / Two Pointers", 1,
  "<p>Detect whether a linked list has a cycle, using <b>O(1) memory</b> (so no visited set). Floyd's tortoise-and-hare: a slow pointer moves one step, a fast pointer two; if a loop exists the fast one laps the slow one and they meet, otherwise the fast one falls off the end.</p><p>Build the list from the values, then link the tail to index <code>pos</code> (0-based) — or leave it null when <code>pos</code> is -1 — and run the detection on the list you built.</p>",
  "Line 1: n (n >= 0). Line 2: the n values (blank when n is 0). Line 3: pos, the index the tail links back to, or -1.",
  "'true' if the list has a cycle, else 'false'.",
  ref_linked_list_cycle,
  [("4\n3 2 0 -4\n1\n", True), ("2\n1 2\n-1\n", True),
   ("1\n1\n0\n", False), ("0\n\n-1\n", False), ("5\n1 2 3 4 5\n4\n", False)],
  PY_HEAD + "    n = int(data[0])\n    vals = list(map(int, data[1:1+n]))\n    pos = int(data[1+n])\n    # TODO: build the list, link tail -> node[pos] when pos >= 0\n    # then detect the cycle with slow/fast pointers\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> vals(n);\n    for (auto& x : vals) cin >> x;\n    int pos; cin >> pos;\n    // TODO: build the list, close the cycle if pos >= 0, then slow/fast detect\n    return 0;\n}\n"),

def ref_remove_nth_from_end():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); vals = list(map(int, d[1:1+n])); k = int(d[1+n])
    del vals[n - k]
    print(*vals)

P("remove-nth-node-from-end", "Remove Nth Node From End of List", "Medium", "Linked List / Two Pointers", 1,
  "<p>Delete the kth node counted from the end, in <b>one pass</b>. Send a lead pointer k steps ahead, then advance both until it hits the end — the trailing pointer now sits just before the victim. A dummy head is what makes deleting the actual head fall out of the same code.</p><p>Guaranteed <code>1 &lt;= k &lt;= n</code>.</p>",
  "Line 1: n. Line 2: the n values. Line 3: k.",
  "The remaining values, space-separated (blank line if the list becomes empty).",
  ref_remove_nth_from_end,
  [("5\n1 2 3 4 5\n2\n", True), ("1\n1\n1\n", True),
   ("2\n1 2\n2\n", False), ("2\n1 2\n1\n", False), ("6\n7 -1 3 3 9 0\n6\n", False)],
  PY_HEAD + "    n = int(data[0])\n    vals = list(map(int, data[1:1+n]))\n    k = int(data[1+n])\n    # TODO: dummy head; lead pointer k ahead; advance both; unlink the victim\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> vals(n);\n    for (auto& x : vals) cin >> x;\n    int k; cin >> k;\n    // TODO: dummy head; lead pointer k ahead; advance both; unlink the victim\n    return 0;\n}\n"),

def ref_reorder_list():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); v = list(map(int, d[1:1+n]))
    out, i, j = [], 0, n - 1
    while i < j:
        out.append(v[i]); out.append(v[j]); i += 1; j -= 1
    if i == j: out.append(v[i])
    print(*out)

P("reorder-list", "Reorder List", "Medium", "Linked List", 1,
  "<p>Reorder <code>L0 L1 … Ln-1</code> into <code>L0 Ln-1 L1 Ln-2 …</code> without changing any node's value. Three classic steps, each worth knowing on its own: find the middle with slow/fast pointers, <b>reverse the second half</b> in place, then weave the two halves together. O(n) time, O(1) space — indexing into an array is not the exercise.</p>",
  "Line 1: n (n >= 1). Line 2: the n values.",
  "The reordered values, space-separated.",
  ref_reorder_list,
  [("4\n1 2 3 4\n", True), ("5\n1 2 3 4 5\n", True),
   ("1\n9\n", False), ("2\n1 2\n", False), ("6\n1 2 3 4 5 6\n", False)],
  PY_HEAD + "    n = int(data[0])\n    vals = list(map(int, data[1:1+n]))\n    # TODO: build the list; find the middle; reverse the second half; weave\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> vals(n);\n    for (auto& x : vals) cin >> x;\n    // TODO: build the list; find the middle; reverse the second half; weave\n    return 0;\n}\n"),

# ----------------------------------------------------------------------------
# Blind 75 — trees (Week 1)
# ----------------------------------------------------------------------------
def _tree_level_order(root):
    """Level-order token list with trailing 'null's trimmed (LeetCode style)."""
    from collections import deque
    if not root: return []
    out, q = [], deque([root])
    while q:
        node = q.popleft()
        if node is None:
            out.append("null"); continue
        out.append(str(node.v)); q.append(node.l); q.append(node.r)
    while out and out[-1] == "null":
        out.pop()
    return out

def ref_max_depth():
    import sys
    root = _build_tree(sys.stdin.read().split("\n")[0].split())
    def depth(n): return 0 if not n else 1 + max(depth(n.l), depth(n.r))
    print(depth(root))

P("maximum-depth-of-binary-tree", "Maximum Depth of Binary Tree", "Easy", "Tree / DFS", 1,
  "<p>Return the number of nodes on the longest root-to-leaf path. This is the template every other tree recursion is built from: solve the children, combine, add one — <code>depth(node) = 1 + max(depth(left), depth(right))</code>, with the empty tree as the base case.</p>",
  "Line 1: level-order tree, space-separated, 'null' for a missing child (a blank line is the empty tree).",
  "The maximum depth.",
  ref_max_depth,
  [("3 9 20 null null 15 7\n", True), ("1 null 2\n", True),
   ("\n", False), ("1\n", False), ("1 2 3 4 null null 5 6\n", False)],
  "import sys\n\ndef main():\n    tokens = sys.stdin.read().split('\\n')[0].split()\n    # TODO: build the tree; return 1 + max(depth(left), depth(right))\n\nmain()\n",
  CPP_HEAD + "    string line; getline(cin, line);\n    // TODO: parse the level-order tokens; recurse 1 + max(left, right)\n    return 0;\n}\n"),

def ref_same_tree():
    import sys
    lines = sys.stdin.read().split("\n")
    a = _build_tree(lines[0].split()); b = _build_tree(lines[1].split())
    def same(p, q):
        if not p and not q: return True
        if not p or not q or p.v != q.v: return False
        return same(p.l, q.l) and same(p.r, q.r)
    print("true" if same(a, b) else "false")

P("same-tree", "Same Tree", "Easy", "Tree / DFS", 1,
  "<p>Are two binary trees structurally identical <i>and</i> equal node by node? Recurse in lockstep: both empty is true, one empty is false, values differ is false, otherwise compare both pairs of children. Note that structure matters — <code>[1,2]</code> and <code>[1,null,2]</code> are different trees.</p>",
  "Line 1: level-order of tree p. Line 2: level-order of tree q. 'null' for a missing child; a blank line is the empty tree.",
  "'true' or 'false'.",
  ref_same_tree,
  [("1 2 3\n1 2 3\n", True), ("1 2\n1 null 2\n", True),
   ("\n\n", False), ("1 2 1\n1 1 2\n", False), ("5 3 8 1\n5 3 8 1\n", False)],
  "import sys\n\ndef main():\n    lines = sys.stdin.read().split('\\n')\n    p_tokens = lines[0].split(); q_tokens = lines[1].split()\n    # TODO: build both trees; recurse in lockstep comparing value + structure\n\nmain()\n",
  CPP_HEAD + "    string a, b; getline(cin, a); getline(cin, b);\n    // TODO: parse both level-order lines; recurse in lockstep\n    return 0;\n}\n"),

def ref_invert_tree():
    import sys
    root = _build_tree(sys.stdin.read().split("\n")[0].split())
    def inv(n):
        if not n: return None
        n.l, n.r = inv(n.r), inv(n.l)
        return n
    print(" ".join(_tree_level_order(inv(root))))

P("invert-binary-tree", "Invert Binary Tree", "Easy", "Tree / DFS", 1,
  "<p>Mirror the tree: swap every node's children, top to bottom. Two lines of recursion — swap, then recurse into both sides (or push children onto a stack/queue for the iterative version).</p><p>Print the result in the same level-order format, with trailing <code>null</code>s trimmed.</p>",
  "Line 1: level-order tree, space-separated, 'null' for a missing child.",
  "The inverted tree in level-order, 'null' for missing children, trailing nulls trimmed.",
  ref_invert_tree,
  [("4 2 7 1 3 6 9\n", True), ("2 1 3\n", True),
   ("\n", False), ("1 2 null 3\n", False), ("1 null 2 null 3\n", False)],
  "import sys\n\ndef main():\n    tokens = sys.stdin.read().split('\\n')[0].split()\n    # TODO: build the tree, swap children recursively, print level-order\n\nmain()\n",
  CPP_HEAD + "    string line; getline(cin, line);\n    // TODO: parse, swap children recursively, print level-order (trim trailing nulls)\n    return 0;\n}\n"),

def ref_subtree_of_another_tree():
    import sys
    lines = sys.stdin.read().split("\n")
    root = _build_tree(lines[0].split()); sub = _build_tree(lines[1].split())
    def same(p, q):
        if not p and not q: return True
        if not p or not q or p.v != q.v: return False
        return same(p.l, q.l) and same(p.r, q.r)
    def has(n):
        if not n: return sub is None
        return same(n, sub) or has(n.l) or has(n.r)
    print("true" if has(root) else "false")

P("subtree-of-another-tree", "Subtree of Another Tree", "Easy", "Tree / DFS", 1,
  "<p>Does <code>root</code> contain a subtree that is <i>identical</i> to <code>sub</code> — same structure, same values, and taken all the way down to the leaves? At every node, run the same-tree check; that nesting of one recursion inside another is the pattern to recognize. O(n·m) worst case.</p>",
  "Line 1: level-order of root. Line 2: level-order of sub. 'null' for a missing child.",
  "'true' or 'false'.",
  ref_subtree_of_another_tree,
  [("3 4 5 1 2\n4 1 2\n", True), ("3 4 5 1 2 null null null null 0\n4 1 2\n", True),
   ("1 1\n1\n", False), ("1 2 3\n1 2 3\n", False), ("1 2 3\n4\n", False)],
  "import sys\n\ndef main():\n    lines = sys.stdin.read().split('\\n')\n    root_tokens = lines[0].split(); sub_tokens = lines[1].split()\n    # TODO: at every node of root, run an exact same-tree check against sub\n\nmain()\n",
  CPP_HEAD + "    string a, b; getline(cin, a); getline(cin, b);\n    // TODO: at every node of root, run an exact same-tree check against sub\n    return 0;\n}\n"),

def ref_level_order():
    import sys
    from collections import deque
    root = _build_tree(sys.stdin.read().split("\n")[0].split())
    if not root:
        print(); return
    out, q = [], deque([root])
    while q:
        level = []
        for _ in range(len(q)):
            n = q.popleft(); level.append(str(n.v))
            if n.l: q.append(n.l)
            if n.r: q.append(n.r)
        out.append(" ".join(level))
    print("\n".join(out))

P("binary-tree-level-order-traversal", "Binary Tree Level Order Traversal", "Medium", "Tree / BFS", 1,
  "<p>Print the values level by level, one line per level. BFS with a queue gives you the order for free; the trick that separates the levels is to <b>snapshot the queue's size</b> before draining exactly that many nodes — everything left afterwards belongs to the next level.</p>",
  "Line 1: level-order tree, space-separated, 'null' for a missing child (a blank line is the empty tree).",
  "One line per level: that level's values, left to right (a blank line for the empty tree).",
  ref_level_order,
  [("3 9 20 null null 15 7\n", True), ("1\n", True),
   ("\n", False), ("1 2 3 4 5 null 7\n", False), ("1 null 2 null 3\n", False)],
  "import sys\n\ndef main():\n    tokens = sys.stdin.read().split('\\n')[0].split()\n    # TODO: BFS; drain len(queue) nodes per level to keep levels separate\n\nmain()\n",
  CPP_HEAD + "    string line; getline(cin, line);\n    // TODO: BFS; drain queue.size() nodes per level to keep levels separate\n    return 0;\n}\n"),

def ref_max_path_sum():
    import sys
    root = _build_tree(sys.stdin.read().split("\n")[0].split())
    best = [float("-inf")]
    def gain(n):
        if not n: return 0
        l = max(gain(n.l), 0); r = max(gain(n.r), 0)
        best[0] = max(best[0], n.v + l + r)     # path that turns at this node
        return n.v + max(l, r)                  # path that continues upward
    gain(root)
    print(best[0])

P("binary-tree-maximum-path-sum", "Binary Tree Maximum Path Sum", "Hard", "Tree / DFS", 1,
  "<p>A path is any node-to-node route through the tree (it need not touch the root). Return the maximum sum of values along one.</p><p>The idea to internalize: each node <b>returns</b> the best downward path through it (value + the better child, clamped at 0 so a negative branch is dropped) while <b>recording</b> the best path that turns at it (value + both children). Two different quantities — one for the parent, one for the answer.</p>",
  "Line 1: level-order tree, space-separated, 'null' for a missing child (at least one node).",
  "The maximum path sum.",
  ref_max_path_sum,
  [("1 2 3\n", True), ("-10 9 20 null null 15 7\n", True),
   ("-3\n", False), ("2 -1\n", False), ("5 4 8 11 null 13 4 7 2 null null null 1\n", False)],
  "import sys\n\ndef main():\n    tokens = sys.stdin.read().split('\\n')[0].split()\n    # TODO: post-order; return value + max(0, best child), record value + both children\n\nmain()\n",
  CPP_HEAD + "    string line; getline(cin, line);\n    // TODO: post-order; return value + max(0, best child), record value + both\n    return 0;\n}\n"),

def ref_serialize_deserialize():
    import sys
    root = _build_tree(sys.stdin.read().split("\n")[0].split())
    parts = []
    def enc(n):
        if not n: parts.append("#"); return
        parts.append(str(n.v)); enc(n.l); enc(n.r)
    enc(root)
    s = ",".join(parts)
    print(s)
    toks = s.split(","); idx = [0]
    def dec():
        t = toks[idx[0]]; idx[0] += 1
        if t == "#": return None
        node = _TN(int(t)); node.l = dec(); node.r = dec()
        return node
    print(" ".join(_tree_level_order(dec())))

P("serialize-and-deserialize-binary-tree", "Serialize and Deserialize Binary Tree", "Hard", "Tree / Design", 1,
  "<p>Turn a tree into a string and rebuild it exactly. The scheme that makes decoding trivial is <b>pre-order with explicit null markers</b>: every node writes its value, then its left subtree, then its right — and a missing child writes a marker. Reading the tokens back in the same order reconstructs the tree with no extra bookkeeping, because each null tells you precisely where a branch ended.</p><p>Use exactly that format: pre-order, comma-separated, <code>#</code> for null. Print the serialization, then the rebuilt tree in level-order to prove the round trip.</p>",
  "Line 1: level-order tree, space-separated, 'null' for a missing child (a blank line is the empty tree).",
  "Line 1: the pre-order serialization ('#' for null, comma-separated). Line 2: the rebuilt tree in level-order (blank if empty).",
  ref_serialize_deserialize,
  [("1 2 3 null null 4 5\n", True), ("\n", True),
   ("1\n", False), ("1 2 null 3 null 4\n", False), ("-1 0 1\n", False)],
  "import sys\n\ndef main():\n    tokens = sys.stdin.read().split('\\n')[0].split()\n    # TODO: build the tree; pre-order serialize with '#' for null; print it\n    # then parse that string back and print the tree in level-order\n\nmain()\n",
  CPP_HEAD + "    string line; getline(cin, line);\n    // TODO: pre-order serialize with '#' for null, then deserialize and re-print\n    return 0;\n}\n"),

def ref_construct_tree():
    import sys
    lines = sys.stdin.read().split("\n")
    pre = list(map(int, lines[0].split())); ino = list(map(int, lines[1].split()))
    pos = {v: i for i, v in enumerate(ino)}
    it = iter(pre)
    def build(lo, hi):
        if lo > hi: return None
        v = next(it); node = _TN(v); m = pos[v]
        node.l = build(lo, m - 1); node.r = build(m + 1, hi)
        return node
    print(" ".join(_tree_level_order(build(0, len(ino) - 1))))

P("construct-binary-tree-preorder-inorder", "Construct Binary Tree from Preorder and Inorder Traversal", "Medium", "Tree / Divide & Conquer", 1,
  "<p>Rebuild the tree from its pre-order and in-order traversals (values are unique). Pre-order hands you the <b>root</b> first; in-order tells you how many nodes fall on each <b>side</b> of it. Recurse on those two slices — and pre-index the in-order positions in a hash map so each lookup is O(1) instead of a scan, making the whole build O(n).</p>",
  "Line 1: the pre-order values. Line 2: the in-order values (a blank pair of lines is the empty tree).",
  "The tree in level-order, 'null' for missing children, trailing nulls trimmed.",
  ref_construct_tree,
  [("3 9 20 15 7\n9 3 15 20 7\n", True), ("-1\n-1\n", True),
   ("\n\n", False), ("1 2 3\n3 2 1\n", False), ("1 2 4 5 3\n4 2 5 1 3\n", False)],
  "import sys\n\ndef main():\n    lines = sys.stdin.read().split('\\n')\n    pre = list(map(int, lines[0].split()))\n    ino = list(map(int, lines[1].split()))\n    # TODO: index in-order positions in a dict; consume pre-order left to right\n\nmain()\n",
  CPP_HEAD + "    string a, b; getline(cin, a); getline(cin, b);\n    // TODO: index in-order positions in a hash map; consume pre-order in order\n    return 0;\n}\n"),

def ref_lca_bst():
    import sys
    lines = sys.stdin.read().split("\n")
    root = _build_tree(lines[0].split())
    p, q = map(int, lines[1].split())
    node = root
    while node:
        if p < node.v and q < node.v: node = node.l
        elif p > node.v and q > node.v: node = node.r
        else: break
    print(node.v)

P("lowest-common-ancestor-of-bst", "Lowest Common Ancestor of a Binary Search Tree", "Medium", "BST", 1,
  "<p>Find the deepest node that has both p and q as descendants (a node counts as its own descendant). In a general tree this needs a full search — in a <b>BST</b> it is a single walk: if both values are smaller go left, if both are larger go right, and the first node that <i>splits</i> them (or equals one of them) is the answer. O(h) time, O(1) space.</p><p>Both values are present in the tree.</p>",
  "Line 1: level-order BST, space-separated, 'null' for a missing child. Line 2: p q.",
  "The value of the lowest common ancestor.",
  ref_lca_bst,
  [("6 2 8 0 4 7 9 null null 3 5\n2 8\n", True), ("6 2 8 0 4 7 9 null null 3 5\n2 4\n", True),
   ("2 1\n2 1\n", False), ("6 2 8 0 4 7 9 null null 3 5\n3 5\n", False),
   ("6 2 8 0 4 7 9 null null 3 5\n0 5\n", False)],
  "import sys\n\ndef main():\n    lines = sys.stdin.read().split('\\n')\n    tokens = lines[0].split()\n    p, q = map(int, lines[1].split())\n    # TODO: walk down; go left when both < node, right when both > node, else stop\n\nmain()\n",
  CPP_HEAD + "    string line; getline(cin, line);\n    long long p, q; cin >> p >> q;\n    // TODO: walk down; both smaller -> left, both larger -> right, else answer\n    return 0;\n}\n"),
# ----------------------------------------------------------------------------
# Blind 75 — strings & sliding window (Week 2)
# ----------------------------------------------------------------------------
def ref_valid_palindrome():
    import sys
    s = sys.stdin.read().split("\n")[0]
    t = [c.lower() for c in s if c.isalnum()]
    print("true" if t == t[::-1] else "false")

P("valid-palindrome", "Valid Palindrome", "Easy", "Two Pointers", 2,
  "<p>Is the string a palindrome once you ignore case and every non-alphanumeric character? Build the cleaned copy if you like, but the O(1)-space answer is the one interviewers want: <b>two pointers</b> walking inward, each skipping junk characters before comparing.</p>",
  "Line 1: the string s (may contain spaces, punctuation, mixed case; may be empty).",
  "'true' or 'false'.",
  ref_valid_palindrome,
  [("A man, a plan, a canal: Panama\n", True), ("race a car\n", True),
   (" \n", False), ("0P\n", False), ("ab_a\n", False)],
  "import sys\n\ndef main():\n    s = sys.stdin.readline().rstrip('\\n')\n    # TODO: two pointers inward, skipping non-alphanumerics, comparing lowercased\n\nmain()\n",
  CPP_HEAD + "    string s; getline(cin, s);\n    // TODO: two pointers inward, skip non-alphanumerics, compare lowercased\n    return 0;\n}\n"),

def ref_longest_palindromic_substring():
    import sys
    s = sys.stdin.read().split("\n")[0].strip()
    if not s:
        print(); return
    best = (0, 0)
    for c in range(len(s)):
        for lo, hi in ((c, c), (c, c + 1)):
            while lo >= 0 and hi < len(s) and s[lo] == s[hi]:
                lo -= 1; hi += 1
            lo += 1; hi -= 1
            if hi - lo > best[1] - best[0]:
                best = (lo, hi)
    print(s[best[0]:best[1] + 1])

P("longest-palindromic-substring", "Longest Palindromic Substring", "Medium", "Strings / Expand Center", 2,
  "<p>Return the longest palindromic substring (the leftmost one if several tie). Checking every substring is O(n&sup3;); the standard answer is <b>expand around center</b> — walk outward from each of the 2n-1 centers (n single characters plus n-1 gaps, which is how you catch even-length palindromes) for O(n&sup2;) time and O(1) space.</p>",
  "Line 1: the string s (lowercase/uppercase letters or digits).",
  "The longest palindromic substring (leftmost on ties).",
  ref_longest_palindromic_substring,
  [("babad\n", True), ("cbbd\n", True),
   ("a\n", False), ("ac\n", False), ("aaaa\n", False), ("forgeeksskeegfor\n", False)],
  "import sys\n\ndef main():\n    s = sys.stdin.readline().rstrip('\\n')\n    # TODO: expand around each center (i, i) and (i, i+1); keep the longest\n\nmain()\n",
  CPP_HEAD + "    string s; getline(cin, s);\n    // TODO: expand around each center (i,i) and (i,i+1); keep the longest\n    return 0;\n}\n"),

def ref_palindromic_substrings():
    import sys
    s = sys.stdin.read().split("\n")[0].strip()
    cnt = 0
    for c in range(len(s)):
        for lo, hi in ((c, c), (c, c + 1)):
            while lo >= 0 and hi < len(s) and s[lo] == s[hi]:
                cnt += 1; lo -= 1; hi += 1
    print(cnt)

P("palindromic-substrings", "Palindromic Substrings", "Medium", "Strings / Expand Center", 2,
  "<p>Count how many substrings are palindromes (different positions count separately). Same expand-around-center machinery as the previous problem, but instead of tracking the longest you <b>count every successful expansion</b> — each one is a distinct palindromic substring.</p>",
  "Line 1: the string s.",
  "The number of palindromic substrings.",
  ref_palindromic_substrings,
  [("abc\n", True), ("aaa\n", True),
   ("a\n", False), ("abba\n", False), ("aabaa\n", False)],
  "import sys\n\ndef main():\n    s = sys.stdin.readline().rstrip('\\n')\n    # TODO: expand around every center; count each successful expansion\n\nmain()\n",
  CPP_HEAD + "    string s; getline(cin, s);\n    // TODO: expand around every center; count each successful expansion\n    return 0;\n}\n"),

def ref_longest_repeating_replacement():
    import sys
    from collections import defaultdict
    lines = sys.stdin.read().split("\n")
    s = lines[0].strip(); k = int(lines[1])
    cnt = defaultdict(int); best = 0; lo = 0; most = 0
    for hi, c in enumerate(s):
        cnt[c] += 1; most = max(most, cnt[c])
        while (hi - lo + 1) - most > k:
            cnt[s[lo]] -= 1; lo += 1
            most = max(cnt.values())
        best = max(best, hi - lo + 1)
    print(best)

P("longest-repeating-character-replacement", "Longest Repeating Character Replacement", "Medium", "Sliding Window", 2,
  "<p>You may change at most k characters; return the length of the longest substring that can be made of one repeated letter. The window is valid when <code>window_length - count_of_most_frequent_letter &lt;= k</code> — that expression is the entire problem, because the cheapest way to unify a window is to overwrite everything that is not its dominant letter. Grow on the right, shrink on the left while invalid.</p>",
  "Line 1: the string s (uppercase letters). Line 2: k.",
  "The length of the longest achievable repeating substring.",
  ref_longest_repeating_replacement,
  [("ABAB\n2\n", True), ("AABABBA\n1\n", True),
   ("A\n0\n", False), ("ABBB\n0\n", False), ("AAAA\n2\n", False), ("ABCDE\n1\n", False)],
  "import sys\n\ndef main():\n    lines = sys.stdin.read().split('\\n')\n    s = lines[0].strip(); k = int(lines[1])\n    # TODO: sliding window; valid while (len - max_count) <= k\n\nmain()\n",
  CPP_HEAD + "    string s; getline(cin, s);\n    long long k; cin >> k;\n    // TODO: sliding window; valid while (len - maxCount) <= k\n    return 0;\n}\n"),

def ref_minimum_window_substring():
    import sys
    from collections import Counter
    lines = sys.stdin.read().split("\n")
    s = lines[0].strip(); t = lines[1].strip()
    if not t or len(t) > len(s):
        print(); return
    need = Counter(t); missing = len(t); lo = 0; best = (0, 0)
    for hi, c in enumerate(s, 1):
        if need[s[hi-1]] > 0: missing -= 1
        need[s[hi-1]] -= 1
        if missing == 0:
            while need[s[lo]] < 0:
                need[s[lo]] += 1; lo += 1
            if best == (0, 0) or hi - lo < best[1] - best[0]:
                best = (lo, hi)
    print(s[best[0]:best[1]])

P("minimum-window-substring", "Minimum Window Substring", "Hard", "Sliding Window", 2,
  "<p>Find the shortest substring of s that contains every character of t, counting duplicates (leftmost window on ties; print an empty line if none exists).</p><p>This is the sliding window at full strength: expand right until the window is <i>feasible</i>, then contract from the left while it stays feasible. A single <code>missing</code> counter — how many required characters are still unmet — turns the feasibility test into an O(1) check, giving O(n) overall.</p>",
  "Line 1: s. Line 2: t. Both non-empty strings of letters.",
  "The minimum window substring, or a blank line if there is none.",
  ref_minimum_window_substring,
  [("ADOBECODEBANC\nABC\n", True), ("a\naa\n", True),
   ("a\na\n", False), ("ab\nb\n", False), ("aaflslflsldkalskaaa\naaa\n", False)],
  "import sys\n\ndef main():\n    lines = sys.stdin.read().split('\\n')\n    s = lines[0].strip(); t = lines[1].strip()\n    # TODO: counts of t; expand right, contract left while still feasible\n\nmain()\n",
  CPP_HEAD + "    string s, t; getline(cin, s); getline(cin, t);\n    // TODO: counts of t; expand right, contract left while still feasible\n    return 0;\n}\n"),

# ----------------------------------------------------------------------------
# Blind 75 — graphs (Week 2)
# ----------------------------------------------------------------------------
def ref_clone_graph():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); m = int(d[1])
    adj = {i: [] for i in range(1, n + 1)}
    for e in range(m):
        u = int(d[2 + 2*e]); v = int(d[3 + 2*e])
        adj[u].append(v); adj[v].append(u)
    # deep copy via DFS
    copies = {}
    def dfs(u):
        if u in copies: return copies[u]
        copies[u] = {"val": u, "nb": []}
        for v in adj[u]:
            copies[u]["nb"].append(dfs(v))
        return copies[u]
    for u in range(1, n + 1):
        dfs(u)
    for u in range(1, n + 1):
        nbs = sorted(c["val"] for c in copies[u]["nb"])
        print(u, *nbs) if nbs else print(u)

P("clone-graph", "Clone Graph", "Medium", "Graph / DFS", 2,
  "<p>Deep-copy a connected undirected graph — every node and every edge, sharing nothing with the original. The whole difficulty is cycles: without memoization the recursion never ends. Keep a <b>map from original node to its copy</b> and create a node's copy <i>before</i> recursing into its neighbours, so a cycle finds the copy already there.</p><p>Nodes are labelled 1..n. Build the graph, clone it, then print the <i>clone's</i> adjacency list.</p>",
  "Line 1: n m. Next m lines: 'u v', an undirected edge.",
  "n lines: node label followed by its neighbours in ascending order.",
  ref_clone_graph,
  [("4 4\n1 2\n2 3\n3 4\n4 1\n", True), ("1 0\n", True),
   ("2 1\n1 2\n", False), ("3 3\n1 2\n2 3\n1 3\n", False)],
  PY_HEAD + "    n = int(data[0]); m = int(data[1])\n    edges = [(int(data[2+2*i]), int(data[3+2*i])) for i in range(m)]\n    # TODO: build the graph, DFS with an old->new map, print the clone's adjacency\n\nmain()\n",
  CPP_HEAD + "    int n, m; cin >> n >> m;\n    vector<vector<int>> adj(n + 1);\n    for (int i = 0; i < m; i++) { int u, v; cin >> u >> v; adj[u].push_back(v); adj[v].push_back(u); }\n    // TODO: DFS with an old->new map, then print the clone's adjacency\n    return 0;\n}\n"),

def ref_connected_components():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); m = int(d[1])
    par = list(range(n))
    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    comps = n
    for e in range(m):
        u = find(int(d[2 + 2*e])); v = find(int(d[3 + 2*e]))
        if u != v:
            par[u] = v; comps -= 1
    print(comps)

P("number-of-connected-components", "Number of Connected Components in an Undirected Graph", "Medium", "Union-Find / DFS", 2,
  "<p>Count the connected components of an undirected graph on nodes <code>0..n-1</code>. Two standard answers: DFS/BFS from every unvisited node (count the launches), or <b>union-find</b> — start with n components and decrement each time a union actually merges two different roots. Union-find is the one that generalizes to streaming edges.</p>",
  "Line 1: n m. Next m lines: 'u v' (0-based, undirected).",
  "The number of connected components.",
  ref_connected_components,
  [("5 3\n0 1\n1 2\n3 4\n", True), ("5 4\n0 1\n1 2\n2 3\n3 4\n", True),
   ("1 0\n", False), ("4 0\n", False), ("4 4\n0 1\n1 0\n2 3\n3 2\n", False)],
  PY_HEAD + "    n = int(data[0]); m = int(data[1])\n    edges = [(int(data[2+2*i]), int(data[3+2*i])) for i in range(m)]\n    # TODO: union-find (or DFS from each unvisited node) and count components\n\nmain()\n",
  CPP_HEAD + "    int n, m; cin >> n >> m;\n    vector<int> par(n);\n    iota(par.begin(), par.end(), 0);\n    // TODO: union each edge; count how many merges actually happened\n    return 0;\n}\n"),

def ref_alien_dictionary():
    import sys, heapq
    from collections import defaultdict
    d = sys.stdin.read().split()
    n = int(d[0]); words = d[1:1+n]
    letters = set("".join(words))
    adj = defaultdict(set); indeg = {c: 0 for c in letters}
    for a, b in zip(words, words[1:]):
        for x, y in zip(a, b):
            if x != y:
                if y not in adj[x]:
                    adj[x].add(y); indeg[y] += 1
                break
        else:
            if len(a) > len(b):
                print(); return                 # prefix after its extension: invalid
    h = [c for c in letters if indeg[c] == 0]
    heapq.heapify(h); out = []
    while h:
        c = heapq.heappop(h); out.append(c)
        for nb in sorted(adj[c]):
            indeg[nb] -= 1
            if indeg[nb] == 0: heapq.heappush(h, nb)
    print("".join(out) if len(out) == len(letters) else "")

P("alien-dictionary", "Alien Dictionary", "Hard", "Graph / Topological Sort", 2,
  "<p>Given words sorted by an unknown alphabet, recover that alphabet. Each adjacent pair of words yields exactly <b>one</b> ordering edge — from the first position where they differ — and nothing after it, which is the detail most people get wrong. Then it is a <b>topological sort</b>; a cycle (or a word that precedes its own prefix) means no valid order exists.</p><p>Several orders can be valid, so print the <b>lexicographically smallest</b> one: run Kahn's algorithm with a min-heap of the currently available letters. Print a blank line if the input is inconsistent.</p>",
  "Line 1: n. Next: n lowercase words (whitespace-separated), sorted in the alien order.",
  "The lexicographically smallest valid alphabet as one string, or a blank line if impossible.",
  ref_alien_dictionary,
  [("5\nwrt wrf er ett rftt\n", True), ("2\nabc ab\n", True),
   ("3\nz x z\n", False), ("2\nz x\n", False), ("4\nba bc ac ab\n", False)],
  PY_HEAD + "    n = int(data[0])\n    words = data[1:1+n]\n    # TODO: one edge per adjacent pair (first differing char); Kahn's with a min-heap\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<string> w(n);\n    for (auto& s : w) cin >> s;\n    // TODO: one edge per adjacent pair (first differing char); Kahn's with a min-heap\n    return 0;\n}\n"),

def ref_word_search():
    import sys
    lines = sys.stdin.read().split("\n")
    rows, cols = map(int, lines[0].split())
    g = [lines[1 + i].strip() for i in range(rows)]
    word = lines[1 + rows].strip()
    def dfs(r, c, k, seen):
        if k == len(word): return True
        if not (0 <= r < rows and 0 <= c < cols) or (r, c) in seen: return False
        if g[r][c] != word[k]: return False
        seen.add((r, c))
        ok = any(dfs(r + dr, c + dc, k + 1, seen) for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)))
        seen.discard((r, c))
        return ok
    found = any(dfs(r, c, 0, set()) for r in range(rows) for c in range(cols))
    print("true" if found else "false")

P("word-search", "Word Search", "Medium", "Backtracking / Grid", 2,
  "<p>Does the word exist as a path of adjacent cells (4-directionally), never reusing a cell? This is <b>backtracking on a grid</b>: mark the cell as used, recurse into the four neighbours, then <i>unmark it on the way out</i> — that undo step is what lets a later path reuse the cell, and forgetting it is the classic bug.</p>",
  "Line 1: rows cols. Next rows lines: a string of cols letters. Last line: the word.",
  "'true' or 'false'.",
  ref_word_search,
  [("3 4\nABCE\nSFCS\nADEE\nABCCED\n", True), ("3 4\nABCE\nSFCS\nADEE\nABCB\n", True),
   ("1 1\nA\nA\n", False), ("2 2\nAB\nCD\nACDB\n", False), ("3 3\nAAA\nAAA\nAAA\nAAAAAAAAA\n", False)],
  "import sys\n\ndef main():\n    lines = sys.stdin.read().split('\\n')\n    rows, cols = map(int, lines[0].split())\n    g = [lines[1+i].strip() for i in range(rows)]\n    word = lines[1+rows].strip()\n    # TODO: DFS from every cell; mark visited, recurse, then UNMARK\n\nmain()\n",
  CPP_HEAD + "    int rows, cols; cin >> rows >> cols;\n    vector<string> g(rows);\n    for (auto& s : g) cin >> s;\n    string word; cin >> word;\n    // TODO: DFS from every cell; mark visited, recurse, then unmark\n    return 0;\n}\n"),

def ref_word_search_ii():
    import sys
    lines = sys.stdin.read().split("\n")
    rows, cols = map(int, lines[0].split())
    g = [lines[1 + i].strip() for i in range(rows)]
    k = int(lines[1 + rows])
    words = lines[2 + rows].split()
    trie = {}
    for w in words:
        node = trie
        for ch in w:
            node = node.setdefault(ch, {})
        node["$"] = w
    found = set()
    def dfs(r, c, node):
        ch = g[r][c]
        if ch not in node: return
        nxt = node[ch]
        if "$" in nxt: found.add(nxt["$"])
        g[r] = g[r][:c] + "#" + g[r][c+1:]
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and g[nr][nc] != "#":
                dfs(nr, nc, nxt)
        g[r] = g[r][:c] + ch + g[r][c+1:]
    for r in range(rows):
        for c in range(cols):
            dfs(r, c, trie)
    print(" ".join(sorted(found)))

P("word-search-ii", "Word Search II", "Hard", "Trie / Backtracking", 1,
  "<p>Find every word from a dictionary that appears in the grid as a path of adjacent, non-reused cells. Running Word Search once per word re-walks the same prefixes over and over; instead build a <b>trie of the dictionary</b> and DFS the grid <i>once</i>, carrying a trie node alongside the position. A cell whose letter has no child in the trie prunes the entire branch — that pruning is the whole reason this scales.</p><p>Print the matched words in alphabetical order (a blank line if none).</p>",
  "Line 1: rows cols. Next rows lines: a string of cols lowercase letters. Then a line with k, then a line with the k words.",
  "The matched words in alphabetical order, space-separated (blank line if none).",
  ref_word_search_ii,
  [("4 4\noaan\netae\nihkr\niflv\n4\noath pea eat rain\n", True),
   ("2 2\nab\ncd\n1\nabcd\n", True),
   ("1 3\nabc\n3\na ab abc\n", False), ("2 2\naa\naa\n2\naaaa aaaaa\n", False)],
  "import sys\n\ndef main():\n    lines = sys.stdin.read().split('\\n')\n    rows, cols = map(int, lines[0].split())\n    g = [lines[1+i].strip() for i in range(rows)]\n    words = lines[2+rows].split()\n    # TODO: build a trie of the words; one DFS over the grid carrying a trie node\n\nmain()\n",
  CPP_HEAD + "    int rows, cols; cin >> rows >> cols;\n    vector<string> g(rows);\n    for (auto& s : g) cin >> s;\n    int k; cin >> k;\n    vector<string> words(k);\n    for (auto& s : words) cin >> s;\n    // TODO: build a trie of the words; one DFS over the grid carrying a trie node\n    return 0;\n}\n"),

# ----------------------------------------------------------------------------
# Blind 75 — intervals (Week 2)
# ----------------------------------------------------------------------------
def ref_insert_interval():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0])
    iv = [(int(d[1 + 2*i]), int(d[2 + 2*i])) for i in range(n)]
    ns, ne = int(d[1 + 2*n]), int(d[2 + 2*n])
    out, i = [], 0
    while i < n and iv[i][1] < ns:
        out.append(iv[i]); i += 1
    while i < n and iv[i][0] <= ne:
        ns = min(ns, iv[i][0]); ne = max(ne, iv[i][1]); i += 1
    out.append((ns, ne))
    out.extend(iv[i:])
    print("\n".join(f"{a} {b}" for a, b in out))

P("insert-interval", "Insert Interval", "Medium", "Intervals", 2,
  "<p>Insert a new interval into a list that is already sorted and non-overlapping, merging where needed. Because the input is sorted you never need to re-sort: sweep once in three phases — everything ending before the new interval, everything <b>overlapping</b> it (absorb into a growing min-start/max-end), then the rest. O(n).</p>",
  "Line 1: n. Next n lines: 'start end', sorted and non-overlapping. Last line: the new interval 'start end'.",
  "The resulting intervals, one 'start end' per line, in order.",
  ref_insert_interval,
  [("2\n1 3\n6 9\n2 5\n", True), ("5\n1 2\n3 5\n6 7\n8 10\n12 16\n4 8\n", True),
   ("0\n5 7\n", False), ("1\n1 5\n2 3\n", False), ("2\n1 5\n6 8\n0 0\n", False)],
  PY_HEAD + "    n = int(data[0])\n    iv = [(int(data[1+2*i]), int(data[2+2*i])) for i in range(n)]\n    ns, ne = int(data[1+2*n]), int(data[2+2*n])\n    # TODO: copy the ones ending before it, absorb overlaps, then copy the rest\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<pair<long long,long long>> iv(n);\n    for (auto& p : iv) cin >> p.first >> p.second;\n    long long ns, ne; cin >> ns >> ne;\n    // TODO: copy the ones ending before it, absorb overlaps, then copy the rest\n    return 0;\n}\n"),

def ref_non_overlapping_intervals():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0])
    iv = sorted((int(d[1 + 2*i]), int(d[2 + 2*i])) for i in range(n))
    iv.sort(key=lambda p: p[1])
    end = float("-inf"); kept = 0
    for a, b in iv:
        if a >= end:
            kept += 1; end = b
    print(n - kept)

P("non-overlapping-intervals", "Non-overlapping Intervals", "Medium", "Intervals / Greedy", 2,
  "<p>Remove the fewest intervals so that none overlap. Equivalently: <i>keep</i> as many as possible — the classic activity-selection greedy. Sort by <b>end</b> time and keep every interval that starts at or after the last kept end; finishing earliest always leaves the most room for what follows. Sorting by start instead is the common wrong turn.</p>",
  "Line 1: n. Next n lines: 'start end'.",
  "The minimum number of intervals to remove.",
  ref_non_overlapping_intervals,
  [("4\n1 2\n2 3\n3 4\n1 3\n", True), ("3\n1 2\n1 2\n1 2\n", True),
   ("0\n", False), ("2\n1 2\n2 3\n", False), ("5\n1 100\n11 22\n1 11\n2 12\n30 40\n", False)],
  PY_HEAD + "    n = int(data[0])\n    iv = [(int(data[1+2*i]), int(data[2+2*i])) for i in range(n)]\n    # TODO: sort by END; keep every interval starting at/after the last kept end\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<pair<long long,long long>> iv(n);\n    for (auto& p : iv) cin >> p.first >> p.second;\n    // TODO: sort by end; greedily keep compatible intervals; answer = n - kept\n    return 0;\n}\n"),

def ref_meeting_rooms():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0])
    iv = sorted((int(d[1 + 2*i]), int(d[2 + 2*i])) for i in range(n))
    ok = all(iv[i][1] <= iv[i+1][0] for i in range(n - 1))
    print("true" if ok else "false")

P("meeting-rooms", "Meeting Rooms", "Easy", "Intervals / Sorting", 2,
  "<p>Can one person attend every meeting? <b>Sort by start time</b> and check each meeting begins no earlier than the previous one ends — a single adjacent-pair scan after sorting. Touching endpoints (<code>[1,5]</code> then <code>[5,8]</code>) do not conflict; that boundary case is the whole test.</p>",
  "Line 1: n (n >= 0). Next n lines: 'start end'.",
  "'true' if all meetings can be attended, else 'false'.",
  ref_meeting_rooms,
  [("3\n0 30\n5 10\n15 20\n", True), ("2\n7 10\n2 4\n", True),
   ("0\n", False), ("2\n1 5\n5 8\n", False), ("3\n5 8\n1 5\n8 9\n", False)],
  PY_HEAD + "    n = int(data[0])\n    iv = [(int(data[1+2*i]), int(data[2+2*i])) for i in range(n)]\n    # TODO: sort by start; conflict iff a meeting starts before the previous ends\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<pair<long long,long long>> iv(n);\n    for (auto& p : iv) cin >> p.first >> p.second;\n    // TODO: sort by start; conflict iff iv[i].second > iv[i+1].first\n    return 0;\n}\n"),
# ----------------------------------------------------------------------------
# Blind 75 — dynamic programming (Week 2)
# ----------------------------------------------------------------------------
def ref_climbing_stairs():
    import sys
    n = int(sys.stdin.read().split()[0])
    a, b = 1, 1
    for _ in range(n - 1):
        a, b = b, a + b
    print(b)

P("climbing-stairs", "Climbing Stairs", "Easy", "DP", 2,
  "<p>You climb 1 or 2 steps at a time; how many distinct ways reach step n? The last move came from step <code>n-1</code> or <code>n-2</code>, so <code>ways(n) = ways(n-1) + ways(n-2)</code> — Fibonacci. This is the smallest complete example of a DP: state, transition, base cases, and an O(1)-space rolling pair.</p>",
  "Line 1: n (n >= 1).",
  "The number of distinct ways.",
  ref_climbing_stairs,
  [("2\n", True), ("3\n", True), ("1\n", False), ("10\n", False), ("40\n", False)],
  PY_HEAD + "    n = int(data[0])\n    # TODO: rolling pair; ways(n) = ways(n-1) + ways(n-2)\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    // TODO: rolling pair; ways(n) = ways(n-1) + ways(n-2)\n    return 0;\n}\n"),

def ref_house_robber():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); a = list(map(int, d[1:1+n]))
    take, skip = 0, 0
    for x in a:
        take, skip = skip + x, max(skip, take)
    print(max(take, skip))

P("house-robber", "House Robber", "Medium", "DP", 2,
  "<p>Maximize the loot from a row of houses, never robbing two adjacent ones. At each house the choice is binary — <b>rob it</b> (add its value to the best total that ended two houses back) or <b>skip it</b> (carry the best so far). Two rolling variables, O(n) time, O(1) space.</p>",
  "Line 1: n (n >= 1). Line 2: n non-negative values.",
  "The maximum amount that can be robbed.",
  ref_house_robber,
  [("4\n1 2 3 1\n", True), ("5\n2 7 9 3 1\n", True),
   ("1\n5\n", False), ("2\n2 1\n", False), ("6\n2 1 1 2 0 9\n", False)],
  PY_HEAD + "    n = int(data[0])\n    a = list(map(int, data[1:1+n]))\n    # TODO: rolling take/skip pair\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<long long> a(n);\n    for (auto& x : a) cin >> x;\n    // TODO: rolling take/skip pair\n    return 0;\n}\n"),

def ref_house_robber_ii():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); a = list(map(int, d[1:1+n]))
    def line(v):
        take, skip = 0, 0
        for x in v:
            take, skip = skip + x, max(skip, take)
        return max(take, skip)
    print(a[0] if n == 1 else max(line(a[1:]), line(a[:-1])))

P("house-robber-ii", "House Robber II", "Medium", "DP", 2,
  "<p>Same rule, but the houses form a <b>circle</b>, so the first and last are adjacent. The trick is to reduce the new problem to the old one instead of inventing a circular DP: the optimal plan either skips the first house or skips the last, so run the linear House Robber on <code>a[1:]</code> and on <code>a[:-1]</code> and take the better. Watch the single-house case.</p>",
  "Line 1: n (n >= 1). Line 2: n non-negative values.",
  "The maximum amount that can be robbed.",
  ref_house_robber_ii,
  [("3\n2 3 2\n", True), ("4\n1 2 3 1\n", True),
   ("1\n7\n", False), ("2\n5 1\n", False), ("5\n1 2 1 1 5\n", False)],
  PY_HEAD + "    n = int(data[0])\n    a = list(map(int, data[1:1+n]))\n    # TODO: max(linear_rob(a[1:]), linear_rob(a[:-1])); handle n == 1\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<long long> a(n);\n    for (auto& x : a) cin >> x;\n    // TODO: max(linearRob(skip first), linearRob(skip last)); handle n == 1\n    return 0;\n}\n"),

def ref_decode_ways():
    import sys
    s = sys.stdin.read().split("\n")[0].strip()
    if not s or s[0] == "0":
        print(0); return
    prev2, prev1 = 1, 1
    for i in range(1, len(s)):
        cur = 0
        if s[i] != "0": cur += prev1
        if 10 <= int(s[i-1:i+1]) <= 26: cur += prev2
        prev2, prev1 = prev1, cur
        if cur == 0: break
    print(prev1)

P("decode-ways", "Decode Ways", "Medium", "DP", 2,
  "<p>Letters map to numbers as A=1 … Z=26; count how many ways a digit string decodes. Same shape as Climbing Stairs — <code>ways(i) = ways(i-1)</code> if the single digit is valid, plus <code>ways(i-2)</code> if the two-digit pair lands in 10..26 — but the traps are all in the zeros: a lone <code>'0'</code> decodes to nothing, and a leading <code>'0'</code> kills the whole string.</p>",
  "Line 1: the digit string s.",
  "The number of decodings (0 if none).",
  ref_decode_ways,
  [("12\n", True), ("226\n", True),
   ("06\n", False), ("10\n", False), ("100\n", False), ("11106\n", False), ("2101\n", False)],
  "import sys\n\ndef main():\n    s = sys.stdin.readline().strip()\n    # TODO: dp over positions; single digit (not '0') + valid pair in 10..26\n\nmain()\n",
  CPP_HEAD + "    string s; cin >> s;\n    // TODO: dp over positions; single digit (not '0') + valid pair in 10..26\n    return 0;\n}\n"),

def ref_unique_paths():
    import sys
    d = sys.stdin.read().split()
    m, n = int(d[0]), int(d[1])
    row = [1] * n
    for _ in range(m - 1):
        for j in range(1, n):
            row[j] += row[j-1]
    print(row[-1])

P("unique-paths", "Unique Paths", "Medium", "DP / Combinatorics", 2,
  "<p>Count the paths from the top-left to the bottom-right of an m×n grid moving only right or down. Every cell is reached from above or from the left, so <code>dp[i][j] = dp[i-1][j] + dp[i][j-1]</code> — and because the DP only ever reads the previous row you can collapse it to <b>one rolling row</b>, O(n) space. (Closed form: C(m+n-2, m-1).)</p>",
  "Line 1: m n.",
  "The number of unique paths.",
  ref_unique_paths,
  [("3 7\n", True), ("3 2\n", True), ("1 1\n", False), ("1 10\n", False), ("10 10\n", False)],
  PY_HEAD + "    m = int(data[0]); n = int(data[1])\n    # TODO: one rolling row of counts; row[j] += row[j-1]\n\nmain()\n",
  CPP_HEAD + "    int m, n; cin >> m >> n;\n    // TODO: one rolling row of counts; row[j] += row[j-1]\n    return 0;\n}\n"),

def ref_lis():
    import sys, bisect
    d = sys.stdin.read().split()
    n = int(d[0]); a = list(map(int, d[1:1+n]))
    tails = []
    for x in a:
        i = bisect.bisect_left(tails, x)
        if i == len(tails): tails.append(x)
        else: tails[i] = x
    print(len(tails))

P("longest-increasing-subsequence", "Longest Increasing Subsequence", "Medium", "DP / Binary Search", 2,
  "<p>Length of the longest strictly increasing subsequence (elements need not be adjacent). The O(n&sup2;) DP — for each i, the best over all smaller earlier values — is the answer you should be able to write instantly. The upgrade worth knowing is O(n log n): keep <code>tails[k]</code> = the smallest possible tail of an increasing subsequence of length k+1, and binary-search each new value into it. <code>tails</code> is not a real subsequence, but its <i>length</i> is the answer.</p>",
  "Line 1: n (n >= 1). Line 2: n integers.",
  "The length of the longest strictly increasing subsequence.",
  ref_lis,
  [("8\n10 9 2 5 3 7 101 18\n", True), ("6\n0 1 0 3 2 3\n", True),
   ("1\n1\n", False), ("7\n7 7 7 7 7 7 7\n", False), ("5\n5 4 3 2 1\n", False)],
  PY_HEAD + "    n = int(data[0])\n    a = list(map(int, data[1:1+n]))\n    # TODO: patience/tails array + bisect_left, or the O(n^2) dp\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> a(n);\n    for (auto& x : a) cin >> x;\n    // TODO: tails vector + lower_bound, or the O(n^2) dp\n    return 0;\n}\n"),

def ref_lcs():
    import sys
    lines = sys.stdin.read().split("\n")
    a = lines[0].strip(); b = lines[1].strip()
    prev = [0] * (len(b) + 1)
    for i in range(1, len(a) + 1):
        cur = [0] * (len(b) + 1)
        for j in range(1, len(b) + 1):
            cur[j] = prev[j-1] + 1 if a[i-1] == b[j-1] else max(prev[j], cur[j-1])
        prev = cur
    print(prev[-1])

P("longest-common-subsequence", "Longest Common Subsequence", "Medium", "DP (2D)", 2,
  "<p>Length of the longest subsequence common to two strings. The canonical <b>2D grid DP</b>: matching characters extend the diagonal (<code>dp[i-1][j-1] + 1</code>), mismatching ones take the better of dropping a character from either string. Fill row by row; only the previous row is ever read, so O(min(n,m)) space is available if you want it.</p>",
  "Line 1: the first string. Line 2: the second string.",
  "The length of the longest common subsequence.",
  ref_lcs,
  [("abcde\nace\n", True), ("abc\ndef\n", True),
   ("abc\nabc\n", False), ("bsbininm\njmjkbkjkv\n", False), ("a\na\n", False)],
  "import sys\n\ndef main():\n    lines = sys.stdin.read().split('\\n')\n    a = lines[0].strip(); b = lines[1].strip()\n    # TODO: 2D dp; match -> diagonal + 1, else max(up, left)\n\nmain()\n",
  CPP_HEAD + "    string a, b; cin >> a >> b;\n    // TODO: 2D dp; match -> diagonal + 1, else max(up, left)\n    return 0;\n}\n"),

def ref_word_break():
    import sys
    lines = sys.stdin.read().split("\n")
    s = lines[0].strip(); words = set(lines[2].split())
    dp = [False] * (len(s) + 1); dp[0] = True
    for i in range(1, len(s) + 1):
        for j in range(i):
            if dp[j] and s[j:i] in words:
                dp[i] = True; break
    print("true" if dp[len(s)] else "false")

P("word-break", "Word Break", "Medium", "DP", 2,
  "<p>Can the string be cut into a sequence of dictionary words (each reusable)? Greedy fails — the longest match first can strand the rest — so make <code>dp[i]</code> mean 'the first i characters are breakable' and try every split point j: <code>dp[j]</code> true <i>and</i> <code>s[j:i]</code> in the dictionary. Store the dictionary in a <b>hash set</b> for O(1) lookups.</p>",
  "Line 1: s. Line 2: k. Line 3: the k dictionary words, space-separated.",
  "'true' or 'false'.",
  ref_word_break,
  [("leetcode\n2\nleet code\n", True), ("catsandog\n5\ncats dog sand and cat\n", True),
   ("applepenapple\n2\napple pen\n", False), ("a\n1\na\n", False),
   ("aaaaaaab\n2\na aa\n", False)],
  "import sys\n\ndef main():\n    lines = sys.stdin.read().split('\\n')\n    s = lines[0].strip()\n    words = set(lines[2].split())\n    # TODO: dp[i] = any(dp[j] and s[j:i] in words)\n\nmain()\n",
  CPP_HEAD + "    string s; cin >> s;\n    int k; cin >> k;\n    unordered_set<string> dict;\n    for (int i = 0; i < k; i++) { string w; cin >> w; dict.insert(w); }\n    // TODO: dp[i] = any(dp[j] && s.substr(j, i-j) in dict)\n    return 0;\n}\n"),

def ref_combination_sum_iv():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0]); nums = list(map(int, d[1:1+n])); target = int(d[1+n])
    dp = [0] * (target + 1); dp[0] = 1
    for t in range(1, target + 1):
        dp[t] = sum(dp[t - x] for x in nums if x <= t)
    print(dp[target])

P("combination-sum-iv", "Combination Sum IV", "Medium", "DP", 2,
  "<p>Count the ways to reach the target by adding numbers from the list, where <b>order matters</b> ([1,2] and [2,1] are two ways) and numbers may repeat. That single word decides the loop order: put the <i>target</i> in the outer loop and the numbers inside (permutations). Swapping the loops counts each multiset once instead — which is the Coin Change II answer, and the mistake to avoid here.</p>",
  "Line 1: n. Line 2: the n distinct positive numbers. Line 3: target.",
  "The number of combinations that sum to the target.",
  ref_combination_sum_iv,
  [("3\n1 2 3\n4\n", True), ("1\n9\n3\n", True),
   ("2\n1 2\n1\n", False), ("3\n4 2 1\n32\n", False), ("2\n2 3\n0\n", False)],
  PY_HEAD + "    n = int(data[0])\n    nums = list(map(int, data[1:1+n]))\n    target = int(data[1+n])\n    # TODO: dp[t] = sum(dp[t-x]); target in the OUTER loop (order matters)\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<long long> nums(n);\n    for (auto& x : nums) cin >> x;\n    long long target; cin >> target;\n    // TODO: dp[t] = sum(dp[t-x]); target in the outer loop (order matters)\n    return 0;\n}\n"),
# ----------------------------------------------------------------------------
# Topic-week problems (replacing the Blind 75 entries that moved to weeks 1-2)
# ----------------------------------------------------------------------------
def ref_pow_x_n():
    import sys
    d = sys.stdin.read().split()
    x = float(d[0]); n = int(d[1])
    neg = n < 0; n = abs(n); r = 1.0
    while n:
        if n & 1: r *= x
        x *= x; n >>= 1
    print(f"{(1.0 / r) if neg else r:.6f}")

P("pow-x-n", "Pow(x, n)", "Medium", "Math / Divide & Conquer", 4,
  "<p>Compute <code>x^n</code> for a real x and a signed integer n. Multiplying n times is O(n); <b>fast (binary) exponentiation</b> squares the base while halving the exponent, giving O(log n) — the same trick that powers matrix exponentiation and rotation composition. A negative exponent inverts the result at the end.</p><p>Print the answer with 6 decimals.</p>",
  "Line 1: x n (x is a real number, n a signed integer).",
  "x^n, printed with 6 decimals.",
  ref_pow_x_n,
  [("2.0 10\n", True), ("2.0 -2\n", True),
   ("2.1 3\n", False), ("1.0 1000\n", False), ("0.5 -3\n", False), ("3.0 0\n", False)],
  PY_HEAD + "    x = float(data[0]); n = int(data[1])\n    # TODO: binary exponentiation; invert at the end when n < 0\n    # print with 6 decimals\n\nmain()\n",
  CPP_HEAD + "    double x; long long n; cin >> x >> n;\n    // TODO: binary exponentiation; invert when n < 0\n    // printf(\"%.6f\\n\", result);\n    return 0;\n}\n",
  checker="float", tol=1e-5),

def ref_sqrtx():
    import sys
    d = sys.stdin.read().split()
    q = int(d[0]); out = []
    for tok in d[1:1+q]:
        x = int(tok); lo, hi, ans = 0, x, 0
        while lo <= hi:
            mid = (lo + hi) // 2
            if mid * mid <= x: ans = mid; lo = mid + 1
            else: hi = mid - 1
        out.append(str(ans))
    print("\n".join(out))

P("sqrt-x", "Sqrt(x)", "Easy", "Binary Search / Math", 4,
  "<p>Return the integer square root — <code>floor(sqrt(x))</code> — without a library sqrt. This is <b>binary search on the answer</b>: the predicate <code>mid*mid &lt;= x</code> is monotone, so you search the value space rather than an array. The same shape reappears in Newton's method and in every 'smallest feasible parameter' interview question.</p>",
  "Line 1: q. Line 2: q non-negative integers.",
  "One integer square root per line.",
  ref_sqrtx,
  [("2\n4 8\n", True), ("1\n0\n", True),
   ("4\n1 2 2147395600 999999999\n", False), ("3\n15 16 17\n", False)],
  PY_HEAD + "    q = int(data[0])\n    nums = [int(x) for x in data[1:1+q]]\n    # TODO: binary search the largest m with m*m <= x\n\nmain()\n",
  CPP_HEAD + "    int q; cin >> q;\n    for (int i = 0; i < q; i++) {\n        long long x; cin >> x;\n        // TODO: binary search the largest m with m*m <= x (mind overflow)\n    }\n    return 0;\n}\n"),

def ref_sparse_matmul():
    import sys
    d = sys.stdin.read().split()
    m, k, n = int(d[0]), int(d[1]), int(d[2])
    A = [[int(d[3 + i*k + j]) for j in range(k)] for i in range(m)]
    off = 3 + m*k
    B = [[int(d[off + i*n + j]) for j in range(n)] for i in range(k)]
    C = [[0]*n for _ in range(m)]
    for i in range(m):
        for p in range(k):
            if A[i][p] == 0: continue      # skip the zeros — that is the point
            for j in range(n):
                C[i][j] += A[i][p] * B[p][j]
    print("\n".join(" ".join(map(str, row)) for row in C))

P("sparse-matrix-multiplication", "Sparse Matrix Multiplication", "Medium", "Matrix / Math", 4,
  "<p>Multiply an m×k matrix by a k×n matrix where most entries are zero. The lesson is loop order and skipping: iterate <code>i, p, j</code> and <code>continue</code> the moment <code>A[i][p]</code> is zero, so the inner loop only runs for non-zeros. Real perception code (Jacobians, pose graphs, factor matrices) is overwhelmingly sparse — exploiting that is the difference between real time and not.</p>",
  "Line 1: m k n. Next m lines: k integers (A). Next k lines: n integers (B).",
  "The m×n product, one row per line.",
  ref_sparse_matmul,
  [("2 3 3\n1 0 0\n-1 0 3\n7 0 0\n0 0 0\n0 0 1\n", True), ("1 1 1\n0\n0\n", True),
   ("2 2 2\n1 2\n3 4\n5 6\n7 8\n", False), ("3 2 1\n0 0\n1 0\n0 2\n5\n6\n", False)],
  PY_HEAD + "    m = int(data[0]); k = int(data[1]); n = int(data[2])\n    A = [[int(data[3+i*k+j]) for j in range(k)] for i in range(m)]\n    off = 3 + m*k\n    B = [[int(data[off+i*n+j]) for j in range(n)] for i in range(k)]\n    # TODO: loop i, p, j and skip when A[i][p] == 0\n\nmain()\n",
  CPP_HEAD + "    int m, k, n; cin >> m >> k >> n;\n    vector<vector<long long>> A(m, vector<long long>(k)), B(k, vector<long long>(n));\n    for (auto& r : A) for (auto& x : r) cin >> x;\n    for (auto& r : B) for (auto& x : r) cin >> x;\n    // TODO: loop i, p, j and skip when A[i][p] == 0\n    return 0;\n}\n"),

def ref_transpose_matrix():
    import sys
    d = sys.stdin.read().split()
    rows, cols = int(d[0]), int(d[1])
    m = [[int(d[2 + i*cols + j]) for j in range(cols)] for i in range(rows)]
    for j in range(cols):
        print(" ".join(str(m[i][j]) for i in range(rows)))

P("transpose-matrix", "Transpose Matrix", "Easy", "Matrix", 5,
  "<p>Swap rows and columns of a (possibly non-square) matrix. Trivial with an output buffer, and worth doing deliberately: transposition is exactly what <code>R<sup>T</sup></code> means for a rotation matrix — and since rotations are orthogonal, that transpose <i>is</i> the inverse rotation. Note that in place is only possible when the matrix is square.</p>",
  "Line 1: rows cols. Next rows lines: cols integers each.",
  "The transpose: cols lines of rows integers.",
  ref_transpose_matrix,
  [("3 3\n1 2 3\n4 5 6\n7 8 9\n", True), ("2 3\n1 2 3\n4 5 6\n", True),
   ("1 1\n5\n", False), ("3 1\n1\n2\n3\n", False)],
  PY_HEAD + "    rows = int(data[0]); cols = int(data[1])\n    vals = list(map(int, data[2:2+rows*cols]))\n    m = [vals[i*cols:(i+1)*cols] for i in range(rows)]\n    # TODO: print element (j, i) for each output row j\n\nmain()\n",
  CPP_HEAD + "    int rows, cols; cin >> rows >> cols;\n    vector<vector<long long>> m(rows, vector<long long>(cols));\n    for (auto& r : m) for (auto& x : r) cin >> x;\n    // TODO: print the transpose (cols rows of rows values)\n    return 0;\n}\n"),

def ref_diagonal_traverse():
    import sys
    d = sys.stdin.read().split()
    rows, cols = int(d[0]), int(d[1])
    m = [[int(d[2 + i*cols + j]) for j in range(cols)] for i in range(rows)]
    out = []
    for s in range(rows + cols - 1):
        cells = [(i, s - i) for i in range(rows) if 0 <= s - i < cols]
        if s % 2 == 0: cells.reverse()          # even diagonals go up-right
        out += [m[i][j] for i, j in cells]
    print(*out)

P("diagonal-traverse", "Diagonal Traverse", "Medium", "Matrix", 5,
  "<p>Walk the matrix in zig-zag diagonals: up-right, then down-left, alternating. The clean way to see it is that every anti-diagonal has a constant <code>i + j</code>, so you enumerate diagonals by that sum and simply <b>reverse every other one</b> — far less error-prone than tracking a direction flag and five boundary cases.</p>",
  "Line 1: rows cols. Next rows lines: cols integers each.",
  "All elements in diagonal order, space-separated on one line.",
  ref_diagonal_traverse,
  [("3 3\n1 2 3\n4 5 6\n7 8 9\n", True), ("2 2\n1 2\n3 4\n", True),
   ("1 4\n1 2 3 4\n", False), ("4 1\n1\n2\n3\n4\n", False), ("2 3\n1 2 3\n4 5 6\n", False)],
  PY_HEAD + "    rows = int(data[0]); cols = int(data[1])\n    vals = list(map(int, data[2:2+rows*cols]))\n    m = [vals[i*cols:(i+1)*cols] for i in range(rows)]\n    # TODO: group cells by i + j; reverse every other diagonal\n\nmain()\n",
  CPP_HEAD + "    int rows, cols; cin >> rows >> cols;\n    vector<vector<long long>> m(rows, vector<long long>(cols));\n    for (auto& r : m) for (auto& x : r) cin >> x;\n    // TODO: group cells by i + j; reverse every other diagonal\n    return 0;\n}\n"),

def ref_min_area_rectangle():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0])
    pts = [(int(d[1 + 2*i]), int(d[2 + 2*i])) for i in range(n)]
    s = set(pts); best = 0
    for i in range(n):
        for j in range(i + 1, n):
            x1, y1 = pts[i]; x2, y2 = pts[j]
            if x1 == x2 or y1 == y2: continue        # need a proper diagonal
            if (x1, y2) in s and (x2, y1) in s:
                area = abs(x1 - x2) * abs(y1 - y2)
                if best == 0 or area < best: best = area
    print(best)

P("minimum-area-rectangle", "Minimum Area Rectangle", "Medium", "Geometry / Hashing", 5,
  "<p>Given points in the plane, find the smallest area of an axis-aligned rectangle with all four corners among them (0 if none exists). Enumerate <b>diagonal pairs</b> — two points sharing neither x nor y — and ask a hash set whether the two implied corners exist. O(n&sup2;) with O(1) lookups, versus the O(n<sup>4</sup>) brute force.</p>",
  "Line 1: n. Next n lines: 'x y' (distinct integer points).",
  "The minimum rectangle area, or 0 if no rectangle exists.",
  ref_min_area_rectangle,
  [("6\n1 1\n1 3\n3 1\n3 3\n2 2\n4 1\n", True), ("4\n0 0\n1 1\n2 2\n3 3\n", True),
   ("7\n1 1\n1 3\n3 1\n3 3\n4 1\n4 3\n2 2\n", False), ("4\n0 0\n0 5\n5 0\n5 5\n", False)],
  PY_HEAD + "    n = int(data[0])\n    pts = [(int(data[1+2*i]), int(data[2+2*i])) for i in range(n)]\n    # TODO: for every diagonal pair, check the other two corners in a set\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<pair<long long,long long>> p(n);\n    for (auto& q : p) cin >> q.first >> q.second;\n    // TODO: for every diagonal pair, check the other two corners in a hash set\n    return 0;\n}\n"),

def ref_flood_fill():
    import sys
    d = sys.stdin.read().split()
    rows, cols = int(d[0]), int(d[1])
    g = [[int(d[2 + i*cols + j]) for j in range(cols)] for i in range(rows)]
    sr, sc, color = int(d[2 + rows*cols]), int(d[3 + rows*cols]), int(d[4 + rows*cols])
    start = g[sr][sc]
    if start != color:
        stack = [(sr, sc)]
        while stack:
            r, c = stack.pop()
            if 0 <= r < rows and 0 <= c < cols and g[r][c] == start:
                g[r][c] = color
                stack += [(r+1, c), (r-1, c), (r, c+1), (r, c-1)]
    print("\n".join(" ".join(map(str, row)) for row in g))

P("flood-fill", "Flood Fill", "Easy", "Grid DFS/BFS", 6,
  "<p>Repaint the 4-connected region of equal values that contains <code>(sr, sc)</code> — the paint-bucket tool, and the same connected-component walk that region-growing segmentation uses. The bug to avoid: if the new color equals the starting color, the naive recursion never terminates, so check that first.</p>",
  "Line 1: rows cols. Next rows lines: cols integers. Last line: sr sc newColor.",
  "The repainted grid, one row per line.",
  ref_flood_fill,
  [("3 3\n1 1 1\n1 1 0\n1 0 1\n1 1 2\n", True), ("2 2\n0 0\n0 0\n0 0 0\n", True),
   ("1 1\n5\n0 0 7\n", False), ("3 4\n1 2 1 1\n1 1 1 2\n2 2 1 1\n0 0 9\n", False)],
  PY_HEAD + "    rows = int(data[0]); cols = int(data[1])\n    vals = list(map(int, data[2:2+rows*cols]))\n    g = [vals[i*cols:(i+1)*cols] for i in range(rows)]\n    sr, sc, color = (int(x) for x in data[2+rows*cols:5+rows*cols])\n    # TODO: DFS/BFS the equal-valued region; bail out if color == g[sr][sc]\n\nmain()\n",
  CPP_HEAD + "    int rows, cols; cin >> rows >> cols;\n    vector<vector<int>> g(rows, vector<int>(cols));\n    for (auto& r : g) for (auto& x : r) cin >> x;\n    int sr, sc, color; cin >> sr >> sc >> color;\n    // TODO: DFS/BFS the equal-valued region; bail out if color == g[sr][sc]\n    return 0;\n}\n"),

def ref_zero_one_matrix():
    import sys
    from collections import deque
    lines = sys.stdin.read().split("\n")
    rows, cols = map(int, lines[0].split())
    g = [list(lines[1 + i].strip()) for i in range(rows)]
    INF = float("inf")
    dist = [[0 if g[i][j] == "0" else INF for j in range(cols)] for i in range(rows)]
    q = deque((i, j) for i in range(rows) for j in range(cols) if g[i][j] == "0")
    while q:
        r, c = q.popleft()
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and dist[nr][nc] == INF:
                dist[nr][nc] = dist[r][c] + 1; q.append((nr, nc))
    print("\n".join(" ".join(str(x) for x in row) for row in dist))

P("zero-one-matrix", "01 Matrix", "Medium", "Multi-source BFS", 6,
  "<p>For every cell, print its distance to the nearest <code>0</code> (4-connected). Running a BFS per cell is O((rc)&sup2;); instead seed the queue with <b>every zero at once</b> and expand outward — one multi-source BFS labels the whole grid in O(rc). This is the discrete distance transform, the same primitive behind obstacle clearance maps and chamfer matching.</p>",
  "Line 1: rows cols. Next rows lines: a string of cols characters ('0'/'1'). At least one '0' exists.",
  "The distance grid, one row per line, values space-separated.",
  ref_zero_one_matrix,
  [("3 3\n010\n000\n000\n", True), ("3 3\n010\n011\n111\n", True),
   ("1 5\n10001\n", False), ("4 4\n1111\n1011\n1101\n0111\n", False)],
  "import sys\n\ndef main():\n    lines = sys.stdin.read().split('\\n')\n    rows, cols = map(int, lines[0].split())\n    g = [lines[1+i].strip() for i in range(rows)]\n    # TODO: seed the BFS queue with EVERY zero, then expand outward once\n\nmain()\n",
  CPP_HEAD + "    int rows, cols; cin >> rows >> cols;\n    vector<string> g(rows);\n    for (auto& s : g) cin >> s;\n    // TODO: seed the BFS queue with every zero, then expand outward once\n    return 0;\n}\n"),

def ref_redundant_connection():
    import sys
    d = sys.stdin.read().split()
    n = int(d[0])
    par = list(range(n + 1))
    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    for e in range(n):
        u, v = int(d[1 + 2*e]), int(d[2 + 2*e])
        ru, rv = find(u), find(v)
        if ru == rv:
            print(u, v); return
        par[ru] = rv

P("redundant-connection", "Redundant Connection", "Medium", "Union-Find", 9,
  "<p>A tree on n nodes had one extra edge added, creating exactly one cycle; return the edge to delete (the <b>last</b> one in the input that closes a cycle). Process edges in order with <b>union-find</b>: the first edge whose endpoints already share a root is the culprit. This is loop-closure bookkeeping in miniature — a pose graph does the same test to decide whether a new constraint adds a cycle.</p>",
  "Line 1: n (the number of nodes and of edges). Next n lines: 'u v' (1-based).",
  "The redundant edge, as 'u v'.",
  ref_redundant_connection,
  [("3\n1 2\n1 3\n2 3\n", True), ("5\n1 2\n2 3\n3 4\n1 4\n1 5\n", True),
   ("4\n1 2\n2 3\n3 4\n1 4\n", False), ("3\n1 2\n2 3\n1 3\n", False)],
  PY_HEAD + "    n = int(data[0])\n    edges = [(int(data[1+2*i]), int(data[2+2*i])) for i in range(n)]\n    # TODO: union-find in input order; report the first edge that closes a cycle\n\nmain()\n",
  CPP_HEAD + "    int n; cin >> n;\n    vector<int> par(n + 1);\n    iota(par.begin(), par.end(), 0);\n    // TODO: union-find in input order; report the first edge that closes a cycle\n    return 0;\n}\n"),

def ref_lfu_cache():
    import sys
    from collections import defaultdict, OrderedDict
    data = sys.stdin.read().split("\n")
    first = data[0].split(); cap = int(first[0]); q = int(first[1])
    vals = {}; freq = {}; buckets = defaultdict(OrderedDict); mn = 0; out = []
    def touch(k):
        nonlocal mn
        f = freq[k]; del buckets[f][k]
        if not buckets[f]:
            del buckets[f]
            if mn == f: mn = f + 1
        freq[k] = f + 1; buckets[f + 1][k] = None
    for i in range(1, q + 1):
        parts = data[i].split()
        if parts[0] == "get":
            k = int(parts[1])
            if k in vals:
                touch(k); out.append(str(vals[k]))
            else:
                out.append("-1")
        else:
            k, v = int(parts[1]), int(parts[2])
            if cap == 0: continue
            if k in vals:
                vals[k] = v; touch(k); continue
            if len(vals) >= cap:
                victim, _ = buckets[mn].popitem(last=False)
                if not buckets[mn]: del buckets[mn]
                del vals[victim]; del freq[victim]
            vals[k] = v; freq[k] = 1; buckets[1][k] = None; mn = 1
    print("\n".join(out))

P("lfu-cache", "LFU Cache", "Hard", "Design / Hashing", 10,
  "<p>A cache that evicts the <b>least frequently used</b> key, breaking ties by least recently used — every operation in O(1). LRU needs one list; LFU needs a <i>list per frequency</i>: a value map, a frequency map, buckets of keys ordered by recency within each frequency, and a running <code>minFreq</code>. A hit moves its key from bucket f to bucket f+1; an eviction pops the oldest key from the <code>minFreq</code> bucket.</p><p>Process <code>put k v</code> and <code>get k</code>; every <code>get</code> prints the value or -1.</p>",
  "Line 1: capacity q. Next q lines: 'put k v' or 'get k'.",
  "One line per 'get': the value, or -1 if absent.",
  ref_lfu_cache,
  [("2 8\nput 1 1\nput 2 2\nget 1\nput 3 3\nget 2\nget 3\nput 4 4\nget 1\n", True),
   ("0 2\nput 0 0\nget 0\n", True),
   ("2 7\nput 1 1\nget 1\nget 1\nput 2 2\nput 3 3\nget 2\nget 1\n", False),
   ("3 8\nput 1 1\nput 2 2\nput 3 3\nget 1\nput 4 4\nget 2\nget 3\nget 4\n", False)],
  "import sys\n\ndef main():\n    data = sys.stdin.read().split('\\n')\n    cap, q = map(int, data[0].split())\n    # TODO: value map + freq map + per-frequency ordered buckets + minFreq\n\nmain()\n",
  CPP_HEAD + "    int cap, q; cin >> cap >> q;\n    // TODO: value map + freq map + list<int> per frequency + minFreq\n    return 0;\n}\n"),

def ref_task_scheduler():
    import sys
    from collections import Counter
    lines = sys.stdin.read().split("\n")
    tasks = lines[0].split(); n = int(lines[1])
    cnt = Counter(tasks); mx = max(cnt.values())
    ties = sum(1 for v in cnt.values() if v == mx)
    print(max(len(tasks), (mx - 1) * (n + 1) + ties))

P("task-scheduler", "Task Scheduler", "Medium", "Greedy / Counting", 11,
  "<p>Identical tasks must be separated by at least <code>n</code> cooldown slots; each task takes one unit of time and idle slots count. Return the minimum total time.</p><p>The schedule is dictated by the <b>most frequent task</b>: it creates <code>mx - 1</code> frames of length <code>n + 1</code>, plus one final slot per task tied at that frequency. When there are enough distinct tasks to fill the gaps, no idling happens at all and the answer is simply the task count — hence the <code>max</code>. Exactly the reasoning behind rate-limited publisher scheduling in a robotics stack.</p>",
  "Line 1: the task letters, space-separated. Line 2: n (the cooldown).",
  "The minimum number of time units.",
  ref_task_scheduler,
  [("A A A B B B\n2\n", True), ("A A A B B B\n0\n", True),
   ("A\n5\n", False), ("A A A A B C D E F G\n2\n", False), ("A B C D A B\n1\n", False)],
  "import sys\n\ndef main():\n    lines = sys.stdin.read().split('\\n')\n    tasks = lines[0].split(); n = int(lines[1])\n    # TODO: max(len(tasks), (maxCount - 1) * (n + 1) + tiesAtMax)\n\nmain()\n",
  CPP_HEAD + "    string line; getline(cin, line);\n    long long n; cin >> n;\n    // TODO: count letters; max(total, (maxCount-1)*(n+1) + tiesAtMax)\n    return 0;\n}\n"),

def ref_sliding_window_median():
    import sys, bisect
    d = sys.stdin.read().split()
    n, k = int(d[0]), int(d[1])
    a = list(map(int, d[2:2+n]))
    win = sorted(a[:k]); out = []
    def med():
        return win[k//2] if k % 2 else (win[k//2 - 1] + win[k//2]) / 2
    out.append(med())
    for i in range(k, n):
        win.pop(bisect.bisect_left(win, a[i-k]))
        bisect.insort(win, a[i])
        out.append(med())
    print(" ".join(f"{x:.5f}" for x in out))

P("sliding-window-median", "Sliding Window Median", "Hard", "Two Heaps / Ordered Window", 8,
  "<p>Print the median of every window of size k as it slides across the stream. Re-sorting each window is O(n k log k); the interview answer keeps the window <b>ordered</b> and pays only for the one element that leaves and the one that arrives — a sorted container with binary-search insert/erase, or the two-heap (max-heap of the low half, min-heap of the high half) construction with lazy deletion.</p><p>Robotics reads this as a streaming <b>median filter</b>: the estimator that shrugs off spike outliers where a moving average would not. Print each median with 5 decimals.</p>",
  "Line 1: n k. Line 2: n integers.",
  "The n-k+1 window medians, space-separated, 5 decimals each.",
  ref_sliding_window_median,
  [("8 3\n1 3 -1 -3 5 3 6 7\n", True), ("4 4\n1 2 3 4\n", True),
   ("5 1\n5 4 3 2 1\n", False), ("6 2\n1 1 2 2 3 3\n", False),
   ("7 5\n7 -2 0 9 4 4 1\n", False)],
  PY_HEAD + "    n = int(data[0]); k = int(data[1])\n    a = list(map(int, data[2:2+n]))\n    # TODO: keep the window sorted (bisect) or two heaps; print each median\n    # with 5 decimals\n\nmain()\n",
  CPP_HEAD + "    int n, k; cin >> n >> k;\n    vector<long long> a(n);\n    for (auto& x : a) cin >> x;\n    // TODO: multiset window with an iterator at the middle, or two heaps\n    // print each median with 5 decimals\n    return 0;\n}\n",
  checker="float", tol=1e-6),

def ref_valid_square():
    import sys
    d = list(map(int, sys.stdin.read().split()))
    pts = [(d[2*i], d[2*i+1]) for i in range(4)]
    ds = sorted((a[0]-b[0])**2 + (a[1]-b[1])**2
                for i, a in enumerate(pts) for b in pts[i+1:])
    ok = ds[0] > 0 and ds[0] == ds[3] and ds[4] == ds[5] and ds[4] == 2 * ds[0]
    print("true" if ok else "false")

P("valid-square", "Valid Square", "Medium", "Geometry", 7,
  "<p>Do four points (in any order) form a square? Sorting the points by angle or reasoning about which pair is a diagonal is a swamp; the robust test is metric: compute all <b>six squared distances</b>, sort them, and require the four smallest to be equal and non-zero and the two largest to be equal to twice a side. Squared distances keep everything in exact integer arithmetic — no floating-point comparisons, no epsilon.</p><p>The same 'compare invariants, not coordinates' move is how you check a rigid transform preserved a shape.</p>",
  "Line 1: 8 integers — x y for each of the four points, in any order.",
  "'true' or 'false'.",
  ref_valid_square,
  [("0 0 1 1 1 0 0 1\n", True), ("0 0 1 1 1 0 0 12\n", True),
   ("1 0 -1 0 0 1 0 -1\n", False), ("0 0 0 0 0 0 0 0\n", False),
   ("0 0 2 0 2 2 0 2\n", False), ("0 0 1 2 3 1 2 -1\n", False)],
  PY_HEAD + "    p = [(int(data[2*i]), int(data[2*i+1])) for i in range(4)]\n    # TODO: sort the six squared distances; 4 equal sides + 2 equal diagonals\n\nmain()\n",
  CPP_HEAD + "    vector<pair<long long,long long>> p(4);\n    for (auto& q : p) cin >> q.first >> q.second;\n    // TODO: sort the six squared distances; 4 equal sides + 2 equal diagonals\n    return 0;\n}\n"),

# ----------------------------------------------------------------------------
# Compile-check every C++ starter so users never hit a template compile error
# ----------------------------------------------------------------------------
def _find_cxx():
    """Pick a compiler that ships <bits/stdc++.h> (a GNU libstdc++ header).

    On Linux CI plain `g++` is real GCC and works. On macOS `g++` is an Apple
    Clang shim over libc++, which lacks that header, so prefer any Homebrew
    versioned `g++-NN` (highest version wins) and fall back to `g++`.
    """
    versioned = []
    for d in os.environ.get("PATH", "").split(os.pathsep):
        try:
            for name in os.listdir(d):
                m = re.fullmatch(r"g\+\+-(\d+)", name)
                if m and os.access(os.path.join(d, name), os.X_OK):
                    versioned.append((int(m.group(1)), name))
        except OSError:
            continue
    if versioned:
        return max(versioned)[1]
    return "g++"

def compile_check():
    cxx = _find_cxx()
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        for p in PROBLEMS:
            src = os.path.join(tmp, "s.cpp")
            with open(src, "w") as f:
                f.write(p["starter"]["cpp"])
            r = subprocess.run([cxx, "-std=c++17", "-O2", "-o", os.path.join(tmp, "a.out"), src],
                               capture_output=True, text=True)
            if r.returncode != 0:
                failures.append((p["id"], r.stderr.strip().split("\n")[0]))
    return failures

HERE = os.path.dirname(os.path.abspath(__file__))
PROBLEMS_JS = os.path.join(HERE, "problems.js")
CURRICULUM_JS = os.path.join(HERE, "curriculum.js")

def ids_in_problems_js(path):
    """Problem ids currently committed in problems.js (empty if absent)."""
    if not os.path.exists(path):
        return set()
    return set(re.findall(r'"id":\s*"([^"]+)"', open(path).read()))

def pids_in_curriculum(path):
    """Problem ids the in-site plan links to (curriculum.js `pid:` fields)."""
    if not os.path.exists(path):
        return set()
    return set(re.findall(r'\bpid:\s*"([^"]+)"', open(path).read()))

def validate(force):
    """Guard the generator<->problems.js<->curriculum.js contract.

    problems.js is fully regenerated from this file, so anything not defined
    here is lost on the next run, and any curriculum link to a missing id
    silently falls back to the first problem in the UI. Catch both here.
    """
    errors, warnings = [], []

    ids = [p["id"] for p in PROBLEMS]
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    if dupes:
        errors.append("duplicate problem id(s) defined in this file: " + ", ".join(dupes))
    new_ids = set(ids)

    # Problems present in the committed problems.js that this run would drop.
    dropped = sorted(ids_in_problems_js(PROBLEMS_JS) - new_ids)
    if dropped:
        msg = ("problems.js currently contains id(s) this generator does NOT define, "
               "so regenerating would delete them: " + ", ".join(dropped) +
               "\n  -> port them into gen_problems.py, or rerun with --force to drop them.")
        (warnings if force else errors).append(msg)

    # Curriculum links that would 404 to the practice page's fallback problem.
    missing = sorted(pids_in_curriculum(CURRICULUM_JS) - new_ids)
    if missing:
        errors.append("curriculum.js links to pid(s) with no problem defined here "
                      "(in-site links silently fall back to the first problem): " + ", ".join(missing))

    return errors, warnings

if __name__ == "__main__":
    force = "--force" in sys.argv
    check_only = "--check" in sys.argv

    errors, warnings = validate(force)
    for w in warnings:
        print(f"WARNING: {w}")
    if errors:
        print("Validation failed:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)

    fails = compile_check()
    if fails:
        print("C++ starter compile failures:")
        for i, e in fails:
            print(f"  {i}: {e}")
        sys.exit(1)
    print(f"All {len(PROBLEMS)} C++ starters compile.")

    banner = "/* AUTO-GENERATED by gen_problems.py. Expected outputs verified by running\n   reference solutions locally. Edit gen_problems.py and rerun to change.\n   Do NOT hand-edit this file: it is overwritten on every run. */\n"
    out = banner + "const PROBLEMS = " + json.dumps(PROBLEMS, indent=2) + ";\n"

    if check_only:
        current = open(PROBLEMS_JS).read() if os.path.exists(PROBLEMS_JS) else ""
        if current != out:
            print("Validation failed:")
            print("  - problems.js is stale: it does not match gen_problems.py output.")
            print("    -> run `python3 gen_problems.py` and commit the regenerated problems.js.")
            sys.exit(1)
        print(f"--check OK: {len(PROBLEMS)} problems; problems.js up to date and consistent with curriculum.js.")
        sys.exit(0)

    with open(PROBLEMS_JS, "w") as f:
        f.write(out)
    total_tests = sum(len(p["tests"]) for p in PROBLEMS)
    print(f"Wrote problems.js: {len(PROBLEMS)} problems, {total_tests} test cases.")
