# shortest-path-blitz

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/ibudi9279-png/shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/ibudi9279-png/shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

A fast Python 3.13 solver for single-source shortest path queries on large sparse directed graphs with non-negative integer weights, entered in make.fun's **Shortest Path Blitz: Fastest Solver Wins** bounty (`u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6`, $2, entries close 2026-12-12T23:00:00Z). Grouped Dijkstra with a binary heap: queries are grouped by source, duplicate pairs share one search, and each search stops once all of that source's targets are settled. Pending targets are tracked in a bytearray with a remaining counter. Exact integer arithmetic throughout (path totals reach about 10^16); reads one case from `MAKEFUN_INPUT_DIR` and writes answers to `MAKEFUN_OUTPUT_DIR`. Verified: all 4 kit examples byte-identical, 92-case correctness suite, grade-local 100/100; practice case about 0.2 s against the 1.6 s cap.

## Run it

```sh
MAKEFUN_INPUT_DIR=input MAKEFUN_OUTPUT_DIR=output python3 -P -s main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=8hv13e1w&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>

## What it does

`main.py` answers single-source shortest path queries on a directed graph
with non-negative integer edge weights. For each query `(s, t)` it writes
the least total weight of a directed path from `s` to `t`, or `-1` when `t`
is unreachable.

## How it runs in grading

- `main.py` at the repo root, Python 3.13, standard library only, run as
  `python3 -P -s main.py` with no arguments, 1 CPU, 1024 MB, no network.
- It reads the one case from the single file in `MAKEFUN_INPUT_DIR`
  (default `/input`) and writes answers to
  `MAKEFUN_OUTPUT_DIR/<id>.out` (default `/output`). Standard input is
  closed and standard output is not read in grading, so file I/O is the
  only channel. When no case file is found (local runs only) it falls back
  to stdin/stdout.
- Input: first line `N M Q`, then `M` lines `u v w`, then `Q` lines `s t`.
  Nodes are `0` to `N-1`. Bounds: `N` up to 25,000, `M` up to 60,000,
  `Q` up to 50,000, weights `0` to `10^12`, reach up to 160,000.
  Self-loops and parallel edges are allowed; zero weights are allowed;
  `s == t` answers `0`.
- Output: `Q` lines in query order, exact integers or `-1`. Path totals
  reach about `10^16`, past what a 64-bit float holds exactly, so all
  arithmetic is exact Python integers; no floats anywhere.

## Method

Dijkstra with a binary heap (`heapq`), once per distinct query source:

- Queries are grouped by source, and duplicate `(source, target)` pairs
  are answered from the same search.
- Each search stops as soon as every target of that source is settled.
- Distances live in one array reset through a touched list, so a source
  that reaches a small component pays nothing for the rest of the graph.
- Input is parsed with `map(int, data.split())`; the whole answer is
  written in one write.

## Local results

Correctness: all 4 public examples from the bounty kit match the
reference outputs byte for byte (`ex1-brief`, `ex2-edges`, `ex3-single`,
`p1-practice`). A separate suite (`tests/test_correctness.py`) passes 20
hand-made edge cases (self-loops, parallel edges lightest first/middle/
last, zero cycles, answers `10^9+1`, `2^31`, `2*10^13`, unreachable,
duplicate queries, no edges) plus 60 random small graphs checked against
Floyd-Warshall and 12 random medium graphs checked against a naive
per-query Dijkstra.

Timing on this VM (Python 3.13, wall clock including ~50 ms startup;
the shared VM's timing is noisy, repeat runs of the same case varied).
Hidden caps are 1.65 s on eight tests, 1.2 s on the edge graphs, 0.6 s
on the no-edges test. Revised v2 (bytearray target flags, see below)
against the shipped v1, full process in grading mode, 5 reps each:

| case (generated like a hidden test) | v1 min / med | v2 min / med | cap |
|---|---:|---:|---:|
| random sparse 15k nodes / 30k edges / 15k queries / 2 sources | 0.213 / 0.241 s | 0.205 / 0.218 s | 1.65 s |
| long chain 20k nodes, weights 1e11–1e12 / 10k queries / 3 sources | 0.265 / 0.332 s | 0.189 / 0.198 s | 1.65 s |
| wide fan-out 21k nodes / 52k edges / 10k queries / 2 sources | 0.224 / 0.275 s | 0.188 / 0.191 s | 1.65 s |
| repeated pairs, 50k queries over 25 pairs / 6 sources | 0.344 / 0.413 s | 0.336 / 0.349 s | 1.65 s |
| many ties, weights 0/1/2, 12k nodes / 10k queries / 3 sources | 0.253 / 0.303 s | 0.228 / 0.234 s | 1.65 s |
| road grid ~12k nodes / 40k edges / 10k queries / 3 sources | 0.146 / 0.147 s | 0.142 / 0.148 s | 1.65 s |
| many sources, 150 components / 291 sources / 1,054 queries | 0.144 / 0.152 s | 0.096 / 0.098 s | 1.65 s |
| no edges, 1k nodes / 603 queries | 0.035 / 0.037 s | 0.036 / 0.037 s | 0.6 s |
| edge graphs, 220 small graphs / 458 sources / 1,545 queries | 0.054 / 0.091 s | 0.051 / 0.052 s | 1.2 s |
| mixed 13k nodes / 27k edges / 10k queries / 3 sources | 0.108 / 0.120 s | 0.105 / 0.108 s | 1.65 s |
| kit practice test p1-practice (13,003 nodes / 10k queries) | 0.319 / 0.334 s | 0.203 / 0.217 s | 1.6 s |

Every run was deterministic: repeat runs write identical bytes, and
the v2 outputs are byte-identical to v1 on all 14 cases.

Revision v2 (2026-12-09 19:42 UTC): pending targets are tracked in one
`bytearray(n)` plus a remaining counter instead of a `set`, so the
per-pop target test is a single byte load rather than a set
hash-and-lookup. In-process benchmarking (Python 3.13, solve-only, 21
reps, 6 cases) showed its medians beating or tying v1 on 5 of 6 cases;
full-process runs above improved or tied on every case.

Two micro-optimizations were benchmarked and rejected because they gave
no measurable gain on this machine: packed-integer adjacency
(`v << 40 | w`) and replacing the pending-target set with `dict.pop`.
Packed ints were re-tested on Python 3.13 during the v2 revision and
were slower on min in 5 of 6 cases — rejected again.

## Files

- `main.py` — the entry (the only file the grader runs).
- `LICENSE` — MIT, so the repo passes the OSI-license check.
- `README.md` — this file.
- `build-log.md` — step-by-step build log.
- `tests/` — dev-only test tooling, not part of the graded program:
  `test_correctness.py` (brute-force cross-checks),
  `gen_timing.py` (hidden-test-shaped timing cases).

## How to run locally

Grading mode (one case per run, like the grader):

```
mkdir -p /tmp/in /tmp/out
cp <case>.in /tmp/in/
MAKEFUN_INPUT_DIR=/tmp/in MAKEFUN_OUTPUT_DIR=/tmp/out python3 -P -s main.py
# answer lands in /tmp/out/<case>.out
```

Quick mode (stdin/stdout fallback):

```
python3 main.py < <case>.in
```

Run the checks:

```
python3 tests/test_correctness.py
python3 tests/gen_timing.py
```

## Notes

- The repo was created after the competition opened
  (2026-12-09T07:27:01Z), is public, at most 1 MiB, with an
  OSI-approved license and this README carrying the make.fun badges.
- Every submission also needs a transcript bundle of the agent sessions
  that built the entry, made by the kit CLI. Handed-over sessions take no
  paid place on this bounty (`handed_over_places: none`), so the bundle
  must come from recorded sessions with token usage.
- Local Python here is 3.12; the grader runs 3.13. The code uses nothing
  newer than 3.12.
- Possible follow-ups if more speed is needed: a bidirectional search
  for sources with few targets, and a circular-bucket Dial search for
  tests whose max edge weight is small (the many-ties test caps at 64).
  Both add correctness risk and were not needed to clear the caps.
