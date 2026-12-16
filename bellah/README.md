# bellah/: start-over design

Only new work lives here. The first-round code (`src/`), data folder (`data/raw/`) and results (`results/`) are
left as they are and used by path, not copied.

| File | What it is |
|---|---|
| `start-over-research-design.md` / `.docx` | The plan: research questions, Steps 0-8, gates, statistics, compute |
| `src/train.py` | NER/POS training for Steps 3-5 (full, LoRA, AdaLoRA; layer bands, module groups, equal budgets; pooled sources; continuing from an adapter; few-shot subsets) |
| `src/peft_setup.py` | LoRA/AdaLoRA set-ups: explicit module lists per layer band and group, equal-budget ranks |
| `src/masakhane_data.py` | MasakhaNER 2.0 and MasakhaPOS for 20 languages, at fixed commits, checked against `data_manifest.json` |
| `src/stats.py` | Run-level statistics: noise floor, paired permutation and Wilcoxon tests, hierarchical bootstrap, Holm |
| `data_manifest.json` | SHA-256 of every data file (120 files) |
| `requirements.txt` | Pinned transformers, peft, accelerate (torch is the platform's own, and is logged) |
| `notebooks/kaggle_smoke.ipynb` | Step 2 smoke test on a Kaggle GPU |

## Reused from the first round, by import or by path

- `src/token_baseline.py`: `read_conll`, `make_collate`, `score` (entity F1 / accuracy with per-sentence counts), `set_seed`
- `src/sib200_report.py`: `read`; `src/token_report.py`: `total`
- `data/raw/`: same download folder and layout (`masakhaner/<lang>/`), so files already there are reused
- `results/pos_conv`, `results/ner_conv`, etc.: `stats.py` and the notebook read them in place

## Quick start

```bash
pip install -r bellah/requirements.txt
python bellah/src/masakhane_data.py --langs swa zul          # download and verify the data
python bellah/src/train.py --task pos --method lora --smoke   # pipeline check
python bellah/src/stats.py compare --a results/pos_conv --tag_a full --b results/pos_conv --tag_b lora --cells in
```

New results go to `bellah/results/<experiment>/` (`runs.jsonl`, `results.jsonl`, `sessions.jsonl`, `adapters/`, `preds/`).

## Checked so far (17 Dec 2026, CPU only, tiny random model; no real training)

- Every method and option runs end to end: LoRA, AdaLoRA, full; layer bands; equal budgets; pooled sources;
  continuing from an adapter; few-shot subsets; resuming.
- Equal budget: FFN on 2 layers got rank 14, i.e. 6,272 LoRA weights against a 6,144 target. AdaLoRA ended at 6,144
  active weights, the same as LoRA r=8.
- The same run repeated on CPU gave identical results. Not yet checked on a GPU.
- `stats.py` on the first-round POS results: LoRA - full = -0.27 points (as reported before); run-level permutation
  p = 0.019; 95% CI [-0.42, -0.11].
- Not yet checked: anything on a GPU, fp16 behaviour, speed, and whether first-round scores reproduce. That is
  what `notebooks/kaggle_smoke.ipynb` is for.
