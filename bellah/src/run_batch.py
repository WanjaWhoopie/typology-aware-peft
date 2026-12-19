#!/usr/bin/env python3
"""Run a batch of commands on the GPUs of one machine (one job per GPU at a time), and collect the results.

A batch file (bellah/batches/*.txt) has one command per line; blank lines and # comments are skipped, and {ROOT} is
replaced by --root. Each GPU gets a worker that takes the next command, with CUDA_VISIBLE_DEVICES set to that GPU.
train.py skips runs already in its --out folder and appends its results under a file lock, so commands can share
an --out folder and a batch can be rerun.

  run        run a batch; each command's output goes to <root>/logs/<n>.log and its outcome to
             <root>/batch_status.jsonl. No new command starts after --hours (Kaggle stops a session at 12 hours).
  remaining  the commands of a batch that did not finish in any of the given sessions, as a new batch file
  merge      copy finished runs from downloaded session folders into one results folder, never overwriting

    python bellah/src/run_batch.py run --batch bellah/batches/b0_checks.txt --root /kaggle/working/bellah_results
    python bellah/src/run_batch.py remaining --batch bellah/batches/b2a_lr_ner.txt --status s1/batch_status.jsonl
    python bellah/src/run_batch.py merge --into bellah/results --sessions ~/Downloads/session1 ~/Downloads/session2
"""
import argparse
import json
import os
import queue
import shlex
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]  # commands run from the repository root


def read_batch(path):
    lines = [l.strip() for l in Path(path).read_text(encoding="utf-8").splitlines()]
    return [l for l in lines if l and not l.startswith("#")]


def cmd_run(a):
    root = Path(a.root)
    (root / "logs").mkdir(parents=True, exist_ok=True)
    lines = read_batch(a.batch)
    todo = queue.Queue()
    for n, line in enumerate(lines, 1):
        todo.put((n, line))
    lock, t0 = threading.Lock(), time.time()
    status_f = root / "batch_status.jsonl"

    def record(entry):
        with lock:
            with open(status_f, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")

    def worker(gpu):
        while True:
            try:
                n, line = todo.get_nowait()
            except queue.Empty:
                return
            if time.time() - t0 > a.hours * 3600:
                record({"batch": a.batch, "n": n, "line": line, "gpu": gpu, "returncode": None,
                        "note": f"not started: past the {a.hours} h limit"})
                continue
            argv = shlex.split(line.replace("{ROOT}", str(root)))
            if argv[0] == "python":
                argv[0] = sys.executable
            env = {**os.environ, "CUDA_VISIBLE_DEVICES": str(gpu), "PYTHONUNBUFFERED": "1"}
            start = time.time()
            print(f"[gpu {gpu}] start {n}/{len(lines)}: {line[:150]}", flush=True)
            with open(root / "logs" / f"{Path(a.batch).stem}_{n:03d}.log", "w", encoding="utf-8") as log:
                rc = subprocess.run(argv, stdout=log, stderr=subprocess.STDOUT, env=env, cwd=REPO).returncode
            took = time.time() - start
            record({"batch": a.batch, "n": n, "line": line, "gpu": gpu, "returncode": rc,
                    "started": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(start)), "seconds": round(took, 1)})
            print(f"[gpu {gpu}] {'done' if rc == 0 else f'FAILED (exit {rc})'} {n}/{len(lines)} in {took / 60:.1f} min; "
                  f"{(time.time() - t0) / 3600:.2f} h elapsed", flush=True)

    threads = [threading.Thread(target=worker, args=(g,)) for g in a.gpus]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    rows = [json.loads(l) for l in status_f.read_text(encoding="utf-8").splitlines() if l.strip()]
    rows = [r for r in rows if r["batch"] == a.batch]
    ok = {r["n"] for r in rows if r["returncode"] == 0}
    print(f"\nbatch {a.batch}: {len(ok)} of {len(lines)} commands finished in {(time.time() - t0) / 3600:.2f} h; "
          f"failed: {sorted({r['n'] for r in rows if r['returncode'] not in (0, None)} - ok) or 'none'}; "
          f"not started: {sorted({r['n'] for r in rows if r['returncode'] is None} - ok) or 'none'}")


def cmd_remaining(a):
    done = set()
    for s in a.status:
        for l in Path(s).read_text(encoding="utf-8").splitlines():
            r = json.loads(l) if l.strip() else {}
            if r.get("returncode") == 0:
                done.add(r["line"])
    rest = [l for l in read_batch(a.batch) if l not in done]
    print(f"# remaining from {a.batch}: {len(rest)} commands not finished in {', '.join(a.status)}")
    print("\n".join(rest))


def read_jsonl(path):
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()] if path.exists() else []


def cmd_merge(a):
    into = Path(a.into)
    for sess in map(Path, a.sessions):
        status = read_jsonl(sess / "batch_status.jsonl")
        name = (f"{Path(status[0]['batch']).stem}_{status[0].get('started', '').replace(':', '')}" if status
                else sess.resolve().name)  # every Kaggle zip unzips to bellah_results, so name it by its batch
        run_dirs = sorted(f.parent for f in sess.rglob("runs.jsonl"))
        for runs_f in [d / "runs.jsonl" for d in run_dirs]:
            src, dst = runs_f.parent, into / runs_f.parent.relative_to(sess)
            dst.mkdir(parents=True, exist_ok=True)
            have = {r["run_id"] for r in read_jsonl(dst / "runs.jsonl")}
            runs = [r for r in read_jsonl(runs_f) if r["run_id"] not in have]
            new_ids = {r["run_id"] for r in runs}
            last = {}  # a crash between the two appends can leave rows of a rerun job twice: keep the last
            for r in read_jsonl(src / "results.jsonl"):
                if r["run_id"] in new_ids:
                    last[(r["run_id"], r["tgt"])] = r
            with open(dst / "results.jsonl", "a", encoding="utf-8") as f:
                f.writelines(json.dumps(r) + "\n" for r in last.values())
            with open(dst / "runs.jsonl", "a", encoding="utf-8") as f:
                f.writelines(json.dumps(r) + "\n" for r in runs)
            with open(dst / "sessions.jsonl", "a", encoding="utf-8") as f:
                f.writelines(json.dumps({**r, "merged_from": name}) + "\n" for r in read_jsonl(src / "sessions.jsonl"))
            safe_ids = {i.replace("/", "-") for i in new_ids}  # train.py names these folders this way
            for sub in ("adapters", "preds"):
                for d in sorted((src / sub).glob("*")) if (src / sub).exists() else []:
                    if d.name in safe_ids and not (dst / sub / d.name).exists():
                        shutil.copytree(d, dst / sub / d.name)
            print(f"{name}: {runs_f.parent.relative_to(sess)}: {len(runs)} new runs "
                  f"({len(read_jsonl(runs_f)) - len(runs)} already present), {len(last)} result rows")
        for f in [p for p in sess.rglob("*") if p.is_file() and p.suffix in (".csv", ".md")
                  and not any(d in p.parents for d in run_dirs)]:  # e.g. exposure/exposure.csv
            dst = into / f.relative_to(sess)
            if dst.exists():
                print(f"{name}: kept the existing {dst} (not overwritten)")
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dst)
            for side in [f.parent / "sentences.jsonl"]:
                if side.exists() and not (dst.parent / side.name).exists():
                    shutil.copy2(side, dst.parent / side.name)
            print(f"{name}: copied {f.relative_to(sess)}")
        logs = into / "_sessions" / name
        for f in [sess / "batch_status.jsonl", *sorted((sess / "logs").glob("*.log"))]:
            if f.exists():
                (logs / f.relative_to(sess)).parent.mkdir(parents=True, exist_ok=True)
                if not (logs / f.relative_to(sess)).exists():
                    shutil.copy2(f, logs / f.relative_to(sess))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run")
    p.add_argument("--batch", required=True)
    p.add_argument("--root", required=True)
    p.add_argument("--gpus", nargs="+", type=int, default=[0])
    p.add_argument("--hours", type=float, default=10.5, help="start no new command after this many hours")
    p = sub.add_parser("remaining")
    p.add_argument("--batch", required=True)
    p.add_argument("--status", nargs="+", required=True)
    p = sub.add_parser("merge")
    p.add_argument("--into", required=True)
    p.add_argument("--sessions", nargs="+", required=True)
    a = ap.parse_args()
    {"run": cmd_run, "remaining": cmd_remaining, "merge": cmd_merge}[a.cmd](a)


if __name__ == "__main__":
    main()
