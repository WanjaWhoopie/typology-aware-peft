# bellah/: start-over design

Only new work lives here. The first-round code (`src/`), data folder (`data/raw/`) and results (`results/`) are
left as they are and used by path, not copied.

| File | What it is |
|---|---|
| `start-over-research-design.md` / `.docx` | The plan: research questions, Steps 0-8, gates, statistics, compute |
| `preregistration.md` / `.docx` | Step 0: questions, protocol, metrics, noise floor, regimes, pooling sets, gate rules, decisions D1-D6; agreed 17 Dec 2026 (Section 11 dates the changes) |
| `language-table.md` / `.docx` | Step 1: features, covariates and dataset sizes for 20 languages, Gate 0 check, recommended sample, sources |
| `src/language_stats.py` | Step 1 measures from the data: verb length, short function words, type-token ratio, pieces per word, prefixed names, entity overlap |
| `src/typology_features.py` | Step 1 database features (Grambank, WALS at fixed commits), hand-coded orthography with sources, Gate 0 check |
| `results/step1/` | Outputs of the two Step 1 scripts (CSV) |
| `src/train.py` | NER/POS training for Steps 3-5 (full, LoRA, AdaLoRA; layer bands, module groups, equal budgets; pooled sources; continuing from an adapter; few-shot subsets) |
| `src/peft_setup.py` | LoRA/AdaLoRA set-ups: explicit module lists per layer band and group, equal-budget ranks |
| `src/masakhane_data.py` | MasakhaNER 2.0 and MasakhaPOS for 20 languages, at fixed commits, checked against `data_manifest.json` |
| `src/stats.py` | Run-level statistics: noise floor, paired permutation and Wilcoxon tests, hierarchical bootstrap, Holm; `corr` for the within-Bantu Spearman test |
| `src/exposure.py` | Pretraining exposure: masked-LM pseudo-perplexity on the 204 parallel SIB-200 sentences, for any sample language (reuses `src/pseudo_perplexity.py`) |
| `src/make_batches.py` | Writes the Step 3 batch files in `batches/` from the pre-registration |
| `src/run_batch.py` | Runs a batch file on the GPUs of one machine (one job per GPU); lists unfinished commands; merges downloaded sessions |
| `batches/` | Step 3 batch files: `b0_checks`, `b1_lr_pos`, `b2a/b2b/b2c_lr_ner` |
| `data_manifest.json` | SHA-256 of every data file (120 dataset files, 4 typology database files, 12 SIB-200 test files) |
| `requirements.txt` | Pinned transformers, peft, accelerate (torch is the platform's own, and is logged) |
| `notebooks/kaggle_smoke.ipynb` | Step 2 smoke test on a Kaggle GPU |
| `notebooks/kaggle_batch.ipynb` | Step 3 on Kaggle: runs one batch file on both T4s and zips the results |

## Reused from the first round, by import or by path

- `src/token_baseline.py`: `read_conll`, `make_collate`, `score` (entity F1 / accuracy with per-sentence counts), `set_seed`
- `src/pseudo_perplexity.py`: `masked_inputs`, `sentence_nll` (same settings: fp16 on GPU, 256 pieces, whole-word masking)
- `src/sib200_report.py`: `read`; `src/token_report.py`: `total`
- `data/raw/`: same download folder and layout (`masakhaner/<lang>/`), so files already there are reused
- `results/pos_conv`, `results/ner_conv`, etc.: `stats.py` and the notebook read them in place

## Quick start

```bash
pip install -r bellah/requirements.txt
python bellah/src/masakhane_data.py --langs swa zul          # download and verify the data
python bellah/src/train.py --task pos --method lora --smoke   # pipeline check
python bellah/src/stats.py compare --a results/pos_conv --tag_a full --b results/pos_conv --tag_b lora --cells in
python bellah/src/language_stats.py                          # Step 1 measures (CPU, a few minutes)
python bellah/src/typology_features.py --sample zul xho sna nya kin lug swa tsn yor hau wol twi   # Gate 0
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

## Kaggle smoke test (17 Dec 2026, Tesla T4, fp16, commit 9639ea1; results in `results/kaggle_smoke_2026-12-17/`)

- All three methods ran on the real model. Swahili POS, seed 1, first-round settings: LoRA r=8 92.7 (first round
  92.8 on an L4 in bf16), full fine-tuning 92.8 (93.2); both within seed noise (`stats.py compare`).
- The same LoRA run repeated on the GPU gave identical scores on both test sets.
- Speed per epoch vs. the L4: LoRA about 2.2x slower, full fine-tuning about 1.5x. Peak memory 4.6 GB (LoRA),
  11.3 GB (full).
- Bug found and fixed afterwards: in fp16, overflow steps fed AdaLoRA zeroed gradients; in the 2-step smoke run
  this pruned every rank. AdaLoRA now skips overflow steps entirely and logs `adalora_steps` and
  `adalora_budget_reached`; checked on CPU with forced overflow steps (0, 3, all). Not yet rerun on a GPU.
- Not tested on a GPU yet: NER, AdaLoRA on a full-length run, layer bands, few-shot subsets.

## Steps 0 and 1 (17 Dec 2026, CPU only; drafts for the supervisor)

- Gate 0 fails for verb-prefix attachment in every sample from MasakhaNER 2.0 / MasakhaPOS: every Bantu language's
  verbs are longer (5.75-9.42 characters) than every non-Bantu language's (2.82-5.27); Setswana is the only Bantu
  language that writes the prefixes separately. Chosen: option C, test attachment only within Bantu (rule in
  `preregistration.md`, Section 7); covered by the approval of 17 Dec 2026.
- Adding Wolof and Twi to the 10-language core breaks the other ties (prefixing, noun classes, type-token ratio).
- 17 Dec 2026: Bellah reported the supervisor's approval; `preregistration.md` is marked agreed, taking it to cover
  the recommended option for D1-D6. It must be committed before any Step 3 result is looked at.
- `stats.py corr` (the within-Bantu test): Spearman rho and exact permutation p-values match a brute-force scipy
  reference for 4-7 languages with ties (largest difference 6e-17); smallest p is 2/40,320 for 8 languages and 2/120
  for 5. On the first-round POS results its per-language LoRA - full differences match `stats.py compare`.

## Step 3 on Kaggle (batches written and tested on CPU, 17 Dec 2026; nothing run on a GPU yet)

Order: `b0_checks` (AdaLoRA at full length, two identical runs, NER timing, exposure), then `b1_lr_pos`, then
`b2a`, `b2b`, `b2c` (NER grid, 4 languages each). [Estimate] b0 under an hour; b1 about 7 T4-hours; each b2 part
about 17 T4-hours, so about 8.5 hours on Kaggle's two T4s. The b0 NER timing replaces the NER estimate.

1. Push the branch (Kaggle clones it).
2. In Kaggle, open `notebooks/kaggle_batch.ipynb`, set `BATCH`, then Save Version → Save & Run All (Commit).
3. Download `bellah_results.zip` from the version's Output tab, unzip, and merge:

```bash
python bellah/src/run_batch.py merge --into bellah/results --sessions <unzipped>/bellah_results
python bellah/src/run_batch.py remaining --batch bellah/batches/b2a_lr_ner.txt --status <unzipped>/bellah_results/batch_status.jsonl
```

Checked on CPU with the tiny random model (scores meaningless):
- 8 commands on two workers that shared one results folder: 7 finished; the one bad command failed with exit 2 and
  was reported. Every result line was whole, with no duplicates.
- A rerun skipped every finished run. `--hours 0` started nothing. `remaining` listed only the failed command.
- Merging two sessions (one overlapping run) twice: the overlapping run and the second merge added nothing; every
  merged run has its result rows, adapter and predictions.
- `exposure.py` ran on zul, twi and wol. It uses the same settings as the first round's script, so hau, kin, lug,
  swa and zul should come out close to `results/pppl/summary.md`. That has not been checked: the real model is not
  on this machine.
