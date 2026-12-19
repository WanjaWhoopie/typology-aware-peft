#!/usr/bin/env python3
"""Pretraining exposure (design, Section 6): how well the pinned model predicts each language's text.

Masked-LM pseudo-perplexity on the 204 parallel SIB-200 test sentences, as in the first round. The scoring
functions of src/pseudo_perplexity.py are reused unchanged; this script pins the model revision and the SIB-200
files (checked against bellah/data_manifest.json) and covers every sample language.

    python bellah/src/exposure.py --build_manifest          # once, to record the SIB-200 checksums
    python bellah/src/exposure.py --out bellah/results/exposure

Writes <out>/sentences.jsonl (one row per sentence) and <out>/exposure.csv (one row per language). The covariate
is pppl_word_l2r: exp(total whole-word NLL / total tokens), the first round's "PPPL word_l2r".
"""
import argparse
import csv
import json
import sys
import time
import types
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForMaskedLM, AutoTokenizer

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(HERE))
try:
    import datasets  # noqa: F401  src/pseudo_perplexity.py imports it at the top; nothing here uses it
except Exception:  # missing or incompatible with the pinned transformers: stand in for it
    sys.modules["datasets"] = types.SimpleNamespace(load_dataset=None)
from pseudo_perplexity import masked_inputs, sentence_nll  # noqa: E402  (reused unchanged)
import masakhane_data as D  # noqa: E402

MODEL = "Davlan/afro-xlmr-large-76L"
MODEL_REVISION = "14a5ee38911f7f9992cf7a1c5fcd1588d9d14319"  # same pin as train.py
SIB_REV = "38977a667f6fc264d5c26ec57a01e16db040b358"  # Davlan/sib200, last changed 2024-02-19
SIB_URL = "https://huggingface.co/datasets/Davlan/sib200/resolve/{rev}/data/{cfg}/{split}.tsv"
FLORES = {l: f"{l}_Latn" for l in D.LANGS if l not in ("pcm", "bbj")}  # pcm and bbj are not in SIB-200
FLORES["swa"] = "swh_Latn"


def load_sib(lang, split, fetcher):
    cfg = FLORES[lang]
    path = fetcher.get(SIB_URL.format(rev=SIB_REV, cfg=cfg, split=split), f"sib200/{cfg}/{split}.tsv")
    return list(csv.DictReader(open(path, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--langs", nargs="+", default=D.SAMPLE, choices=sorted(FLORES))
    ap.add_argument("--split", default="test")
    ap.add_argument("--bs", type=int, default=32)
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--raw", default=str(REPO / "data" / "raw"))
    ap.add_argument("--out", default=str(REPO / "bellah" / "results" / "exposure"))
    ap.add_argument("--limit", type=int, default=None, help="sentences per language (pipeline tests only)")
    ap.add_argument("--build_manifest", action="store_true", help="download and record checksums, then stop")
    args = ap.parse_args()
    fetcher = D.Fetcher(args.raw, record=args.build_manifest)
    texts = {l: load_sib(l, args.split, fetcher) for l in args.langs}
    ids = {l: [r["index_id"] for r in rows] for l, rows in texts.items()}
    if len({tuple(v) for v in ids.values()}) != 1:
        sys.exit("SIB-200 files are not parallel: sentence ids differ between languages")
    if args.build_manifest:
        fetcher.save()
        print(f"recorded {len(texts)} SIB-200 files in the manifest")
        return

    revision = MODEL_REVISION if args.model == MODEL else None
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    tok = AutoTokenizer.from_pretrained(args.model, revision=revision)
    model = AutoModelForMaskedLM.from_pretrained(
        args.model, revision=revision, dtype=torch.float16 if device.type == "cuda" else torch.float32).to(device).eval()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rows, summary = [], []
    for l in args.langs:
        t0 = time.time()
        sents = texts[l][:args.limit]
        for n, r in enumerate(sents):
            enc = tok(r["text"], truncation=True, max_length=256)
            row = {"lang": l, "item": n, "index_id": r["index_id"], "n_words": len(r["text"].split()),
                   "n_tokens": len(enc["input_ids"]) - 2}
            for variant in ("token", "word_l2r"):
                row[f"nll_{variant}"] = sentence_nll(model, *masked_inputs(enc, tok.mask_token_id, variant),
                                                     device, args.bs)
            rows.append(row)
        rr = rows[-len(sents):]
        toks = sum(r["n_tokens"] for r in rr)
        summary.append({"lang": l, "sentences": len(rr), "nll_per_sentence_word_l2r": np.mean([r["nll_word_l2r"] for r in rr]),
                        "pppl_word_l2r": float(np.exp(sum(r["nll_word_l2r"] for r in rr) / toks)),
                        "pppl_token": float(np.exp(sum(r["nll_token"] for r in rr) / toks)),
                        "tokens_per_word": toks / sum(r["n_words"] for r in rr), "seconds": time.time() - t0})
        print(f"{l}: pseudo-perplexity {summary[-1]['pppl_word_l2r']:.2f} (whole-word), "
              f"{summary[-1]['seconds']:.0f}s", flush=True)
    meta = {"model": args.model, "revision": revision, "sib200_revision": SIB_REV, "split": args.split,
            "data_digest": fetcher.digest(), "device": torch.cuda.get_device_name(0) if device.type == "cuda" else "cpu"}
    with open(out / "sentences.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps({**r, **meta}) + "\n")
    with open(out / "exposure.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0]) + list(meta))
        w.writeheader()
        w.writerows({**s, **meta} for s in summary)
    print(f"wrote {out}/exposure.csv")


if __name__ == "__main__":
    main()
