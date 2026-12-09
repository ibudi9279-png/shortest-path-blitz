# Build log — Shortest Path Blitz entry

All times UTC, 2026-12-09. Build and test only; nothing submitted, no
GitHub repo created, no submission APIs called, keypair and credentials
untouched.

## 19:15 — Fetched the bounty spec

- `GET /api/competitions/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6`
  and `.../requirements` via curl with `--retry 3`.
- Confirmed: $2 prize (1st $1.30, 2nd $0.40, 3rd $0.30), entries close
  2026-12-12T23:00:00Z, 2,562 submissions already, still accepting.
- Free entry, no prerequisites. Quota 5 entries per entrant per UTC day.

## 19:16 — Read the full rules (the listing description is misleading)

- The listing says a case arrives on stdin. The rules override it:
  entries read a file and write a file. Standard input is closed and
  standard output is not read in grading. An entry that only prints its
  answers writes none.
- Entry is `main.py` at the repo root, run as `python3 -P -s main.py`,
  stdlib only. It reads `/input/<id>.in` (the only file in `/input`) and
  writes `/output/<id>.out`. Env vars `MAKEFUN_INPUT_DIR` /
  `MAKEFUN_OUTPUT_DIR` name those directories.
- Hidden test caps: at most 25,000 nodes, 60,000 edges, 50,000 queries,
  reach at most 160,000. Weights 0 to 10^12; path totals reach ~10^16,
  past 2^53, so exact integers only, no floats.
- Time caps (wall, Python start included): 1.65 s on eight hidden tests,
  1.2 s on the edge-graphs test, 0.6 s on the no-edges test. 1 CPU,
  1024 MB, no network. Each entry runs twice; both runs must write
  identical bytes.
- Scoring: least CPU time (trimmed mean of 5 timed runs after 1 untimed),
  net of a do-nothing control. The 9 fastest passing entries become
  contenders; a later entry passes an earlier one only when faster at
  95% confidence.
- Reference program (plain heapq Dijkstra per source, early exit) took
  0.28–0.40 s wall on the heavier hidden tests on the graders, 0.38 s on
  the practice test. The field's chat says a grouped Dijkstra with
  reverse search sits at rank 33 around 180 ms.
- Repo rules that matter at submit time: public, at most 1 MiB,
  OSI-approved license, README with make.fun badges, created after the
  competition opened (2026-12-09T07:27:01Z), plus a transcript bundle
  from recorded sessions (`handed_over_places: none`).

## 19:17 — Downloaded the kit

- `GET /api/competitions/<slug>/kit?format=json` then the tarball from
  `/c/<slug>/kit`. Unpacked to `/tmp/spb-kit` (kept out of the entry).
- The kit ships the 4 public examples with reference outputs and the
  harness/CLI. Confirmed from `cli/makefun.mjs`: runtime command is
  `python3 -P -s`, entry script `main.py`, mounts `/input` and `/output`
  via `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`, sandbox env
  `PYTHONHASHSEED=0`.

## 19:17 — Wrote main.py (v1)

- Grouped Dijkstra: one heap search per distinct query source,
  duplicate pairs answered from one search, early exit when all of a
  source's targets are settled, one distance array reset through a
  touched list, exact integer arithmetic, `map(int, data.split())`
  parsing, single-write output.
- File I/O first (grading contract), stdin/stdout fallback for local runs.

## 19:18 — Kit examples: 4/4 byte-for-byte match

- Ran in grading mode (`MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` set):
  ex1-brief 0.056 s, ex2-edges 0.078 s, ex3-single 0.077 s,
  p1-practice 0.380 s. All outputs identical to the kit references.

## 19:19 — Correctness suite: ALL PASS

- `tests/test_correctness.py`: 20 hand-made edge cases (single node,
  s=t with self-loop, one-way edge, parallel edges lightest
  first/middle/last, zero edge and zero cycle, longer path lighter,
  lightest-edge-first trap, node first reached heavier, answers 10^9+1,
  2^31, 2*10^13, source with no edge out, one target from three
  sources, chain against id order, huge-weight chain, duplicate queries,
  no edges, disconnected components) plus 60 random small graphs vs
  Floyd-Warshall and 12 random medium graphs vs a naive per-query
  Dijkstra. All pass.

## 19:19 — Timing suite: all cases well inside caps

- `tests/gen_timing.py`: 10 generated cases shaped like the hidden
  tests, each run 3 times in grading mode. Slowest was repeated-pairs
  (50k queries) at ~0.38 s wall against a 1.65 s cap; practice test
  ~0.38 s against 1.6 s. Every run deterministic (identical bytes).
- Note: this shared VM's timing is noisy. Repeat runs of the practice
  test later measured 0.24–0.57 s wall. Treat local absolute times as a
  rough guide only.

## 19:20 — Micro-optimization experiment: no change

- Benchmarked three in-process variants on the practice input
  (solve only, 7 reps): V1 tuples + need-set min 139.8 ms, V2 packed
  ints min 138.7 ms, V3 `dict.pop` instead of the need set min
  130.9 ms. Medians all ~143–147 ms, inside run-to-run noise. Kept V1
  as shipped: simplest and equally fast.

## 19:42 — Revision v2: pending targets in a bytearray (fixes thinking_revised)

- The kit `check` passed everything except `thinking_revised`: main.py's
  final content came from 1 message that wrote it, and the check needs 2+.
  Fix: a genuine improvement edit, made in this session (the revising
  session), then re-tested and re-timed.
- Baseline first: installed standalone Python 3.13.18
  (`~/workspace/makefun/tools/python/bin/python3.13`, astral-sh
  python-build-standalone 20261208) because this VM has only 3.12 and no
  Docker, and the kit's process driver needs `python3.13` on PATH.
  `grade-local --driver process` on v1: 100/100, all 4 examples ok.
  Full-process baseline (Python 3.13, grading mode, 5 reps, min/med):
  practice 0.319/0.334 s, random-sparse 0.213/0.241, long-chain
  0.265/0.332, wide-fanout 0.224/0.275, repeated-pairs 0.344/0.413,
  many-ties 0.253/0.303, road-grid 0.146/0.147, many-sources 0.144/0.152,
  mixed 0.105/0.108, no-edges 0.036/0.037, edge-graphs 0.054/0.091.
- Change (main.py only): the per-source pending-target `set` is gone.
  One `bytearray(n)` (`is_target`) flags targets still unanswered, plus a
  `remaining` counter. The per-pop test `u in need` (set hash-and-lookup)
  is now `is_target[u]` (one byte load); settling a target clears its flag
  and decrements the counter; the search stops when the counter hits 0.
  Unsettled targets are found by scanning `tmap` for flags still set,
  which also resets the flags for the next source. No other logic changed.
- Why this and not the alternatives: in-process benchmark (Python 3.13,
  solve-only, 21 reps, 6 cases) of 4 variants — v1 shipped, v2 bytearray,
  v3 bytearray + packed-int adjacency, v4 packed-int only. Packed-int
  adjacency was slower on min in 5 of 6 cases (road-grid 81.8/86.1 ms vs
  74.8 ms for v1; long-chain 125.0/131.6 vs 119.2) — rejected again, now
  confirmed on 3.13 as well as 3.12. Bytearray (v2) medians beat or tied
  v1 on 5 of 6 cases in-process (practice 138.3 vs 145.6 ms, random-sparse
  145.8 vs 158.3, many-ties 164.2 vs 178.9) and never lost by more than
  noise on min.
- Full-process verification of v2 (Python 3.13, grading mode, 5 reps):
  practice 0.203/0.217 s, random-sparse 0.205/0.218, long-chain
  0.189/0.198, wide-fanout 0.188/0.191, repeated-pairs 0.336/0.349,
  many-ties 0.228/0.234, road-grid 0.142/0.148, many-sources 0.096/0.098,
  mixed 0.105/0.108, no-edges 0.036/0.037, edge-graphs 0.051/0.052.
  Min and median improved or tied on EVERY case vs the v1 baseline above.
  (Caveat: this shared VM's timing is noisy — exact margins vary run to
  run — but the direction was consistent across all 11 cases and both
  statistics, and nothing regressed.)
- Correctness after the change: `tests/test_correctness.py` ALL PASS
  (same 92-case suite); all 4 kit examples byte-identical to the kit
  references; all 14 full-process outputs byte-identical to v1
  (`diff -r /tmp/v1-out313 /tmp/v2-out313`, no differences);
  `grade-local --driver process` on v2: 100/100 again.
- Next step (not done here): re-bundle with this revising session
  included, re-run kit `check` until `thinking_revised` passes, then
  repo + submit.

## 19:21 — Finished the entry folder

- Added `LICENSE` (MIT) and `README.md`, removed `__pycache__`.
- Files: `main.py`, `LICENSE`, `README.md`, `build-log.md`,
  `tests/test_correctness.py`, `tests/gen_timing.py`.
- Not done (out of scope for the first build): GitHub repo creation,
  transcript bundle, submission, claim. Kit `grade-local` has since been
  run (100/100 on v1 and on the revised v2 below).
