# Research audit and workplan: Typology-Aware PEFT for Morphologically Rich, Low-Resource Languages

**Date:** 16 December 2026
**Inputs audited:** the draft PDF (12 pages), the repository at commit `96ce66b` (plus the untracked `docs/*.py`, `docs/*.docx` and `action plan after results1.docx`), every `results/*/results.jsonl` and `runs.jsonl`, the experiment logs, the work plan and the literature notes.
**Not done:** no model was trained or re-run for this audit. Data, checkpoints and the proposal are not in the repository, so nothing could be reproduced end to end.

**Labels used throughout**

- **[Observed]**: read directly from a result file or summary in the repository.
- **[Recomputed]**: derived by me from the per-seed rows in `results/*/results.jsonl`. The derivations are listed in the Appendix.
- **[Expected]**: a prediction, not a result.
- **[Unverified]**: a claim I could not check.

---

## 1. Executive research assessment

1. **The draft is not yet a paper about typology-aware PEFT.**
   - No typology-aware method exists in `src/` or `notebooks/`. There are no typology vectors, no allocation, and no layer analysis.
   - There is no AdaLoRA, adapter, MAD-X or mixture baseline.
   - The abstract describes a framework that has not been built.
   - The Results section reports baselines and input-side interventions that failed.

2. **The evidence does support a narrower story, and it is worth telling.** Four results are robust:
   - **(a) PEFT is not short of capacity.** Converged, tuned LoRA comes within 0.5 F1 of full fine-tuning on NER and 0.2 points on POS, on four Bantu languages. The first-run 3-point NER gap was undertraining.
   - **(b) Morphology does not help through the input.**
     - With frozen embeddings, Morfessor cuts and the Serengeti vocabulary both lose accuracy.
     - Against a matched masked-LM control, the Serengeti vocabulary still loses 1.5 F1 on NER and 0.9 points on POS.
   - **(c) Zero-shot transfer depends mostly on the target language.**
     - The target explains 81–96% of the transfer variance for NER and SIB-200.
     - A family effect appears only for POS, and only against one clean contrast language (Hausa).
   - **(d) The only replicated positive signal is NER transfer into isiZulu.**
     - It rises by +9.5 and +12.4 F1 from Luganda and Swahili with the Serengeti vocabulary, against a matched control.
     - The likely cause is how isiZulu writes proper names: a noun-class prefix attached to the capitalised name (*uKaunda*).

3. **Several claims in the draft do not hold up against the artifacts** (details in §6 and §9):
   - **"LoRA is source-dominated / amplifies the source" (Table 4)** is driven by the Amharic and Hausa rows. Restricted to the four Bantu languages, the same runs give identical structure for full fine-tuning and LoRA. The converged runs do too.
   - **"swa→zul +4.9 under Morfessor-inside" is a direction error.** The +4.9 cell is **zul→swa**. swa→zul is **−3.3**.
   - **"Morphological relatedness measurably governs POS transfer" is reported selectively.** The NER and SIB-200 matrices, which show no family advantage, are left out. The effect also cannot be separated from genealogy, shared vocabulary or annotation conventions.
   - **The Spearman ρ = 1 explanation (Table 6) uses a metric chosen after the first one failed.** The repository's own notes say so. The draft presents it as a finding.

4. **Statistical reliability is the weakest technical layer.**
   - Every result uses 3 seeds. The CIs resample those 3 seeds with replacement.
   - A near-identical rerun moved Luganda in-language NER by −1.8 F1, with a CI that excludes zero, and moved lug→swa by −4.0.
   - Until this is fixed, differences below about 1–2 points in-language, or about 5 points in a single transfer cell, cannot be interpreted.

5. **The room for improvement is not where the planned method looks for it.**
   - **In-language, there is almost no headroom.**
     - On Swahili dev, the rank sweep is flat from 0.14% to 2.47% trainable parameters: 93.2–94.5 F1 on NER, 93.6–94.2 on POS.
     - Full fine-tuning is only 0.2–0.5 points above LoRA. The work plan's goal G2 (+2 F1 over LoRA at the same budget) is therefore implausible in-language.
   - **The headroom is in two other places:**
     - Few-shot: with 100 sentences, NER is 7–29 F1 below full-data LoRA.
     - Zero-shot: NER transfer into isiZulu reaches only 40–53 F1.

6. **Publication readiness: not submittable in its current form.**
   - The PDF still contains ACL template text, has an empty reference list and is not anonymised.
   - The Method section describes a training protocol that Tables 2–7 did not use.
   - ARR's 4 January 2027 deadline is 19 days away. A rigorous method paper cannot be built by then. A reframed controlled-analysis paper is possible but tight.

7. **Recommendation.**
   - Reframe the paper around one question: *where does morphological typology matter for PEFT in Bantu languages?*
   - Add languages within the Bantu family, so typology (conjunctive vs disjunctive orthography) is no longer confounded with family.
   - Turn the isiZulu lead into a tested mechanism.
   - Put any allocation method behind a cheap headroom test (E3) before building it.
   - Keep "framework" out of the title unless E3 and E6 succeed.

**Where this audit disagrees with `action plan after results1.docx`**

- **The layer-wise probe is not "the test that decides the project."**
  - A frozen probe shows where morphology is *encoded*. It does not show where adaptation capacity *helps*.
  - Layer-wise morphosyntactic probing of mBERT and XLM-R already exists ([Acs et al.](https://arxiv.org/abs/2306.06205); [Morph Call](https://arxiv.org/pdf/2104.12847)).
  - The decisive test is whether the best allocation **differs by language** in the regimes that have headroom (E3).
- **The plan's claim that "source matters more under LoRA (42% vs 30%)" is direct evidence for contribution 1.** I recomputed it, and it does not survive restriction to the Bantu languages or the converged runs (§6.3).
- **Typology-driven source selection (its Test 3) is underpowered with 4 languages.** It also overlaps [Idris et al. 2026](https://arxiv.org/abs/2601.03168). It becomes viable only after adding languages (E2).

---

## 2. Reconstructed research objectives and hypotheses

### 2.1 Four documents, four different statements of the research

| Source | Stated objective |
|---|---|
| Abstract | Propose a "Typology-Aware PEFT Framework" that "dynamically integrates linguistic structures… into parameter-efficient modules" via "data-driven, dynamic morphological discovery"; aim for "state-of-the-art transfer efficiency and performance" |
| Introduction (3 contributions) | (1) investigate the typology–PEFT relationship; (2) use linguistic characteristics to guide PEFT configuration, including allocation of trainable parameters; (3) evaluate performance and efficiency |
| §3.1 (3 questions) | (i) how well PEFT retains full fine-tuning; (ii) whether adaptation and transfer vary across language groups; (iii) whether morphology-informed input and vocabulary adaptation help |
| `docs/work-plan.md` | RQ1 morpheme-preserving tokenization; RQ2 data-driven typology vectors; RQ3 typology-gated Mixture-of-LoRA; RQ4 generative LLMs; goals G1–G8 |

Only §3.1 matches what was actually run. The abstract and contribution 2 describe work that has not started.

### 2.2 Research logic map (intended → evidenced)

| Link | As written | What the evidence says |
|---|---|---|
| Problem | Multilingual models "perform poorly" on MRLs | AfroXLMR is strong in-language: NER 86–93, POS 89–98 [Observed]. The weakness is transfer and very low data |
| Gap | PEFT ignores typology; topology-aware PEFT (IFCLoRA) is English-centric | Typology-conditioned adapters already exist (MAD-G, UDapter, Hyper-X, TIPA, phylogeny adapters, MoI-MoE; §10). IFCLoRA is about *network topology*, not *linguistic typology* |
| RQs | Three versions (above) | Only §3.1's three are testable with the current code |
| Hypotheses | Never stated explicitly | Reconstructed below (H1–H5) |
| Method | A typology-aware framework | Not implemented |
| Experiments | Baselines, tokenization variants, vocabulary transfer, transfer matrices | Done (about 410 fine-tuning runs) |
| Results | Mostly negative or null for morphology | Mostly sound as measured, with the errors in §9 |
| Claims | "Redirect the problem from whether to use PEFT to how to allocate it" | Not implied by the results. In-language allocation has about 0.5 points of headroom |
| Contributions | Framework, typology–PEFT relationship, efficiency | Only the efficiency contribution and a descriptive typology–transfer analysis are supported |

### 2.3 Reconstructed hypotheses

| # | Hypothesis | Why it matters | Test | Metric | What would contradict it | Status | Legitimate conclusion today |
|---|---|---|---|---|---|---|---|
| H1 | PEFT is capacity-limited for MRLs, and the gap grows with morphological complexity | Motivates a special PEFT for MRLs | Converged LoRA vs full FT across languages | Paired in-language difference; correlation with a complexity measure | Gap ≈ 0 and unrelated to complexity | **Refuted** for 4 Bantu languages × 2 tasks (converged) | "On AfroXLMR-large, tuned LoRA is within 0.5 points of full FT; we find no capacity penalty for these languages" |
| H2 | Morpheme-aligned input improves PEFT | Motivates segmentation or vocabulary methods | Morfessor cuts; vocabulary transfer ± MLM | Δ vs plain LoRA | No gain, or loss, with adaptation | **Not supported** (frozen; vocabulary with MLM). Cut *quality* untested | "Neither unsupervised cuts nor a lower-fertility vocabulary helps under PEFT" |
| H3 | Typologically closer languages transfer better | Basis for typology-guided transfer | Transfer matrices, family contrast | Relative zero-shot score | No family advantage | **Task-dependent:** POS yes (vs Hausa only); NER and SIB-200 no | "A family advantage appears for POS but not for NER or topic classification" |
| H4 | Linguistic information can configure PEFT (allocation, selection) better than uniform | Core of the title and contribution 2 | Not run | — | Typology-informed ≤ uniform or ≤ shuffled control | **Not tested** | None |
| H5 | Layers specialise by linguistic level, so rank should follow | Premise of the abstract (IFCLoRA analogy) | Not run | — | Optimal allocation the same for all languages | **Not tested** | None |

---

## 3. Project and codebase audit

### 3.1 Pipeline trace

1. **Data.** Downloaded at run time; never stored in the repository.
   - MasakhaNER: CoNLL files fetched from the GitHub `main` branch.
   - MasakhaPOS: Hugging Face.
   - UD Amharic-ATT: GitHub `master` branch. It is split 70/10/20 with a fixed seed, because the treebank has only a test file.
   - Official splits are used everywhere else.
2. **Training** (`src/token_baseline.py`, `src/sib200_baseline.py`).
   - Model: `AutoModelForTokenClassification`. Each word's label sits on its first subword.
   - LoRA via `peft`: α = 2r, dropout 0.1, targets q/v (or all linear layers).
   - Optimiser: AdamW, weight decay 0.01, 10% linear warm-up, batch size 16, maximum length 256, gradient clipping at 1.0.
   - The checkpoint is chosen by the source dev score each epoch, with optional early stopping.
   - Each trained model is evaluated on the test sets of all languages, so the transfer matrix comes from the same runs.
3. **Variants.**
   - `--segment` / `--seg_mode` (Morfessor cuts and the capital split).
   - `vocab_transfer.py` (FVT) and `mlm_adapt.py` (masked-LM pass on the embeddings only).
4. **Reporting.**
   - `token_report.py`, `variants_report.py` and `mlm_report.py` compute paired bootstrap CIs, transfer matrices and variance shares.
   - `build_workbook.py` builds `results/results.xlsx`.

The pipeline is clean, readable and well documented. Per-sentence counts are stored, so new statistics can be computed without retraining. That is a real asset.

### 3.2 Implemented vs executed vs completed vs verified

| Component | Implemented | Executed | Completed | Verified by this audit |
|---|---|---|---|---|
| SIB-200 full FT vs LoRA, 6×6 (10 epochs, r=8) | ✓ | ✓ 36 runs | ✓ | Shares and family means recomputed ✓ |
| NER/POS first baselines, 6 languages (5/10 epochs, r=8, no early stopping) | ✓ | ✓ 72 runs | ✓ | Tables 2–4 match the artifacts ✓ (except the claims in §6.3) |
| Tokenizer fragmentation and isiZulu boundary F1 | ✓ | ✓ | ✓ | Summary read; not in the paper's Results |
| Luganda pseudo-perplexity | ✓ | ✓ | ✓ | Not in the paper |
| Morfessor silver (isiZulu) | ✓ | ✓ | ✓ | Not in the paper |
| Morfessor-words / Morfessor-inside (frozen, undertrained r=8 baseline) | ✓ | ✓ 72 runs | ✓ | Table 5 ✓; isiZulu cells ✗ (§6.4) |
| Serengeti FVT (frozen) | ✓ | ✓ 36 runs | ✓ | Tables 5–7 ✓ |
| **Scrambled-cut control** | ✓ (`scramble_segment.py`; segmentations exist) | **✗ no training runs** | ✗ | — |
| LoRA sweep (Swahili dev, 1 seed) | ✓ | ✓ 12 runs | ✓ | Read ✓ |
| Converged baselines (4 languages) | ✓ | ✓ 48 runs | ✓ | Recomputed ✓ |
| Low data: NER 100 and 1,000, POS 100 | ✓ | ✓ 72 runs | Partly (**POS 1,000 not run**) | Per-seed values read ✓ |
| Serengeti+MLM and AfroXLMR+MLM (A100) | ✓ | ✓ 48 runs | ✓ | Table 10 ✓ |
| isiZulu capital split (label on the prefix) | ✓ | ✓ 12 runs | ✓ (acknowledged null design) | ✓ |
| **Relabelled capital split (label on the name)** | ✗ | ✗ | ✗ | — |
| **Supervised isiZulu segmenter (gold-quality cuts)** | ✗ | ✗ | ✗ | — |
| **AdaLoRA, MAD-X, DoRA, adapters** | ✗ | ✗ | ✗ | — |
| **Typology vectors (URIEL, learned), gating, MoLoRA** | ✗ | ✗ | ✗ | — |
| **Layer-wise allocation or probing** | ✗ | ✗ | ✗ | — |
| **Few-shot transfer (source → 100/1k target), leave-one-out** | ✗ | ✗ | ✗ | — |
| **Decoder LLM (RQ4)** | ✗ | ✗ | ✗ | — |

That is about 410 fine-tuning runs in total. They are well organised, but none tests the method in the title.

### 3.3 Implementation and methodology issues

| # | Issue | Where | Severity | Effect |
|---|---|---|---|---|
| I1 | **CIs resample 3 seeds with replacement.** Run-to-run variance is badly underestimated. A near-identical rerun produced "significant" shifts (§6.6) | `sib200_report.resample_seeds`, `token_report.boot` | **High** | Every claim below about 1–2 points in-language is unreliable |
| I2 | **Protocols are mixed in the paper.** Tables 2–7 use 5/10 fixed epochs and r=8 with no early stopping. §3.3 says "up to 20 epochs, early stopping" with r=32 for NER | Paper §3.3 vs `results/{ner,pos,*_morfessor*,*_serengeti_fvt}/meta.json` | **High** | Misreports the method. The variant deltas are measured against an undertrained baseline |
| I3 | **Tuning is asymmetric.** LoRA got a rank/target sweep. Full FT kept lr 2e-5 and batch 16, untuned. LoRA's lr was not swept either | `token_baseline.py` defaults | Medium | "LoRA ≈ full FT" is if anything flattering to LoRA. The conclusion's direction is safe; its size is not |
| I4 | **Few-shot runs use the full-size dev set** (hundreds of sentences) for early stopping, and **one fixed 100-sentence subset** for every seed | `load_all(train_size=…)` | Medium | Few-shot scores are optimistic (unrealistic dev). Subset-sampling variance, which dominates at n=100, is never measured |
| I5 | **Hardware and precision differ between compared arms.** The MLM arms ran on an A100 (bf16). The converged baseline ran on an L4 (bf16). The first runs record `amp: None` (older code) | `meta.json` | Medium | Adds variance to "AfroXLMR+MLM vs converged LoRA". Table 10's second row is a cross-hardware comparison |
| I6 | **No determinism controls.** No `torch.use_deterministic_algorithms` and no `CUBLAS_WORKSPACE_CONFIG` | `token_baseline.py` | Medium | Same-seed reruns are not reproducible (§6.6) |
| I7 | **No checkpoints or adapters saved.** Per-subword predictions are discarded | `train_one` | Medium | Every new analysis (readout schemes, probing fine-tuned layers, error analysis) needs retraining. LoRA adapters are only a few MB |
| I8 | **Datasets fetched from moving branches** (`masakhane-ner/main`, `UD_Amharic-ATT/master`), with no checksum | `NER_URL`, `UD_AMH_URL` | Medium (reproducibility) | An upstream change would silently change the data |
| I9 | `meta.json` is **rewritten on every start**, so a resumed run records only the last session's arguments and GPU | `main()` | Low | Provenance is lost when runs are resumed |
| I10 | **The LR schedule spans `--epochs` (20 or 40), while patience is 3.** Early stops happen at high learning rate, so the training length a configuration gets depends on dev-score noise | `train_one` | Low–Medium | Confounds the sweep: r=32 q/v ran 17 epochs, while r=8/16 q/v stopped at 8 |
| I11 | **Label on the first subword.** For isiZulu prefix+capital names, the label sits on the lowercase prefix piece (`▁u`) | `encode` | **High for the isiZulu finding** | A modelling choice that may *cause* the isiZulu transfer gap. It must be ablated (E5) |
| I12 | **Collapsed runs are excluded, not counted.** One of 12 LoRA runs at n=100 collapsed (F1 3.0) | `token_report.py` | Low | LoRA instability at very low data is a finding to report, not only to exclude |
| I13 | **Masked-LM losses compared across tokenizers.** Per-token losses for different vocabularies are not comparable, and the paper's own §2.4 says so | Paper §4.3, `mlm_summary.md` | Low | "Embeddings remain undertrained" is an inference, not a measurement |
| I14 | **Amharic is not comparable.** POS uses UD syntactic words (clitics split) and NER uses MasakhaNER 1.0 | Data | Medium for any family claim | The amh row and column mix script, tokenization, annotation and family |

No data leakage was found.

- Test sets are never used for selection. The sweep used dev only, and the checkpoint is chosen on source dev.
- Morfessor is trained on raw web text and only looks words up. That is unsupervised and uses no labels.
- SIB-200 sentences are parallel across languages, but the train and test sentences are disjoint, so no translation of a test sentence is seen in training.
- **[Unverified]:** whether AfroXLMR-76L's pretraining data includes FLORES/SIB-200 text. Check the model card before claiming SIB-200 is uncontaminated.

### 3.4 Paper numbers vs artifacts

| Paper statement | Artifact | Match |
|---|---|---|
| Table 2 (POS, 6 languages): pooled −0.83 [−1.00, −0.66] | `results/pos` (first run, 10 epochs) | ✓ as measured, but this is the **undertrained** protocol, not §3.3's |
| "Transfer recovers only 42–80%" | LoRA relative range 0.44–0.79; 0.42–0.80 is the **full FT** range | Minor mismatch |
| Table 4: target/source shares 0.44/0.30 (full) vs 0.30/0.42 (LoRA) | `results/pos` 6×6 | ✓ numerically; **not robust** (§6.3) |
| Table 5 variant deltas | `variants_summary.md` | ✓ |
| Table 6, ρ = 1 | `variants_summary.md` | ✓ numerically; **post-hoc metric** (§6.4) |
| "Same isiZulu cells turn positive under Morfessor-inside (swa→zul +4.9, amh→zul +2.8)" | `ner_morfessor_inner/comparison.md` | **✗** +4.9 is zul→swa. swa→zul = −3.3; kin→zul −3.7; hau→zul −1.9 |
| Table 8: first gap NER −3.03, POS −0.52 (4-language mean) | Recomputed | ✓ |
| Table 9: NER 100/1,000/all = −0.04/−1.25/−0.52 | `ner_n100`, `ner_n1000` (collapsed run excluded) | ✓ |
| Table 10 | `mlm_summary.md` | ✓ (second row crosses hardware) |
| "Final budgets 0.56% (NER) and 0.14% (POS)" | `runs.jsonl` | ✓ |
| "3.4–4.8 GB vs 11.3 GB, about 3× faster" | `results/pos/summary.md` | ✓ (POS, first run) |

---

## 4. Draft paper assessment

### 4.1 Structural and presentation problems (fix before anything else)

1. **The PDF is not anonymised.** It has author names and emails, which is grounds for desk rejection at ARR.
2. **ACL template text is still in the PDF.**
   - §5 "BibTeX Files" is template text, with a broken "Table ??".
   - The "Limitations" and "Acknowledgments" sections are template text, so there is effectively no real Limitations section. ARR requires one.
   - "Example Appendix" is still there.
3. **The reference list is empty.** There is also a stray "‘‘‘" in §2.3.
4. **About four pages go to material the paper never uses.**
   - Related work covers tokenization only (including Hindi studies), and a one-page Table 1 compares prior tokenizer papers.
   - §2.4 defines WER, CER, PER, perplexity, BPB and QA accuracy, none of which the experiments use.
   - Meanwhile the directly relevant literature from your own reading log is not cited: typology-conditioned adapters, PEFT for cross-lingual transfer, African NER transfer, vocabulary transfer with adaptation.
5. **Results the Method section promises are missing:**
   - SIB-200 (described in §3.2 as "the principal topic-classification experiments").
   - The tokenizer and morpheme-boundary analysis (§3.4).
   - The Morfessor-vs-gold evaluation (§3.5).
6. **Method and results disagree** (I2):
   - The variant experiments used r=8 for NER, while §3.3 says r=32.
   - Table 2 is a 6-language POS table, while §3.2 says the "converged NER and POS comparisons… focus on the four Bantu languages".
7. **Captions don't name the task.** For example, Table 2 is POS, but its caption does not say so.
8. **The abstract conflates "Topology-Aware" with typology.** IFCLoRA allocates rank from a network-topology prior on the frozen model ([arXiv 2607.22251](https://arxiv.org/abs/2607.22251)). It has nothing to do with linguistic typology. A reviewer will read the phrase as a confusion.
9. **AI-assistance disclosure.** The experiment logs credit "analysis with Claude", and the literature notes were written by research agents. The ARR Responsible NLP checklist asks about AI-assistant use. Disclose it, and verify every agent-written number before citing it (the reading log already warns about this).

### 4.2 Alignment of abstract, introduction, method, results and conclusion

| Section | Says | Aligned with results? |
|---|---|---|
| Abstract | Proposes a dynamic typology-aware framework; aims for SOTA | **No.** No framework, no SOTA comparison |
| Intro contribution 2 | Linguistic characteristics guide parameter allocation | **No.** Never tested |
| §3.1 questions | (i) PEFT vs full FT; (ii) group variation; (iii) morphology input | **Yes**, these were run |
| §3.3 protocol | Converged, tuned LoRA | **Only §4.3** |
| §4 summaries | "Redirect… to how to allocate it, the thesis the framework tests" | Rhetorical. The sweep (flat) argues against in-language allocation headroom |
| Conclusion / Limitations | Missing | — |

### 4.3 Claim-by-claim verdicts

| # | Claim (paper) | Verdict | Reason |
|---|---|---|---|
| A1 | Multilingual models "perform poorly" on MRLs | **Contradicted** (in-language, AfroXLMR) / **partially supported** (transfer) | NER 86–93, POS 89–98 in-language |
| A2 | "Standard architectural assumptions break down" because of multi-inflected tokens | **Unsupported** | Fragmentation is measured but never linked to a performance loss. The LoRA gap does not track fertility |
| A3 | Layers specialise by abstraction level, and transfer ignores this | **Not yet testable** with current experiments | No layer analysis |
| A4 | The proposed framework integrates morphology dynamically | **Unsupported** (not implemented) | — |
| A5 | State-of-the-art transfer efficiency and performance | **Unsupported** | No SOTA comparison |
| R1 | LoRA trails full FT by 0.83 (POS, 6 languages) | **Supported as measured**, superseded | Undertrained protocol; converged gap −0.27 (4 languages) |
| R2 | "The gap does not track morphological richness… no morphology penalty" | **Unsupported** | Richness was never measured. Amharic is morphologically rich, not a "low-morphology" contrast. In the converged runs isiZulu has the *largest* Bantu gap on POS (−0.5) and one of the largest on NER (−0.9). n = 4–6 |
| R3 | Bantu languages are the strongest sources, Afroasiatic the weakest (POS) | **Supported, with confounds** | Amharic differs in script, POS tokenization (UD syntactic words) and data size |
| R4 | "Swahili… outranked by Kinyarwanda and Luganda as a source" | **Not robust** | Converged POS LoRA source means: kin .73, swa .72, lug .71 (tied) |
| R5 | "Morphological relatedness measurably governs POS transfer" | **Partially supported** | The family effect holds for POS (Bantu→Bantu 66.1 vs Hausa→Bantu 49.5 [Recomputed, full FT]). It is **absent** for NER (65.3 vs 66.3) and SIB-200 (79.1 vs 80.6), which the paper omits. "Morphological" is not separable from genealogical or lexical relatedness |
| R6 | "LoRA is source-dominated… amplifies the source's role" | **Contradicted by evidence** | Disappears in the Bantu-only subset and in the converged runs (§6.3) |
| R7 | Every input variant lowers accuracy reliably | **Supported** for the frozen-embedding, r=8 undertrained setting. Small cells (POS Morfessor-inside −0.47) are within noise | — |
| R8 | The extra word-start marker causes most of the Morfessor damage | **Supported** (paired arms with nearly equal token counts) | — |
| R9 | "The morpheme cuts themselves are not the main harm" | **Not yet testable** | The scrambled-cut control was prepared but never run |
| R10 | Serengeti loss "ranks exactly" with the new-token share in entity words (ρ = 1); "fails because of unadapted token vectors" | **Partially supported / causal part unsupported** | Post-hoc metric (the repo's own note says it was chosen after the all-token share did not line up); n = 6, anchored by Amharic. The MLM run is consistent with the idea but compares different baselines |
| R11 | isiZulu cells turn positive under Morfessor-inside (swa→zul +4.9) | **Contradicted by artifacts** | Direction error (§6.4) |
| R12 | Trainable embeddings are "the necessary condition for any vocabulary-side method" | **Unsupported** (overreach) | With trained embeddings it *still* loses |
| R13 | Results are "the empirical basis for routing morphological signal through adaptation capacity" | **Unsupported inference** | A failed input route does not establish the allocation route. The repo's own interpretation says the opposite ("These results do not yet show that morphology must be handled on the model side") |
| R14 | The converged gap is −0.52 NER / −0.27 POS; the original gap was undertraining | **Supported** | Per-seed directions are consistent (§6.1). CIs too narrow; tuning asymmetric |
| R15 | "LoRA even exceeds full FT on two cells (kin)" | **Within noise** | Converged full FT for kin *fell* from 87.6 (first run) to 86.4 |
| R16 | "No size-dependent penalty; stable across data regimes" | **Inconclusive** | NER at 1,000 is −1.2 [−1.8, −0.7]; one subset per size; LoRA collapsed once at n=100; no POS at 1,000 |
| R17 | The MLM pass is neutral for AfroXLMR | **Supported** (CIs span 0; cross-hardware caveat) | — |
| R18 | Serengeti still trails with trained embeddings | **Supported** | The "undertrained" explanation is inference (I13) |
| R19 | The isiZulu capital split was a null design | **Supported** (honest, correct) | — |
| R20 | Single transfer cells move by up to about 5 points on a rerun | **Supported** [Recomputed: up to 6.0 per seed, 4.0 in a cell mean] | — |

---

## 5. Research question alignment matrix

| RQ (any version) | Hypothesis | Experiment(s) run | Metric | Evidence | Status | Gap to close |
|---|---|---|---|---|---|---|
| §3.1 (i) PEFT vs full FT | H1 | First baselines; sweep; converged; low-data | Paired Δ | Converged −0.5 / −0.2 | **Answered** (4 languages, 3 seeds) | More seeds; symmetric tuning; few-shot with multiple subsets |
| §3.1 (ii) group variation in transfer | H3 | 6×6 matrices (3 tasks); 4×4 converged | Relative transfer; family means | POS only | **Partially answered** | Within-Bantu typological contrast (E2); overlap and pretraining covariates |
| §3.1 (iii) morphology input / vocabulary | H2 | Morfessor ×2, FVT frozen, FVT+MLM, capital split | Δ vs plain LoRA | Negative | **Mostly answered**, except cut quality | Scrambled control; gold-quality cuts (isiZulu); rerun at converged settings |
| Contribution 2 / abstract: typology guides PEFT configuration | H4, H5 | **None** | — | — | **Not started** | E3 headroom gate, then E6/E7 |
| Work plan RQ1 G1 (≥15% lower fertility without changing vocabulary, higher boundary F1) | — | Fragmentation study only | Fertility, boundary F1 | No method | Not started | Drop for this paper |
| Work plan RQ2 (latent typology predicts transfer) | — | None (Idris et al. 2026 overlaps) | — | — | Not started | Fold into E2 as a descriptive covariate analysis |
| Work plan RQ3 (typology-gated MoLoRA) | — | None | — | — | Not started | Conditional on E3/E6 |
| Work plan RQ4 (decoder LLM) | — | None | — | — | Not started | **Drop from this paper** |

**RQs that are too broad, overlapping or untestable as written**

- "Can we automatically discover a language's structural traits from raw text?" Six languages cannot validate a typology encoder. [Östling & Kurfalı (2023)](https://doi.org/10.1162/coli_a_00491), per your notes, argue that something like 1,000 languages are needed.
- "Typology-aware framework dynamically integrates agglutination, prefixation, feature-alignment": no operational definition and no falsifier.
- §3.1 (ii), "vary systematically across language groups", needs more than two groups and more than one clean contrast language.

---

## 6. Existing experiments and results assessment

### 6.1 Converged LoRA vs full fine-tuning (4 Bantu languages, NER and POS)

- **Objective:** Is PEFT capacity-limited?
- **Design:** Full FT (lr 2e-5) vs LoRA (NER r=32 q/v, POS r=8 q/v, lr 3e-4); up to 20 epochs with patience 3; 3 seeds; L4, bf16.
- **Baseline:** Full fine-tuning. **Change:** the trainable parameter set.
- **Observed [Recomputed per seed]:**

  | Language | NER full | NER LoRA | POS full | POS LoRA |
  |---|---|---|---|---|
  | kin | 85.8 / 86.4 / 86.9 | 86.6 / 86.9 / 87.1 | 98.2 / 98.2 / 98.1 | 98.3 / 98.4 / 98.4 |
  | lug | 89.7 / 89.9 / 90.2 | 89.8 / 88.7 / 89.2 | 92.6 / 91.7 / 92.5 | 92.1 / 91.6 / 91.8 |
  | swa | 93.0 / 93.0 / 93.2 | 92.1 / 91.6 / 92.6 | 93.2 / 92.8 / 93.0 | 92.8 / 92.7 / 92.6 |
  | zul | 89.7 / 89.2 / 90.4 | 88.8 / 89.1 / 88.6 | 89.7 / 89.5 / 89.9 | 89.5 / 88.9 / 89.2 |

- **Supports the hypothesis?** It refutes H1 for these languages.
  - LoRA is below full FT in every seed for swa and zul, and above it in every seed for kin.
- **Is the gap meaningful?** It is small, about 0.5 points.
- **Alternative explanations:** asymmetric tuning (I3); AfroXLMR already saw these languages in adaptive pretraining.
- **Limitations:** 4 languages, 1 backbone, 3 seeds.
- **Next:** add seeds 4–8 (E1); a symmetric learning-rate sweep for full FT (1 seed, Swahili dev).

### 6.2 Low-data runs (100 and 1,000 sentences)

- **Observed [Recomputed]:**

  | | kin | lug | swa | zul |
  |---|---|---|---|---|
  | LoRA NER, n=100 vs all data | 57.8 vs 86.9 | 74.8 vs 89.3 | 85.3 vs 92.1 | 71.0 (2 runs; third collapsed at 3.0) vs 88.9 |
  | LoRA−full, NER n=1,000 | −1.8 | −2.4 | −0.5 | −0.3 |

  - LoRA collapsed in 1 of 12 runs at n=100.
- **Supports "no size-dependent penalty"?** Inconclusive.
  - There are only three sizes, with one subset each.
  - Per-seed spread at n=1,000 is about 2–4 F1 for Luganda (full FT 84.2 / 86.6 / 88.1).
- **The key insight is the headroom.** n=100 is 7–29 F1 below full data. This is where a typology or transfer method can show value.
- **Next:** multiple subsets per size, a small dev set (I4), and few-shot *transfer* (source-trained LoRA, then 100 target sentences).

### 6.3 Transfer matrices and the "LoRA amplifies the source" claim

**[Recomputed]** share of off-diagonal variance explained by target and by source, plus family means:

| Runs | Method | 6×6 target / source | Same runs, 4 Bantu only | Bantu→Bantu | Hausa→Bantu |
|---|---|---|---|---|---|
| SIB-200 (first) | full | 0.95 / 0.03 | 0.94 / 0.08 | 79.1 | 80.6 |
| SIB-200 (first) | LoRA | 0.96 / 0.02 | 0.99 / 0.08 | 79.2 | 80.2 |
| NER (first) | full | 0.81 / 0.06 | 0.87 / 0.05 | 65.3 | 66.3 |
| NER (first) | LoRA | 0.79 / 0.07 | 0.85 / 0.05 | 63.6 | 65.2 |
| POS (first) | full | **0.44 / 0.30** | 0.65 / 0.15 | 66.1 | 49.5 |
| POS (first) | LoRA | **0.30 / 0.42** | 0.64 / 0.20 | 65.2 | 48.2 |
| NER (converged) | full / LoRA | — | 0.90 / 0.02 vs 0.83 / 0.05 | — | — |
| POS (converged) | full / LoRA | — | **0.65 / 0.20 vs 0.66 / 0.20** | — | — |

**How to read this**

- **The 6×6 POS inversion is real but narrow.** I resampled the 3 seeds per cell 2,000 times. The source share is 95% [0.24, 0.35] for full FT and [0.38, 0.47] for LoRA.
- **It comes entirely from the Amharic and Hausa rows and columns.** With those rows and columns removed, or in the converged runs, full FT and LoRA have the same structure.
- **Amharic POS uses UD syntactic words.** So the inversion may reflect tokenization and annotation mismatch rather than LoRA.
- **Even if it were real, a source/target variance split does not motivate layer-wise allocation.** "The regime a typology-guided allocation method is designed to exploit" is a non sequitur.
- **The family advantage appears only for POS**, against one clean contrast language (Hausa).
  - NER and SIB-200 show none. Hausa is as good a source for Bantu NER as Bantu languages are.
  - This fits [Beukman & Fokam (2023)](https://doi.org/10.18653/v1/2023.ijcnlp-main.14), per your notes: entity overlap, not genetic distance, predicts African NER transfer.
- **The paper must report all three tasks.** Reporting only POS is selective.

**Source-selection headroom [Recomputed, converged LoRA]** (best source minus mean of the three sources, per target):

| Task | kin | lug | swa | zul |
|---|---|---|---|---|
| NER | +5.0 | +5.2 | +5.5 | +7.8 |
| POS | +3.0 | +6.6 | +2.5 | +2.4 |

- Choosing the source well can gain about 2–8 points.
- With 3 candidate sources per target, any "typology predicts the best source" claim rests on 4 decisions. The language pool must grow (E2).
- The method must also beat pooled multi-source training, which the ZGUL notes say is very strong.

### 6.4 Tokenization variants (frozen embeddings, first-run r=8 baseline)

- **Design is good:** paired arms; Morfessor-words vs Morfessor-inside isolates the word-start marker.
- **Observed:** all variants are negative in-language and zero-shot (Table 5 ✓).
- **Alternative explanations:**
  - The baseline was undertrained.
  - Embeddings were frozen, so the model could not absorb the new input. Your own notes say every positive result in the literature lets something adapt.
  - Morfessor's precision on isiZulu gold is 0.51.
- **The isiZulu claim does not hold for Morfessor-inside [Recomputed]:**

  | Source → zul | Serengeti-FVT (frozen) | Morfessor-inside |
  |---|---|---|
  | lug | +7.9 | +0.8 |
  | swa | +7.5 | **−3.3** (paper says +4.9) |
  | hau | +3.4 | −1.9 |
  | kin | +0.8 | −3.7 |
  | amh | −5.5 | +2.8 |

  - The +4.9 is **zul→swa**, row zul, column swa of `ner_morfessor_inner/comparison.md`.
  - Under Morfessor-inside there is no isiZulu-target pattern. Remove the sentence.
- **Table 6 (ρ = 1):** label it exploratory and post hoc, or drop it.
- **Next:** rerun the inside arm and the scrambled-cut control at converged settings (E4).

### 6.5 Serengeti vocabulary + MLM vs AfroXLMR + MLM

- **Design:** a strong matched control (same text, steps and hardware for both arms).
- **Observed:** in-language −1.5 NER and −0.9 POS, lower in every language. NER lug→zul +9.5 and swa→zul +12.4, but lug→kin −4.7. POS transfer unchanged.
- **Supports:** "a lower-fertility vocabulary does not help in-language under PEFT", consistent with [FOCUS](https://doi.org/10.18653/v1/2023.emnlp-main.829) (original vocabulary + LAPT almost as good, per your notes).
- **The isiZulu gains replicate across two setups, above the noise floor.** This is the project's most interesting signal.
- **Alternative explanation:** Serengeti's tokenization of prefix+capital names puts the capital into the *first* (labelled) subword (`▁uM andela`). It may help through the **label position** rather than through morphology (I11). E5 tests this directly.

### 6.6 Capital split and the rerun noise floor

- **Design flaw (acknowledged):** the label stayed on the prefix.
- **The useful by-product is the noise floor.** Only 6 Luganda word types changed (5 of 120,117 tokens), so the non-isiZulu cells are near-identical reruns. **[Recomputed]** per-seed differences, rerun minus converged:

  | Cell | Seed 1 | Seed 2 | Seed 3 | Cell mean |
  |---|---|---|---|---|
  | lug→lug | −1.3 | −0.6 | −3.5 | −1.8 |
  | lug→swa | −5.5 | −0.6 | −6.0 | −4.0 |
  | lug→kin | −2.1 | −0.6 | −3.6 | −2.1 |
  | kin→swa | +0.1 | −4.1 | +0.5 | −1.2 |
  | swa→swa | +0.4 | +0.9 | −0.1 | +0.4 |

- **Implications:**
  - A run can move 3–6 points without any real change.
  - With 3 seeds, the bootstrap CI for lug→lug ([−3.6, −0.2]) "detects" an effect that does not exist.
  - **Every claim needs more seeds and a test that treats runs, not sentences, as the unit of replication.**

### 6.7 Thematic answers

**A. Performance**

| Question | Answer |
|---|---|
| Outperforming conventional PEFT? | No proposed method exists. Every intervention is ≤ plain LoRA in-language |
| Consistent across languages? | Losses yes. The single gain (isiZulu NER transfer) is target- and task-specific |
| Concentrated in a family? | POS family effect only (vs Hausa) |
| Typological features linked to results? | Untested quantitatively. isiZulu (conjunctive orthography) is the outlier target for NER |
| Low-resource gain or only average parity? | Parity in-language. Nothing tested where headroom exists (few-shot transfer) |
| Worse anywhere? | All variants are worse in-language |
| Robust to data size? | Inconclusive (§6.2) |

**B. Parameter efficiency**

| Question | Answer |
|---|---|
| Trainable parameters | LoRA 0.14% (POS, r=8 q/v) and 0.56% (NER, r=32 q/v); SIB-200 0.33% (r=8 q/v plus the trainable classification head) |
| Memory and time | LoRA 3.4–5.3 GB vs 11.3 GB; about 3× faster per epoch; converged NER LoRA 394–562 s vs full 1,069–2,023 s per run (L4) |
| Performance at equal budget | Sweep: flat between 0.14% and 2.47% (single seed). No equal-budget comparison of different *allocations* exists |
| Performance per parameter | Trivially in LoRA's favour. Not a contribution on its own |
| Inference cost | Not measured. Merged LoRA adds no inference overhead, so only measure it if a method adds runtime modules |

**C. Cross-lingual transfer**

| Question | Answer |
|---|---|
| Does typological similarity improve transfer? | POS: family yes (one contrast). NER and topic: no |
| Related vs unrelated languages? | See above. Amharic is confounded |
| Typology or pretraining exposure? | Not separable. Luganda pseudo-perplexity is 40 vs 8–15 for the others, so exposure differs. Add it as a covariate (E2) |
| Is typological information contributing to adaptation? | Not tested |

**D. Morphological sensitivity**

| Question | Answer |
|---|---|
| Does the method help morphologically complex languages? | No method yet |
| Is complexity measured appropriately? | Fertility and boundary F1 exist (isiZulu gold only). No per-language complexity index is used in analysis |
| Does fragmentation correlate with performance? | Not testable with n = 4–6. The LoRA gap shows no visible relation to fertility |
| Morphology or language identity? | Every comparison is between languages, so language identity is fully confounded. Within-language manipulations (scrambled vs real cuts, relabelled names) are the way out |
| Morphological generalisation? | Not measured. Possible with MasakhaPOS: accuracy on test words unseen in training, split by prefix class |

**E. Statistical reliability**

| Question | Answer |
|---|---|
| Multiple seeds? | 3 (1 for the sweep) |
| Significance? | Bootstrap CIs only; anti-conservative (I1, §6.6) |
| CIs reported? | Yes, but too narrow for run-level variance |
| Larger than training variance? | Large effects yes (variants −2 to −7; Serengeti isiZulu +9 to +12). Small effects (≤1 point) cannot be told apart from noise |
| Fair and reproducible? | Paired design is good. Tuning is asymmetric, hardware mixed, data unpinned, nothing saved |

---

## 7. What is working

1. **Engineering discipline.** One script, resumable runs, per-sentence counts saved, experiment logs, a fixed sweep selection rule, and dev-only tuning.
2. **Honest internal interpretation.** The `interpretation.md` files and experiment logs flag post-hoc choices, null designs and noise more carefully than the draft does. Use them as the paper's voice.
3. **Matched controls.** The AfroXLMR+MLM control is exactly what a reviewer asks for, as is the words-vs-inside pairing.
4. **The undertraining finding** (first −3.0 → converged −0.5) is a useful methodological lesson for the African NLP community.
5. **A robust negative result:** input-side morphology does not help a strong African encoder under PEFT.
6. **A mechanistic lead with a typological basis:** NER transfer into isiZulu and the prefix+capital name orthography.
   - 971 of 3,007 isiZulu test entity words have this form; no other core language has more than 19 word types like it [Observed, `capsplit_seg/stats.csv`].
   - The effect replicates across two setups and exceeds the noise floor.
7. **A broad, verified reading log.** 41 papers with notes, and the prior-work risks already identified (Idris et al. 2026, Nakashole 2025, Fekete et al. 2025).

## 8. What is not working

1. **No method.** The paper's title, abstract and contribution 2 have nothing behind them.
2. **The draft overclaims beyond its own artifacts** (R2, R5, R6, R10–R13).
3. **Statistics cannot resolve the effects that matter** (≤1 point).
4. **The language sample cannot support typology claims.**
   - Four Bantu languages and one usable contrast.
   - Amharic is confounded, and genealogy is perfectly confounded with typology.
5. **Evaluation regimes don't match the thesis.** All method-relevant tests are in-language at full data, where there is no headroom.
6. **The paper is padded with irrelevant related work and metric definitions**, and omits the relevant PEFT and typology literature.
7. **Work plan drift.** RQ2–RQ4 (typology encoder, MoLoRA, LLM pilot) are still in the plan but are not feasible before 4 January.

## 9. Critical scientific and methodological weaknesses (ranked)

| Rank | Weakness | Why it is critical | Fix |
|---|---|---|---|
| 1 | No typology-aware method; the title and abstract promise one | Reviewers judge the paper against its own claims | Reframe now (§13–14). Build a method only if E3 passes |
| 2 | Claims contradicted or unsupported by artifacts (R6, R11, R5, R10, R13) | Integrity and credibility | Correct them in the next draft (Action 1, §18) |
| 3 | Anti-conservative statistics with 3 seeds | Most mid-size claims become uninterpretable | E1 plus the statistics protocol (§12.5) |
| 4 | Typology confounded with family, script and data (n = 1 clean contrast) | No typology claim can be made | E2: vary typology *within* Bantu (conjunctive zul/xho vs disjunctive tsn, etc.) |
| 5 | Tests run where there is no headroom | A method cannot show gains in-language | Few-shot and zero-shot protocols (E3, E5, E6) |
| 6 | Protocol mixing between tables | Misreported method; variant deltas against a weak baseline | Rerun variants at converged settings (E4) or label the protocol per table |
| 7 | Label-on-first-subword choice untested for prefix+capital names | It may be the mechanism behind the main positive signal | E5 |
| 8 | Novelty undercut by uncited prior work | Desk-level reviewer objection | Rewrite related work (§10) |
| 9 | Reproducibility: no pinned data, no saved adapters, nondeterminism, mixed hardware | Reruns cannot be audited | Roadmap phase 2 (§15.4) |

---

## 10. Novelty and related-work assessment

### 10.1 Closest prior work

| Work | What it does | Overlap with this project | Verified |
|---|---|---|---|
| [Nakashole, ACL 2025](https://aclanthology.org/2025.acl-long.1059) | Morphological Index; MoI-MoE routes inputs by morphological structure; **10 Bantu languages**, noun-class recognition | Typology-guided adaptation for Bantu morphology: **the closest "typology-aware" work** | Exists (search); details from your notes |
| [Idris, Mitra & Eiselen, arXiv 2026](https://arxiv.org/abs/2601.03168) | Embedding similarity vs URIEL to predict transfer; 12 African languages; AfroXLM-R, AfriBERTa, Serengeti; 816 transfer runs | "Does similarity or typology predict transfer?" for your languages, models and tasks | Exists (search) |
| [Faisal & Anastasopoulos, AACL 2022](https://aclanthology.org/2022.aacl-main.34) | Adapters organised by a phylogenetic tree (family → subgroup → language) | Linguistically structured parameter sharing in PEFT | Exists (search) |
| MAD-G (Ansell et al. 2021), UDapter (Üstün et al. 2020), Hyper-X (Üstün et al. 2022) | Adapters generated from typology or language vectors | "Typology-aware PEFT" in general | From your notes (DOIs in the reading log) |
| [TIPA, Findings of EACL 2026](https://aclanthology.org/2026.findings-eacl.119) | Training-free, URIEL-weighted aggregation of language adapters | Typology-weighted combination of PEFT modules | Exists (search); your notes report LoRA "did not see strong results" |
| [LT-SFT, ACL 2022](https://aclanthology.org/2022.acl-long.125) | Composable sparse fine-tuning; beats MAD-X on MasakhaNER zero-shot | PEFT for African cross-lingual NER | Exists (search) |
| AdaLoRA (Zhang et al. 2023); [AlphaLoRA, EMNLP 2024](https://aclanthology.org/2024.emnlp-main.1141/); [IFCLoRA, arXiv 2607.22251](https://arxiv.org/abs/2607.22251) | Model-internal allocation of rank or experts (importance; heavy-tailed spectra; information-flow topology) | Allocation, but not linguistic | Exist (search) |
| [Language-specific LoRA subspaces in MNMT (arXiv 2409.05224)](https://arxiv.org/pdf/2409.05224) | Per-language LoRA modules, learned language-specific capacity | Language-conditioned allocation | Exists (search) |
| [Fekete et al., ACL 2025](https://doi.org/10.18653/v1/2025.acl-short.19) | Random adapters help as much as structured ones (regularisation) | **Mandatory shuffled or random control** for any typology method | From your notes |
| [FOCUS, EMNLP 2023](https://doi.org/10.18653/v1/2023.emnlp-main.829) | Vocabulary specialisation; original vocabulary + LAPT nearly as good | Anticipates your Serengeti result | From your notes |
| [Beukman & Fokam, IJCNLP-AACL 2023](https://doi.org/10.18653/v1/2023.ijcnlp-main.14) | Entity overlap, not genetic distance, predicts African NER transfer | Anticipates your NER/POS family asymmetry | From your notes |
| [Acs et al. (NLE)](https://arxiv.org/abs/2306.06205); [Morph Call](https://arxiv.org/pdf/2104.12847) | Layer-wise morphosyntactic probing of mBERT and XLM-R | The earlier plan's "Test 1" is largely known for non-Bantu languages | Exist (search) |
| [Findings of EMNLP 2026 (paper .440)](https://aclanthology.org/2026.findings-emnlp.440.pdf) | Typology-conditioned subspace alignment in federated multilingual adaptation | Typology-conditioned PEFT | **[Unverified]**: snippets only; read before citing |

My searches found **no published work that allocates LoRA rank by linguistic typology** ([search results](https://arxiv.org/pdf/2604.06202) were theoretical or used hand-set ranks). That combination is open. Your own sweep suggests that is partly because it has little room to help in-language.

### 10.2 Contribution audit

| Kind | Current | Verdict |
|---|---|---|
| Intellectual | "Morphology should enter PEFT through allocation, not input" | Asserted, not shown. Weak |
| Methodological | None (no method). The converged-vs-undertrained lesson and the noise-floor measurement are modest methodological points | Weak |
| Empirical | Controlled negative results for input-side morphology on Bantu with PEFT and matched MLM control; transfer structure across 3 tasks; isiZulu orthography lead | **Moderate.** The isiZulu lead is the most original part, if turned into a tested mechanism |

**Is it more than an incremental combination?**

- As a "typology-aware PEFT framework": no.
- As a controlled analysis paper with a tested, typology-grounded mechanism (conjunctive noun-class prefixation on proper names as a transfer barrier for NER, across several conjunctive and disjunctive Bantu languages, with an intervention that closes part of the gap): yes, it could be. MasakhaNER 2.0 *noted* the capitalisation pattern for sna/xho/zul but, per your notes, never tested it.

**What would convince a skeptic:**

1. The effect generalises across ≥2 conjunctive targets (zul, xho, maybe sna) and does not appear for disjunctive targets (tsn, swa).
2. A *within-language* manipulation (readout or relabelling, source-side prefix augmentation) moves transfer in the predicted direction.
3. A random-prefix control does not.
4. ≥5 seeds and run-level statistics back all of the above.

---

## 11. Missing experiments, ranked by importance

| Rank | Experiment | Answers | Why now |
|---|---|---|---|
| 1 | **E1** Noise floor: seeds 4–8 plus same-seed reruns | All claims | Without it no small effect is interpretable |
| 2 | **E5** isiZulu label position, relabelled split, prefix augmentation | Mechanism of the only positive signal | Cheap; highest originality per GPU-hour |
| 3 | **E2** Add xho, sna, nya, tsn (+ hau as the clean contrast) | Typology vs family; generality of E5 | Required for *any* typology claim; LoRA runs are cheap |
| 4 | **E3** Allocation headroom gate (layer bands at equal budget, few-shot and zero-shot) | Whether a typology-aware allocation can help at all | Decides whether H4/H5 belong in the paper |
| 5 | **E4** Variants at converged settings + scrambled cuts + gold-quality isiZulu cuts | Whether cut *quality* matters | Keeps §4.2 claims valid; answers R9 |
| 6 | **E6** Typology-weighted multi-source LoRA (few-shot) vs pooled vs best source vs shuffled | H4 via source weighting | Only after E2; the strongest typology-method candidate |
| 7 | **E7** AdaLoRA (+ uniform, oracle, typology-mapped) at equal budget | H5 against the real competitor | Only if E3 passes |
| 8 | **E8** Symmetric full-FT tuning (lr sweep) | Fairness of H1 | Cheap; preempts a reviewer objection |
| 9 | **E9** Frozen layer probe (isiZulu boundaries, noun-class prefixes) | Descriptive support for layer narratives | Optional figure |
| 10 | **E10** Second backbone (Serengeti or AfroXLMR-base) | Robustness | Optional |

**Explicitly not recommended now:** the RQ2 typology encoder, MoLoRA, the decoder-LLM pilot, and a 1%/5%/10%/25%/50% data ladder. MasakhaNER train sets are 3–8k sentences, so 100 / 500 / 1,000 / all covers the relevant range.

---

## 12. Recommended experimental configurations

### 12.1 Languages

| Role | Languages | Rationale |
|---|---|---|
| Core (keep) | kin, lug, swa, zul | Existing results |
| **Conjunctive name-prefix candidates** | **xho** (Nguni, like zul); **sna** (candidate) | Test whether the isiZulu effect is typological. **Count prefix+capital entity words with `src/capsplit_segment.py` before committing** |
| **Disjunctive contrast within Bantu** | **tsn** (Sotho-Tswana, disjunctive orthography); **nya** | Separates orthographic typology from family |
| Non-Bantu contrast | **hau** (keep); optionally one more Latin-script language (e.g. yor or wol) | Hausa is the clean contrast. Report **amh separately** (script, UD syntactic words, MasakhaNER 1.0) |

Confirm on the MasakhaNER 2.0 and MasakhaPOS dataset cards that xho, sna, nya and tsn are present in both. Your work plan lists 20 languages each; I did not re-check this.

### 12.2 Training

| Setting | Value |
|---|---|
| Backbone | `Davlan/afro-xlmr-large-76L` (24 layers) |
| LoRA reference | NER r=32 q/v; POS r=8 q/v; α = 2r; lr 3e-4 (add {1e-4, 5e-4} on Swahili dev, 1 seed) |
| Full FT | Sweep lr {1e-5, 2e-5, 3e-5} on Swahili dev, 1 seed (E8) |
| Epochs | Up to 20, patience 5 (not 3), LR schedule unchanged; report best epoch |
| Seeds | **5 (1–5) for all headline comparisons**; 2 same-seed reruns per arm on a subset to estimate nondeterminism |
| Determinism | `torch.use_deterministic_algorithms(True, warn_only=True)`, `CUBLAS_WORKSPACE_CONFIG=:4096:8`; one GPU type for compared arms |
| Saving | LoRA adapters and per-subword test logits (argmax and top-2) for every run |

### 12.3 Low-data and transfer protocol

| Setting | Value |
|---|---|
| Sizes | 100, 1,000, all (optionally 500) |
| Subsets | **3 different subsets × 3 seeds** per size (subset variance dominates at n=100) |
| Dev | Cap at 100 sentences for n ≤ 1,000 (true few-shot), or fixed epochs; state which |
| Zero-shot | Source-trained model on every target test set (as now) |
| **Few-shot transfer (new)** | Source LoRA (or pooled multi-source LoRA) → continue on 100 / 1,000 target sentences |
| Collapse | Report the rate per arm; analyse with and without collapsed runs |

### 12.4 Allocation gate (E3)

- **Arms at equal trainable parameters** (q/v):
  - uniform r=8 on all 24 layers;
  - r=24 on layers 1–8 only;
  - r=24 on layers 9–16 only;
  - r=24 on layers 17–24 only.
  - Use `peft`'s `layers_to_transform`.
- **For NER**, scale to r=32 uniform vs r=96 per band.
- **Regimes:** in-language n=100 and zero-shot (full-data source).
- **Read-out:** language × arm interaction. Compute the *oracle gap*: the per-language best arm minus the global best arm.

### 12.5 Statistics protocol (pre-register in the repo before running)

1. **One primary metric per question, and the pooling set, written down before the runs.**
2. **Unit of replication = run.** Report the per-seed paired differences.
   - Test: paired permutation test, or Wilcoxon over (language × seed) pairs.
   - CI: hierarchical bootstrap that resamples seeds first, then sentences, with ≥5 seeds.
3. **Correct for multiple comparisons within a family of variants** (Holm).
4. **Never interpret a single transfer cell below the measured rerun floor.** Pool cells defined in advance (e.g. "all sources → conjunctive targets").
5. **Variance shares** get seed-bootstrap CIs and are reported for all three tasks, with and without Amharic.
6. **Post-hoc analyses are labelled exploratory** (e.g. new-token share).

---

## 13. Improved research questions and hypotheses

| RQ | Question | Hypothesis (falsifiable) | Primary test | Falsified if |
|---|---|---|---|---|
| **RQ1 Capacity** | Is standard PEFT capacity-limited for morphologically rich Bantu languages once trained to convergence and tuned symmetrically? | H1: converged LoRA is within 1 point of full FT for every language, and the gap does not grow with fertility | E1 + E8 (+ E2 languages, LoRA vs full in-language for the new ones, optional) | Pooled gap > 1 point, or gap increases with fertility across ≥8 languages |
| **RQ2 Input-side morphology** | Does exposing morpheme boundaries to a pretrained encoder help NER/POS under PEFT, and does boundary *quality* matter? | H2: real cuts > scrambled cuts (same count) ≥ none, *only if* embeddings can adapt; gold-quality cuts > Morfessor (isiZulu) | E4 | Real = scrambled (within the noise floor) |
| **RQ3 Typology and transfer** | Which source/target properties explain PEFT transfer among Bantu languages: genealogy, orthographic convention, lexical/entity overlap, pretraining exposure? | H3: controlling for entity overlap and target pretraining exposure, *conjunctive name-prefix orthography of the target* predicts low NER transfer (not POS) | E2 + regression on the expanded matrix | No effect after covariates, or the same effect for POS |
| **RQ4 Mechanism** | Is the conjunctive-target NER deficit caused by where the label sits (a lowercase prefix piece) rather than by morphology per se? | H4: reading the word label from the first capitalised subword, or relabelling the split name, recovers ≥X points of zero-shot F1 into conjunctive targets, and typologically correct source-side prefix augmentation beats a random-prefix control | E5 | No recovery beyond the noise floor, or random ≈ typological augmentation |
| **RQ5 Typology-guided PEFT (conditional)** | Can typological information configure PEFT (source weighting or layer allocation) better than uniform, pooled multi-source and model-internal (AdaLoRA) allocation, at equal budget, in few-shot transfer? | H5: typology-weighted > pooled and > shuffled-typology weights; typology-mapped allocation > uniform and AdaLoRA | E3 gate → E6 / E7 | Gate fails (oracle gap < noise floor), or the typology arm ≤ shuffled control |

Set X in RQ4 before running E5, e.g. one third of the gap between lug→zul and kin→zul.

### 13.1 Paper-level revisions

| Element | Current issue | Why it is a problem | Proposed revision | Gain |
|---|---|---|---|---|
| **Title** | Promises a typology-aware PEFT method | Nothing implemented | *If E3/E6 fail or are not run:* "Is Morphology the Bottleneck? Parameter-Efficient Adaptation and Cross-Lingual Transfer for Bantu Languages". *If E6 succeeds:* "Typology-Guided Parameter-Efficient Transfer for Low-Resource Bantu Languages" | Claims match evidence |
| **Abstract** | Framework, SOTA, "perform poorly" | Contradicted or unsupported | See the draft below (current evidence only; update when E-runs land) | Honest, specific, reviewer-proof |
| **Problem formulation** | "Models perform poorly on MRLs" | In-language performance is strong | "Strong in-language, weak and uneven in transfer and with very little data; unknown whether morphology is the reason" | Matches the data; sets up RQ1–RQ4 |
| **Motivation** | PEFT "ignores layer specialisation" | Untested premise | "PEFT practice assumes language-agnostic configuration; we test whether morphology needs special treatment, and where" | Testable |
| **Research gap** | Tokenizer literature only | Misses the real competitors | Typology-conditioned adapters exist (§10). Untested: whether *morphological* typology matters for PEFT on Bantu NER/POS once baselines are converged, and *which* typological property drives transfer failures | Positions the paper honestly |
| **RQs / hypotheses** | Three inconsistent versions | Confuses reviewers | RQ1–RQ4 above (RQ5 conditional) | Alignment |
| **Contributions** | Framework | Unsupported | §14 | — |
| **Methodology** | Protocol misreported | Integrity | One protocol table: per experiment, the epochs, rank, seeds, hardware and baseline | Reproducibility |
| **Setup** | Amharic mixed in | Confounded | Report Amharic separately; Hausa as the contrast | Clean contrasts |
| **Results** | POS only for transfer | Selective | All three tasks in one transfer figure (heat maps); variants as a forest plot with run-level CIs; isiZulu mechanism section | Complete, visual |
| **Discussion** | "Redirect to allocation" | Non sequitur | Discuss where headroom is (few-shot, transfer) and what the null results rule out | Scientific value of nulls |
| **Limitations** | Template text | Desk-reject risk | One family plus contrasts; one backbone; ~5 seeds; orthography vs morphology confound; unsupervised cuts | Required by ARR |

**Draft abstract (only results already obtained; replace bracketed scope once E-runs land):**

> Parameter-efficient fine-tuning (PEFT) is the practical route to adapting multilingual encoders to African languages, and it is often assumed that the rich prefixing morphology of Bantu languages calls for morphology-aware adaptation. We test where this assumption holds, using AfroXLMR-large for named-entity recognition and part-of-speech tagging in Kinyarwanda, Luganda, Swahili and isiZulu, with Hausa and Amharic as contrasts. Trained to convergence with a tuned rank, LoRA comes within 0.5 F1 (NER) and 0.2 accuracy points (POS) of full fine-tuning while training 0.56% and 0.14% of the parameters. An apparent 3-point gap in our first runs was an artefact of undertraining. Supplying morphological structure through the input does not help. Unsupervised morpheme segmentation and a transferred lower-fertility vocabulary both reduce accuracy, and the vocabulary swap still trails a matched masked-language-model control (−1.5 F1, −0.9 accuracy). The difficulty lies instead in cross-lingual transfer, which recovers 45–92% of in-language NER performance and is governed mainly by the target language. The clearest typological signal is specific: NER transfer into isiZulu, whose proper names carry noun-class prefixes (uKaunda), rises by 9–12 F1 from two source languages when the vocabulary keeps prefix and capital together. [Mechanism and multi-language results to be added after E2/E5.]

---

## 14. Revised research contribution statement

**Version A (analysis paper; achievable with Tier 1)**

1. A controlled evaluation of PEFT on Bantu NER and POS, with converged and symmetrically tuned baselines and run-level statistics. It shows no capacity penalty for morphologically rich Bantu languages, and that an apparent PEFT gap was an undertraining artefact.
2. Matched-control evidence that morphological information supplied through the input does not improve a strong African encoder under PEFT:
   - segmentation, including a scrambled-cut control and (for isiZulu) gold-quality cuts;
   - vocabulary transfer with a masked-LM control.
3. A transfer analysis across 3 tasks and [9–11] languages that separates orthographic typology from family. It identifies conjunctive noun-class prefixation on proper names as a specific, testable barrier to NER transfer.
4. *[If E5 is positive]* a simple typology-informed intervention (label readout or source-side prefix augmentation) that recovers [X] F1 of zero-shot NER transfer into conjunctive targets, beating a random-prefix control.

**Version B (method paper; only if E3/E6 pass)**
Version A plus:

5. A typology-guided PEFT configuration (source weighting or allocation) that beats uniform LoRA, pooled multi-source LoRA, AdaLoRA and a shuffled-typology control at equal budget in few-shot transfer.

---

## 15. Prioritised experimental workplan

### Tier 1: Essential

**E1: Noise floor and seed expansion**

| Field | Description |
|---|---|
| Experiment | Seeds 4–8 for converged full FT and LoRA (NER, POS, kin/lug/swa/zul), plus 2 same-seed reruns per arm for swa and lug |
| Research question | RQ1, and all statistical claims |
| Hypothesis | [Expected] the pooled LoRA−full gap stays within 1 point; the run-level SD for lug NER is about 1–2 F1 |
| Method | Existing script; determinism flags; adapters and logits saved |
| Baseline | Existing seeds 1–3 |
| Dataset | MasakhaNER 2.0, MasakhaPOS |
| Metrics | Entity F1, accuracy; per-run SD; same-seed rerun SD; minimum detectable effect |
| Expected insight | Which existing claims survive |
| Priority | **Critical** |
| Estimated effort | About 12 L4-hours (NER full ≈ 8 h); 0.5 day of engineering |
| Dependency | Code changes, roadmap phase 2 (§15.4) |
| Success criteria | Noise floor quantified; headline claims recomputed with run-level tests |

**E5: isiZulu mechanism (label position, relabelled split, prefix augmentation)**

| Field | Description |
|---|---|
| Experiment | (a) **Eval-only readouts** on saved models: first subword (current), first capitalised subword, max-confidence subword. (b) **Relabelled capital split**: label on the name piece, evaluated at the original word level. (c) **Source-side prefix augmentation**: attach typical isiZulu prefixes (u-, ka-, ku-, e-, kwa-, ngu-) to capitalised entity words in source training data, label kept, vs a **random-prefix control** of equal length |
| Research question | RQ4 (and RQ3 via E2 targets) |
| Hypothesis | [Expected] (a) and (b) raise X→zul F1; (c) typological prefix > random prefix > none |
| Method | `token_baseline.py`: readout option in `evaluate`; augmentation flag in `load_all` |
| Baseline | Converged LoRA; Serengeti+MLM gains (+9.5, +12.4) as a reference point |
| Dataset | MasakhaNER 2.0 (zul; xho and sna after E2) |
| Metrics | Entity F1 into conjunctive targets (pooled over sources, defined in advance); in-language F1 unchanged |
| Expected insight | Whether the isiZulu gap is a labelling or orthography artefact that a typology-informed fix closes |
| Priority | **Critical** |
| Estimated effort | (a) free given E1's saved models; (b) about 2 h; (c) 4 sources × 2 arms × 5 seeds ≈ 5 L4-hours; 1–2 days of engineering |
| Dependency | E1 saving (for a); E2 for multi-target generality |
| Success criteria | Pooled gain into conjunctive targets above the measured floor in ≥2 targets; random control does not match it |

**E2: Within-Bantu typological expansion**

| Field | Description |
|---|---|
| Experiment | LoRA (converged config) in-language + full transfer matrix for kin, lug, swa, zul, xho, sna, nya, tsn, hau (amh reported separately); 5 seeds |
| Research question | RQ3 (and RQ1 generality) |
| Hypothesis | [Expected] conjunctive-name targets (zul, xho, maybe sna) show low NER transfer from disjunctive sources; POS less affected |
| Method | Existing pipeline; add covariates: entity-token overlap (Beukman & Fokam), target pseudo-perplexity (exposure), fertility, prefix+capital rate |
| Baseline | Genealogy-only and overlap-only regressions |
| Dataset | MasakhaNER 2.0, MasakhaPOS (confirm coverage) |
| Metrics | Relative transfer; mixed-effects regression with source and target random effects |
| Expected insight | Whether typology explains transfer beyond overlap and exposure |
| Priority | **Critical** for any typology claim |
| Estimated effort | About 9–10 L4-hours (LoRA only); 1 day of engineering (loaders, covariates) |
| Dependency | E1 code changes |
| Success criteria | Effect of orthographic typology estimated with CIs after covariates; reported whatever the sign |

**E3: Allocation headroom gate**

| Field | Description |
|---|---|
| Experiment | Equal-budget layer-band LoRA arms (§12.4) × 6 languages × NER/POS; n=100 in-language (3 subsets × 2 seeds) and zero-shot (3 seeds) |
| Research question | Gate for RQ5 (H5) |
| Hypothesis | [Expected, uncertain] the best band is similar across languages, so the oracle gap is small |
| Method | `layers_to_transform` in `build_model` |
| Baseline | Uniform allocation |
| Dataset | MasakhaNER 2.0, MasakhaPOS |
| Metrics | Language × arm interaction; oracle gap vs noise floor |
| Expected insight | Whether any typology-aware allocation can beat a single tuned allocation |
| Priority | **Critical** (decides the method) |
| Estimated effort | About 15–20 L4-hours; 0.5 day of engineering |
| Dependency | E1 (floor) |
| Success criteria | Proceed to E7 only if the oracle gap is above the floor in ≥2 languages *and* the preferences line up with a typological property; otherwise report as a negative result and drop H5 |

**E4: Input-side variants at converged settings, with controls**

| Field | Description |
|---|---|
| Experiment | Morfessor-inside, scrambled-inside (same cut counts), and, for isiZulu only, supervised-segmenter cuts (Moeng et al. CRF, about 97 F1 per your notes); converged LoRA; 5 seeds |
| Research question | RQ2 |
| Hypothesis | [Expected] real ≈ scrambled under frozen embeddings |
| Method | Existing `--segment results/morfessor_scrambled_seg --seg_mode inner`; train the CRF on NCHLT |
| Baseline | Converged LoRA |
| Dataset | MasakhaNER 2.0, MasakhaPOS |
| Metrics | Δ vs baseline; real − scrambled |
| Expected insight | Whether boundary quality matters at all |
| Priority | **Critical** (keeps the §4.2 claims valid) |
| Estimated effort | About 7 L4-hours; 1–2 days for the CRF segmenter (or drop the gold-quality arm and say so) |
| Dependency | E1 |
| Success criteria | Real vs scrambled difference estimated with run-level CI |

### Tier 2: High value

| Experiment | RQ | Hypothesis | Method | Baseline | Data | Metrics | Priority | Effort | Dependency | Success criteria |
|---|---|---|---|---|---|---|---|---|---|---|
| **E6** Typology-weighted multi-source LoRA (few-shot 100/1k target) | RQ5 | Weights from orthographic/morphological typology beat pooled and shuffled weights | Train a LoRA per source; combine by weighted averaging or initialisation (TIPA-style) | Target-only LoRA; pooled multi-source; best single source (oracle); **shuffled weights** | E2 languages, NER/POS | F1/accuracy at 100/1k | High | About 10–15 L4-h; 2 days of engineering | E2 | Typology > pooled and > shuffled beyond the floor, leave-one-language-out |
| **E7** AdaLoRA and typology-mapped allocation | RQ5 | Typology-mapped > uniform ≈ AdaLoRA | `peft.AdaLoraConfig`; mapping fit on n−1 languages | Uniform; oracle | As E3 | As E3 | High *only if E3 passes* | About 10 L4-h | E3 | Beats uniform and AdaLoRA in held-out languages |
| **E8** Symmetric full-FT tuning | RQ1 | Gap unchanged or slightly wider | lr sweep, Swahili dev, 1 seed | Current full FT | MasakhaNER/POS | Dev score | High (cheap) | About 2 L4-h | — | Report the tuned full FT |
| **Error analysis** | RQ3/RQ4 | Errors concentrate on prefixed names (zul) and unseen word forms | Saved predictions; by entity type, prefix class, seen/unseen | — | Test sets | Error rates | High | 1–2 days, no GPU | E1 saving | Figure for the paper |

### Tier 3: Optional

| Experiment | Purpose | Priority | Effort |
|---|---|---|---|
| **E9** Frozen layer-wise probe (isiZulu morpheme boundaries; noun-class prefix identity) | Descriptive figure; context for E3 | Low | About 2–3 h GPU; 1 day |
| **E10** Second backbone (Serengeti full model, or AfroXLMR-base) on E1/E5 | Robustness | Medium–Low | About 10 L4-h |
| SIB-200 in the final paper | Third task for transfer structure (no family effect) | Low (data already exists; only write-up) | 0 GPU |
| Decoder LLM pilot (RQ4) | Out of scope for this paper | Drop | — |

**Total Tier 1 ≈ 50–55 L4-hours** (about 2 weeks of Kaggle and Colab quota), plus about 5–7 engineering days.

### 15.4 Execution roadmap

| Phase | Tasks | Depends on | Output | Done when | Duration | Likely blockers |
|---|---|---|---|---|---|---|
| **1. Immediate corrections** | Fix the draft errors (§4.3, §18 action 1); anonymise; remove template text; report all three transfer tasks; protocol table | — | Corrected draft v2 | Every claim in v2 is in the "Supported" or explicitly hedged column of §4.3 | 1–2 days | Co-author agreement on the reframing |
| **2. Code and implementation** | C1 save adapters and logits; C2 determinism flags and per-run hardware in `runs.jsonl`; C3 pin dataset commits and checksums; C4 readout option; C5 multi-subset few-shot with small dev; C6 `layers_to_transform` arms; C7 prefix augmentation flag; C8 stats module (run-level permutation, hierarchical bootstrap, Holm) | Phase 1 decision | Tagged commit; smoke test passes | Smoke run reproduces a converged cell within the rerun floor | 2–4 days | peft/transformers version drift on Colab (pin versions) |
| **3. Essential experiments** | E1 → E5(a) → E5(b, c) → E2 → E3 → E4 | Phase 2 | `results/<exp>/` with summaries | All Tier 1 runs finished, none silently excluded | About 2 weeks (compute-bound) | GPU quota; MasakhaPOS coverage for the new languages |
| **4. Additional analyses** | Covariate regression on the expanded matrix; error analysis on prefixed names and unseen forms; E6/E7 if E3 passes | Phase 3 | Figures and tables | Each RQ has a primary result with CI | 3–5 days | E3 outcome (go/no-go) |
| **5. Statistical validation** | Apply the pre-registered protocol; recompute every reported number from raw jsonl with one script | Phases 3–4 | `results/final_stats.md` | No number in the paper lacks a run-level CI | 1–2 days | — |
| **6. Paper revision** | Title, abstract, RQs, related work (§10), results figures, discussion, limitations | Phase 5 | Submission draft | An internal skeptical read finds no unsupported claim | 1–2 weeks | Page limit; deadline |
| **7. Final reproducibility checks** | Fresh-environment rerun of 2–3 cells; release adapters and code; data licences; AI-assistance disclosure | Phase 6 | Release tag | Rerun matches within the floor | 2–3 days | Licence of MasakhaPOS (CC BY-NC) for released adapters |

---

## 16. Reviewer simulation (ACL Rolling Review)

Scores use the ARR scales. They are my judgement of the **current draft**, not a prediction of any particular reviewer.

### Reviewer 1: Methodological rigour

- **Summary:** Compares LoRA and full fine-tuning on AfroXLMR for 4–6 African languages, tests segmentation and vocabulary-transfer inputs, and analyses zero-shot transfer matrices.
- **Strengths:** paired designs; a matched MLM control; dev-only tuning with a fixed selection rule; candid acknowledgement of a null design (capital split); per-sentence bootstrap.
- **Major weaknesses:**
  1. Method section describes a protocol that most tables did not use.
  2. 3 seeds; CIs ignore run-level variance, and the authors' own rerun shows 2–6-point swings.
  3. Asymmetric tuning (LoRA swept, full FT fixed).
  4. Cross-hardware comparisons.
  5. Post-hoc metric (ρ = 1).
  6. Few-shot uses a full-size dev set and one subset.
- **Minor weaknesses:** collapse exclusion; relative-transfer ranges misquoted; captions omit the task.
- **Missing experiments:** more seeds; scrambled-cut control; symmetric tuning; variants rerun at converged settings.
- **Questions for the authors:**
  - Were Tables 2–7 trained with early stopping?
  - Why does Table 4's source/target inversion vanish when Amharic and Hausa are removed?
  - How many reruns underlie "about 5 points"?
- **Scores:** Soundness 2/5. Overall 1.5/5 (do not accept in current form). Confidence 4/5.

### Reviewer 2: Novelty

- **Summary:** As above.
- **Strengths:** Focus on Bantu languages; the isiZulu proper-name observation is interesting.
- **Major weaknesses:**
  1. The title and abstract promise a typology-aware framework; none is presented.
  2. Related work ignores typology-conditioned adapters (MAD-G, UDapter, Hyper-X, phylogeny adapters, TIPA) and the closest Bantu work (Nakashole 2025).
  3. "Topology-aware" (IFCLoRA) is confused with typology.
  4. The main findings echo known results: vocabulary specialisation ≈ original vocabulary + adaptation (FOCUS); overlap, not genealogy, drives African NER transfer (Beukman & Fokam); similarity and typology predicting transfer for these languages (Idris et al. 2026); LoRA ≈ FT when converged.
- **Missing:** a method, or a sharper mechanistic finding.
- **Questions:** What is the method? How does the work differ from MoI-MoE and TIPA?
- **Scores:** Excitement 1.5/5. Overall 1.5/5. Confidence 4/5.

### Reviewer 3: Empirical NLP evaluation

- **Summary:** As above.
- **Strengths:** Standard Masakhane benchmarks; three tasks; a reproducible pipeline.
- **Major weaknesses:**
  1. Four core languages from one family; Amharic confounded by script, tokenization and dataset version.
  2. SIB-200 and the tokenizer study are described but not reported.
  3. No error analysis beyond one cell.
  4. One backbone.
  5. Only POS transfer is reported, although NER and SIB-200 contradict the family narrative.
- **Questions:** Do xho or sna show the isiZulu effect? What do the NER and SIB-200 matrices look like? What is the error profile on prefixed names?
- **Scores:** Soundness 2/5. Overall 2/5. Confidence 3/5.

### Aggregate

- **Current draft:** reject. Desk-reject risk from anonymity, template text, missing Limitations and empty references.
- **After Tier 1 + rewrite (Version A):** realistic Findings or strong-workshop range (AfricaNLP, MRL, SIGTYP, Insights from Negative Results). Main-conference chances depend on E5 + E2 producing a clean, multi-language mechanism.
- **Version B:** main-conference competitive only if E6/E7 beat pooled multi-source *and* a shuffled-typology control in held-out languages.

---

## 17. Publication readiness assessment

| Dimension | Current | Needed for submission |
|---|---|---|
| Formatting / ARR compliance | ✗ (not anonymised, template text, no Limitations, no references) | Fix (1 day) |
| Claims ↔ evidence | ✗ (§4.3) | Rewrite (2 days) |
| Method | ✗ (none) | Version A: none needed. Version B: E3→E6/E7 |
| Statistics | ✗ (3 seeds, narrow CIs) | E1 + §12.5 |
| Typology design | ✗ (n = 1 clean contrast) | E2 |
| Related work | ✗ | Rewrite around §10 |
| Reproducibility | Partial | Pinned data, saved adapters, determinism, per-run hardware |

**The 4 January 2027 ARR deadline (19 days away):**

- A Version A submission is feasible only if Actions 1–3 (§18) start now and E1 + E5(a, b) + E4 finish by about 28 December.
- E2 is the piece most likely to slip, and without it the typology claims stay thin.
- **My recommendation: do not submit a method paper on 4 January.** Either submit a Version A analysis paper with a deliberately narrow scope, or target the next ARR cycle (check dates) with Version A or B complete.

---

## 18. Immediate next five actions

1. **Correct the draft (no compute; 1–2 days).**
   - Remove template text; anonymise; add references and a real Limitations section.
   - Fix the zul→swa error.
   - Withdraw or qualify R2, R6, R10, R12 and R13.
   - Report SIB-200 and NER transfer alongside POS.
   - Add a per-table protocol table.
   - Replace the abstract with the §13 draft.
   - Cut §2.4 and Table 1 to about half a page.
2. **Decide the framing and venue with the supervisor** (Version A by 4 Jan, or Version A/B next cycle), using the headroom evidence (§1 item 5, §6.2–6.3).
3. **Make the code changes** (1–2 days), then **run E1**.
   - Save adapters and logits; add determinism flags; pin dataset revisions; record hardware per run; add a readout option; add multi-subset few-shot with a small dev set.
   - **Write the statistics protocol (§12.5) into the repo before running anything.**
4. **Run E5(a) eval-only readouts on E1's saved models, then E5(b, c).** In parallel, count prefix+capital entity words in xho, sna, nya and tsn to fix the E2 language list.
5. **Run the E3 allocation gate** before writing any allocation-method code. Record the go/no-go rule now (§15, E3 success criteria).

---

## Appendix: how the recomputed numbers were derived

All recomputations read `results/<dir>/results.jsonl` (per seed, source and target score) with numpy.

- **Variance shares:** the off-diagonal cells of the seed-mean score matrix. Target share = variance of the column means over cells ÷ total variance. Source share is the same with row means. This is the same formula as `token_report.py`, applied to the 6×6 matrices and to their 4×4 Bantu sub-blocks (`results/{sib200,ner,pos}`) and to `results/{ner,pos}_conv`.
- **Seed-resampled CI of the POS shares:** for each cell, the 3 seeds resampled with replacement, 2,000 draws.
- **Family means:** mean of Bantu→Bantu off-diagonal cells; mean of hau→Bantu cells.
- **Rerun differences:** `results/ner_capsplit` minus `results/ner_conv` (LoRA), matched by seed, for cells whose source and target are not isiZulu (isiZulu data changed in the capital-split run).
- **isiZulu cells:** variant minus `results/ner` (LoRA) for `ner_serengeti_fvt` and `ner_morfessor_inner`. The Morfessor-inside per-cell table in `results/ner_morfessor_inner/comparison.md` (row = source) gives zul→swa +4.9 and swa→zul −3.3.
- **Source-selection headroom:** per target, the best of the three Bantu sources minus their mean (converged LoRA).
- **Low-data headroom:** in-language seed means of `ner_n100`, `ner_n1000`, `pos_n100` vs `*_conv` (LoRA).

**Sources checked for §10:**

- [Nakashole 2025](https://aclanthology.org/2025.acl-long.1059)
- [Idris et al. 2026](https://arxiv.org/abs/2601.03168)
- [Faisal & Anastasopoulos 2022](https://aclanthology.org/2022.aacl-main.34)
- [TIPA](https://aclanthology.org/2026.findings-eacl.119)
- [LT-SFT](https://aclanthology.org/2022.acl-long.125)
- [AlphaLoRA](https://aclanthology.org/2024.emnlp-main.1141/)
- [IFCLoRA](https://arxiv.org/abs/2607.22251)
- [LAARA](https://arxiv.org/pdf/2607.19391)
- [Language-specific LoRA (MNMT)](https://arxiv.org/pdf/2409.05224)
- [Acs et al.](https://arxiv.org/abs/2306.06205)
- [Morph Call](https://arxiv.org/pdf/2104.12847)
- [Turkic PEFT framework](https://arxiv.org/pdf/2604.06202)
- [Findings EMNLP 2026 .440](https://aclanthology.org/2026.findings-emnlp.440.pdf)

**The draft's tokenizer citations, confirmed to exist:**

- [Goel & Sadat 2025](https://aclanthology.org/2025.indonlp-1.5)
- [Pattnayak et al. 2025](https://arxiv.org/abs/2504.16977)
- [Dwivedi & Gopalan 2026](https://aclanthology.org/2026.acl-long.1037/)
- [Gren & Kurfalı 2026](https://aclanthology.org/2026.eacl-srw.49)

The specific numbers the draft quotes from these papers were not checked against their full texts.
