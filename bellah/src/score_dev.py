#!/usr/bin/env python3
"""Score saved LoRA models on the dev sets of every sample language (RQ2; preregistration.md, Section 11, item 8).

train.py scores dev only for the training language, but RQ2 chooses a source language or a placement on the dev set
of the *target* language. This script loads each saved adapter, scores it on all 12 dev sets with train.py's own
evaluate(), and never scores a test set.

Self-check: a model's score on its own language's dev set must repeat the best_dev that train.py logged, to within
0.1 points. A model that does not is flagged (own_dev_ok false), the script exits with an error at the end, and
rq2.py refuses to use the scores.

A pooled model (trained with --pool on several languages) is scored only on the languages it was not trained on. Its
self-check uses the dev sentences train.py selected it on: --dev_size of each training language, in the same order.

    python bellah/src/score_dev.py --task ner --runs_dir "/kaggle/input/**/rq2_adapters/ner" --seeds 1 \\
        --out /kaggle/working/bellah_results/s4_dev_ner

--runs_dir is a results folder: runs.jsonl plus adapters/<run_id>/. It may contain ** (the first match is used).
The output has the same layout as train.py's (runs.jsonl, results.jsonl), so finished models are skipped on a rerun
and run_batch.py merge works. Every result row has "split": "dev".
"""
import argparse
import gc
import glob
import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")  # as train.py: must be set before CUDA starts

import torch  # noqa: E402
from transformers import AutoTokenizer  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import masakhane_data as D  # noqa: E402
import train as T  # noqa: E402  (model loading, evaluation and logging are reused unchanged)

TOLERANCE = 0.001  # 0.1 points


def find_runs_dir(pattern):
    hits = sorted(p for p in glob.glob(pattern, recursive=True) if (Path(p) / "runs.jsonl").exists())
    if not hits:
        sys.exit(f"no folder with a runs.jsonl matches {pattern!r}")
    if len(hits) > 1:
        sys.exit(f"{pattern!r} matches several folders, name one: {hits}")
    return Path(hits[0])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--task", required=True, choices=["ner", "pos"])
    ap.add_argument("--runs_dir", required=True, help="folder with runs.jsonl and adapters/; ** is allowed")
    ap.add_argument("--seeds", nargs="+", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--langs", nargs="+", default=D.SAMPLE, choices=D.LANGS, help="dev sets to score")
    ap.add_argument("--model", default=T.MODEL)
    ap.add_argument("--max_len", type=int, default=256)
    ap.add_argument("--raw", default=str(T.REPO / "data" / "raw"))
    ap.add_argument("--limit", type=int, default=None, help="cap every dev set (pipeline tests only)")
    args = ap.parse_args()
    args.revision = T.MODEL_REVISION if args.model == T.MODEL else None
    metric = "f1" if args.task == "ner" else "acc"

    src_dir = find_runs_dir(args.runs_dir)
    runs = [json.loads(l) for l in (src_dir / "runs.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    runs = [r for r in runs if r["task"] == args.task and r["method"] == "lora" and r["seed"] in args.seeds]
    missing = [r["run_id"] for r in runs if not (src_dir / "adapters" / r["run_id"] / "adapter_model.safetensors").exists()]
    if missing or not runs:
        sys.exit(f"{src_dir}: {len(runs)} LoRA runs for seeds {args.seeds}, {len(missing)} without weights: {missing[:5]}")

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    runs_f = out / "runs.jsonl"
    done = {json.loads(l)["run_id"] for l in runs_f.read_text().splitlines()} if runs_f.exists() else set()
    todo = [r for r in runs if r["run_id"] not in done]
    print(f"{len(todo)} models to score ({len(runs) - len(todo)} already finished) from {src_dir}", flush=True)
    if not todo:
        return

    torch.use_deterministic_algorithms(True, warn_only=True)
    torch.backends.cudnn.benchmark = False
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    amp_dtype = torch.float16 if device.type == "cuda" else None  # fp16, as in every training run
    env = T.env_info(device, amp_dtype)
    T.append_lines(out / "sessions.jsonl", [json.dumps({"started": time.strftime("%Y-%m-%dT%H:%M:%S"),
                                                        "args": vars(args), **env}) + "\n"])
    tok = AutoTokenizer.from_pretrained(args.model, revision=args.revision)
    collate = T.make_collate(tok)
    labels = D.labels_for(args.task)
    l2i = {c: i for i, c in enumerate(labels)}
    fetcher, dev, raw = D.Fetcher(args.raw), {}, {}
    pooled_langs = [l for r in todo if "+" in r["src"] for l in r["src"].split("+")]
    for lang in dict.fromkeys([*args.langs, *pooled_langs]):
        raw[lang] = (D.load_ner if args.task == "ner" else D.load_pos)(lang, fetcher)["validation"]
        dev[lang] = D.encode(raw[lang][:args.limit], tok, l2i, args.max_len)  # dev only: the test split is not encoded

    def pooled_dev(r):  # as load_task and train_one in training
        sents = []
        for l in r["src"].split("+"):
            part = raw[l][:args.limit] if args.limit else D.subsample(raw[l], r["dev_size"], l, r["subset"], 1)
            sents += D.encode(part, tok, l2i, args.max_len)
        return sents

    bad = []
    for i, r in enumerate(todo, 1):
        t0 = time.time()
        args.init_from = str(src_dir / "adapters" / r["run_id"])
        model, _ = T.load_model(args, labels, 0, 0, r["seed"])
        model.to(device)
        rows, srcs = [], r["src"].split("+")
        for tgt in (args.langs if len(srcs) == 1 else [l for l in args.langs if l not in srcs]):
            s = T.evaluate(args.task, model, dev[tgt], labels, collate, device, amp_dtype)
            rows.append({"run_id": r["run_id"], "task": args.task, "tag": r["tag"], "method": "lora", "src": r["src"],
                         "tgt": tgt, "seed": r["seed"], "subset": r["subset"], "train_size": r["train_size"],
                         "split": "dev", "metric": metric, **s})
        if len(srcs) == 1:
            own = next((x["score"] for x in rows if x["tgt"] == r["src"]), None)
        else:
            own = T.evaluate(args.task, model, pooled_dev(r), labels, collate, device, amp_dtype)["score"]
        ok = None if own is None or args.limit else abs(own - r["best_dev"]) <= TOLERANCE
        if ok is False:
            bad.append(r["run_id"])
        T.append_lines(out / "results.jsonl", [json.dumps(x, default=float) + "\n" for x in rows])
        T.append_lines(runs_f, [json.dumps({  # written last, so a crash scores this model again
            "run_id": r["run_id"], "task": args.task, "tag": r["tag"], "method": "lora", "src": r["src"],
            "seed": r["seed"], "split": "dev", "best_dev": r["best_dev"], "own_dev": own, "own_dev_ok": ok,
            "best_epoch": r["best_epoch"], "trained_on_gpu": r["gpu"], "seconds": time.time() - t0,
            "peak_mem_gb": torch.cuda.max_memory_allocated() / 1e9 if device.type == "cuda" else None,
            "limit": args.limit, "data_digest": fetcher.digest(), **env}, default=float) + "\n"])
        print(f"[{i}/{len(todo)}] {r['run_id']}: own dev {own if own is None else round(own, 5)}, logged "
              f"{r['best_dev']:.5f}{'' if ok is not False else '  MISMATCH'}; {time.time() - t0:.0f}s", flush=True)
        del model
        gc.collect()
        if device.type == "cuda":
            torch.cuda.empty_cache()
    if bad:
        sys.exit(f"{len(bad)} models do not repeat their logged dev score: {bad}")
    print(f"Done. Dev scores in {out}")


if __name__ == "__main__":
    main()
