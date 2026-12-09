"""Shortest Path Blitz solver.

Reads one case and writes one line per query: the least total weight of a
directed path from s to t, or -1 when t is unreachable.

Grading I/O (see the bounty rules): the program is main.py at the repo root,
run by Python 3.13 as `python3 -P -s main.py` with no arguments. It reads the
case from the single file in MAKEFUN_INPUT_DIR (default /input) and writes
the answers to MAKEFUN_OUTPUT_DIR/<id>.out (default /output). Standard input
is closed and standard output is not read in grading, so file I/O is the
only channel. When no case file is found (local runs), it falls back to
reading stdin and writing stdout.

Method: Dijkstra with a binary heap, once per distinct query source, with
queries grouped by source, duplicate (source, target) pairs answered from
one search, and an early exit as soon as every target of that source is
settled. Pending targets are tracked in one bytearray (indexed by node,
plus a remaining counter) instead of a set, so the per-pop target test is
a single byte load rather than a set hash-and-lookup. Distances live in one
array reset through a touched list, so a source that reaches a small
component pays nothing for the rest of the graph. All arithmetic is exact Python integers: path totals reach ~1e16,
past what a 64-bit float holds exactly, so no floats anywhere.
"""

import os
import sys
from heapq import heappop, heappush

INF = 1 << 62


def solve_numbers(nums):
    n = nums[0]
    m = nums[1]
    q = nums[2]
    adj = [[] for _ in range(n)]
    p = 3
    for _ in range(m):
        u = nums[p]
        v = nums[p + 1]
        w = nums[p + 2]
        p += 3
        adj[u].append((v, w))
    ans = [None] * q
    by_src = {}
    for qi in range(q):
        s = nums[p]
        t = nums[p + 1]
        p += 2
        if s == t:
            ans[qi] = "0"
        else:
            lst = by_src.get(s)
            if lst is None:
                by_src[s] = [(qi, t)]
            else:
                lst.append((qi, t))
    if not by_src:
        return ans
    dist = [INF] * n
    touched = []
    is_target = bytearray(n)
    for s, qlist in by_src.items():
        tmap = {}
        for qi, t in qlist:
            lst = tmap.get(t)
            if lst is None:
                tmap[t] = [qi]
            else:
                lst.append(qi)
        remaining = len(tmap)
        for t in tmap:
            is_target[t] = 1
        dist[s] = 0
        touched.append(s)
        heap = [(0, s)]
        push = heappush
        pop = heappop
        while heap and remaining:
            d, u = pop(heap)
            if d != dist[u]:
                continue
            if is_target[u]:
                ds = str(d)
                for qi in tmap[u]:
                    ans[qi] = ds
                is_target[u] = 0
                remaining -= 1
                if not remaining:
                    break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    if dist[v] == INF:
                        touched.append(v)
                    dist[v] = nd
                    push(heap, (nd, v))
        for t in tmap:
            if is_target[t]:
                for qi in tmap[t]:
                    ans[qi] = "-1"
                is_target[t] = 0
        for node in touched:
            dist[node] = INF
        touched.clear()
    return ans


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    in_path = None
    out_path = None
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    for name in names:
        if name.endswith(".in"):
            in_path = os.path.join(in_dir, name)
            out_path = os.path.join(out_dir, name[:-3] + ".out")
            break
    if in_path is not None:
        with open(in_path, "rb") as f:
            data = f.read()
        ans = solve_numbers(list(map(int, data.split())))
        os.makedirs(out_dir, exist_ok=True)
        with open(out_path, "w") as f:
            f.write("\n".join(ans))
            f.write("\n")
    else:
        data = sys.stdin.buffer.read()
        ans = solve_numbers(list(map(int, data.split())))
        sys.stdout.write("\n".join(ans))
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
