# Start-over research design: typology-aware PEFT for Bantu languages

**Date:** 16 December 2026

**Status:** proposal for discussion. Nothing in this document has been run yet. Numbers marked **[Observed]** come from the first round of experiments in this repository. Numbers marked **[Estimate]** are planning guesses.

---

## 1. Why start over

The draft's abstract and introduction ask one question: **can a language's morphological typology tell us how to configure parameter-efficient fine-tuning (PEFT), so that it adapts and transfers better than a standard configuration?**

The first round of about 410 fine-tuning runs answered the questions around it, but not this one.

**What the first round established [Observed]**

- **Cheap fine-tuning is not short of capacity.**
  - Trained to convergence, LoRA is within 0.5 F1 of full fine-tuning on NER and 0.2 points on POS, on Kinyarwanda, Luganda, Swahili and isiZulu.
  - The first 3-point NER gap came from stopping training too early.
- **The LoRA rank sweep is flat.** Every size from 0.14% to 2.47% of the weights scores about the same on Swahili dev: 93.2–94.5 F1 on NER and 93.6–94.2 on POS.
- **Feeding word structure in through the input does not help.**
  - Morfessor cuts and the Serengeti vocabulary both lower accuracy.
  - With a matched masked-LM control, the Serengeti vocabulary still loses 1.5 F1 on NER and 0.9 points on POS.
- **The room to improve is elsewhere.**
  - With 100 training sentences, NER is 7–29 F1 below full data.
  - Zero-shot NER into isiZulu reaches only 40–53 F1.
  - Picking the best source language is worth 2–8 points over an average source.
- **One structural lead.** NER transfer into isiZulu gains 9.5 and 12.4 F1 from Luganda and Swahili with the Serengeti vocabulary. isiZulu attaches noun-class prefixes to names (*uKaunda*).

**What the first design got wrong**

1. **No headroom check before building a method.** The abstract's idea only works if the best PEFT setup differs between languages. That precondition was never tested. The one hint, the flat rank sweep, argues against it within a language.
2. **The method was tested where there was no room to improve.** In-language, full-data training is already near its ceiling on AfroXLMR-large.
3. **Typology could not be separated from family.** Four Bantu languages and one clean outsider (Hausa) cannot tell a typological effect from a family effect. Amharic also differs in script and data.
4. **Gaps were interpreted before the baseline was converged and the noise was measured.** With 3 seeds, a near-identical rerun moved Luganda in-language NER by 1.8 F1, and single transfer cells by up to 6 points.
5. **Most of the effort went to the input side (tokenization).** The abstract's method puts structure *into the PEFT modules*, which is a different route.

This design fixes these in order. No typology-aware method is built until the data show it has room to win.

---

## 2. Claims in the abstract and where each is tested

| Claim in the abstract or introduction | Tested in |
|---|---|
| Models perform poorly on morphologically rich languages, because words with many inflections break their assumptions | Step 3 (where the gaps are), Step 7 (errors on complex words) |
| Different layers specialise in levels of linguistic abstraction, and standard PEFT ignores this | Step 4a (where to put trainable parameters) |
| Standard cross-lingual transfer treats target languages as uniform | Step 4b (which source languages to learn from), Step 5 |
| Contribution 1: the relationship between typology and PEFT adaptation | Steps 1 and 4 |
| Contribution 2: linguistic characteristics guide PEFT configuration, including allocation | Step 5 |
| "Data-driven, dynamic morphological discovery" | Step 6 |
| Contribution 3: performance and computational efficiency | Steps 3 and 5 (equal parameter budgets; memory and time recorded on every run) |

---

## 3. Research questions and hypotheses

These replace the work plan's RQ1–RQ4.

| RQ | Question | Hypothesis | Primary test | Falsified if |
|---|---|---|---|---|
| **RQ1 Gap** | Where does standard PEFT fall short on morphologically rich African languages: within a language, with little data, or across languages? | LoRA's shortfall is small with full data and large with little data and in transfer | Step 3 | Shortfalls are within the noise floor in every regime |
| **RQ2 Signal** | Does the best PEFT setup (where parameters go; which source languages help) differ between languages, and does the difference follow typology rather than family, script or pretraining exposure? | In at least one regime, the per-language best setup beats the single best setup, and a typology feature predicts which setup a language prefers | Step 4 | The per-language advantage is within the noise floor, or typology predicts the preference no better than family does |
| **RQ3 Method** | Does a setup chosen from typology beat uniform LoRA, model-internal allocation (AdaLoRA, IFCLoRA-style) and a shuffled-typology control, at equal budget, on languages it was not fitted on? | Yes, in the regimes that passed Gate B | Step 5 | The typology-driven method is no better than the shuffled control or AdaLoRA |
| **RQ4 Discovery** | Can typology measured from raw text replace database features (URIEL, Grambank, WALS) without losing the gains? | Raw-text features keep at least half of the gain (threshold to be fixed in Step 0) | Step 6 | Raw-text features lose most of the gain |

Efficiency (contribution 3) is not a separate question. It is measured in every step.

---

## 4. Design rules

1. **Test the premise first.** Check where the model is actually weak before proposing a fix.
2. **Measure headroom before building a method.** If every language prefers the same setup, typology has nothing to choose.
3. **Vary typology within one family, and family within one typology.** Otherwise neither effect can be isolated.
4. **One training protocol and a measured noise floor.** Nothing below the noise floor is interpreted.
5. **Controls that can embarrass the method.** Every typology-driven method is compared with a shuffled-typology version of itself. [Fekete et al. (ACL 2025)](https://doi.org/10.18653/v1/2025.acl-short.19) found random structure can help as much as linguistic structure.
6. **Select on dev, report on test.** Every "best setup" is chosen on dev data or on separate seeds, so per-language winners are not inflated by selection.

---

## 5. Step-by-step plan

### Step 0: Turn the abstract into testable questions (2 days, no GPU)

- **Purpose:** fix the questions, features, metrics and pass rules before any result is seen.
- **Tasks:**
  - Adopt RQ1–RQ4 (Section 3).
  - Fix the typology features (Section 6).
  - Fix one primary metric per question: entity F1 for NER, accuracy for POS, and the pooled difference from the baseline over run-level pairs.
  - Fix the regimes, seeds, pooling sets and every gate's pass rule (Section 7).
- **Output:** a short pre-registration file committed to the repository.
- **Done when:** the supervisor has agreed the file.

### Step 1: Choose languages that vary typology, not just family (2–3 days, no GPU)

- **Purpose:** make RQ2 answerable.
- **Candidate sample** (about 10 languages). Checked on 17 December 2026: MasakhaNER 2.0 and MasakhaPOS cover the same 20 languages, eight of them Bantu (isiZulu, isiXhosa, chiShona, chiChewa, Setswana, Kinyarwanda, Luganda, Swahili), and AfroXLMR-large-76L's model card lists all candidates below:

  | Role | Candidates |
  |---|---|
  | Bantu, prefixes written attached to the word | isiZulu, isiXhosa; chiShona to check |
  | Bantu, prefixes written as separate words | Setswana |
  | Other Bantu (classify their orthography in this step) | Kinyarwanda, Luganda, Swahili, chiChewa |
  | Non-Bantu contrasts | Yoruba (very little inflection), Hausa; Igbo or Wolof optional |
  | Left out of the main sample | Amharic: not in MasakhaNER 2.0 or MasakhaPOS, so it needs other datasets and a different script |

- **Tasks:**
  - Classify each language's orthography and morphology from grammar sources before fixing the sample. Do not rely on memory.
  - Record the features and covariates for each language (Section 6).
  - Check that AfroXLMR-large-76L's pretraining covers each language (model card).
- **Gate 0:** no feature may be perfectly tied to family in the sample. If two features move together, add a language until they don't.
- **Output:** a language table with features, covariates and dataset sizes.

### Step 2: Make the numbers trustworthy before any training (3–4 days, no GPU)

- **Purpose:** every later number is comparable and auditable.
- **Tasks:**
  - **One protocol for every method:** up to 20 epochs with early stopping (patience 5); the same tuning effort for every method, including the full fine-tuning learning rate.
  - **Seeds:** 5 for every headline comparison; 3 for exploratory grids.
  - **Reproducibility:** pin dataset versions with checksums; turn on deterministic algorithms; record GPU type, peak memory and time per run in the run log.
  - **Save everything:** every adapter and every test prediction, so new analyses don't need retraining.
  - **Few-shot runs:** 3 different training subsets per size, with a small dev set (at most 100 sentences).
  - **Statistics script** (Section 8).
- **Done when:** a smoke test reproduces one existing converged result within the noise of the first round.

### Step 3: Baselines and a map of where improvement is possible (RQ1, about 2 weeks of compute)

- **Purpose:** find where PEFT falls short, and measure the noise.
- **Methods:** full fine-tuning, LoRA, AdaLoRA, and IFCLoRA if its code is available and runs.
- **Tasks:** NER and POS (SIB-200 topic classification optional, zero-shot only).
- **Regimes:**
  1. all training data, in-language;
  2. 1,000 training sentences;
  3. 100 training sentences;
  4. zero-shot transfer (train on one language, test on another);
  5. few-shot transfer (adapter trained on a source language, then 100 target sentences).
- **Noise floor first:** rerun a subset of settings with the same seed and with new seeds. The noise floor is the 95% range of differences between reruns of the same setting.
- **Output:** a "room to improve" table per regime: LoRA's gap to full fine-tuning, the gap to the in-language ceiling, and memory and time.
- **Gate A:** the method is tested only in regimes where the gap is larger than the noise floor. From the first round, expect little data and transfer to pass, and in-language full data to fail.

### Step 4: Does the best setup differ by language? (RQ2, the decisive test, about 1.5 weeks)

- **Purpose:** decide whether a typology-guided method can win at all.
- **4a. Where the parameters go** (equal trainable-parameter budget):
  - uniform LoRA on all 24 layers;
  - LoRA only on layers 1–8, 9–16 or 17–24, at three times the rank;
  - attention only vs. feed-forward only;
  - this directly tests the abstract's claim that layers specialise.
- **4b. Which languages to learn from:**
  - each source language alone (reusing Step 3 runs);
  - all other languages pooled;
  - the best single source per target.
- **Analysis:**
  1. For each language, choose its best option on dev data or seeds 1–3, and score it on test data or seeds 4–5.
  2. Compare it with the single option that does best across all languages. This difference is the **per-language advantage**.
  3. Check whether typology features predict each language's preferred option for languages left out of the fit, compared with (a) always choosing the overall best and (b) predicting from family alone. Use covariates: pretraining exposure, data size and entity overlap.
- **Gate B (go/no-go for the method):** build a method only for 4a, 4b or both where:
  - the per-language advantage is larger than the noise floor in at least 3 languages; **and**
  - typology predicts the preference for held-out languages better than both the overall-best rule and family alone.
- **If neither passes:** skip Step 5. The paper becomes an analysis: typology does not call for special PEFT setups, and here is where it does matter (Section 9).

### Step 5: Build the typology-aware method (RQ3, about 2 weeks)

- **Purpose:** the method in the title, built only where Gate B passed.
- **If 4a passed (where parameters go):** a mapping from typology features to how much rank each layer band gets. Start with a rule or a linear model fitted on the training languages. Try a hypernetwork only if the simple version works.
- **If 4b passed (which sources):** a typology-weighted combination of source-language LoRAs, or a small mixture of LoRAs whose gate uses typology features.
- **Evaluation:** leave one language out; at equal parameter budget; 5 seeds; memory and time reported.
- **Baselines:**
  - uniform LoRA;
  - AdaLoRA, and IFCLoRA if it runs;
  - pooled multi-source LoRA and the best single source;
  - a MAD-X- or TIPA-style adapter;
  - **the same method with shuffled typology features.**
- **Success:** beats uniform LoRA, AdaLoRA and the shuffled control by more than the noise floor, pooled over held-out languages.

### Step 6: Typology from raw text (RQ4, about 1 week)

- **Purpose:** the abstract's "data-driven morphological discovery".
- **Tasks:**
  - Compute the same features from raw text instead of databases:
    - Morfessor splits give prefix and suffix rates and morphemes per word;
    - the tokenizer gives pieces per word.
  - Check the raw-text features against gold segmentation where it exists (isiZulu).
  - Swap them into the Step 5 method.
- **Success:** the method keeps at least the share of its gain fixed in Step 0.
- **Note:** this is where the existing Morfessor work belongs: as a way to *measure* a language's structure, not as input to the model.

### Step 7: Why it works or fails (3–5 days, little GPU)

- **Purpose:** turn results into an explanation.
- **Tasks (from saved predictions):**
  - errors by entity type;
  - prefixed names (isiZulu *uKaunda*), including reading the label from the first capitalised piece of the word instead of the first piece;
  - word forms not seen in training;
  - long, many-piece words.
- **Optional:** a layer-wise probe of where morphology is encoded, as a descriptive figure only.

### Step 8: Robustness and write-up (1–2 weeks)

- Repeat the main comparison (Step 5, or the Step 4 analysis if Gate B failed) on a second model, such as AfroXLMR-base or Serengeti.
- Write an efficiency table and a real Limitations section.
- Release the code and adapters. Check data licences first: the MasakhaNER and MasakhaPOS READMEs give the annotations as CC BY 4.0 NC (non-commercial), and the MasakhaPOS Hugging Face card lists AFL-3.0, so confirm which applies.

---

## 6. Typology features and covariates

Fixed in Step 0, recorded in Step 1.

| Feature | How it is measured |
|---|---|
| Orthographic attachment of prefixes (attached vs. separate) | Grammar sources; share of words with prefix and stem written together in segmented text |
| Morphemes per word | Gold segmentation where available; otherwise unsupervised estimate (and compared in Step 6) |
| Prefixing vs. suffixing balance | WALS feature 26A and Grambank, where available |
| Noun-class or gender system | Grambank |

| Covariate | Why |
|---|---|
| Language family | The main confound |
| Script | Amharic differs |
| Pretraining exposure | Pseudo-perplexity under AfroXLMR (Luganda was 40 vs. 8–15 for the others in the first round [Observed]) |
| Training-set size | Differs across datasets |
| Entity overlap with source languages | [Beukman & Fokam (2023)](https://doi.org/10.18653/v1/2023.ijcnlp-main.14) found it predicts African NER transfer better than genetic distance |
| Pieces per word under the tokenizer | A model-side measure, kept as a covariate rather than a typology feature |

---

## 7. Gates at a glance

| Gate | After | Pass rule | If it fails |
|---|---|---|---|
| Gate 0 | Step 1 | No feature perfectly tied to family in the sample | Add languages |
| Gate A | Step 3 | LoRA's gap is larger than the noise floor in the regime | Drop that regime from method testing |
| Gate B | Step 4 | Per-language advantage above the noise floor in ≥3 languages, and typology predicts preferences better than the overall-best rule and family alone | Skip Step 5; write the analysis paper |
| Step 5 success | Step 5 | Beats uniform LoRA, AdaLoRA and shuffled typology by more than the noise floor on held-out languages | Report as a negative method result |
| Step 6 success | Step 6 | Raw-text features keep the share of the gain fixed in Step 0 | Report database features as necessary |

---

## 8. Statistics

1. **The unit of replication is a run.** Report per-seed paired differences.
2. **Tests:** paired permutation test or Wilcoxon over (language × seed) pairs.
3. **Confidence intervals:** hierarchical bootstrap that resamples seeds first, then test sentences, with at least 5 seeds.
4. **Multiple comparisons:** Holm correction within each family of comparisons.
5. **No single-cell claims below the noise floor.** Pool cells using sets fixed in advance (for example, "all sources → attached-prefix targets").
6. **Report all tasks**, including the ones that don't show the expected pattern.
7. **Label anything chosen after seeing results as exploratory.**

---

## 9. Possible outcomes and the paper each gives

| Outcome | Paper |
|---|---|
| Gate B passes for 4a and Step 5 succeeds | Method paper: typology-guided allocation of PEFT capacity |
| Gate B passes for 4b and Step 5 succeeds | Method paper: typology-guided multi-source transfer with PEFT |
| Gate B passes, Step 5 fails | Analysis paper with a clear negative method result |
| Gate B fails | Analysis paper: where morphological typology matters (and does not) for PEFT in Bantu languages, with the isiZulu mechanism from Step 7 |

Every outcome produces a paper. Only the first two support the current title.

---

## 10. Timeline [Estimate]

| Week | Work |
|---|---|
| 1 | Step 0 and Step 1; start Step 2 code |
| 2 | Finish Step 2; smoke test; start noise-floor reruns |
| 3–4 | Step 3 |
| 5–6 | Step 4; Gate B decision with the supervisor at the end of week 6 |
| 7–8 | Step 5 (or, if Gate B fails, Step 7 in depth and start writing) |
| 9 | Step 6 |
| 10 | Step 7 |
| 11–12 | Step 8 and writing |

Related work and method sections can be written from week 5. The 4 January 2027 ARR deadline is not reachable with this plan. The work plan expects an ARR cycle around May 2027 for EMNLP 2027; check the dates.

---

## 11. Compute [Estimate]

Based on first-round run times on an L4 [Observed]: converged NER full fine-tuning took 1,069–2,023 s per run, converged NER LoRA 394–562 s, converged POS full fine-tuning 112–179 s, and 100-sentence NER runs 81–172 s. New languages have different dataset sizes, so these are rough.

| Step | Main cost | L4-hours [Estimate] |
|---|---|---|
| 3 | Full fine-tuning on all data; low-data runs with 3 subsets; noise reruns | 70–100 |
| 4 | Layer-band grid; pooled multi-source training | 60–80 |
| 5 | Method and baselines, held-out languages | 30–50 |
| 6 | Method with raw-text features | about 10 |
| 7 | Mostly analysis of saved predictions | 0–5 |
| 8 | Second model | 20–30 |
| **Total** | | **about 190–280** |

These are L4-hours. Kaggle offers older T4 or P100 GPUs (16 GB), with about 30 GPU-hours a week as commonly reported, so the same runs take longer there; measure the speed in the Step 2 smoke test. At that pace this is several months of compute. Either find a larger GPU budget (a university cluster or cloud credits) or use a lean version:

- 8 languages instead of 10;
- 3 seeds for exploratory grids, 5 only for final comparisons;
- full fine-tuning only for all-data, in-language runs;
- pooled multi-source training from the 3 nearest sources instead of all.

The lean version roughly halves the cost [Estimate].

---

## 12. What carries over from the first round

| Existing work | Use in this design |
|---|---|
| Training pipeline and reporting scripts | Reused, with the Step 2 changes |
| Tokenizer fragmentation study | Features and covariates in Step 1 |
| Morfessor segmentations | Raw-text typology features in Step 6 |
| Converged, low-data and transfer runs on 4 languages | A pilot to set the noise floor and the Step 4 grid; final numbers are rerun under one protocol |
| isiZulu prefix+name finding | A concrete hypothesis for Steps 4 and 7 |
| Serengeti + masked-LM result | A short section showing input-side structure does not help |

## 13. What to drop

- Tokenizer redesign as the main line of work (the work plan's RQ1 and goal G1).
- The "+2 F1 over LoRA within a language" target (goal G2). The first round shows there is no room for it.
- The decoder-LLM pilot (the work plan's RQ4).
- A separate neural typology encoder. Ten languages cannot train or validate one. RQ4 here uses features computed from raw text instead.

---

## 14. Risks

| Risk | Mitigation |
|---|---|
| Gate B fails | Planned: the analysis paper (Section 9) |
| Orthography or morphology of a candidate language misclassified | Classify each language from grammar sources in Step 1, not from memory |
| Typology features missing from databases for some languages | Use grammar sources; record gaps |
| IFCLoRA code unavailable or not reproducible | Keep AdaLoRA as the required model-internal baseline |
| Winner's curse when choosing per-language best setups | Select on dev or separate seeds, score on test (rule 6) |
| Compute quota | Lean version (Section 11) |
| Release licences | Annotations are CC BY 4.0 NC per both READMEs (the MasakhaPOS Hugging Face card says AFL-3.0); confirm before releasing adapters |

---

## 15. Decisions needed from the supervisor

1. Accept the restart and the gate-based design?
2. Approve the language sample after the Step 1 checks.
3. Where the compute comes from: free quota with the lean version, or a larger budget.
4. Target venue and cycle.
5. Whether to write up the first round's results separately, as a short workshop or negative-results paper, while this design runs.

---

## Closest prior work to position against

- [Nakashole, ACL 2025](https://aclanthology.org/2025.acl-long.1059): routing by morphological structure across 10 Bantu languages.
- [Idris, Mitra & Eiselen, 2026](https://arxiv.org/abs/2601.03168): whether embedding similarity or typology predicts transfer for African languages.
- [TIPA, Findings of EACL 2026](https://aclanthology.org/2026.findings-eacl.119): typology-weighted aggregation of language adapters.
- [Faisal & Anastasopoulos, AACL 2022](https://aclanthology.org/2022.aacl-main.34): adapters organised by language family tree.
- [AdaLoRA](https://arxiv.org/abs/2303.10512) and [IFCLoRA](https://arxiv.org/abs/2607.22251): model-internal rank allocation.
- [Fekete et al., ACL 2025](https://doi.org/10.18653/v1/2025.acl-short.19): random adapter structure as a control.
- [Beukman & Fokam, 2023](https://doi.org/10.18653/v1/2023.ijcnlp-main.14): entity overlap and African NER transfer.

No published work found so far allocates LoRA capacity by linguistic typology. Search again before submission.
