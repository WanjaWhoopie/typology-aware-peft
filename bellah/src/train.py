#!/usr/bin/env python3
"""NER and POS training for the start-over design (Steps 3-5). Builds on src/token_baseline.py, which stays as it
is; its collate, scoring and seeding functions are imported from there unchanged.

What is new compared with src/token_baseline.py:
  - 20 MasakhaNER 2.0 / MasakhaPOS languages, pinned and checksummed (masakhane_data.py); Amharic is not included
  - methods: full fine-tuning, LoRA and AdaLoRA; LoRA on chosen module groups (qv, attn, ffn, all) and layer bands
    (e.g. 1-8), with an option to match another set-up's parameter count (peft_setup.py)
  - one run can train on several languages pooled (--pool) or continue from a saved source adapter (--init_from)
  - few-shot: several fixed training subsets (--subsets) and a small dev set (--dev_size), independent of the seed
  - deterministic algorithms on, precision fixed (fp16 by default on every GPU, so T4, L4 and A100 runs match)
  - every run saves its adapter and the top-2 predictions of every subword on every test set
  - one log line per run with versions, GPU, git commit, data checksum digest, memory, time and dev history;
    each session is appended to sessions.jsonl (meta.json is no longer overwritten)

    python bellah/src/train.py --task pos --smoke
    python bellah/src/train.py --task ner --method lora --lora_r 32 --train_langs swa zul --out bellah/results/s3_ner_lora
    python bellah/src/train.py --task ner --method lora --lora_layers 1-8 --lora_budget_ref qv:all:32 \\
        --train_langs zul --train_size 100 --subsets 1 2 3 --dev_size 100 --seeds 1 2 --out bellah/results/s4_bands
    python bellah/src/train.py --task ner --method lora --lora_r 32 --train_langs zul --train_size 100 --dev_size 100 \\
        --init_from "bellah/results/s3_ner_lora/adapters/ner__lora__qv_Lall_r32__swa__nall__sub1__seed{seed}" \\
        --tag fewshot_from_swa --out bellah/results/s3_fewshot

Results go to <out>/results.jsonl (one row per run and test language, with per-sentence counts for the bootstrap)
and <out>/runs.jsonl (one row per run). A run is skipped if its run_id is already in runs.jsonl, so an interrupted
session resumes where it stopped.
"""
import os

os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")  # must be set before CUDA starts: deterministic cuBLAS

import argparse  # noqa: E402
import gc  # noqa: E402
import json  # noqa: E402
import platform  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

try:
    import fcntl  # noqa: E402
except ImportError:  # Windows: no locking, so give each job its own --out there
    fcntl = None

import numpy as np  # noqa: E402
import torch  # noqa: E402
from torch.utils.data import DataLoader  # noqa: E402
from transformers import AutoModelForTokenClassification, AutoTokenizer, get_linear_schedule_with_warmup  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(HERE))
from token_baseline import make_collate, score, set_seed  # noqa: E402  (reused unchanged)

import masakhane_data as D  # noqa: E402
import peft_setup as P  # noqa: E402

MODEL = "Davlan/afro-xlmr-large-76L"
MODEL_REVISION = "14a5ee38911f7f9992cf7a1c5fcd1588d9d14319"  # Hugging Face commit, last changed 2025-01-12


def append_lines(path, lines):
    """Append whole lines under an exclusive lock, so two jobs (one per GPU) can share one --out folder."""
    with open(path, "a", encoding="utf-8") as f:
        if fcntl:
            fcntl.flock(f, fcntl.LOCK_EX)  # released when the file closes
        f.write("".join(lines))


def git_state():
    try:
        commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True,
                                timeout=10).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "src", "bellah/src"],
                               capture_output=True, text=True, timeout=10).stdout.strip()
        return {"git_commit": commit or None, "code_changed_since_commit": bool(dirty)}
    except Exception:
        return {"git_commit": None, "code_changed_since_commit": None}


def env_info(device, amp_dtype):
    import peft
    import transformers
    cuda = device.type == "cuda"
    return {"python": platform.python_version(), "torch": torch.__version__,
            "transformers": transformers.__version__, "peft": peft.__version__,
            "cuda": torch.version.cuda, "gpu": torch.cuda.get_device_name(0) if cuda else None,
            "gpu_capability": ".".join(map(str, torch.cuda.get_device_capability(0))) if cuda else None,
            "amp": str(amp_dtype), "deterministic": torch.are_deterministic_algorithms_enabled(),
            "cublas_workspace": os.environ.get("CUBLAS_WORKSPACE_CONFIG"), **git_state()}


def auto_tag(args):
    if args.method == "full":
        return "full"
    rank = f"b{args.lora_budget_ref.replace(':', '-')}" if args.lora_budget_ref else f"r{args.lora_r}"
    return f"{args.lora_targets}_L{args.lora_layers.replace(',', '+')}_{rank}"


def make_run_id(args, srcs, subset, seed):
    parts = [args.task, args.method, args.tag, "+".join(srcs), f"n{args.train_size or 'all'}", f"sub{subset}",
             f"seed{seed}"]
    return "__".join(parts)


@torch.no_grad()
def evaluate(task, model, examples, labels, collate, device, amp_dtype, keep=False, bs=64):
    """Word-level score from the first subword of each word (as src/token_baseline.py). With keep=True, also the
    top-2 labels and probabilities of every subword with its word index, for later readout analyses."""
    model.eval()
    preds, top_ids, top_p, wids, ptr = [], [], [], [], [0]
    for i in range(0, len(examples), bs):
        chunk = examples[i:i + bs]
        batch = {k: v.to(device) for k, v in collate(chunk).items()}
        batch.pop("labels")
        with torch.autocast(device_type=device.type, dtype=amp_dtype, enabled=amp_dtype is not None):
            logits = model(**batch).logits
        arg = logits.argmax(-1).cpu().numpy()
        if keep:
            p2, i2 = logits.float().softmax(-1).topk(2, dim=-1)
            p2, i2 = p2.cpu().numpy(), i2.cpu().numpy()
        for j, ex in enumerate(chunk):
            n = len(ex["input_ids"])
            preds.append([labels[p] for p, g in zip(arg[j, :n], ex["labels"]) if g != -100])
            if keep:
                w = np.asarray(ex["word_ids"])
                m = w >= 0
                top_ids.append(i2[j, :n][m])
                top_p.append(p2[j, :n][m])
                wids.append(w[m])
                ptr.append(ptr[-1] + int(m.sum()))
    gold = [e["tags"] for e in examples]
    fill = "O" if task == "ner" else "X"  # words cut off by truncation count as wrong
    out = score(task, gold, [p + [fill] * (len(g) - len(p)) for p, g in zip(preds, gold)])
    if keep:
        out["_preds"] = {"top_ids": np.concatenate(top_ids).astype(np.int8),
                         "top_p": np.concatenate(top_p).astype(np.float16),
                         "word_ids": np.concatenate(wids).astype(np.int16), "sent_ptr": np.asarray(ptr, np.int32)}
    return out


def load_model(args, labels, n_steps, budget_steps, seed):
    base = AutoModelForTokenClassification.from_pretrained(
        args.model, revision=args.revision, num_labels=len(labels), id2label=dict(enumerate(labels)),
        label2id={c: i for i, c in enumerate(labels)})
    if not args.init_from:
        return P.build(base, args.method, args, budget_steps)
    from peft import PeftModel
    path = Path(args.init_from.format(seed=seed))
    model = PeftModel.from_pretrained(base, path, is_trainable=True)
    cfg = model.peft_config["default"]
    return model, {"init_from": str(path), "lora_r": cfg.r, "lora_modules": len(cfg.target_modules)}


def train_one(srcs, subset, seed, data, labels, tok, args, device, amp_dtype, out, rid):
    set_seed(seed)
    collate = make_collate(tok)
    train = [e for l in srcs for e in data[l]["train"]]
    dev = [e for l in srcs for e in data[l]["validation"]]
    loader = DataLoader(train, batch_size=args.bs, shuffle=True, collate_fn=collate,
                        generator=torch.Generator().manual_seed(seed))
    total = len(loader) * args.epochs
    min_epoch = min(args.budget_epochs, args.epochs) if args.method == "adalora" else 0
    model, info = load_model(args, labels, total, len(loader) * max(min_epoch, 1), seed)
    model.to(device)
    params = [p for p in model.parameters() if p.requires_grad]
    trainable = {n for n, p in model.named_parameters() if p.requires_grad}
    n_train, n_all = sum(p.numel() for p in params), sum(p.numel() for p in model.parameters())
    opt = torch.optim.AdamW(params, lr=args.lr, weight_decay=0.01)
    sched = get_linear_schedule_with_warmup(opt, int(0.1 * total), total)
    scaler = torch.amp.GradScaler(device.type, enabled=(amp_dtype == torch.float16))
    if device.type == "cuda":
        torch.cuda.reset_peak_memory_stats()
    t0, step, history, skipped, ada_step = time.time(), 0, [], 0, 0
    best, best_epoch, best_state, epochs_run = -1.0, 0, None, 0
    for epoch in range(1, args.epochs + 1):
        epochs_run = epoch
        model.train()
        for batch in loader:
            batch = {k: v.to(device) for k, v in batch.items()}
            with torch.autocast(device_type=device.type, dtype=amp_dtype, enabled=amp_dtype is not None):
                loss = model(**batch).loss
            scaler.scale(loss).backward()
            scaler.unscale_(opt)
            norm = torch.nn.utils.clip_grad_norm_(params, 1.0)
            scaler.step(opt)
            scaler.update()
            if args.method == "adalora":
                # AdaLoRA's schedule counts its own steps. An fp16 overflow step (the scaler skips it; the gradients
                # are not finite) is left out entirely: it neither feeds the importance scores nor advances the
                # schedule. (Zeroing those gradients instead left all-zero scores, and pruned every rank.)
                if torch.isfinite(norm):
                    model.base_model.update_and_allocate(ada_step)
                    ada_step += 1
                else:
                    skipped += 1
            opt.zero_grad(set_to_none=True)
            sched.step()
            step += 1
        dev_r = evaluate(args.task, model, dev, labels, collate, device, amp_dtype)
        history.append(round(dev_r["score"], 5))
        print(f"    epoch {epoch:2d}  loss {loss.item():.3f}  dev {args.metric} {dev_r['score']:.3f}", flush=True)
        if epoch < min_epoch or (args.method == "adalora" and not P.adalora_budget_fixed(model, ada_step)):
            continue  # AdaLoRA: only checkpoints after its final budget step are eligible
        if dev_r["score"] > best:
            best, best_epoch = dev_r["score"], epoch
            best_state = {n: p.detach().cpu().clone() for n, p in model.named_parameters() if n in trainable}
        elif args.patience and epoch - best_epoch >= args.patience:
            print(f"    early stop: no dev improvement for {args.patience} epochs", flush=True)
            break
    if best_state is None:  # AdaLoRA never reached its final budget step (e.g. a smoke run): keep the last epoch
        best, best_epoch = dev_r["score"], epochs_run
        print("    WARNING: AdaLoRA did not reach its final budget step; the last epoch is kept and the run is "
              "flagged (adalora_budget_reached false).", flush=True)
    else:
        model.load_state_dict(best_state, strict=False)
    seconds = time.time() - t0
    peak = torch.cuda.max_memory_allocated() / 1e9 if device.type == "cuda" else None
    if args.method == "adalora":
        info["adalora_effective_params"] = P.adalora_effective_params(model)
        info["adalora_skipped_steps"] = skipped
        info["adalora_steps"] = ada_step
        info["adalora_budget_reached"] = P.adalora_budget_fixed(model, ada_step)
    safe = rid.replace("/", "-")
    if args.method != "full" and not args.no_adapter:
        model.save_pretrained(out / "adapters" / safe)

    rows = []
    for tgt in ([] if args.no_test else args.eval_langs):
        r = evaluate(args.task, model, data[tgt]["test"], labels, collate, device, amp_dtype, keep=not args.no_preds)
        pr = r.pop("_preds", None)
        if pr is not None:
            (out / "preds" / safe).mkdir(parents=True, exist_ok=True)
            np.savez_compressed(out / "preds" / safe / f"{tgt}.npz", **pr)
        rows.append({"run_id": rid, "task": args.task, "model": args.model, "method": args.method, "tag": args.tag,
                     "src": "+".join(srcs), "tgt": tgt, "seed": seed, "subset": subset,
                     "train_size": args.train_size, "metric": args.metric, **r})
    run = {"run_id": rid, "task": args.task, "model": args.model, "revision": args.revision, "method": args.method, "tag": args.tag,
           "src": "+".join(srcs), "seed": seed, "subset": subset, "train_size": args.train_size,
           "dev_size": args.dev_size, "init_from": args.init_from, "lr": args.lr, "epochs": args.epochs,
           "patience": args.patience, "bs": args.bs, "max_len": args.max_len, "n_params": n_all,
           "n_trainable": n_train, "trainable_pct": 100 * n_train / n_all, **info, "peak_mem_gb": peak,
           "seconds": seconds, "seconds_per_epoch": seconds / epochs_run, "epochs_run": epochs_run,
           "best_epoch": best_epoch, "best_dev": best, "dev_history": history, "collapsed": best < args.collapse,
           "train_sentences": len(train), "dev_sentences": len(dev), "data_digest": args.data_digest, **args.env}
    if run["collapsed"]:
        print(f"    WARNING: best dev {args.metric} {best:.3f} is below {args.collapse}: the run likely collapsed. "
              "It is kept and flagged, not dropped.", flush=True)
    del model, opt, best_state
    gc.collect()
    if device.type == "cuda":
        torch.cuda.empty_cache()
    return run, rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--task", required=True, choices=["ner", "pos"])
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--model_revision", default=None,
                    help=f"Hugging Face commit of the model (default for {MODEL}: {MODEL_REVISION[:10]})")
    ap.add_argument("--method", default="lora", choices=["full", "lora", "adalora"])
    ap.add_argument("--train_langs", nargs="+", default=D.CORE, choices=D.LANGS,
                    help="each is its own run (source), unless --pool")
    ap.add_argument("--pool", action="store_true", help="one run on all --train_langs together (multi-source)")
    ap.add_argument("--eval_langs", nargs="+", default=None, choices=D.LANGS,
                    help="test sets to score every run on (default: the core sample plus the training languages)")
    ap.add_argument("--seeds", nargs="+", type=int, default=[1, 2, 3, 4, 5])
    ap.add_argument("--train_size", type=int, default=None, help="few-shot: sentences per training language")
    ap.add_argument("--subsets", nargs="+", type=int, default=[1],
                    help="which fixed training/dev subsets to use (with --train_size or --dev_size)")
    ap.add_argument("--dev_size", type=int, default=None, help="cap the dev set (e.g. 100 for few-shot runs)")
    ap.add_argument("--epochs", type=int, default=20)
    ap.add_argument("--patience", type=int, default=5, help="early stopping; the LR schedule still spans --epochs")
    ap.add_argument("--bs", type=int, default=16)
    ap.add_argument("--max_len", type=int, default=256)
    ap.add_argument("--lr", type=float, default=None, help="default: 2e-5 for full, 3e-4 for LoRA and AdaLoRA")
    ap.add_argument("--lora_r", type=int, default=8)
    ap.add_argument("--lora_targets", default="qv", choices=list(P.GROUPS))
    ap.add_argument("--lora_layers", default="all", help="all, or 1-based bands such as 1-8 or 1-8,17-24")
    ap.add_argument("--lora_budget_ref", default=None,
                    help="GROUP:LAYERS:R, e.g. qv:all:8: pick the rank that matches that set-up's LoRA weight count")
    ap.add_argument("--budget_epochs", type=int, default=8,
                    help="AdaLoRA: epochs its rank budget schedule spans; no early stop or checkpoint before that")
    ap.add_argument("--init_from", default=None,
                    help="LoRA adapter folder to continue from; {seed} is replaced by the run's seed")
    ap.add_argument("--tag", default=None, help="name of this arm in the results (default: built from the set-up)")
    ap.add_argument("--precision", default="fp16", choices=["fp16", "bf16", "fp32", "auto"],
                    help="GPU only. fp16 works on T4, P100, L4 and A100, so runs on different GPUs stay comparable")
    ap.add_argument("--no_deterministic", action="store_true")
    ap.add_argument("--no_test", action="store_true", help="tuning: score dev only")
    ap.add_argument("--no_preds", action="store_true", help="do not save subword predictions")
    ap.add_argument("--no_adapter", action="store_true", help="do not save the LoRA/AdaLoRA adapter")
    ap.add_argument("--raw", default=str(REPO / "data" / "raw"))
    ap.add_argument("--out", default=None, help="results folder for this experiment (required unless --smoke)")
    ap.add_argument("--limit", type=int, default=None, help="cap every split (pipeline tests only)")
    ap.add_argument("--smoke", action="store_true", help="tiny run to test the pipeline end to end")
    args = ap.parse_args()

    if args.smoke:
        args.train_langs, args.eval_langs, args.seeds, args.epochs = ["swa"], ["swa", "zul"], [1], 1
        args.limit = args.limit or 32
        args.budget_epochs = 1
        args.out = args.out or str(REPO / "bellah" / "results" / f"smoke_{args.task}_{args.method}")
    if not args.out:
        ap.error("--out is required (one folder per experiment)")
    if args.init_from and args.method != "lora":
        ap.error("--init_from works with --method lora only")
    args.revision = args.model_revision or (MODEL_REVISION if args.model == MODEL else None)
    args.lr = args.lr or (2e-5 if args.method == "full" else 3e-4)
    args.metric = "f1" if args.task == "ner" else "acc"
    args.collapse = 0.2 if args.task == "ner" else 0.5
    args.tag = args.tag or auto_tag(args)
    args.eval_langs = list(dict.fromkeys((args.eval_langs or D.CORE) + args.train_langs))

    if not args.no_deterministic:
        torch.use_deterministic_algorithms(True, warn_only=True)
        torch.backends.cudnn.benchmark = False
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if device.type == "cuda":
        auto = torch.bfloat16 if torch.cuda.get_device_capability(0)[0] >= 8 else torch.float16
        amp_dtype = {"fp16": torch.float16, "bf16": torch.bfloat16, "fp32": None, "auto": auto}[args.precision]
    else:
        amp_dtype = None
        print("WARNING: no GPU found; fine for --smoke or --limit tests only.")
    args.env = env_info(device, amp_dtype)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    runs_f, res_f = out / "runs.jsonl", out / "results.jsonl"
    done = {json.loads(l)["run_id"] for l in runs_f.read_text().splitlines()} if runs_f.exists() else set()
    append_lines(out / "sessions.jsonl", [json.dumps({"started": time.strftime("%Y-%m-%dT%H:%M:%S"),
                                                      "args": {k: v for k, v in vars(args).items() if k != "env"},
                                                      **args.env}) + "\n"])

    tok = AutoTokenizer.from_pretrained(args.model, revision=args.revision)
    groups = [list(args.train_langs)] if args.pool else [[l] for l in args.train_langs]
    langs = list(dict.fromkeys(args.train_langs + args.eval_langs))
    jobs = [(srcs, sub, seed) for sub in args.subsets for seed in args.seeds for srcs in groups]
    todo = [j for j in jobs if make_run_id(args, *j) not in done]
    print(f"{len(todo)} runs to do ({len(jobs) - len(todo)} already finished); arm {args.tag}\n", flush=True)
    t_start, data_sub = time.time(), None
    for i, (srcs, sub, seed) in enumerate(todo, 1):
        if data_sub != sub:  # subsets change only the training and dev sentences; reload per subset
            fetcher = D.Fetcher(args.raw)
            data, labels = D.load_task(args.task, langs, tok, args.max_len, fetcher, args.train_size, sub,
                                       args.dev_size, args.limit)
            args.data_digest, data_sub = fetcher.digest(), sub
        rid = make_run_id(args, srcs, sub, seed)
        print(f"[{i}/{len(todo)}] {rid}", flush=True)
        run, rows = train_one(srcs, sub, seed, data, labels, tok, args, device, amp_dtype, out, rid)
        append_lines(res_f, [json.dumps(r, default=float) + "\n" for r in rows])
        append_lines(runs_f, [json.dumps(run, default=float) + "\n"])  # written last, so a crash re-runs this job
        diag = [r["score"] for r in rows if r["tgt"] in srcs]
        elapsed = time.time() - t_start
        shown = (f"test {args.metric} on training language(s) {np.mean(diag):.3f}" if diag
                 else f"best dev {run['best_dev']:.3f}")
        print(f"    {shown}; {run['seconds']:.0f}s; peak {run['peak_mem_gb'] or 0:.1f} GB; "
              f"about {elapsed / i * (len(todo) - i) / 60:.0f} min left\n", flush=True)
    print(f"Done. Results in {out}")


if __name__ == "__main__":
    main()
