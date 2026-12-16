#!/usr/bin/env python3
"""Run-level statistics for the start-over design (Section 8 of bellah/start-over-research-design.md).

The first-round reports (src/token_report.py) resample test sentences and redraw 3 seeds; a near-identical rerun
then moved single results by 2-6 points with intervals that excluded zero. Here a run is the unit of replication:

  noise    per-cell seed spread, and (with --b) differences between reruns of the same runs -> the noise floor
  compare  arm B minus arm A, paired by (source, target, seed, subset): sign-flip permutation test over runs,
           Wilcoxon, and a hierarchical bootstrap (seeds, then test sentences) for the pooled difference
  holm     Holm-adjust a list of p-values (one family of comparisons)

    python bellah/src/stats.py noise --a bellah/results/s3_ner_lora
    python bellah/src/stats.py noise --a bellah/results/s3_ner_lora --b bellah/results/s3_ner_lora_rerun
    python bellah/src/stats.py compare --a bellah/results/s3_ner_full --b bellah/results/s3_ner_lora --cells in
    python bellah/src/stats.py compare --a results/pos_conv --tag_a lora --b bellah/results/smoke_pos --cells in
    python bellah/src/stats.py holm --p 0.01 0.04 0.03

Works on the first-round folders too (results/*): rows without run_id, tag or subset get them from method/seed.
Reuses read() from src/sib200_report.py and total() from src/token_report.py unchanged.
"""
import argparse
import itertools
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))
from sib200_report import read  # noqa: E402  (reused unchanged)
from token_report import total  # noqa: E402  (reused unchanged)


def rows_of(folder, tag=None):
    rows = read(Path(folder) / "results.jsonl")
    for r in rows:  # first-round rows: no tag/subset; their method name is the arm
        r.setdefault("tag", r.get("method"))
        r.setdefault("subset", 1)
        r.setdefault("train_size", None)
    tags = sorted({r["tag"] for r in rows})
    if tag is None and len(tags) > 1:
        sys.exit(f"{folder} holds several arms {tags}: choose one with --tag_a/--tag_b")
    return [r for r in rows if tag is None or r["tag"] == tag]


def kind(r):
    return "in" if r["tgt"] in r["src"].split("+") else "transfer"


def select(rows, cells, tgts, srcs):
    return [r for r in rows if (cells == "all" or kind(r) == cells) and (not tgts or r["tgt"] in tgts)
            and (not srcs or r["src"] in srcs)]


def task_of(rows):
    return "ner" if rows[0]["metric"] == "f1" else "pos"


def perm_test(d, n=20000, seed=0):
    """Two-sided sign-flip test of mean(d) = 0 over paired runs; exact when there are 16 pairs or fewer."""
    d = np.asarray(d, float)
    obs = abs(d.mean())
    if len(d) <= 16:
        signs = np.array(list(itertools.product([1, -1], repeat=len(d))))
    else:
        signs = np.random.default_rng(seed).choice([1, -1], size=(n, len(d)))
    return float(np.mean(np.abs((signs * d).mean(axis=1)) >= obs - 1e-12))


def wilcoxon(d):
    try:
        from scipy.stats import wilcoxon as w
        return float(w(d).pvalue) if np.any(np.asarray(d) != 0) else 1.0
    except Exception:
        return None


def hier_boot(task, cells, n=2000, seed=0):
    """cells: list of (A, B), each seeds x sentences x k counts with seeds paired. Each resample redraws seeds
    (with replacement, same draw for both arms) and test sentences (same draw for both arms). Returns the
    bootstrap distribution of the pooled (mean over cells) difference B - A."""
    rng = np.random.default_rng(seed)
    pooled = np.zeros(n)
    for A, B in cells:
        s, m = A.shape[0], A.shape[1]
        sent = rng.integers(0, m, size=(n, m))
        pick = rng.integers(0, s, size=(n, s))
        diff = np.stack([total(task, B[i][sent]) - total(task, A[i][sent]) for i in range(s)])  # seeds x n
        pooled += diff[pick, np.arange(n)[:, None]].mean(axis=1)
    return pooled / len(cells)


def holm(p):
    p = np.asarray(p, float)
    order = np.argsort(p)
    adj = np.empty_like(p)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(p) - rank) * p[i]))
        adj[i] = running
    return adj


def cmd_compare(a):
    ra = select(rows_of(a.a, a.tag_a), a.cells, a.tgts, a.srcs)
    rb = select(rows_of(a.b, a.tag_b), a.cells, a.tgts, a.srcs)
    key = lambda r: (r["src"], r["tgt"], r["seed"], r["subset"], r["train_size"])  # noqa: E731
    ia, ib = {key(r): r for r in ra}, {key(r): r for r in rb}
    common = sorted(set(ia) & set(ib), key=str)
    if not common:
        sys.exit("no paired runs: check --cells, --tgts, --srcs and the tags")
    task = task_of(ra)
    d = np.array([ib[k]["score"] - ia[k]["score"] for k in common]) * 100
    by_cell = defaultdict(list)
    for k in common:
        by_cell[k[:2] + k[4:]].append(k)
    cells = [(np.array([ia[k]["items"] for k in ks], float), np.array([ib[k]["items"] for k in ks], float))
             for ks in by_cell.values()]
    bad = [c for c, (A, B) in zip(by_cell, cells) if A.shape != B.shape]
    if bad:
        sys.exit(f"cells {bad}: the two arms were scored on different test sentences (a smoke or --limit run?)")
    dist = hier_boot(task, cells, n=a.n_boot) * 100
    lo, hi = np.percentile(dist, [2.5, 97.5])
    print(f"B ({a.b} {a.tag_b or ''}) minus A ({a.a} {a.tag_a or ''}), cells: {a.cells}, metric points")
    print(f"paired runs {len(common)} in {len(cells)} cells; unpaired: A {len(ia) - len(common)}, "
          f"B {len(ib) - len(common)}")
    print(f"mean difference over runs   {d.mean():+.2f}  (sd {d.std(ddof=1) if len(d) > 1 else 0:.2f})")
    print(f"pooled over cells (equal weight) {np.mean([np.mean([ib[k]['score'] - ia[k]['score'] for k in ks]) * 100 for ks in by_cell.values()]):+.2f}, "
          f"95% CI [{lo:+.2f}, {hi:+.2f}] (hierarchical bootstrap: seeds, then sentences)")
    print(f"sign-flip permutation p = {perm_test(d):.4f}; Wilcoxon p = {wilcoxon(d)}")
    print("\nper cell (source -> target): mean difference, runs")
    for c, ks in sorted(by_cell.items(), key=str):
        print(f"  {c[0]:>12} -> {c[1]:<4} n={c[2]}  {np.mean([ib[k]['score'] - ia[k]['score'] for k in ks]) * 100:+.2f}  ({len(ks)})")


def cmd_noise(a):
    ra = select(rows_of(a.a, a.tag_a), a.cells, a.tgts, a.srcs)
    cell = defaultdict(list)
    for r in ra:
        cell[(r["src"], r["tgt"], r["train_size"])].append(r["score"] * 100)
    sds = {c: np.std(v, ddof=1) for c, v in cell.items() if len(v) > 1}
    print(f"seed spread in {a.a}: {len(sds)} cells with 2+ runs")
    for k in ("in", "transfer"):
        v = [sd for c, sd in sds.items() if (c[1] in c[0].split("+")) == (k == "in")]
        if v:
            pooled = float(np.sqrt(np.mean(np.square(v))))
            print(f"  {k:<8} pooled seed SD {pooled:.2f}; two runs of the same cell differ by up to about "
                  f"{1.96 * np.sqrt(2) * pooled:.2f} points (95%)")
    if not a.b:
        return
    rb = select(rows_of(a.b, a.tag_b), a.cells, a.tgts, a.srcs)
    key = lambda r: (r["src"], r["tgt"], r["seed"], r["subset"], r["train_size"])  # noqa: E731
    ia, ib = {key(r): r for r in ra}, {key(r): r for r in rb}
    common = sorted(set(ia) & set(ib), key=str)
    print(f"\nreruns (same source, target, seed, subset) in {a.b}: {len(common)} pairs")
    for k in ("in", "transfer"):
        d = np.array([(ib[c]["score"] - ia[c]["score"]) * 100 for c in common if (c[1] in c[0].split("+")) == (k == "in")])
        if len(d):
            print(f"  {k:<8} mean {d.mean():+.2f}, sd {d.std():.2f}, 95% of |difference| below "
                  f"{np.percentile(np.abs(d), 95):.2f}, largest {np.abs(d).max():.2f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("compare", "noise"):
        p = sub.add_parser(name)
        p.add_argument("--a", required=True)
        p.add_argument("--b", required=(name == "compare"))
        p.add_argument("--tag_a")
        p.add_argument("--tag_b")
        p.add_argument("--cells", default="all", choices=["in", "transfer", "all"])
        p.add_argument("--tgts", nargs="+")
        p.add_argument("--srcs", nargs="+")
        p.add_argument("--n_boot", type=int, default=2000)
    p = sub.add_parser("holm")
    p.add_argument("--p", nargs="+", type=float, required=True)
    a = ap.parse_args()
    if a.cmd == "holm":
        for raw, adj in zip(a.p, holm(a.p)):
            print(f"{raw:.4f} -> {adj:.4f}")
    else:
        {"compare": cmd_compare, "noise": cmd_noise}[a.cmd](a)


if __name__ == "__main__":
    main()
