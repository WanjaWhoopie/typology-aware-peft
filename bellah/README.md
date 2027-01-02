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
| `src/score_dev.py` | RQ2: scores saved LoRA models on the dev sets of all 12 languages; checks each against its logged dev score; never scores a test set. Pooled models are scored on their held-out language only |
| `src/rq2.py` | RQ2 / Gate B: packs the models for Kaggle, makes every choice and prediction from dev scores, and tests them on seeds 4 and 5 once the choices are committed |
| `src/exposure.py` | Pretraining exposure: masked-LM pseudo-perplexity on the 204 parallel SIB-200 sentences, for any sample language (reuses `src/pseudo_perplexity.py`) |
| `src/make_batches.py` | Writes the Step 3 batch files in `batches/` from the pre-registration |
| `src/run_batch.py` | Runs a batch file on the GPUs of one machine (one job per GPU); lists unfinished commands; merges downloaded sessions |
| `batches/` | Step 3 batch files: `b0_checks`, `b1_lr_pos`, `b2a/b2b/b2c_lr_ner`, `b2e_lr_ner` (the 2 swa runs b2d did not start), `b2f_seed1_t4` (12 repeats on T4s, seed 1 of the baselines for yor, hau, wol and twi), `b3_seed2` to `b3_seed5` (all-data baselines, one seed each) |
| `data_manifest.json` | SHA-256 of every data file (120 dataset files, 4 typology database files, 12 SIB-200 test files) |
| `requirements.txt` | Pinned transformers, peft, accelerate (torch is the platform's own, and is logged) |
| `notebooks/kaggle_smoke.ipynb` | Step 2 smoke test on a Kaggle GPU |
| `notebooks/kaggle_batch.ipynb` | Step 3 on Kaggle: runs one batch file on both T4s and zips the results |
| `notebooks/colab_batch.ipynb` | Step 3 on Colab: runs one batch file on one GPU, keeps results on Google Drive so a second Run all skips finished runs, and zips them |
| `notebooks/colab_placement.ipynb` | RQ2 on Colab: runs the placement batches on an L4, one Drive folder and one zip per batch |
| `run_placement_guide.md` | Who runs which placement batch on Colab, and how |
| `src/check_machine.py` | Compares repeated runs with the logged ones (GPU, versions, scores to within 0.1 points) before a new machine is used |
| `notebooks/colab_pooled.ipynb` | RQ2 on Colab: checks the machine, then runs the pooled-source batches on a T4. Not used: the check failed |
| `run_pooled_guide.md` | Who runs which pooled-source batch on Kaggle, and how |
| `notebooks/kaggle_last_seeds.ipynb`, `run_last_seeds_guide.md` | The last seeds on Kaggle from 2 Jan 2027 (pooled NER seeds 3–5, AdaLoRA seeds 2–5): the notebook, and who runs what |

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
- **Browser disconnected** from the runtime at 18:53 EAT (UTC+3) on 22 Dec, during run 8. The runtime kept training, and nothing was rerun.
- **Training minutes per NER run on the L4** (mean, range): full 39.3 (23.9–60.3), LoRA 13.5 (3.4–21.0), AdaLoRA 21.9 (13.0–30.4).
- **NER grid after b2c:** 106 of 108 runs. The last two (swa with LoRA at 3e-4 and 1e-3) came with b2e, below.

**Mean dev F1 (x 100, seed 1) as it stood on 24 Dec, before the swa runs:**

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

## Batch b2e on Kaggle: NER learning-rate grid, swa leftovers (25 Dec 2026, version 1 on a second account, commit c4cf9f3, 2 x Tesla T4, fp16)

Merged on 25 Dec 2026 into `results/s3_lr_ner/`. The logs are in
`results/_sessions/b2e_lr_ner_2026-12-25T101009/` (the folder name is in UTC) [Observed].
- **Purpose:** the 2 swa LoRA runs (3e-4 and 1e-3) that b2d did not start. They are lines of `b2b_lr_ner.txt`, copied unchanged into `batches/b2e_lr_ner.txt`.
- **Changed in the Kaggle copy only:**
  - `BATCH` is set to `b2e_lr_ner.txt`. The 10.5 h limit is unchanged.
  - `b2e_lr_ner.txt` was not on GitHub when the run started; it was pushed later, in 5abcbaa.
  - So the first cell holds the two commands, and the run cell writes the file if the clone does not have it. The commands are identical to the file's.
- **Run:** the session took 1,776 s (0.49 h).
  - 2 of 2 commands finished in 0.45 h, one per GPU, and none failed.
  - Torch 2.11.0+cu130 and Python 3.13.16, the same as b0–b2d.
- **Checks on the merged files:**
  - Both runs and their 24 result rows are identical to the downloaded copy.
  - Both are at commit c4cf9f3 with no local changes, use the pinned model revision and the same data, are deterministic and fp16, and neither collapsed.
  - Each has 12 test sets, 12 prediction files and its adapter.
  - Rechecked on 25 Dec from the pushed files: the 106 earlier runs are unchanged. Recomputing F1 from the saved predictions gives the same counts in all but 9 of 39,014 sentences, and in those 9 two labels are exactly tied.
- **Training minutes:** LoRA 3e-4 22.3, LoRA 1e-3 27.1 (wall-clock, from the log).
- **Scores:** dev 0.9403 at 3e-4 (best epoch 11 of 16), dev 0.9381 at 1e-3 (best epoch 14 of 19). Neither diverged.
- **NER grid:** complete, 108 of 108 runs.

## NER learning rates (chosen 25 Dec 2026, after b2e)

Mean dev score of the training language over the 12 languages [Observed]. Following Section 11 of the
pre-registration, this mean alone picks the rate; ties go to the default, and test scores are not used.

| Method | Grid (mean dev) | Chosen |
|---|---|---|
| Full | 1e-5: 0.89458 · 2e-5: **0.89544** · 5e-5: 0.89116 | 2e-5, the default (0.09 points above 1e-5) |
| LoRA | 1e-4: 0.86466 · 3e-4: **0.87470** · 1e-3: 0.86829 | 3e-4, the default (0.64 points above 1e-3) |
| AdaLoRA | 1e-4: 0.80916 · 3e-4: 0.84724 · 1e-3: **0.86092** | 1e-3 (1.37 points above 3e-4) |

- **Per language** (the rate with the best dev score):
  - Full: 2e-5 in 7 languages, 1e-5 in 3 (sna, yor, hau), 5e-5 in 2 (xho, twi).
  - LoRA: 1e-3 in 6, 3e-4 in 5, 1e-4 in 1 (tsn).
  - AdaLoRA: 1e-3 in 11, 3e-4 in 1 (wol).
- **Top of the grid:** AdaLoRA chose the highest rate tried, as it did for POS.
  - A higher rate was not tried. Adding one now would be a change made after seeing dev results, and would need a dated entry in the pre-registration.
- **Rates for Step 3 onwards:**
  - POS: full 2e-5, LoRA 1e-3, AdaLoRA 1e-3.
  - NER: full 2e-5, LoRA 3e-4, AdaLoRA 1e-3.
  - The grid runs at these rates count as seed 1 of the all-data baselines (Section 11, item 3), except NER for yor, hau, wol and twi. For those four, the T4 repeats of batch b2f count (items 5 and 6).
- **LoRA's choice rests on the unstable twi run at 1e-3:** without twi, 1e-3 leads 88.62 to 88.46. The rule includes twi, so this is reported and does not change the choice.

**Test F1 at these rates (seed 1, 12 training languages, b2c runs for yor, hau, wol and twi; preliminary, no noise floor yet) [Observed]:**

| Method | In-language | Zero-shot mean (132 pairs) |
|---|---|---|
| Full fine-tuning, 2e-5 | 89.72 | 65.08 |
| LoRA, 3e-4 | 87.28 | 64.35 |
| AdaLoRA, 1e-3 | 85.99 | 61.62 |

- Full fine-tuning minus LoRA is 2.44 in-language (positive in all 12) and 0.74 zero-shot (positive in 68% of pairs).
- The in-language gap is 1.71 for the 8 Bantu languages (T4) and 3.89 for the 4 non-Bantu ones (L4). Family and machine are mixed here, so it is not evidence of a family or typology effect.

## Batches b3_seed2 to b3_seed5 on Kaggle: all-data baselines (26 Dec 2026, commit a53b204, 2 x Tesla T4 each, fp16)

Merged on 26 Dec 2026 into `results/s3_base_ner/` and `results/s3_base_pos/`. The logs are in
`results/_sessions/b3_seed2_2026-12-26T002822/`, `b3_seed3_2026-12-26T002901/`, `b3_seed4_2026-12-26T000945/` and `b3_seed5_2026-12-26T001027/` (names in UTC) [Observed].
- **Who ran what:** seeds 2 and 3 by Whoopie (pushed in e1a93c3 and da813e8); seeds 4 and 5 by Bellah (versions 6 and 7 of the Kaggle notebook).
- **Purpose:** seeds 2 to 5 of full fine-tuning and LoRA at the chosen rates, NER and POS, 12 languages (`preregistration.md`, Section 11, item 3).
- **Changed in the Kaggle copy only (seeds 4 and 5):** `BATCH`. `HOURS` is 10.5. The lines that built b2d were removed from the run cell.
- **Runs:** seeds 4 and 5 ran at the same time.
  - Seed 2: 50 of 50 commands in 9.09 h, 48 of 48 runs, none failed.
  - Seed 3: 50 of 50 commands in 8.34 h, 48 of 48 runs, none failed.
  - Seed 4: 31,230 s (8.67 h), 48 of 48 runs. Command 2 (POS LoRA, tsn) failed after 19 s with sigstore's `TUFError`, the start-up race described under b1. Its repeat, command 50, finished.
  - Seed 5: 32,644 s (9.07 h), 48 of 48 runs, none failed.
  - Seeds 4 and 5 together used 17.7 h of Bellah's 30 GPU hours for the week.
- **Checks on the merged files:**
  - The runs are exactly the 192 planned ones, once each, with 12 test sets, 12 prediction files and, for LoRA, the adapter.
  - All 2,592 adapter and prediction files and all rows are identical to the four downloaded zips.
  - The weights of the 96 LoRA runs (`*.safetensors`) are ignored by Git, so they exist only on Bellah's laptop and in the four zips. They are needed for the source-language dev scores (RQ2).
  - All are at commit a53b204 with no local changes, on Tesla T4s, with the same package versions, model revision, data and settings as the seed-1 T4 runs. All are deterministic, and none collapsed.
  - Recomputing F1 from the saved predictions of 16 NER runs (4 per seed) gives the same counts in all but 117 of 312,112 sentences, and in those 117 two labels are exactly tied.
- **Mean test scores** (entity F1 for NER, accuracy for POS), next to seed 1 from the grid. Seed 1 of yor, hau, wol and twi NER is the T4 repeat from batch b2f, so every run in this table is on a T4.

  | Task | Seed | Full, in-language | LoRA, in-language | Gap | Full, zero-shot | LoRA, zero-shot | Gap |
  |---|---|---|---|---|---|---|---|
  | NER | 1 | 89.55 | 87.46 | 2.08 | 65.00 | 64.16 | 0.84 |
  | NER | 2 | 89.62 | 87.95 | 1.67 | 64.60 | 64.06 | 0.54 |
  | NER | 3 | 89.43 | 87.80 | 1.64 | 64.41 | 64.28 | 0.13 |
  | NER | 4 | 89.35 | 87.50 | 1.85 | 64.86 | 63.71 | 1.15 |
  | NER | 5 | 89.65 | 87.84 | 1.81 | 64.70 | 64.16 | 0.54 |
  | POS | 1 | 90.92 | 90.84 | 0.08 | 59.42 | 58.40 | 1.02 |
  | POS | 2 | 90.93 | 90.85 | 0.08 | 60.31 | 58.86 | 1.46 |
  | POS | 3 | 90.82 | 90.92 | -0.10 | 59.98 | 58.55 | 1.43 |
  | POS | 4 | 90.78 | 90.77 | 0.01 | 60.13 | 58.67 | 1.46 |
  | POS | 5 | 90.88 | 90.77 | 0.12 | 60.56 | 59.02 | 1.54 |
  | **NER** | **mean** | **89.52** | **87.71** | **1.81** | **64.71** | **64.07** | **0.64** |
  | **POS** | **mean** | **90.87** | **90.83** | **0.04** | **60.08** | **58.70** | **1.38** |

  - The in-language NER gap is larger for yor, hau, wol and twi (2.83, 2.94, 2.79, 2.06 and 3.24 in seeds 1 to 5) than for the 8 Bantu languages (1.71, 1.04, 1.06, 1.74 and 1.09). All of these runs are on T4s, so the machine does not explain the difference. Four languages against eight is not evidence of a typology effect.
  - twi NER varies most: full fine-tuning minus LoRA is +1.79, +4.25, +3.82, -1.42 and +4.46 for seeds 1 to 5. In seed 4, full fine-tuning's best epoch was 5. hau also changes sign once (-0.57 in seed 3).
  - Best epoch 20, the last allowed: 2 NER runs of seed 2, 3 NER runs of seed 3, 3 NER runs and 1 POS run of seed 5, none of seed 4.
- **Gate A, all data in-language** (`preregistration.md`, Section 7) [Observed]. A regime passes if the gap (full fine-tuning minus LoRA, 12 languages, 5 seeds) is larger than N = 1.96 x sqrt(2) x sigma of LoRA **and** has a Holm-adjusted p below 0.05.

  | Task | Gap | 95% interval | p, not yet adjusted | sigma | N | Gap larger than N? |
  |---|---|---|---|---|---|---|
  | NER | 1.81 | 1.47 to 2.17 | < 0.001 | 0.72 | 1.99 | no |
  | POS | 0.04 | -0.06 to 0.14 | 0.45 | 0.24 | 0.66 | no |

  - **Neither task passes with all data.** This is final: both conditions are needed, and the Holm step, which waits for the other regimes, cannot change the second one.
  - **NER:** LoRA is reliably behind full fine-tuning, in all 12 languages (0.54 for swa to 4.21 for wol), but by less than two single runs of one setting can differ. The rule was fixed before these runs and stays as it is.
  - **Check with the L4 runs as seed 1** (Section 11, item 5): NER gap 1.88 (1.54 to 2.24), N 2.01. The outcome is the same.
- **Zero-shot, all data** [Observed]: LoRA is 23.64 F1 points (NER) and 32.13 accuracy points (POS) below its own in-language score, over 132 pairs and 5 seeds (p < 0.0001; N 4.16 and 4.85). There is far more room to improve across languages than within them. **The regime passes for both tasks:** the Holm step multiplies p by at most 5, the number of regimes, so it stays far below 0.05.
  - Full fine-tuning minus LoRA is much smaller there: 0.64 (0.45 to 0.84) for NER and 1.38 (1.23 to 1.54) for POS.
- **Not looked at on purpose:** zero-shot scores by source language in seeds 4 and 5. The pre-registration chooses sources on seeds 1-3 (dev) and tests them on seeds 4 and 5, so only the mean over all 132 pairs was computed.

## Batch b2f on Kaggle: seed 1 of yor, hau, wol and twi on T4s (26 Dec 2026, commit 0f31bba, 2 x Tesla T4, fp16)

Run by Whoopie, merged on 26 Dec 2026 into `results/s3_seed1_t4/`. The logs are in `results/_sessions/b2f_seed1_t4_2026-12-26T123019/` (name in UTC) [Observed].
- **Purpose:** the grid runs of these four languages (b2c) ran on an NVIDIA L4 and the 8 Bantu languages on T4s, so machine and family were mixed in seed 1. The 12 runs at the chosen rates (full 2e-5, LoRA 3e-4, AdaLoRA 1e-3) were repeated on T4s and count as seed 1 of the baselines, whatever they score (`preregistration.md`, Section 11, items 5 and 6). They have their own folder because their run names are the same as in `s3_lr_ner/`.
- **Runs:** 12 of 12 in 3.99 h, none failed.
- **Checks:** the runs are exactly the 12 planned ones, each with 12 test sets and prediction files, and the weights of the 8 LoRA and AdaLoRA runs. GPU, package versions, model revision, data and settings are the same as in the other T4 runs. `train.py` has not changed since the grid. All rows and all 168 weight and prediction files are identical to the zip. Recomputing F1 from the saved predictions of 4 runs gives the same counts in all but 41 of 78,028 sentences, and in those 41 two labels are exactly tied.
- **L4 against T4, own-language test F1:**

  | Method | yor | hau | wol | twi | Mean difference |
  |---|---|---|---|---|---|
  | Full fine-tuning | 88.70 to 89.10 | 87.56 to 87.00 | 87.91 to 87.67 | 83.30 to 81.63 | -0.52 |
  | LoRA | 85.97 to 85.48 | 84.01 to 85.28 | 83.09 to 83.49 | 78.84 to 79.84 | +0.55 |
  | AdaLoRA | 84.43 to 86.01 | 83.84 to 83.63 | 77.39 to 80.48 | 76.71 to 76.99 | +1.18 |

  - The differences are about as large as between two seeds: at most 1.67 for full fine-tuning and 1.27 for LoRA, against N 1.99. AdaLoRA moved most (3.09 on wol); it has no noise floor yet.
  - The seed-1 gap between full fine-tuning and LoRA for these four languages is 2.83 on T4s, against 3.89 on the L4.
- **Not used to choose a rate:** all 36 b2c runs stay in the learning-rate grid.

## Batches b3_seed2 to b3_seed5: the plan (written 25 Dec 2026; all four seeds done on 26 Dec)

Seeds 2–5 of the all-data baselines at the chosen rates (`preregistration.md`, Section 11, item 3), on Kaggle's GPU T4 x2. The steps are in `run_b3_guide.md`.
- **Runs:** 48 per seed, 192 in all: full fine-tuning and LoRA, NER and POS, 12 languages. Each run is tested on all 12 test sets, so it gives in-language and zero-shot scores.
  - The commands are those of the seed-1 grid runs at the chosen rates, with only the seed and the output folder changed.
  - AdaLoRA's seeds 2–5 are not included. They come later, because Gate A compares full fine-tuning with LoRA.
- **Who ran what:** Whoopie ran seeds 2 and 3 (and b2f); Bellah ran seeds 4 and 5. The split is by seed, so every comparison of methods or languages stays inside one session.
- **Time:** [Estimate] 9.1 h per seed on two T4s, and 10.5 h if Kaggle is 15% slower. This comes from the measured seed-1 times. The times of yor, hau, wol and twi were measured on an L4 and scaled up.
- **50 commands for 48 runs:** two short POS runs go first, because one of the first two jobs of a session can die in the start-up race described under b1. They are listed again at the end, where `train.py` skips them if they finished.
- **Results** go to `results/s3_base_ner/` and `results/s3_base_pos/`. For the statistics, seed 1 is read from:
  - NER: the 8 Bantu languages from `s3_lr_ner/`, and yor, hau, wol and twi from `s3_seed1_t4/`.
  - POS: all 12 languages from `s3_lr_pos/`.
- **Checked on 25 Dec 2026, on CPU with training replaced by a stand-in:** all 48 runs of the seed-2 batch were recorded once. A simulated start-up crash of command 1 was repaired by its repeat at the end.
- **Push first:** Kaggle clones the branch, so the batch files must be on GitHub before the runs.

## Batches b4_n100_seed1, 2 and 3: 100 training sentences (26–27 Dec 2026; all three seeds done)

- **Purpose:** the 100-sentence regime of RQ1: does LoRA fall further behind full fine-tuning when a language has only 100 training sentences? (`preregistration.md`, Section 6 and Section 11, item 7)
- **Runs:** 144 per seed (432 in all): full fine-tuning and LoRA, NER and POS, 12 languages, 3 fixed samples of 100 sentences, each with 100 dev sentences. Learning rates as chosen on all data. Each run is tested on its own language's full test set. Results go to `s3_n100_ner` and `s3_n100_pos`.
- **Changed for this regime:** up to 100 epochs with patience 20 (elsewhere 20 and 5), because an epoch is only 7 steps.
- **Time:** 4.05 h for seed 1, 4.08 h for seed 2 and about 4.0 h for seed 3, each on two T4s [Observed].
- **Gate A, 100 sentences in-language** (`preregistration.md`, Section 7; 12 languages, 3 samples x 3 seeds, 108 pairs per task) [Observed]:

  | Task | Full | LoRA | Gap | 95% interval | p, not yet adjusted | sigma | N | Gap larger than N? |
  |---|---|---|---|---|---|---|---|---|
  | NER | 71.98 | 70.13 | 1.85 | 1.36 to 2.35 | < 0.001 | 2.00 | 5.53 | no |
  | POS | 88.99 | 88.76 | 0.23 | 0.14 to 0.32 | < 0.001 | 0.28 | 0.78 | no |

  - **Neither task passes with 100 sentences.** This is final, for the same reason as with all data: the Holm step cannot change the second condition.
  - LoRA is behind on average, but by less than two single runs of one setting can differ. The NER gap is about the same as with all data (1.81), so 100 sentences do not make LoRA fall further behind.
  - **By seed** (1, 2, 3): NER 1.11, 2.50, 1.95. POS 0.18, 0.37, 0.13. **By sample** (1, 2, 3): NER 2.35, 1.41, 1.80. POS 0.25, 0.19, 0.24. The gap is above 0 in 87 of 108 NER pairs and 74 of 108 POS pairs.
  - **NER by language:** wol 3.77, xho 3.67, hau 3.07, kin 2.76, tsn 2.28, yor 1.80, twi 1.70, swa 1.27, sna 0.77, nya 0.71, zul 0.53, lug -0.06. **POS** runs from -0.14 (swa) to 0.67 (lug).
  - **LoRA is unstable for NER at this size.** Its spread over seeds is 2.00, against 0.72 with all data. The largest is zul sample 1 (69.5, 68.2 and 58.9 for seeds 1 to 3). Without that sample N is 4.92, and with the spread of full fine-tuning (1.43) it is 3.96. The outcome is the same either way. These two checks were added after the results were seen.
  - The 108 pairs share languages and samples. With one average per language (12 units, exact sign-flip test, also added afterwards), p is 0.001 for NER and 0.012 for POS.
  - **AdaLoRA is not run at 100 sentences:** item 7 adds it only if the regime passes.
- **Training length, all three seeds:** 421 of 432 runs stopped by patience. The other 11 reached epoch 100 first: 10 LoRA NER runs and 1 full fine-tuning POS run (nya sample 1, seed 2). For those 10, a higher limit might raise LoRA a little, which would make the NER gap smaller, not larger.
- **Seed 1** (Bellah, version 8 of the Kaggle notebook, commit 0f31bba, 2 x Tesla T4; merged 26 Dec 2026, logs in `results/_sessions/b4_n100_seed1_2026-12-26T133211/`) [Observed]:
  - 50 of 50 commands and 144 of 144 runs, none failed, none collapsed. Rows and all 360 weight and prediction files are identical to the zip.
  - The runs are exactly the planned ones, with the same package versions, GPU type, model revision and source files as the all-data baselines. Redrawing the samples with `masakhane_data.py` confirms that the three samples of a language differ (NER: at most 5 of 100 sentences shared; POS: 8 to 22, because POS has only 693 to 893 training sentences), and that no training sentence is in its dev sample.
  - Recomputing F1 from the saved predictions of all 72 NER runs gives the same counts in all but 37 of 117,042 sentences, and in those 37 two labels are exactly tied.
  - **Training length:** 141 of 144 runs stopped by patience. Three LoRA NER runs reached epoch 100 first (kin sample 2, wol sample 1, tsn sample 2; best epochs 94, 84 and 87). The best epoch was after 20 in all 36 LoRA NER runs, 29 of 36 full fine-tuning NER runs, 24 of 36 LoRA POS runs and 29 of 36 full fine-tuning POS runs. The limit stays at 100.
  - **Mean test scores, one seed of three, preliminary:** NER full 71.77, LoRA 70.66, gap 1.11 (above 0 in 26 of 36 pairs). POS full 88.96, LoRA 88.77, gap 0.18 (21 of 36). The result over all three seeds is above.
- **Seeds 2 and 3** (merged 27 Dec 2026, commit df34b35, whose code is the same as 0f31bba) [Observed]:
  - **Seed 2:** Bellah, version 9 of the Kaggle notebook, logs in `results/_sessions/b4_n100_seed2_2026-12-26T203544/`. **Seed 3:** Whoopie, logs in `results/_sessions/b4_n100_seed3_2026-12-26T203721/`.
  - Each has 50 of 50 commands and 144 of 144 runs, none failed, none collapsed. They pass the same checks as seed 1, and all rows, weights, predictions and logs are identical to the zips. The 72 LoRA weight files of each seed are only on Bellah's laptop and in the zips, not on GitHub.
  - Recomputing F1 for all 144 NER runs gives the same counts in all but 74 of 234,084 sentences, and in those 74 two labels are exactly tied.
- **Checked on 26 Dec without a GPU:**
  - All 50 commands of seed 1 ran through `train.py` with a tiny stand-in model (LoRA itself was replaced by a stand-in too): 144 distinct runs, 100 training and 100 dev sentences each, and the two repeated commands were skipped. Seeds 2 and 3 are the same commands with another seed.
  - A full fine-tuning run frees its weights and optimizer before the next one starts, so three runs per command fit on a T4.
  - Every NER sample has at least 5 examples of each entity type, and no training sentence is in its dev sample.

## Batches b8_ada_seeds2-3 and 4-5: AdaLoRA seeds 2 to 5 (plan written 1 Jan 2027; seeds 2 and 3 done on 2 Jan)

- **Runs:** 96 in all, 24 per seed: NER and POS, 12 languages, all data, at the chosen rate of 1e-3. Each run is tested on all 12 test sets, so it gives in-language and zero-shot scores. The commands are those of the seed-1 grid runs, with only the seed and the output folder changed (`preregistration.md`, Section 11, item 3). Results go to `s3_base_ner` and `s3_base_pos`, next to full fine-tuning and LoRA.
- **Who runs what:** Whoopie seeds 2 and 3, Bellah seeds 4 and 5, as for the other two methods. Steps in `run_last_seeds_guide.md`.
- **Time:** [Estimate] 8.8 T4-hours per seed, from the measured seed-1 times on T4s, so about 9 h per batch on two T4s.
- **AdaLoRA is not run** at 1,000 or 100 sentences or in few-shot transfer.
- **Seeds 2 and 3 (2 Jan, Whoopie, commit 309d8d0) [Observed]:** 48 of 48 runs finished, none failed. GPU type, versions and data match the LoRA runs. No scores are summarised here until all five seeds are in.
- **Seeds 4 and 5:** running on Bellah's Kaggle since 2 Jan, 13:00. Single-seed batches `b8_ada_seed4` and `b8_ada_seed5` let Whoopie run the same commands. The copy of a seed that is complete first counts (`run_last_seeds_guide.md`).

## RQ2 (from 27 Dec 2026)

- **Rules:** `preregistration.md`, Section 7 (Gate B) and Section 11, item 8, written before any RQ2 score was computed or opened. Zero-shot is the only regime that passed Gate A, so both parts are judged there.
- **Source language (4b), first stage:**
  1. `rq2.py pack` collects the 72 all-data LoRA models of seeds 1–3 (214 MB zip). They go to Kaggle as a **private** dataset.
  2. Batch `b5_rq2_dev` on Kaggle's T4s scores them on all 12 dev sets (under an hour [Estimate]). Results go to `s4_dev_ner` and `s4_dev_pos`.
  3. `rq2.py choose --part source`, then commit `results/s4_rq2/source_choices.json`.
  4. `rq2.py test --part source` opens seeds 4 and 5 by source language.
- **Placement (4a):** batches `b6_place_{pos,ner}_seed1` to `5` on Colab L4s, 72 runs each (`run_placement_guide.md`). About 2.5 h per POS seed and 16 h per NER seed [Estimate]. Results go to one folder per task and seed, `s4_place_*` and `s4_place_dev_*`, then `rq2.py choose` and `test` with `--part placement`.
- **Checked on 27 Dec without a GPU:**
  - The seed 1 placement batch of each task ran from start to end through `run_batch.py` with a tiny 24-layer model, 12 sentences per split and a stand-in for the peft library: 72 runs trained, 864 test scores and 864 dev scores per task. The ranks were 8, 24, 24, 24, 4 and 3 at equal budget (feed-forward 6% lower).
  - `score_dev.py` repeated the logged dev score of all 144 test models exactly, and flagged a model whose weights had been changed.
  - On 8 invented data sets (4 per part, both tasks), `rq2.py` gave the same choices, predictions, limits and verdicts as a separately written version. It refused to open test scores before the choices were committed and after they were edited.
  - **Not checked:** the real peft library and the real model, which can't run on the laptop. The dev-score check covers this on the first model.

### POS placement on Colab: batches b6_place_pos_seed1 to 5 (27 Dec 2026, run by Whoopie, commit 47d69d1, 1 x NVIDIA L4, fp16)

- **Complete [Observed]:** 360 of 360 runs (6 placements x 12 training languages x 5 seeds), 4,320 test scores and 2,592 dev scores. 11.4 hours on the L4, up to 5.8 GB per run, no collapsed run. 60 runs were stopped by the 20-epoch limit instead of by early stopping.
- **Checked before merging:** commands, commit, data checksum, library versions, learning rate and ranks are as planned. All 216 models of seeds 1–3 repeat their logged dev score. The merged files are identical to the zips.
- **Adapters:** not in the zips. The only copy is on Whoopie's Google Drive.
- **Choices, from dev scores of seeds 1–3 only** (`results/s4_rq2/placement_choices.json`, written 28 Dec by `rq2.py choose --part placement`; a separate calculation gives the same scores and best placements). Zero-shot dev accuracy, mean over the 12 target languages [Observed]:

  | Placement | Uniform | Layers 1–8 | Layers 9–16 | Layers 17–24 | Attention only | Feed-forward only |
  |---|---|---|---|---|---|---|
  | Dev accuracy | 58.21 | 51.18 | 55.98 | 57.02 | 58.45 | **59.63** |

  - Feed-forward only is the best placement of 11 of the 12 languages. isiXhosa prefers layers 17–24, in all three seeds.
  - The typology, family and overall-best rules all predict feed-forward only for all 12 languages.
- **What this already decides:** Gate B cannot pass for POS placement, whatever the test scores are.
  - Condition 1 needs an advantage in at least 3 languages. Only isiXhosa's own choice differs from the overall best, so at most 1 language can have one.
  - Condition 2 needs typology to score higher than family and the overall best. The three rules make the same predictions, so they get the same score.
- **Test on seeds 4 and 5** (28 Dec, `rq2.py test --part placement`, after the choices were pushed in 54060b3; `results/s4_rq2/placement_test.json`; a separate calculation agrees) [Observed]:
  - **Gate B does not pass for POS placement.** Condition 1: no language gains more than the noise limit (1.29 points) from its own choice; 3 are needed. isiXhosa's own choice scores 0.13 below feed-forward only. Condition 2: typology, family and overall best all score 60.31.
  - Zero-shot test accuracy, mean over the 12 target languages:

    | Placement | Uniform | Layers 1–8 | Layers 9–16 | Layers 17–24 | Attention only | Feed-forward only |
    |---|---|---|---|---|---|---|
    | Zero-shot | 58.62 | 51.63 | 56.28 | 57.29 | 59.05 | **60.31** |
    | In-language | 90.75 | 90.27 | 89.89 | 89.79 | 90.90 | 90.81 |

  - Feed-forward only beats uniform LoRA by 1.69 points, in all 12 languages and in both seeds (1.54 and 1.83). Exact sign-flip test over the 12 languages: p = 0.0005, or 0.002 after Holm over the five comparisons with uniform. **This significance test was not in the plan, so it is exploratory.** The choice of feed-forward only was made on dev and fixed before.
  - In scale: the POS room to improve in transfer is 32.13 points (T4 runs), so the gain recovers about 5% of it.
  - Learning rates were tuned for uniform LoRA only.
- **NER placement:** not run. From the POS times, about 73 hours on one L4 for all 5 seeds [Estimate].

### Source languages: dev scores and choices, batch b5_rq2_dev on Kaggle (27–28 Dec 2026, version 10, commit 47d69d1, 2 x Tesla T4, fp16)

- **Complete [Observed]:** 8 of 8 commands in 29 minutes. The 72 all-data LoRA models of seeds 1–3 were scored on all 12 dev sets (432 scores per task). Every model repeats its logged dev score exactly. Merged into `results/s4_dev_ner` and `results/s4_dev_pos`.
- **Choices, from dev scores only** (`results/s4_rq2/source_choices.json`, written 28 Dec by `rq2.py choose --part source`; a separately written version gives the same choices, predictions and rankings) [Observed]:

  | | NER | POS |
  |---|---|---|
  | Overall-best source (runner-up) | chiShona (isiZulu) | chiShona (Luganda) |
  | Languages whose own best source differs from the overall best | 9 of 12 | 7 of 12 |
  | Languages with the same best source in all three seeds | 5 of 12 | 7 of 12 |
  | Typology rule names the language's own best source | 2 of 12 | 2 of 12 |
  | Family rule names the language's own best source | 0 of 12 | 4 of 12 |

- **Dev scores of the rules**, seeds 1–3, for orientation only. They are not the test and decide nothing [Observed]:

  | Source chosen by | NER (F1) | POS (accuracy) |
  |---|---|---|
  | Typology | 73.98 | 63.42 |
  | Family | 61.65 | 66.40 |
  | Overall best | 70.52 | 65.43 |
  | The language's own best on dev | 76.94 | 69.10 |
  | Mean of all 11 sources | 64.25 | 58.35 |


### Source languages: test on seeds 4 and 5 (28 Dec 2026, `rq2.py test --part source`, after the choices were pushed in 933a8a1)

Results in `results/s4_rq2/source_test.json`. A separate calculation gives the same numbers. [Observed]

| | NER | POS |
|---|---|---|
| Condition 1: languages whose own best source beats the overall best by more than the limit (needs 3) | 3: isiZulu +2.97, Hausa +10.84, Wolof +8.29 (limit 2.94) | 3: isiXhosa +13.03, Hausa +4.56, Wolof +4.29 (limit 3.43) |
| Condition 2: typology above family and overall best | yes | no |
| **Gate B, first stage (single sources)** | **passes** | **does not pass; closed** |

| Zero-shot test score, source chosen by | NER (F1) | POS (accuracy) |
|---|---|---|
| Typology | 75.45 | 63.46 |
| Family | 61.93 | 66.75 |
| Overall best | 70.98 | 65.64 |
| Covariates | 73.75 | 60.03 |
| Typologically nearest language | 74.50 | 62.94 |
| Highest entity overlap | 71.26 | – |
| Mean of same-family sources | 64.81 | 60.88 |
| Mean of all 11 sources | 63.93 | 58.84 |
| The language's own best on dev | 76.62 | 69.52 |

| Typology minus | NER | Holm p | POS | Holm p |
|---|---|---|---|---|
| Family | +13.51 (won 7, tied 4, lost 1) | 0.031 | −3.29 (won 2, tied 2, lost 8) | 0.098 |
| Overall best | +4.47 (won 6, tied 3, lost 3) | 0.125 | −2.18 (won 2, tied 2, lost 8) | 0.098 |

- **Wording allowed by item 8:** for NER, typology predicts the source better than family (adjusted p < 0.05). Against the overall-best source it only scored higher. For POS it did not predict better than either.
- **How fragile the NER pass is (exploratory, added after seeing the result):**
  - Condition 1 is met by 0.03 points: isiZulu +2.97 (seeds 3.25 and 2.68) against 2.94.
  - Most of the lead over family comes from isiZulu, isiXhosa and chiShona (+39.8, +61.0, +42.6), where the family rule picks Swahili. Without these three the lead is 2.09 (p 0.125).
  - Most of the lead over the overall best comes from chiShona (+37.0). Without it the lead is 1.50 (p 0.25).
- **Likely reason (exploratory):** only these three languages attach a lowercase prefix to names (40–61% of entity mentions, under 1% in the other nine). NER transfer among the three averages 82.2 F1, against 39.0 from the other nine languages. Prefixed names is one of the four features of the typology rule.
- **Limitation:** the prefixed-name share is measured on labelled NER training data, so this rule is not free of target-language labels. Step 6 (raw text) was meant to test that.

### Pooled source languages, NER: the runs (28 Dec 2026 to 2 Jan 2027, all five seeds done)

The second stage of 4b (`preregistration.md`, Section 11, items 8 and 10). 4b passes for NER only if this stage passes too.

- **Runs:** `b7_pool_ner_seed1` to `5`, 12 LoRA runs each. Each run trains on 11 languages together (517 sentences each, 5,687 in total) and is tested on the 12th. Seeds 1–3 are also scored on the dev set of that 12th language.
- **Where:** Kaggle's two T4s, about 3 h per seed [Estimate] (`run_pooled_guide.md`). The first plan was Whoopie's Colab Pro with `notebooks/colab_pooled.ipynb`.
- **The check on Colab failed (28 Dec) [Observed]:** `b7_check_t4` repeated one Kaggle run (NER, LoRA, Setswana, seed 4) on a Colab T4. GPU type, library versions and data were the same. Best dev moved by 0.66 points and the 12 test scores by 0.06 to 3.44, against a limit of 0.1. As item 10 says, the pooled runs go to Kaggle (`results/_sessions/b7_check_t4_colab_2026-12-28/check.txt`).
  - **Kaggle does repeat itself:** the POS Swahili runs of 17 and 19 December (LoRA 3e-4 and full 2e-5, seed 1, two sessions) have the same dev score in every epoch both ran and the same test scores. This was not checked for NER.
  - **Size of the gap:** 1.07 points on average over the 12 test sets, against 2.10 between two Kaggle seeds of the same model. It has no clear direction (mean −0.12). This is one run only.
  - **Cause:** not known. The runs do not log the processor or the GPU driver.
- **Seeds 1 and 2 are trained and merged (28 Dec) [Observed]:** 24 of 24 runs finished on Kaggle's T4 x2 at commit a807a13, seed 1 by Bellah and seed 2 by Whoopie. A run took 26 to 32 minutes. Settings, versions, data and saved weights all match the plan. Test scores have not been compared.
  - **Dev scores [Observed]:** both seeds are scored on dev, and all 24 models repeat their logged score exactly. Seed 1 was scored on 29 Dec in a short session of its own (`b7_pool_dev_ner_seed1`, at commit 4aedc84, same scoring code), because its training session had a limit of 2.9 h and the training took 3.04 h. No choice is made before seed 3 is scored too.
  - **Epoch limit:** the best epoch was the last one (20) in 7 of 24 pooled runs, against 6 of 48 single-source LoRA runs (seeds 2–5). Some pooled models may therefore still have been improving. Epochs 16 to 20 added 0.34 points on average to the dev score they are selected on (at most 1.11). The limit stays at 20, as item 10 fixes; this belongs in the paper's limitations.
- **Seeds 3 to 5 are trained and merged (2 Jan 2027) [Observed]:** 36 of 36 runs finished on Kaggle's T4 x2, seeds 3 and 4 by Whoopie (commit 309d8d0) and seed 5 by Bellah (commit eb4bee3, 12 runs in 2.96 h). The training code is the same in all commits. GPU type, versions, data and settings match seeds 1 and 2. Over all 60 runs the best epoch was the last one (20) in 17.
- **Tested on a laptop CPU only [Observed]:**
  - The seed 1 batch ran from start to end with a tiny model, 12 sentences per split and a stand-in for the peft library: 12 models trained and 12 scored on dev.
  - Training and dev scoring use the same 814 dev sentences in the same order.
  - On 8 invented data sets, `rq2.py` gave the same pooled choices, conditions and rule means as a separately written version. The first-stage and placement files come out unchanged.
  - Every code cell of the notebook ran with Colab, Drive, the GPU name and pip replaced by stand-ins. It refused an L4, stopped when the check failed, and went on when it passed.

### Pooled source languages, NER: choices and test on seeds 4 and 5 (2 Jan 2027, `rq2.py test --part pooled`, after the choices were pushed in eb4bee3)

Choices in `results/s4_rq2/pooled_choices.json`, results in `results/s4_rq2/pooled_test.json`. A separate calculation gives the same numbers. [Observed]

- **Choices, from the dev scores of seeds 1–3:** the family and overall-best rules choose the pooled model for all 12 languages. The typology rule chooses it for 6 and a single source for the other 6, so only those 6 can separate the rules. The smallest adjusted p possible is then 0.0625.

| | NER |
|---|---|
| Condition 1: languages whose own best option beats the overall best by more than 2.94 (needs 3) | 1: Hausa +6.21 |
| Condition 2: typology above family and overall best | no |
| **Gate B, second stage** | **does not pass; 4b is closed for NER too** |

| Zero-shot test score (F1), option chosen by | NER |
|---|---|
| Typology | 75.18 |
| Family, overall best, always pooled | 75.93 |
| Covariates | 75.01 |
| The language's own best on dev | 76.84 |

- **Typology minus pooled:** −0.75, won 0, tied 6, lost 6, Holm p 0.0625. Per language: chiShona −3.35, chiChewa −2.35, Twi −2.02, Luganda −0.68, Yorùbá −0.45, Setswana −0.13.
- **Wording allowed:** typology does not improve on a model trained on all other languages together. The difference is not significant, so the pooled model is not shown to be better either.
- **Against the first stage (exploratory):** the pooled model is 0.48 above the single source that typology picks (75.45), and higher in 9 of 12 languages.
- **RQ2 as a whole:** Gate B stays closed in all three cases tested (POS placement, POS source, NER source). NER placement was not run.
