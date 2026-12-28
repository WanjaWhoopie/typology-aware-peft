#!/usr/bin/env python3
"""Does this machine give the same scores as the logged runs? Compares repeated runs with the originals, run by run.

Every run in --runs that is also in --against (same run_id) must have the same GPU type and the same PyTorch and CUDA
versions, and its best dev score and its test scores must agree to within 0.1 points (preregistration.md, Section 5
and Section 11, item 10). Exits with an error if they do not, or if there is nothing to compare.

    python bellah/src/check_machine.py --runs <root>/t4_check --against bellah/results/s3_base_ner
"""
import argparse
import json
import sys
from pathlib import Path

TOLERANCE = 0.1  # points


def read(path):
    return [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", required=True)
    ap.add_argument("--against", required=True)
    a = ap.parse_args()
    old = {r["run_id"]: r for r in read(Path(a.against) / "runs.jsonl")}
    old_test = {(r["run_id"], r["tgt"]): r["score"] for r in read(Path(a.against) / "results.jsonl")}
    path = Path(a.runs) / "runs.jsonl"
    new = [r for r in read(path) if r["run_id"] in old] if path.exists() else []
    if not new:
        sys.exit(f"CHECK FAILED: no finished run in {a.runs} that is also in {a.against}")
    problems = []
    for r in new:
        o = old[r["run_id"]]
        print(r["run_id"])
        for k in ("gpu", "torch", "cuda", "transformers", "peft", "data_digest"):
            if r[k] != o[k]:
                problems.append(f"{k} is {r[k]}, was {o[k]}")
        pairs = [("best dev", r["best_dev"], o["best_dev"])]
        pairs += [(f"test {x['tgt']}", x["score"], old_test[x["run_id"], x["tgt"]])
                  for x in read(Path(a.runs) / "results.jsonl") if (x["run_id"], x["tgt"]) in old_test and x["run_id"] == r["run_id"]]
        for name, now, then in pairs:
            gap = 100 * abs(now - then)
            print(f"  {name}: {100 * now:.3f} here, {100 * then:.3f} logged, difference {gap:.3f} points")
            if gap > TOLERANCE:
                problems.append(f"{name} differs by {gap:.3f} points")
    if problems:
        sys.exit("CHECK FAILED: " + "; ".join(problems) + ". Do not run the batches on this machine.")
    print("CHECK PASSED: this machine repeats the logged run.")


if __name__ == "__main__":
    main()
