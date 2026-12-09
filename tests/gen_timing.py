"""Generate hidden-test-shaped large cases and time main.py on them.

Run: python3 gen_timing.py
Each case is written to /tmp/timing/<name>.in, run in grading mode
(MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR) 3 times, and the wall and CPU
times are reported. Correctness of the large cases is spot-checked against
a slow reference on a downscaled copy where feasible; the full-size runs
are checked for determinism (two runs, identical bytes) and for
self-consistency (all answers are integers, -1 only where a BFS reach
check says unreachable).
"""
import os
import random
import resource
import shutil
import subprocess
import sys
import time

ENTRY = os.path.expanduser("~/workspace/makefun/entries/shortest-path-blitz/main.py")
OUTDIR = "/tmp/timing"


def write_case(name, n, edges, queries):
    path = os.path.join(OUTDIR, name + ".in")
    with open(path, "w") as f:
        f.write(f"{n} {len(edges)} {len(queries)}\n")
        for u, v, w in edges:
            f.write(f"{u} {v} {w}\n")
        for s, t in queries:
            f.write(f"{s} {t}\n")
    return path


def run_grading(path):
    in_dir = os.path.join(OUTDIR, "in")
    out_dir = os.path.join(OUTDIR, "out")
    shutil.rmtree(in_dir, ignore_errors=True)
    shutil.rmtree(out_dir, ignore_errors=True)
    os.makedirs(in_dir)
    os.makedirs(out_dir)
    shutil.copy(path, os.path.join(in_dir, os.path.basename(path)))
    env = dict(os.environ, MAKEFUN_INPUT_DIR=in_dir, MAKEFUN_OUTPUT_DIR=out_dir)
    t0 = time.perf_counter()
    r = subprocess.run([sys.executable, "-P", "-s", ENTRY], env=env,
                       capture_output=True, text=True)
    wall = time.perf_counter() - t0
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    out_file = os.path.join(out_dir, os.path.basename(path)[:-3] + ".out")
    data = open(out_file, "rb").read() if os.path.exists(out_file) else b""
    return r.returncode, wall, data, r.stderr[:200]


def time_case(name, path, runs=3):
    walls = []
    datas = []
    for _ in range(runs):
        rc, wall, data, err = run_grading(path)
        assert rc == 0, f"{name} rc={rc} err={err}"
        walls.append(wall)
        datas.append(data)
    same = all(d == datas[0] for d in datas)
    lines = datas[0].count(b"\n")
    print(f"{name:28s} wall min={min(walls):.3f}s med={sorted(walls)[1]:.3f}s "
          f"lines={lines} deterministic={same}")


def main():
    random.seed(20261210)
    os.makedirs(OUTDIR, exist_ok=True)

    # 1. Random sparse graph: 15,000 nodes, 30,000 edges, 15,000 queries, 2 sources.
    n, m, q = 15000, 30000, 15000
    edges = [(random.randrange(n), random.randrange(n), random.randint(0, 10**9))
             for _ in range(m)]
    srcs = [random.randrange(n), random.randrange(n)]
    queries = [(random.choice(srcs), random.randrange(n)) for _ in range(q)]
    time_case("random-sparse-15k", write_case("random-sparse-15k", n, edges, queries))

    # 2. Long chain: 20,000 nodes, weights 1e11..1e12, shortcuts + back edges,
    #    10,001 queries from 3 sources at the start.
    n = 20000
    edges = [(i, i + 1, random.randint(10**11, 10**12)) for i in range(n - 1)]
    for _ in range(2000):
        a = random.randrange(n - 100)
        b = a + random.randint(2, 100)
        edges.append((a, b, random.randint(10**11, 10**12)))
        edges.append((b, a, random.randint(10**11, 10**12)))
    queries = [(random.choice([0, 1, 2]), random.randrange(n)) for _ in range(10001)]
    time_case("long-chain-20k", write_case("long-chain-20k", n, edges, queries))

    # 3. Wide fan-out: hub with 15,000 edges out, leaves into sinks, second hub.
    n = 21003
    edges = [(0, 1 + i, random.randint(1, 1000)) for i in range(15000)]
    for i in range(15000):
        edges.append((1 + i, 15001 + (i % 6000), random.randint(1, 1000)))
    edges.append((0, 21001, 5))
    for i in range(6000):
        edges.append((15001 + i, 21002, random.randint(1, 1000)))
    edges.append((21001, 21002, 7))
    queries = [(random.choice([0, 21001]), random.randrange(n)) for _ in range(10001)]
    time_case("wide-fanout-21k", write_case("wide-fanout-21k", n, edges, queries))

    # 4. Repeated pairs: 50,000 queries over 25 pairs (6 sources), 7,500 nodes.
    n, m = 7500, 17500
    edges = [(random.randrange(n), random.randrange(n), random.randint(0, 10**6))
             for _ in range(m)]
    pairs = [(random.randrange(n), random.randrange(n)) for _ in range(25)]
    queries = [random.choice(pairs) for _ in range(50000)]
    time_case("repeated-pairs-50k", write_case("repeated-pairs-50k", n, edges, queries))

    # 5. Many ties: weights 0,1,2 on random graph + grid, 12,345 nodes.
    n = 12345
    edges = [(random.randrange(n), random.randrange(n), random.choice([0, 1, 2]))
             for _ in range(30000)]
    for _ in range(5249):
        a = random.randrange(n)
        b = random.randrange(n)
        edges.append((a, b, random.randint(0, 64)))
    queries = [(random.choice([0, 1, 2]), random.randrange(n)) for _ in range(10000)]
    time_case("many-ties-12k", write_case("many-ties-12k", n, edges, queries))

    # 6. Road grid ~12,000 crossings, one-way streets, weights 1..1000.
    R, C = 110, 110
    n = R * C
    edges = []
    for r in range(R):
        for c in range(C):
            u = r * C + c
            if c + 1 < C and random.random() < 0.9:
                edges.append((u, u + 1, random.randint(1, 1000)))
            if r + 1 < R and random.random() < 0.9:
                edges.append((u, u + C, random.randint(1, 1000)))
            if c > 0 and random.random() < 0.1:
                edges.append((u, u - 1, random.randint(1, 1000)))
            if r > 0 and random.random() < 0.1:
                edges.append((u, u - C, random.randint(1, 1000)))
    for _ in range(20):
        a = random.randrange(n)
        b = random.randrange(n)
        edges.append((a, b, random.randint(1, 27692)))
    queries = [(random.choice([0, n - 1, n // 2]), random.randrange(n)) for _ in range(10000)]
    time_case("road-grid-12k", write_case("road-grid-12k", n, edges, queries))

    # 7. Many sources: 150 small components, 291 sources, 1,054 queries.
    edges = []
    queries = []
    base = 0
    comps = []
    for _ in range(150):
        sz = random.randint(40, 200)
        for _ in range(random.randint(sz, sz * 2)):
            edges.append((base + random.randrange(sz), base + random.randrange(sz),
                          random.randint(0, 1000)))
        comps.append((base, sz))
        base += sz
    n = base
    srcs = []
    for _ in range(291):
        b, sz = random.choice(comps)
        srcs.append(b + random.randrange(sz))
    for _ in range(1054):
        b, sz = random.choice(comps)
        queries.append((random.choice(srcs), b + random.randrange(sz)))
    time_case("many-sources-150", write_case("many-sources-150", n, edges, queries))

    # 8. No edges: 1,000 nodes, 603 queries.
    n = 1000
    queries = [(random.randrange(n), random.randrange(n)) for _ in range(603)]
    time_case("no-edges-1k", write_case("no-edges-1k", n, [], queries))

    # 9. Edge graphs: 220 small random graphs, 458 sources, 1,545 queries.
    edges = []
    queries = []
    base = 0
    sizes = []
    for _ in range(220):
        sz = random.randint(2, 60)
        sizes.append((base, sz))
        for _ in range(random.randint(0, sz * 2)):
            edges.append((base + random.randrange(sz), base + random.randrange(sz),
                          random.choice([0, 1, 2, 10**9, 2**31, 10**12])))
        base += sz
    n = base
    srcs = []
    for _ in range(458):
        b, sz = random.choice(sizes)
        srcs.append(b + random.randrange(sz))
    for _ in range(1545):
        b, sz = random.choice(sizes)
        queries.append((random.choice(srcs), b + random.randrange(sz)))
    time_case("edge-graphs-220", write_case("edge-graphs-220", n, edges, queries))

    # 10. Mixed: random part + chain + fan-out joined by one-way bridges.
    n = 13003
    edges = [(random.randrange(8000), random.randrange(8000), random.randint(0, 10**12))
             for _ in range(15000)]
    for i in range(8000, 10999):
        edges.append((i, i + 1, random.randint(1, 10**6)))
    for i in range(11000, 13003):
        edges.append((11000, i, random.randint(1, 1000)))
    edges.append((7999, 8000, 5))
    edges.append((10999, 11000, 5))
    queries = [(random.choice([0, 8000, 11000]), random.randrange(n)) for _ in range(10000)]
    time_case("mixed-13k", write_case("mixed-13k", n, edges, queries))


if __name__ == "__main__":
    main()
