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

## Batch b0 on Kaggle (19 Dec 2026, version 1, commit 38fc70d, 2 x Tesla T4, fp16; torch 2.11.0+cu130, transformers 5.27.1, peft 0.22.0)

Read from the version's log [Observed]; the results zip is not downloaded or merged yet. All 5 commands finished in
0.49 h (1,945 s of GPU quota: Kaggle counts session time, not time per GPU).

| Check | Result |
|---|---|
| AdaLoRA, POS swa, full length | Budget reached (786,432 effective parameters, equal to LoRA r=8 on q and v); test 92.01; best epoch 20 of 20 (still improving at the end) |
| Same LoRA run twice (POS swa, seed 1, both on GPU 1) | Identical: dev 93.56 and test 92.73 both times (smoke test 92.7; first round 92.8) |
| NER LoRA swa (6,593 training sentences) | 24.4 min on a T4 (estimate 21); test F1 91.89; best epoch 14; 5.2 GB |
| POS run times | LoRA 2.7 min, AdaLoRA 4.4 min (estimates 3.2 and 3.4); 4.6 GB |
| Exposure, 12 languages | 11.2 min. hau 10.16, lug 40.04 match the first round; kin 8.21 vs 8.19, swa 12.13 vs 12.08, zul 11.07 vs 11.04. Pieces per word are slightly higher for kin and zul (2.571 vs 2.56, 3.027 vs 3.02), probably a tokenizer version difference; not checked per sentence |

Exposure (pseudo-perplexity, whole-word; lower = better predicted): tsn 7.06, kin 8.21, hau 10.16, zul 11.07,
sna 11.24, twi 11.89, yor 12.04, swa 12.13, nya 12.73, xho 18.78, lug 40.04, wol 51.11.


## Batch b1 on Kaggle: POS learning-rate grid (19 Dec 2026, version 2, commit 38fc70d, 2 x Tesla T4, fp16)

Merged into `results/s3_lr_pos/` (runs, results, adapters, predictions); the logs are in
`results/_sessions/b1_lr_pos_2026-12-19T145917/` [Observed].
- **Run:** 107 of 108 commands finished in 4.97 h; the session took 18,068 s (estimate 3.6 h).
- **Checks on the merged files:**
  - Every run is at commit 38fc70d with no local changes, uses the pinned model revision, is deterministic and fp16, and none collapsed.
  - Every run has 12 test sets and 12 prediction files.
  - All 72 LoRA and AdaLoRA adapters are present.
  - Every AdaLoRA run reached its budget.
- **Failed:** command 2, full fine-tuning at 2e-5 on zul. It died 20 s after starting, during `model.train()`.
  - transformers 5.27 loads Hub `kernels` at that point, and they check signatures through sigstore.
  - The two jobs that started together on the fresh VM both tried to create sigstore's cache, and one got `FileExistsError`.
  - The settings had nothing to do with it, and a rerun is enough. The first two jobs of any new batch can hit the same race.
- **Run times:** mean minutes per run: full 5.9, LoRA 3.1, AdaLoRA 4.9.

Mean dev score of the training language over the 12 languages [Observed]. Following Section 11 of the
pre-registration, this mean alone picks the rate; test scores are not used.

| Method | Grid (mean dev) | Chosen |
|---|---|---|
| LoRA | 1e-4: 0.91096 · 3e-4: 0.91904 · 1e-3: **0.92122** | 1e-3 (0.22 points above 3e-4) |
| AdaLoRA | 1e-4: 0.85036 · 3e-4: 0.90278 · 1e-3: **0.91957** | 1e-3 (1.68 points above 3e-4) |
| Full | 1e-5: 0.91935 · 2e-5: **0.92032** · 5e-5: 0.91994 | 2e-5 (0.04 points above 5e-5). The zul run at 2e-5 failed in b1 and was rerun in b2a (below) |

- **Top of the grid:** LoRA and AdaLoRA both chose the highest rate tried. AdaLoRA at 1e-3 still had its best epoch at 18 or later in 4 of the 12 languages.
  - A higher rate was not tried.
  - Adding one now would be a change made after seeing dev results, and would need a dated entry in the pre-registration.
- **Not pinned:** the Hub kernel code that transformers downloads at `model.train()`. Which layers it replaces has not been checked yet.

## Batch b2a on Kaggle: NER learning-rate grid, part 1 (19–20 Dec 2026, version 3, commit 38fc70d, 2 x Tesla T4, fp16)

Merged on 20 Dec 2026: the NER runs into `results/s3_lr_ner/`, the zul POS rerun into `results/s3_lr_pos/`. The batch logs are in
`results/_sessions/b2a_lr_ner_2026-12-19T203023/` [Observed]. The zul rerun ran on its own before the batch, so its
log is only in the Kaggle log of version 3.
- **Changed in the Kaggle copy only:**
  - The batch is set to `b2a_lr_ner.txt` (zul, xho, sna and nya).
  - The time limit for starting new commands is 9.5 h, down from 10.5, so that a run started late finishes before Kaggle's 12 h stop.
  - The zul POS run at 2e-5 is rerun first, alone on GPU 0. Running alone also builds sigstore's cache before two jobs start together.
  - `bellah/notebooks/kaggle_batch.ipynb` is unchanged.
- **Run:** the session took 36,520 s (10.1 h).
  - The zul rerun took 7.9 min.
  - Then 30 of 36 NER commands finished in 9.95 h, and none failed.
  - Commands 31–36 did not start because the 9.5 h limit had passed: nya with LoRA and AdaLoRA, at all three rates.
- **Checks on the merged files:**
  - All 31 new runs are identical to the Kaggle copy.
  - All are at commit 38fc70d with no local changes, use the pinned model revision, are deterministic and fp16, and none collapsed.
  - Every run has 12 test sets and 12 prediction files.
  - All 18 LoRA and AdaLoRA adapters are present.
  - All 9 AdaLoRA runs reached their budget.
  - The POS grid is now complete: 108 runs.
- **Training minutes per NER run** (mean, range): full 51.6 (30.5–69.9), LoRA 20.5 (12.4–28.5), AdaLoRA 34.3 (25.0–39.6). That is longer than estimated, which is why 6 commands did not start.
- **POS rate for full fine-tuning:**
  - The zul rerun scored 0.90558 on dev (best epoch 16) and 0.8946 on test.
  - The 12-language mean dev at 2e-5 is therefore 0.92032, so 2e-5 is chosen. The table under b1 is updated.
  - The POS rates are now: full fine-tuning 2e-5, LoRA 1e-3, AdaLoRA 1e-3.
  - The 2e-5 margin is 0.04 points. It is smaller than the usual difference between seeds, but the rule picks it, and it is also the default.
- **NER rates:** none chosen yet. The rule averages dev over all 12 languages.
  - Still to run: the 6 nya commands above, b2b (tsn, kin, lug, swa; 36 commands) and b2c (yor, hau, wol, twi; 36 commands). That is 78 runs.
  - So far AdaLoRA has its best epoch at 18 or later in 6 of its 9 NER runs, and LoRA in 3 of 9.
- **GPU quota:** 15.7 of 30 h used in the week that resets on 26 Dec 2026, leaving room for about one more part.

## Batch b2b on Kaggle: NER learning-rate grid, part 2 (20 Dec 2026, version 4, commit 38fc70d, 2 x Tesla T4, fp16)

Merged on 20 Dec 2026 into `results/s3_lr_ner/`. The logs are in
`results/_sessions/b2b_lr_ner_2026-12-20T090401/` [Observed].
- **Changed in the Kaggle copy only:**
  - The batch is set to `b2b_lr_ner.txt` (tsn, kin, lug and swa).
  - The zul rerun line is removed.
  - The 9.5 h limit for starting new commands is unchanged.
- **Run:** the session took 37,314 s (10.4 h).
  - 30 of 36 commands finished in 10.33 h, and none failed. The sigstore startup race did not occur.
  - Commands 31–36 did not start because the 9.5 h limit had passed: swa with LoRA and AdaLoRA, at all three rates.
- **Checks on the merged files:**
  - All 30 new runs are identical to the Kaggle copy.
  - All are at commit 38fc70d with no local changes, use the pinned model revision, are deterministic and fp16, and none collapsed.
  - Every run has 12 test sets and 12 prediction files.
  - All 18 LoRA and AdaLoRA adapters are present.
  - All 9 AdaLoRA runs reached their budget.
- **Training minutes per NER run** (mean, range): full 52.6 (28.7–84.9), LoRA 22.0 (7.6–37.1), AdaLoRA 34.0 (17.5–52.0). kin is the slowest: full fine-tuning took 76–85 min.
- **NER grid so far:** 60 of 108 runs.
  - Complete: zul, xho, sna, tsn, kin and lug.
  - nya and swa have full fine-tuning only.
  - yor, hau, wol and twi (b2c) have not started.
  - Still to run: 48 runs, b2c's 36 plus 12 LoRA and AdaLoRA runs for nya and swa. No NER rates are chosen until all 12 languages are in.
  - AdaLoRA has its best epoch at 18 or later in 5 of the 9 b2b runs.
- **GPU quota:** 93,847 s (26.1 h) of 30 h used in the week that resets on 26 Dec 2026 at 02:00 CAT.

## Batch b2d on Kaggle: NER learning-rate grid, nya and swa leftovers (22 Dec 2026, version 5, commit 38fc70d, 2 x Tesla T4, fp16)

Merged on 22 Dec 2026 into `results/s3_lr_ner/`. The logs are in
`results/_sessions/b2d_lr_ner_2026-12-21T221756/` (the folder name is in UTC) [Observed].
- **Purpose:** the 12 LoRA and AdaLoRA runs for nya and swa that b2a and b2b did not start, run on the quota left before the 26 Dec reset.
- **Changed in the Kaggle copy only:**
  - The run cell builds the batch from the nya lines of `b2a_lr_ner.txt` and the swa lines of `b2b_lr_ner.txt`, with AdaLoRA first. There is no `b2d` file in `batches/`.
  - The limit for starting new commands is 3.0 h, to stay inside the 3.9 h of quota left.
- **Run:** the session took 11,812 s (3.3 h).
  - 10 of 12 commands finished in 3.24 h, and none failed.
  - Commands 11 and 12 did not start because the 3.0 h limit had passed: swa with LoRA at 3e-4 and 1e-3.
- **Checks on the merged files:**
  - All 10 new runs are identical to the Kaggle copy, and the 60 earlier runs are unchanged.
  - Dev and test scores match the Kaggle log for all 10.
  - All are at commit 38fc70d with no local changes, use the pinned model revision, the same package versions and the same data as the earlier runs, are deterministic and fp16, and none collapsed.
  - Every run has 12 test sets, 12 prediction files and its adapter.
  - All 6 AdaLoRA runs reached their budget.
- **Training minutes per NER run** (mean, range): LoRA 29.3 (22.0–34.8), AdaLoRA 40.2 (36.3–43.2).
- **NER grid so far:** 70 of 108 runs.
  - Complete: zul, xho, sna, nya, tsn, kin and lug. swa lacks LoRA at 3e-4 and 1e-3.
  - yor, hau, wol and twi (b2c) have not started.
  - Still to run: 38 runs, b2c's 36 plus the 2 swa runs. No NER rates are chosen until all 12 languages are in.
- **Top of the grid, again:** AdaLoRA has its highest dev score at 1e-3, the highest rate tried, in all 8 languages so far.
- **Late best epochs (of 20):** 18 or later in 2 of the 6 AdaLoRA runs and 3 of the 4 LoRA runs. nya with LoRA at 1e-3 has its best epoch at 20, the last one.
- **GPU quota:** 105,659 s (29.3 h) of 30 h used in the week that resets on 26 Dec 2026 at 02:00 CAT.

## Batch b2c on Google Colab: NER learning-rate grid, yor hau wol twi (22–23 Dec 2026, run by Whoopie, commit c4cf9f3, 1 x NVIDIA L4, fp16)

Merged on 24 Dec 2026 into `results/s3_lr_ner/`. The logs are in
`results/_sessions/b2c_lr_ner_2026-12-22T131707/` [Observed].
- **Run:** all 36 commands finished and none failed: 15.9 GPU-hours on one GPU.
- **Different machine from the other eight languages:**
  - NVIDIA L4 instead of Tesla T4, torch 2.14.1 instead of 2.11.0, Python 3.13.18 instead of 3.13.16. transformers, peft, the model revision and the data are the same.
  - The commit is later (c4cf9f3 instead of 38fc70d), but the two differ only in documents and results, not in code, batches or data.
  - **Consequence:** in the seed-1 NER runs, all four non-Bantu languages are on the L4 and all eight Bantu languages are on the T4. Comparisons of methods or rates within a language are not affected. A Bantu against non-Bantu comparison mixes language with machine until the effect of the machine is measured.
- **Checks on the merged files:**
  - All 36 new runs are identical to the zip, and the 70 earlier runs are unchanged.
  - The commands are exactly those of `b2c_lr_ner.txt`, and every score matches its per-sentence counts.
  - No local code changes; deterministic and fp16.
  - Every run has 12 test sets and 12 prediction files, and all 24 adapters are present.
  - All 12 AdaLoRA runs reached their budget.
- **One unstable run:** twi with LoRA at 1e-3 fell from dev F1 0.671 (epoch 1) to 0.005 (epoch 3) and did not recover. The epoch-1 checkpoint was kept.
  - The `collapsed` flag is false, because it only looks at the best dev score.
  - It is the only NER or POS run so far with a drop of more than 0.3. The run stays in the grid.
- **NER grid so far:** 106 of 108 runs. Still to run: swa with LoRA at 3e-4 and 1e-3.

**Mean dev F1 (x 100, seed 1) and the rate it points to:**

| Method | Low rate | Middle rate | High rate | Languages | Rate |
|---|---|---|---|---|---|
| Full fine-tuning (1e-5, 2e-5, 5e-5) | 89.46 | **89.54** | 89.12 | 12 | 2e-5, chosen |
| LoRA (1e-4, 3e-4, 1e-3) | 85.82 | **86.87** | 86.19 | 11, without swa | 3e-4, provisional |
| AdaLoRA (1e-4, 3e-4, 1e-3) | 80.92 | 84.72 | **86.09** | 12 | 1e-3, chosen |

- **LoRA** is provisional because the rule needs all 12 languages. For 1e-3 to win, swa would have to score 7.5 points higher at 1e-3 than at 3e-4; the largest such gain in the other 11 languages is 1.3.
- **LoRA's choice rests on the unstable twi run:** without twi, 1e-3 leads 88.10 to 87.90. The rule includes twi, so this is reported and does not change the choice.
- **AdaLoRA** is best at 1e-3, the highest rate tried, in 11 of 12 languages (all but wol), so its best rate may lie above the grid.

**Test F1 at these rates (seed 1, 11 training languages without swa; preliminary, no noise floor yet):**

| Method | In-language | Zero-shot mean (121 pairs) |
|---|---|---|
| Full fine-tuning, 2e-5 | 89.46 | 65.39 |
| LoRA, 3e-4 | 86.85 | 64.58 |
| AdaLoRA, 1e-3 | 85.49 | 61.84 |

- Full fine-tuning minus LoRA is 2.61 in-language (positive in all 11) and 0.80 zero-shot (positive in 71% of pairs).
- The in-language gap is 1.88 for the 7 Bantu languages and 3.89 for the 4 non-Bantu ones. This is the comparison that is mixed with the machine, so it is not evidence of a family or typology effect.

## Next: batch b2e (written 24 Dec 2026, not run yet)

`batches/b2e_lr_ner.txt`, 14 runs for Whoopie's Kaggle account on GPU T4 x2. The steps are in `run_b2e_guide.md`. [Estimate] 4.6 to 5.2 hours, from the T4 times of the 8 Bantu languages.
- **Runs 1–2:** swa with LoRA at 3e-4 and 1e-3, the last two of the NER grid. They settle the LoRA rate.
- **Runs 3–14:** yor, hau, wol and twi at the chosen rates (full fine-tuning 2e-5, LoRA 3e-4, AdaLoRA 1e-3), with the same setting and seed as in b2c but on T4s.
  - **Why:** b2c ran on an L4 and the 8 Bantu languages on T4s, so machine and family are mixed in seed 1. With these runs, every language's baseline is on a T4.
  - They go to `results/s3_seed1_t4/`, because their run names are the same as in `s3_lr_ner/` and the merge would skip them there.
- **How they are used** (`preregistration.md`, Section 11, item 5, dated 24 Dec 2026, before the runs):
  - The T4 runs become seed 1 of the all-data baselines for these four languages, whatever they score. The results are also reported with the b2c runs as seed 1, as a check.
  - All 36 b2c runs stay in the learning-rate grid. Each language has all its rates on one machine, so the choice of rate is fair. The T4 repeats are not used to choose a rate.
  - The 12 L4 and T4 pairs are reported as a measure of the machine's effect. For comparison, two seeds of one setting differ by up to 1.22 points (full fine-tuning) and 1.15 (LoRA) 95% of the time in the first round's converged NER runs (4 Bantu languages, 3 seeds, in-language test F1) [Observed].
  - The b2c scores had been seen when this was decided, and the entry says so.
  - If the swa runs move the LoRA rate away from 3e-4, the four LoRA repeats have to be run again at the new rate.
- **Tested without a GPU:**
  - The swa commands are exactly the ones the grid is missing, and the other 12 equal those in `b2c_lr_ner.txt` apart from the folder.
  - Merging a stand-in session into a copy of the results gave 108 grid runs and 12 repeats, left the b2c rows unchanged, and added nothing the second time.
  - The training itself was not rerun on CPU, because the commands and `train.py` are the ones already used in b2b and b2c.
- **Push first:** Kaggle clones the branch, so the batch file must be on GitHub before the run.
