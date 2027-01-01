# Pre-registration (Step 0)

**Date:** 17 December 2026. **Status:** agreed. On 17 December 2026 Bellah reported the supervisor's approval to proceed. That approval is taken to cover the recommended option for each of decisions D1–D6 (Section 10) unless the supervisor says otherwise. This file has to be committed before any Step 3 result is looked at.

**Origin of each rule:** marked **[Design]** when it comes from `start-over-research-design.md`, and **[Proposed]** when this draft adds or sharpens it. The approval of 17 December 2026 is taken to cover every [Proposed] item unless the supervisor says otherwise.

**Results:** none are reported here. Every threshold is fixed before any Step 3 result exists.

Anything not fixed here, or changed after a result is seen, is reported as **exploratory**.

---

## 1. Questions

| RQ | Question | Primary test | Falsified if |
|---|---|---|---|
| RQ1 Gap | Where does standard PEFT fall short: within a language, with little data, or across languages? | Step 3, Gate A | LoRA's shortfall is within the noise floor in every regime [Design] |
| RQ2 Signal | Does the best PEFT setup (where parameters go; which source languages help) differ between languages, and does typology predict the difference better than family? | Step 4, Gate B | The per-language advantage is within the noise floor, or typology predicts no better than family [Design] |
| RQ3 Method | Does a setup chosen from typology beat uniform LoRA, AdaLoRA and a shuffled-typology control at equal budget on held-out languages? | Step 5 | The method is no better than the shuffled control or AdaLoRA [Design] |
| RQ4 Discovery | Can typology measured from raw text replace database features without losing the gain? | Step 6 | Raw-text features keep less than half the gain [Design threshold, fixed here at 50%] |

Efficiency is measured on every run (peak memory, time, trainable parameters) and reported, but it is not a separate question [Design].

## 2. Languages

- **Sample:** to be approved after `language-table.md`. Recommended: 12 languages (isiZulu, isiXhosa, chiShona, chiChewa, Kinyarwanda, Luganda, Swahili, Setswana, Yorùbá, Hausa, Wolof, Twi). Lean alternative: 8.
- **Gate 0 result:** verb-prefix attachment is tied to family in every sample from these datasets.
- **Chosen handling: option C** (chosen 17 December 2026; decision D1, covered by the approval of 17 December 2026):
  - Attachment is tested only within Bantu (Section 7, "Attachment within Bantu").
  - No result is described as an effect of attachment apart from family.
  - The two attachment measures (verb length, short function words) are left out of the typology rule in Gate B, which compares typology with family across all languages.
  - Options A (rewriting isiZulu with prefixes split off) and B (adding Sepedi or Sesotho data) are not pursued.

## 3. Data, model and protocol

| Item | Fixed value | Source |
|---|---|---|
| NER data | MasakhaNER 2.0, GitHub commit `ba5843cd08aa491d5f96a5e809e71eb9ec461391`, checksums in `data_manifest.json` | [Design] |
| POS data | MasakhaPOS, Hugging Face revision `78183f7e6d8d1afb52a193996738df9111ba4789`, checksums in `data_manifest.json` | [Design] |
| Model | `Davlan/afro-xlmr-large-76L`, revision `14a5ee38911f7f9992cf7a1c5fcd1588d9d14319` | [Design] |
| Second model (Step 8 only) | AfroXLMR-base or Serengeti: choose before Step 8 | [Design] |
| Training | Up to 20 epochs, early stopping on dev with patience 5; batch 16; max length 256 pieces; fp16 with loss scaling; deterministic algorithms on | [Design]; values from `src/train.py` |
| Learning rates | 2e-5 for full fine-tuning; 3e-4 for LoRA and AdaLoRA | [Proposed] |
| LoRA default | Rank 8 on query and value, all 24 layers, α = 16, dropout 0.1 | Current `train.py` default |
| AdaLoRA | Starts at about 1.5× the rank, ends at the rank of the LoRA it is compared with; budget schedule over 8 epochs | Current `train.py` |
| Equal budget | Every arm compared at "equal budget" has the same number of trainable LoRA weights (`--lora_budget_ref`), within one rank step | [Design] |
| Saved | Every run's adapter, test predictions (top-2), run log with GPU, memory, time, versions and git commit | [Design] |

**On learning rates:**
- The design asks for the same tuning effort for every method.
- Proposal: a 3-value grid per method (full fine-tuning 1e-5, 2e-5, 5e-5; LoRA and AdaLoRA 1e-4, 3e-4, 1e-3), on dev, one seed, NER and POS.
- Run it on two languages that are not used for any held-out evaluation, or, if every language is held out at some point, on all languages at all-data before any other Step 3 run.
- If the grid is not approved, the defaults above are used for every language and that is stated as a limitation.

## 4. Primary metrics

| Task | Metric | Definition |
|---|---|---|
| NER | Entity F1 | Exact span and type match over PER, ORG, LOC, DATE, micro-averaged over the test set (`score()` in `src/token_baseline.py`). Words cut off by the 256-piece limit count as wrong. |
| POS | Accuracy | Word-level accuracy over all words, punctuation included (same function) |

**Primary statistic:** the difference between two arms, paired by (language, seed, subset), averaged over the languages of a pooling set with equal weight per language [Design].

**Tests:** two-sided sign-flip permutation test over paired runs, exact when there are 16 pairs or fewer, with the Wilcoxon test as a check. The 95% interval comes from a hierarchical bootstrap: seeds, then test sentences, 2,000 resamples. All three are computed by `bellah/src/stats.py compare`. [Design]

**Holm correction:** applied within each family of comparisons, listed in Section 7.

**Single-language claims** [Proposed]:
- With 5 seeds, the smallest possible exact p-value for one language is 2/32 = 0.0625, so no single-language difference can reach p < 0.05.
- Single-language statements therefore use the noise-floor rule (Section 5) only, and are described as "above the noise floor", never as significant.

## 5. Noise floor

| Term | Definition | Source |
|---|---|---|
| Seed SD (σ) | For each task × regime, the root-mean-square of the per-language standard deviations over seeds of the uniform LoRA baseline (`stats.py noise`) | [Proposed] |
| Cell noise floor (N) | 1.96 × √2 × σ: how far two single runs of the same setting differ 95% of the time | [Design] "95% range of differences between reruns" |
| Determinism check | Same setting and same seed, rerun on the same GPU type. Must match to within 0.1 points; if not, that cause is found before Step 4 | [Proposed] |

The first round's POS seed noise was about 0.55 points [Observed, first round]. N is re-measured on the new protocol and the new languages.

## 6. Regimes, seeds and pooling sets

**Regimes** [Design, with the POS correction proposed]:

| Regime | NER | POS |
|---|---|---|
| All training data, in-language | yes | yes |
| 1,000 training sentences, in-language | yes | no: every POS training set has 693–893 sentences |
| 100 training sentences, in-language | yes | yes |
| Zero-shot transfer: train on one source language (all data), test on another | all ordered pairs in the sample | all ordered pairs |
| Few-shot transfer: source adapter, then 100 target sentences | two sources per target: the pooled other languages, and the single best zero-shot source chosen on dev | same |

**Seeds and subsets:**
- Headline comparisons: seeds 1–5 [Design].
- Exploratory grids: seeds 1–3 [Design].
- 100- and 1,000-sentence regimes: 3 training subsets, with a dev set of at most 100 sentences [Design].
- Few-shot transfer: 3 subsets × 3 seeds [Proposed, to keep the number of runs down].
- Full fine-tuning: run only in the all-data, in-language regime and the 100-sentence regime. LoRA's gap to full fine-tuning is measured there. [Proposed, from the lean version]

**Pooling sets**, fixed now [Proposed]:

| Set | Languages (12-language sample) |
|---|---|
| ALL | all sample languages |
| BANTU-ATTACHED | isiZulu, isiXhosa, chiShona, chiChewa, Kinyarwanda, Luganda, Swahili |
| NON-BANTU | Yorùbá, Hausa, Wolof, Twi |
| BANTU | BANTU-ATTACHED plus Setswana (the within-Bantu attachment analysis) |
| PREFIXED-NAMES | isiZulu, isiXhosa, chiShona |
| Setswana | reported on its own, never pooled |

In transfer regimes a cell is a (source, target) pair. Pools are defined by target language, with every source in the sample except the target.

## 7. Gates and success rules

### Gate 0 (Step 1)

Passed for prefixing, noun class or gender, type-token ratio and prefixed names once Wolof and Twi are in. Short function words pass only narrowly (Twi 0.076 against Kinyarwanda 0.112). Failed for verb length in every sample. Both attachment measures are handled as in Section 2.

### Gate A (Step 3), per task × regime

Comparison family for Holm: the regimes of one task.

The regime passes if both hold:
1. The pooled room to improve, over ALL, has a Holm-adjusted p < 0.05.
2. Its point estimate is larger than N.

Room to improve is the larger of [Proposed]:
- full fine-tuning minus LoRA (in the regimes where full fine-tuning runs);
- in transfer regimes, in-language LoRA (all data) minus transfer LoRA.

Methods are tested only in passing regimes [Design].

### Gate B (Step 4), separately for 4a (where parameters go) and 4b (which sources)

**Options** [Design]:
- **4a:** uniform LoRA on all 24 layers; LoRA on layers 1–8, 9–16 or 17–24 at three times the rank; attention only; feed-forward only. All at equal budget.
- **4b:** each single source; all other languages pooled; the best single source per target.

**Selection** [Design, rule 6]:
- Each language's best option is chosen on dev scores from seeds 1–3.
- The single overall-best option is the one with the highest mean dev score over all languages from seeds 1–3.
- Both are scored on test with seeds 4–5.

**Per-language advantage:** test score of the language's own choice minus test score of the overall-best option. Mean of seeds 4 and 5, paired by seed.

**Prediction test** (leave one language out) [Proposed]: for each held-out language, three rules predict its best option from the other languages' dev choices.

| Rule | Prediction |
|---|---|
| Typology | Majority choice of the 3 nearest languages by Gower distance (ties: the nearest) over the features that passed Gate 0: prefixing, noun class or gender, type-token ratio, prefixed names, and morphemes per word once computed. Verb length and short function words are left out (Section 2). |
| Family | Majority choice among the other languages of the same family group (Bantu or not); ties: the overall best |
| Overall best | The overall-best option fitted without the held-out language |
| Covariates (reported, not part of the gate) | As Typology, using pretraining exposure, training-set size and pieces per word |

Each rule is scored by the mean test score (seeds 4–5) of the option it predicts, over held-out languages.

**Pass rule:**
1. Per-language advantage larger than N / √2 in at least 3 languages. N / √2 is the 95% noise range of a 2-seed paired mean. [Design, threshold proposed]
2. **And** the Typology rule's mean test score is higher than both the Family rule's and the Overall-best rule's. [Design]

With 8–12 languages this test has little power. The number of languages where Typology beats Family, loses or ties is reported alongside the mean.

**If neither 4a nor 4b passes:** Step 5 is skipped and the paper is the analysis paper [Design].

### Attachment within Bantu (Steps 3 and 4) [Proposed, following option C]

- **Languages:** the BANTU pool: 8 languages in the 12-language sample, 5 in the lean 8.
- **Measure:** verb length (characters per VERB word). Setswana is the only one that writes the prefixes separately; the others differ in degree (7.44–9.41 characters).
- **Outcomes, per task:**
  1. LoRA's gap to full fine-tuning, in each regime that passed Gate A;
  2. each Step 4a option's score minus uniform LoRA's (layers 1–8, 9–16, 17–24, attention only, feed-forward only).
- **Test:** Spearman correlation between verb length and each outcome across the Bantu languages. Exact permutation p-value: all 8! = 40,320 orderings (5! = 120 in the lean sample). Holm over the outcomes of one task.
- **Sensitivity:** every correlation is repeated without Setswana. Setswana's own outcome is also compared with the mean of the attached languages, using the noise floor N.
- **How results are worded:**
  - Holds with and without Setswana: "within Bantu, longer verbs go with X".
  - Holds only with Setswana: "Setswana differs from the other Bantu languages in X". Not attributed to attachment, since anything else particular to Setswana could cause it.
  - Never: "attachment causes X", or "attachment, not family, explains X".
- **Power:** low with 8 languages and lower with 5. A null result is reported as inconclusive, not as evidence of no effect.
- **Code:** `bellah/src/stats.py corr`, with `--tgts` for the BANTU pool and `--drop tsn` for the sensitivity check. Checked on 17 December 2026: rho and exact p-values match a brute-force scipy reference.

### Step 5 success (RQ3)

- **Setting:** leave one language out, equal budget, seeds 1–5, only in regimes that passed Gate A, on held-out languages.
- **Comparisons:** the method minus each of uniform LoRA, AdaLoRA and the same method with shuffled typology features. Shuffled means feature vectors permuted across languages, 3 permutations fixed by seed.
- **Holm family:** these three comparisons, per task.
- **Success:** every comparison over ALL has a Holm-adjusted p < 0.05 and a point estimate larger than N. [Design, sharpened]
- **Also reported, not part of the rule:** MAD-X or TIPA-style adapters, pooled multi-source LoRA, the best single source and IFCLoRA if it runs.

### Step 6 success (RQ4)

- **Retained share:** (raw-text method minus uniform LoRA) divided by (database method minus uniform LoRA), over ALL.
- **Pass:** the share is at least 0.5 and the raw-text method passes the Step 5 rule against uniform LoRA. Defined only if Step 5 succeeded. [Design: "at least half"; rule proposed]

## 8. Typology features and covariates

**Features**, as measured in `language-table.md` (definitions there):

| Feature | Measure used in analyses |
|---|---|
| Verb-prefix attachment | Verb length (characters per VERB word); grammar sources as labels. Within-Bantu analysis only |
| Separate function words | Share of 1–3-letter AUX, PRON, PART words. Reported; not in the Gate B typology rule |
| Word-form richness | Type-token ratio over 20,000 words; morphemes per word from Morfessor or gold segmentation when computed (Step 6, or before Step 4 if the predictor needs it) |
| Prefixing vs. suffixing | WALS 26A, else Grambank prefix share |
| Noun class or gender | WALS 31A, else Grambank (rule in `language-table.md`) |
| Prefixed names | Share of entity mentions written lowercase prefix plus capital |

**Covariates:**

| Covariate | Measure |
|---|---|
| Family | Narrow Bantu or not (WALS genus) |
| Pretraining exposure | Word-level pseudo-perplexity on SIB-200 under the pinned model (`src/pseudo_perplexity.py`), measured for every sample language before Step 3 |
| Training-set size | Sentences, per task |
| Entity overlap | Matrix in `results/step1/entity_overlap.csv` (NER transfer only) |
| Pieces per word | Pinned tokenizer, NER training text |

Script is not a covariate: all candidate languages use Latin script.

## 9. What is exploratory

- Every Step 7 analysis: errors by entity type, prefixed names, unseen word forms, long words, layer probes.
- SIB-200.
- Any regime, pool, feature or seed set not listed above.
- Any rule changed after a result is seen. The change and the reason are recorded in this file with a date.

## 10. Decisions for the supervisor (recommended options taken as approved, 17 December 2026)

| # | Decision | Recommendation |
|---|---|---|
| D1 | How to handle verb-prefix attachment being tied to family | Chosen on 17 December 2026: option C, test within Bantu only. Needs the supervisor's agreement |
| D2 | Language sample | 12 languages; lean 8 if compute is short |
| D3 | Learning-rate grid for every method, or fixed defaults | The grid: the design requires equal tuning effort |
| D4 | Practical threshold: N for pooled comparisons (strict), or only the statistical rule | N, as written: a pooled gain smaller than one run's noise is hard to act on |
| D5 | The Gate B prediction rules (3 nearest neighbours by Gower distance; family majority) | As written |
| D6 | Few-shot transfer from two sources per target instead of all pairs | As written; all pairs need 132 source–target pairs instead of 24 for 12 languages (5.5 times the runs), or 56 instead of 16 for 8 |

Once agreed, this file is committed and every later change is dated here.

## 11. Dated changes and clarifications

**17 December 2026, before any Step 3 run:**

1. **Sample:** the 12 languages of Section 2.
2. **Learning rates:** the grid of Section 3 runs on all 12 languages (every language is held out at some point). It uses all data, seed 1, both tasks and every method.
   - One learning rate is chosen per task and method: the one with the highest mean dev score over the 12 languages.
   - Ties go to the default (2e-5 for full fine-tuning, 3e-4 otherwise).
   - Test scores are never used for the choice.
3. **Reuse of grid runs:** the grid runs evaluate on all 12 test sets and keep their adapters and predictions. The runs at the chosen learning rate then count as seed 1 of the Step 3 all-data baselines, in-language and zero-shot. Seeds 2–5 run afterwards with the chosen rate.
4. **Pipeline checks before the grid:**
   - AdaLoRA at full length on a GPU must reach its final budget (`adalora_budget_reached`).
   - Two identical runs (same setting, same seed) must agree to within 0.1 points (Section 5).

**24 December 2026, after the b2c results were seen and before any run of batch b2e:**

5. **Seed 1 of the NER all-data baselines for yor, hau, wol and twi** (changes item 3 for these four languages only):
   - **What happened:** their grid runs (batch b2c) ran on an NVIDIA L4 with torch 2.14.1. The grid runs of the 8 Bantu languages ran on Tesla T4s with torch 2.11.0. In seed 1, the machine is therefore mixed with Bantu against non-Bantu.
   - **Change:** the 12 runs at the chosen rates (4 languages, 3 methods) are repeated on T4s with the same setting and seed (batch b2e). The repeats count as seed 1 of the baselines, in-language and zero-shot, whatever they score.
   - **Not changed:** all 36 b2c runs stay in the learning-rate grid, and the rule for choosing a rate is the same. The repeats are not used to choose a rate.
   - **If the last two grid runs (swa, LoRA) move the LoRA rate away from 3e-4,** the four LoRA repeats are run again on T4s at the new rate, and those count as seed 1.
   - **Status:** the b2c dev and test scores had been seen when this was written, so the change is reported as made after a result was seen. The reason is the machine, not the scores. As a check, the results are also reported with the b2c runs as seed 1, together with the 12 differences between the two machines.
   - The supervisor has not yet been asked about this change.

**25 December 2026, after the two swa runs and before any of the T4 repeats:**

6. **NER learning rate for LoRA, and the batch of the T4 repeats:**
   - With swa in, the rule of item 2 gives 3e-4 for LoRA (mean dev F1 87.47, against 86.83 at 1e-3). The four LoRA repeats of item 5 keep that rate.
   - Batch b2e was run with the two swa runs only. The 12 repeats of item 5 are now in their own batch, b2f. The commands are unchanged.

**26 December 2026, before any run of the 100-sentence regime under this protocol** (approved by Bellah the same day; the supervisor has not yet been asked):

7. **The 100-sentence regime (batches b4_n100_seed1, 2 and 3):**
   - **Training length:** up to 100 epochs with patience 20, instead of 20 and 5, for every method in this regime. All other regimes keep 20 and 5.
     - **Reason:** 100 sentences give 7 training steps per epoch, so 20 epochs are 140 steps. All-data NER takes 219 to 490 steps for one epoch.
     - **Evidence, first-round pilot** (4 languages, 40 epochs allowed, patience 5): the best epoch was after 20 in 21 of the 24 LoRA runs and 11 of the 24 full fine-tuning runs, and 7 LoRA runs were still going at epoch 40. One LoRA run (NER, isiZulu, seed 3) was stopped at epoch 6 with a test F1 of 0.03.
     - The old limit would therefore cut LoRA off more often than full fine-tuning, and part of the gap would only show the time limit.
   - **Seeds and subsets:** 3 seeds x 3 subsets, so 9 runs per language, task and method, as in the few-shot transfer regime. Section 6 fixes the 3 subsets, but not whether they are crossed with all 5 seeds. That would be 15 runs, and is left out because of the compute.
   - **Learning rates:** those chosen on all data (item 2). They are not tuned again for 100 sentences, and this is stated as a limitation.
   - **Noise floor:** sigma is taken over seeds within one language and one subset. Another subset is another setting, not a rerun, and the comparisons are paired by subset. `stats.py noise` pooled the subsets before; results with one subset do not change.
   - **Methods:** full fine-tuning and LoRA, which Gate A needs. AdaLoRA follows only if the regime passes, and its budget schedule (8 epochs, here 56 steps) must be set again first.
   - **Known before this was written:** the first-round pilot scores at 100 sentences, and the all-data results of seeds 1 to 5. No 100-sentence run existed for the current languages, learning rates and LoRA rank together.

**27 December 2026, before any score of RQ2 was computed or opened** (approved by Bellah the same day; the supervisor has not yet been asked):

8. **RQ2, Step 4: order, options and rules.**

   **Why now:** Gate A passed only in the zero-shot regime (both tasks). It failed in-language, with all data and with 100 sentences. Both parts of Step 4 are therefore judged on zero-shot transfer.

   **Known before this was written:** the zero-shot means over all 132 pairs, for each method and seed, and the noise values below. No zero-shot score had been compared by source language for seeds 4 and 5, and no model had been scored on another language's dev set.

   **Per task:** each part passes or fails separately for NER and for POS. Step 5 runs only for a task and part that passed.

   **4b, source language, first stage: the 11 single sources.** No new training: the models are the all-data LoRA runs of Step 3.
   - **Dev scores:** the 72 LoRA models of seeds 1–3 are scored on all 12 dev sets with `bellah/src/score_dev.py`. Each model's score on its own dev set must repeat the one logged in training to within 0.1 points. If it does not, nothing is used until the cause is found.
   - **A language is never its own source.** The overall-best source is the one with the highest mean dev score after subtracting each target's mean over its 11 sources, because each source is scored on a different set of 11 targets. Where the overall-best source is the target itself, the runner-up is used.
   - **Held-out language:** its dev scores are not used in any prediction for it, and it cannot be predicted as its own source. Each other language's choice is its best source on dev, leaving out itself and the held-out language.
   - **Typology rule:** as in Section 7, over four features: prefixing, noun class or gender, type-token ratio and prefixed names. Morphemes per word is left out, because it was not computed. Numbers are divided by their range over the 12 languages. A feature missing for one of two languages is skipped.
   - **Values filled in:** Kinyarwanda is in neither database and chiChewa has no value for prefixing. Compared on two or three features only, Kinyarwanda looked close to almost every language. They are set as follows; the Step 1 tables and Gate 0 are not changed.

     | Language | Feature | Value | Source |
     |---|---|---|---|
     | Kinyarwanda | Prefixing | prefixing | Lee-Kleinberg (n.d.), *The Kinyarwanda -iz- Morpheme*, honors thesis, Swarthmore College, p. 5: negation, subject, tense and object come before the verb root |
     | Kinyarwanda | Noun class or gender | noun classes | The same thesis, p. 6: 16 noun classes marked by prefixes |
     | chiChewa | Prefixing | prefixing | Mchombo (2004), *The Syntax of Chichewa*, Cambridge University Press, Sections 1.2–1.4: noun-class prefixes; negation, subject, tense and object markers are added before the verb stem (he calls them proclitics) |

   - **Noise limit for the per-language advantage (N / √2):** 2.94 points for NER and 3.43 for POS, from N = 4.16 and 4.85 of the zero-shot regime.
   - **Freeze:** the choices and predictions are written to `bellah/results/s4_rq2/source_choices.json` from dev scores alone, and committed. `bellah/src/rq2.py test` opens the scores of seeds 4 and 5 by source only if that file is committed and unchanged.

   **4b, second stage: pooled sources, only for a task that passes the first stage.**
   - **Same amount of data as one source:** 517 sentences from each of the other 11 languages for NER and 69 for POS (the mean training size divided by 11), with 74 and 14 dev sentences each. Pooling all data would take about 11 times as long.
   - Pooling is then added as a twelfth option and both conditions of Gate B are checked again. 4b passes only if both stages pass. This is stricter than the original rule.
   - If the first stage fails, 4b is closed. Pooled runs are then reported only if there is compute, and as a comparison, not as part of the gate.

   **Reported next to Gate B, not part of it:**
   - The typology rule against the family rule and against the overall-best rule: exact sign-flip test over the 12 held-out languages, Holm over the two comparisons of a task, and the number of languages won, tied and lost.
   - **Wording:** "typology predicts the source better than family" only if that test gives an adjusted p < 0.05. Otherwise the paper says that it scored higher, or did not. The gate only decides whether to go on to Step 5: in a simulation with invented scores and no typology effect it was passed by chance in up to 19% of cases, and with a real typology effect it was passed in 52% to 81%.
   - Rules that name a source directly: the typologically nearest language; the mean over the languages of the same family group; the mean over all 11 sources; and for NER, the language with the highest entity overlap.
   - The covariate rule of Section 7.

   **4a, placement:**
   - **Options:** the six of Section 7. Uniform LoRA is rank 8 on query and value in all 24 layers. The three layer bands use rank 24, attention only rank 4 and feed-forward only rank 3. The feed-forward option has 6% fewer LoRA weights, the nearest whole rank.
   - **Learning rates:** those of uniform LoRA (3e-4 NER, 1e-3 POS). They are not tuned per option, which is stated as a limitation.
   - **Score of an option for a target language:** the mean over the 11 models trained on the other languages. In-language scores are reported, but they decide nothing.
   - **Choice and test:** as in Section 7, on dev with seeds 1–3 and on test with seeds 4 and 5.
   - **Held-out language:** its dev scores are not used in any prediction for it, and models trained on it are left out of the other languages' means.
   - **Noise limit:** N = 1.96 x √2 x σ, where σ is the spread over the 5 seeds of that same mean, for uniform LoRA on the same GPU type. On the T4 runs, N / √2 is 0.92 for NER and 1.16 for POS.
   - **Machine:** all placement runs, uniform LoRA included, run on one GPU type (NVIDIA L4 on Google Colab). No placement run is compared with a T4 run, because repeating LoRA runs on the other machine moved scores by up to 1.3 points.
   - **Order:** POS first, then NER one seed at a time. The gate is computed for a task only when all 5 seeds are complete. An incomplete task is reported as not tested.
   - **Not saved:** subword predictions, because of their size (about 1 GB). Per-sentence counts and the adapters are kept.
   - **Attachment within Bantu:** the correlation of Section 7 uses the same option scores.

**27 December 2026, 11:25 (Kigali time), while the dev-scoring run was still in Kaggle's queue:**

9. **Test scores by source language appeared in a workbook before the choices were made.**
   - **What happened:** commit 2d9d860 (Whoopie, 11:09) added the tabs "S3 Transfer NER" and "S3 Transfer POS" to `results/results.xlsx`. They show the test score of every source and target language, averaged over seeds 1–5, for LoRA and full fine-tuning, with the best source of each target in bold. Item 8 keeps these scores of seeds 4 and 5 closed until the choices are committed.
   - **Order:** the rules of item 8 and the script that makes the choices were committed at 11:05 (b18bb61), before that commit. The tables may have been made earlier than they were committed, so the sentence in item 8 that no such comparison existed is true only as far as Bellah knew.
   - **Who has seen them:** nobody, as reported by Bellah on 27 December. The tabs are written by a script (`src/build_workbook.py`), which Whoopie ran.
   - **What does not change:** the rules of item 8 stay as committed. `bellah/src/rq2.py choose` makes the choices from the dev scores of seeds 1–3 alone and does not read the workbook or any test score.
   - **From now on:** the two tabs stay closed until `source_choices.json` is committed. The paper's limitations or appendix will mention this.

**28 December 2026, 14:25 (Kigali time), after the first stage of 4b was tested and before any pooled model was trained:**

10. **RQ2, 4b, second stage: details that item 8 left open.**
    - **Known before this was written:** all first-stage results on seeds 4 and 5 (`results/s4_rq2/source_test.json`). NER passed the first stage, with condition 1 met by only 0.03 points. POS did not pass, so there is no pooled stage for POS.
    - **Models:** 12 target languages x 5 seeds = 60 LoRA runs for NER. Each is trained on the other 11 languages together, with the sizes of item 8: 517 training and 74 dev sentences per language. The best epoch is chosen on those 11 x 74 dev sentences.
    - **Sentences:** one fixed random subset per language (subset 1), the same for all seeds and targets. The spread over seeds therefore does not include the effect of drawing other sentences. This is stated as a limitation.
    - **Not tuned again:** learning rate 3e-4, rank 8 on query and value, up to 20 epochs with patience 5, as for the single sources.
    - **Dev scores:** the pooled models of seeds 1–3 are scored on the full dev set of their target language with `score_dev.py`. Each must first repeat its logged score on its own 11 x 74 dev sentences to within 0.1 points.
    - **How pooled enters the rules:** as one more option, "pooled", next to the 11 single sources. Every rule of item 8 is used unchanged: own best, overall best (now centred on the mean over a target's 12 options), typology, family and covariates. The noise limit stays 2.94 points.
    - **Held-out language:** a pooled model for another language has seen 517 training sentences of the held-out language, as one of its 11 sources. It is kept, because leaving two languages out would take 132 models per seed. The pooled model used for the held-out language itself has seen none of its data.
    - **Also reported, not part of the gate:** always using the pooled model.
    - **Freeze:** the choices are written to `results/s4_rq2/pooled_choices.json` from dev scores alone and committed. Only then does `rq2.py test --part pooled` open the pooled test scores of seeds 4 and 5. The files of the first stage do not change.
    - **Machine:** Tesla T4 with PyTorch 2.11.0+cu130, as for the single-source models. On any machine other than Kaggle's, one Kaggle run is repeated first (NER, LoRA, Setswana, seed 4). Its best dev score and its test scores on all 12 languages must each agree to within 0.1 points, the limit of Section 5. If they do not, the pooled runs go to Kaggle.

**29 December 2026, 11:45 (Kigali time), before any test score of a pooled model was compared:**

11. **RQ3 and RQ4 (Steps 5 and 6) are left out of this paper and become future work.**
    - **Decided by:** Bellah. Prof. Haddad and Whoopie had not been asked when this was written.
    - **Reason:** time. The pooled stage of RQ2 ends on 2 or 3 January at the earliest and the paper is due on 4 January. Steps 5 and 6 depend on Gate B and would need new training runs after that.
    - **Known when this was decided:** all results of RQ1, of 4a on POS and of the first stage of 4b, and the dev scores of the pooled models of seeds 1 and 2. No test score of a pooled model had been compared.
    - **Not run:** no experiment of Step 5 or Step 6 was started.
    - **What does not change:** the pooled stage of 4b and Gate B run and are reported as items 8 and 10 say, whatever they show. The success rules of Section 7 for RQ3 and RQ4 stay as they are for later work.
