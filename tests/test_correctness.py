"""Correctness tests for main.py: brute-force cross-checks and edge cases.

Run: python3 test_correctness.py
Reference implementations (independent of main.py):
  - Floyd-Warshall for tiny graphs (N <= 40).
  - Per-query naive Dijkstra with O(N^2) min extraction for medium graphs.
Both are deliberately written differently from the solver (no grouping, no
early exit, no touched-list reset) so a shared bug is unlikely.
"""
import random
import subprocess
import sys
import os

ENTRY = os.path.expanduser("~/workspace/makefun/entries/shortest-path-blitz/main.py")
INF = 1 << 62


def floyd(n, edges, queries):
    d = [[INF] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for u, v, w in edges:
        if w < d[u][v]:
            d[u][v] = w
    for k in range(n):
        dk = d[k]
        for i in range(n):
            dik = d[i][k]
            if dik == INF:
                continue
            di = d[i]
            nd_base = dik
            for j in range(n):
                nd = nd_base + dk[j]
                if nd < di[j]:
                    di[j] = nd
    return [-1 if d[s][t] == INF else d[s][t] for s, t in queries]


def naive_per_query(n, edges, queries):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    out = []
    for s, t in queries:
        dist = [INF] * n
        done = [False] * n
        dist[s] = 0
        for _ in range(n):
            u = -1
            best = INF
            for i in range(n):
                if not done[i] and dist[i] < best:
                    best = dist[i]
                    u = i
            if u < 0:
                break
            done[u] = True
            if u == t:
                break
            for v, w in adj[u]:
                nd = dist[u] + w
                if nd < dist[v]:
                    dist[v] = nd
        out.append(-1 if dist[t] == INF else dist[t])
    return out


def run_solver(n, edges, queries):
    lines = [f"{n} {len(edges)} {len(queries)}"]
    lines += [f"{u} {v} {w}" for u, v, w in edges]
    lines += [f"{s} {t}" for s, t in queries]
    data = ("\n".join(lines) + "\n").encode()
    r = subprocess.run([sys.executable, "-P", "-s", ENTRY],
                       input=data, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"solver rc={r.returncode} stderr={r.stderr.decode()[:500]}")
    return [int(x) for x in r.stdout.decode().split()]


def check_case(name, n, edges, queries, ref_fn):
    got = run_solver(n, edges, queries)
    want = ref_fn(n, edges, queries)
    ok = got == want
    print(f"{'PASS' if ok else 'FAIL'}  {name}  (n={n} m={len(edges)} q={len(queries)})")
    if not ok:
        for i, (g, w) in enumerate(zip(got, want)):
            if g != w:
                print(f"   first diff query {i}: {queries[i]} got {g} want {w}")
                break
    return ok


def main():
    random.seed(20261210)
    all_ok = True

    # Hand-made edge cases from the bounty rules' hidden-test list.
    cases = [
        ("single node, s=t", 1, [], [(0, 0)]),
        ("s=t with self-loop", 1, [(0, 0, 5)], [(0, 0)]),
        ("one-way edge", 2, [(0, 1, 3)], [(0, 1), (1, 0)]),
        ("parallel lightest first", 2, [(0, 1, 1), (0, 1, 5), (0, 1, 9)], [(0, 1)]),
        ("parallel lightest middle", 2, [(0, 1, 9), (0, 1, 1), (0, 1, 5)], [(0, 1)]),
        ("parallel lightest last", 2, [(0, 1, 9), (0, 1, 5), (0, 1, 1)], [(0, 1)]),
        ("zero edge and zero cycle", 3, [(0, 1, 0), (1, 2, 0), (2, 1, 0), (1, 0, 0)], [(0, 2), (2, 0), (0, 0)]),
        ("longer path lighter", 3, [(0, 1, 100), (0, 2, 1), (2, 1, 1)], [(0, 1)]),
        ("lightest edge first misses", 4, [(0, 1, 1), (1, 3, 100), (0, 2, 2), (2, 3, 2)], [(0, 3)]),
        ("node first reached heavier", 4, [(0, 1, 10), (0, 2, 1), (2, 1, 1), (1, 3, 1), (2, 3, 50)], [(0, 3)]),
        ("answer 1e9+1", 3, [(0, 1, 10**9), (1, 2, 1)], [(0, 2)]),
        ("answer 2^31", 3, [(0, 1, 2**31 - 1), (1, 2, 1)], [(0, 2)]),
        ("answer 2e13", 3, [(0, 1, 10**13), (1, 2, 10**13)], [(0, 2)]),
        ("source with no edge out", 3, [(1, 2, 7)], [(0, 1), (0, 0), (1, 2)]),
        ("one target from three sources", 4, [(0, 3, 5), (1, 3, 2), (2, 3, 9)], [(0, 3), (1, 3), (2, 3)]),
        ("chain against id order", 5, [(4, 3, 1), (3, 2, 1), (2, 1, 1), (1, 0, 1)], [(4, 0), (0, 4)]),
        ("huge weights chain", 4, [(0, 1, 10**12), (1, 2, 10**12), (2, 3, 10**12)], [(0, 3)]),
        ("duplicate queries", 3, [(0, 1, 4), (1, 2, 6)], [(0, 2), (0, 2), (0, 2), (2, 0)]),
        ("no edges, many queries", 5, [], [(0, 0), (0, 4), (3, 3), (4, 1)]),
        ("disconnected components", 6, [(0, 1, 1), (2, 3, 1), (4, 5, 1)], [(0, 3), (2, 5), (0, 1), (5, 4)]),
    ]
    for name, n, edges, queries in cases:
        all_ok &= check_case(name, n, edges, queries, floyd)

    # Random small graphs vs Floyd-Warshall.
    for trial in range(60):
        n = random.randint(1, 40)
        m = random.randint(0, n * 3)
        edges = []
        for _ in range(m):
            u = random.randrange(n)
            v = random.randrange(n)
            w = random.choice([0, 0, 1, 2, 3, 10, 10**9, 10**12, random.randint(0, 1000)])
            edges.append((u, v, w))
        q = random.randint(1, 30)
        queries = [(random.randrange(n), random.randrange(n)) for _ in range(q)]
        all_ok &= check_case(f"random small #{trial}", n, edges, queries, floyd)

    # Random medium graphs vs naive per-query Dijkstra.
    for trial in range(12):
        n = random.randint(60, 200)
        m = random.randint(0, n * 4)
        edges = []
        for _ in range(m):
            u = random.randrange(n)
            v = random.randrange(n)
            w = random.choice([0, 1, 2, random.randint(0, 10**6), random.randint(0, 10**12)])
            edges.append((u, v, w))
        q = random.randint(1, 60)
        queries = [(random.randrange(n), random.randrange(n)) for _ in range(q)]
        all_ok &= check_case(f"random medium #{trial}", n, edges, queries, naive_per_query)

    print("ALL PASS" if all_ok else "SOME FAILURES")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
