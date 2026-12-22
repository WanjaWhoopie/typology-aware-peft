# PEFT vs. full fine-tuning in low-resource and cross-lingual settings (African languages focus), and the reliability of such comparisons

Scope note: coverage searched through December 2026. Work from 2025–2026 is tagged **[2025]** / **[2026]**. Each entry says how it was read: **[full text]** = the PDF/HTML was read here (numbers checked against tables); **[abstract only]** = only the abstract or landing page was read; **[secondary]** = claim seen only in a search snippet or another paper's summary. "Not verified" marks anything not checked against a primary source. Search was by topic only.

Our setup, for reference in the "Relevance" lines: AfroXLMR-large-76L (~559M), LoRA r=8 on query/value (0.14% trainable), AdaLoRA, full fine-tuning (FT); MasakhaNER 2.0 (NER) and MasakhaPOS (POS), 12 languages; LR tuned per method on dev (FT {1e-5, 2e-5, 5e-5}; LoRA/AdaLoRA {1e-4, 3e-4, 1e-3}); 5 seeds; 20 epochs with early stopping; conditions: full data, 100/1,000 sentences, cross-lingual transfer. In the earlier round, LoRA came within 0.5 F1 / 0.3 acc of FT once trained to convergence, and reruns moved scores by 3–6 points.

## Q1. Core methods (LoRA, AdaLoRA, MAD-X, LT-SFT, BitFit): what each actually claims for low-resource or cross-lingual use

### Takeaway
None of the five method papers shows that the plain method beats full fine-tuning for in-language low-resource sequence labelling. LoRA and AdaLoRA were tested almost only on English GLUE/SQuAD-style benchmarks, and their "low budget" means a small parameter budget, not little data. The cross-lingual wins (MAD-X, LT-SFT) come from adding target-language modules trained on unlabelled text. Task-only PEFT trails or merely matches full FT on unseen languages. BitFit matches FT on English PTB POS but is weak for cross-lingual transfer.

### Cited Findings
- **LoRA.** Hu, Shen, Wallis, Allen-Zhu, Li, Wang, Wang, Chen. "LoRA: Low-Rank Adaptation of Large Language Models." ICLR 2022 (venue as widely cited; the arXiv v2 PDF read here has no venue header). arXiv:2106.09685. **[full text]** — [arXiv](https://arxiv.org/abs/2106.09685)
  - Setup: RoBERTa-base/large and DeBERTa-XXL on GLUE; GPT-2 on E2E/WebNLG; GPT-3 175B on WikiSQL/MNLI/SAMSum. Main encoder configuration is r=8 on W_q and W_v (same as ours).
  - Full-data parity (Table 2, GLUE dev): RoBERTa-base FT 86.4 vs LoRA 87.2 avg; RoBERTa-large FT 88.9 vs LoRA 89.0, or 88.6 under the restricted "†" setup matching Houlsby et al.; DeBERTa-XXL FT 91.1 vs LoRA 91.3. — [arXiv](https://arxiv.org/abs/2106.09685)
  - Low-data regime (Appendix F.3, Table 16; GPT-3 175B, MNLI-m validation accuracy): MNLI-100: FT 60.2 vs LoRA 63.8; MNLI-1k: 85.8 vs 85.6; MNLI-10k: 88.9 vs 89.2; full (392k): 89.5 vs 91.7. The authors call 1k/10k "comparable considering the (±0.3) variance due to random seeds". Prefix-embedding tuning collapsed to 37.6 on MNLI-100. — [arXiv](https://arxiv.org/abs/2106.09685)
  - Weight-type choice (Table 5, GPT-3 at a fixed 18M budget): adapting W_q and W_v together beat putting all capacity in one matrix. — [arXiv](https://arxiv.org/abs/2106.09685)
  - Protocol details that weaken the parity claim (Appendix D):
    - Results are the "median over 5 random seeds; the result for each run is taken from the best epoch" on GLUE dev, which is also the reported set.
    - The FT rows marked "*" are numbers copied from prior work, not rerun.
    - For MRPC/RTE/STS-B, LoRA modules start from the best MNLI checkpoint (except the † rows).
    - LoRA LRs on RoBERTa-base were 4e-4–5e-4 (Table 9).
    — [arXiv](https://arxiv.org/abs/2106.09685)
  - Limitations: no multilingual, cross-lingual or token-level task. The low-data evidence is one task (MNLI) on a 175B decoder.
  - Relevance to RQ1: LoRA's claims come from English, encoder-scale classification under a dev-as-test protocol. For full-data NER/POS on African languages they are suggestive only. Our grid (1e-4/3e-4/1e-3) brackets the RoBERTa LoRA LRs.

- **AdaLoRA.** Zhang, Chen, Bukharin, Karampatziakis, He, Cheng, Chen, Zhao. "AdaLoRA: Adaptive Budget Allocation for Parameter-Efficient Fine-Tuning." ICLR 2023 (header verified in PDF). arXiv:2303.10512. **[full text]** — [arXiv](https://arxiv.org/abs/2303.10512)
  - Setup: DeBERTaV3-base on GLUE (dev), SQuAD v1.1/v2.0; BART-large on XSum/CNN-DM. LoRA baselines are applied to all weight matrices (Wq, Wk, Wv, Wf1, Wf2), because the authors found this better than q,v only (Section 4, Appendix F).
  - GLUE (Table 1, "mean of 5 runs using different random seeds"): Full FT 88.09 avg; LoRA r=8 (1.33M) 88.34; AdaLoRA (1.27M) 89.31. At ~0.3M parameters: LoRA r=2 88.15 vs AdaLoRA 88.86. The largest per-task gain is RTE (AdaLoRA 88.09 vs LoRA 85.20 at ~1.3M). — [arXiv](https://arxiv.org/abs/2303.10512)
  - SQuAD v2.0 (Table 2, EM/F1): Full FT 85.4/88.4. At a 0.08% parameter budget, LoRA 84.7/87.5 vs AdaLoRA 85.6/88.7 (the "1.2% F1" headline). — [arXiv](https://arxiv.org/abs/2303.10512)
  - Figure 1 (DeBERTaV3-base, MNLI-m, 0.28M budget), LoRA on a single matrix type: Wf1 89.91, Wf2 89.99 vs Wq 88.58, Wk 88.98, Wv 89.36. LoRA on top layers 10–12 gives 88.6 vs layers 1–3 77.87. FFN matrices and upper layers matter more than q/v. — [arXiv](https://arxiv.org/abs/2303.10512)
  - LR handling: main GLUE grid {5e-5, 8e-5, 1e-4, 2e-4}. Appendix C.2: LR tuned from {8e-5 … 1e-3} for every method. AdaLoRA LR 1e-3 on SQuAD. — [arXiv](https://arxiv.org/abs/2303.10512)
  - Limitations: "low budget" means a small number of trainable parameters, not little data. No low-resource or multilingual experiments. GLUE results are on dev (dev = test protocol). Adds several hyperparameters (initial/final budget, γ, schedule).
  - Relevance: no prior evidence for AdaLoRA on African languages, low-data or cross-lingual NER/POS. Its gains over LoRA are 0.5–1 point averages on GLUE, below our observed 3–6 point rerun swings.

- **MAD-X.** Pfeiffer, Vulić, Gurevych, Ruder. "MAD-X: An Adapter-Based Framework for Multi-Task Cross-Lingual Transfer." EMNLP 2020, pp. 7654–7673. Anthology 2020.emnlp-main.617. **[full text]** — [ACL Anthology](https://aclanthology.org/2020.emnlp-main.617/)
  - Setup: XLM-R base (and large, mBERT). Zero-shot WikiANN NER over 16 typologically diverse languages, plus XCOPA and XQuAD. Language adapters (MLM on Wikipedia), task adapters and invertible adapters. LR 5e-5 for XLM-R FT and 1e-4 for adapters (fixed, not swept per method). NER trained 100 epochs. Five NER runs; three for QA and CCR.
  - Table 2 (NER F1, averaged over all source→16 target pairs): XLM-R-base FT 32.6; task-adapter-only MAD-X (–LAD –INV) 29.8; MAD-X –INV 37.6; full MAD-X 38.2; XLM-R-large FT 34.6; MAD-X-large 39.2. — [ACL Anthology](https://aclanthology.org/2020.emnlp-main.617/)
  - The authors' reading (Section 6): task adapters alone are "on par with XLM-R" for languages seen in pretraining. But "looking at unseen languages, the performance of MAD-X that only uses task adapters deteriorates significantly compared to XLM-R". Language adapters drive the gain, especially for low-resource languages. — [ACL Anthology](https://aclanthology.org/2020.emnlp-main.617/)
  - Limitations: WikiANN silver labels; no in-language low-data condition; one fixed LR per method.
  - Relevance to RQ1 (cross-lingual): this is the clearest evidence that standard task-only PEFT (our LoRA condition) does not beat full FT for unseen or low-resource targets. PEFT's cross-lingual advantage in this literature comes from extra target-language modules.

- **LT-SFT (composable sparse fine-tuning).** Ansell, Ponti, Korhonen, Vulić. "Composable Sparse Fine-Tuning for Cross-Lingual Transfer." ACL 2022, pp. 1778–1796. Anthology 2022.acl-long.125. **[full text]** — [ACL Anthology](https://aclanthology.org/2022.acl-long.125/)
  - Setup: mBERT for POS/DP (UD) and NER on **MasakhaNER 1.0** (Hausa, Igbo, Kinyarwanda, Luganda, Luo, Nigerian Pidgin, Swahili, Wolof, Yorùbá; English CoNLL-03 source). XLM-R for AmericasNLI. Language SFTs and task SFTs are composed. Both SFTs and adapters use LR 5e-5 (not swept per method). Task training 10 epochs.
  - Table 2 (zero-shot, averaged over target languages, best reduction factor):
    - NER F1: LT-SFT 71.7; MAD-X 69.9; BitFit 54.9; LT-SFT task-only 55.3; MAD-X task-only 52.4.
    - POS accuracy: LT-SFT 71.1; MAD-X 68.6; BitFit 58.1; task-only variants 51.3 / 52.1.
    — [ACL Anthology](https://aclanthology.org/2022.acl-long.125/)
  - Footnote 3: full fine-tuning "is more prone to overfitting than sparse/adapter fine-tuning" in the cross-lingual setting, because target-language performance deteriorates faster than source-language performance, which defeats source-dev early stopping. — [ACL Anthology](https://aclanthology.org/2022.acl-long.125/)
  - Appendix (Table 7 text): BitFit is far more competitive on high-resource than on low-resource or unseen languages; its "lack of capacity is more problematic for language adaptation". — [ACL Anthology](https://aclanthology.org/2022.acl-long.125/)
  - Limitations: Table 2 has no full-FT baseline. No seed count is reported (not verified whether single-run). All methods share one LR.
  - Relevance: on African NER, task-only sparse or adapter fine-tuning is 15–17 F1 below the composed versions. The cross-lingual benefit is a language-adaptation effect.

- **BitFit.** Ben Zaken, Ravfogel, Goldberg. "BitFit: Simple Parameter-efficient Fine-tuning for Transformer-based Masked Language-models." ACL 2022 (short), pp. 1–9. Anthology 2022.acl-short.1. **[full text]** — [ACL Anthology](https://aclanthology.org/2022.acl-short.1/)
  - Claim: "with small-to-medium training data", BitFit is competitive with or better than full FT; for larger data it is competitive with other sparse methods. — [ACL Anthology](https://aclanthology.org/2022.acl-short.1/)
  - Token-level evidence (Section 4): PTB POS full FT 97.2/97.4/97.2 vs BitFit 97.2/97.4/97.1 (BERT-base/BERT-large/RoBERTa-base). — [ACL Anthology](https://aclanthology.org/2022.acl-short.1/)
  - Data-size evidence (Figure 2, BERT-base, SQuAD subsets): "BitFit dominates over Full-FT in the smaller-data regime, while the trend is reversed when more training data is available" (figure only, no table). — [ACL Anthology](https://aclanthology.org/2022.acl-short.1/)
  - Protocol (Appendix A.2): FT LRs {1e-5, 2e-5, 3e-5, 5e-5}; BitFit {1e-4, 4e-4, 7e-4, 1e-3}; 5 seeds (mean ± std). Separate per-method LR grids about 10× apart, like ours. — [ACL Anthology](https://aclanthology.org/2022.acl-short.1/)
  - Contrary evidence: in UniPELT (Q3), BitFit "generally performs the worst". In LT-SFT it is 17 F1 below LT-SFT on African NER transfer.

### Inferences
- Under fair protocols, the method papers support "LoRA ≈ FT at full data on English encoder classification". Our earlier full-data result (within 0.5 F1 / 0.3 acc) is consistent with that and adds a non-English, token-level data point.
- LoRA's only low-data result (GPT-3 MNLI-100) does not transfer to a 559M encoder doing token classification. The cross-lingual "PEFT wins" in MAD-X and LT-SFT apply to *composed language + task* modules, not to the standalone task-LoRA we train. For RQ1's cross-lingual arm, the closest prior analogue to our LoRA is the "task-adapter-only" (TA-only) rows. Those were worse than or equal to full FT (MAD-X Table 2: 29.8 vs 32.6).
- Two method papers (AdaLoRA Fig. 1; He et al. 2022, Q3) find FFN-targeted low-rank updates beat attention-targeted ones at equal budget. Our q,v-only LoRA is therefore the least expressive placement. If LoRA "falls short" anywhere, placement is a confound to rule out, e.g. with an all-linear-layers ablation at matched parameters.

### Gaps
- No method paper evaluates LoRA or AdaLoRA on in-language low-resource NER/POS, or on African languages.
- LT-SFT does not report seeds, and Table 2 has no full-FT baseline. A direct FT vs LT-SFT number on MasakhaNER from that paper is not available.
- LoRA's OpenReview ID and AdaLoRA's OpenReview ID were not verified here. arXiv IDs are given instead.

## Q2. He et al. (2021, ACL): exact findings on low-resource and zero-shot cross-lingual settings and how the gain changes with training-set size

### Takeaway
He et al. find that Houlsby adapters beat full FT mainly on small (<5k), domain-shifted classification datasets: about +1.9 points on low-resource TAE tasks, shrinking to +0.7 (1k) and +0.4 (5k) on GLUE with RoBERTa. The gain vanishes as data grows. In zero-shot cross-lingual transfer with XLM-R-large, adapters win by about 1–3.7 points even with full source data, and the XNLI gain does not grow as data shrinks. Two caveats: the headline numbers use per-task-tuned adapter sizes, and the learning-rate robustness test uses a grid that suits adapters.

### Cited Findings
- **Citation.** He, Liu, Ye, Tan, Ding, Cheng, Low, Bing, Si. "On the Effectiveness of Adapter-based Tuning for Pretrained Language Model Adaptation." ACL-IJCNLP 2021, pp. 2208–2222. Anthology 2021.acl-long.172. **[full text]** — [ACL Anthology](https://aclanthology.org/2021.acl-long.172/)
- **Setup.**
  - Adapter: Houlsby-style, two per layer; adapter, LayerNorm and head are trained.
  - Monolingual: RoBERTa-base on 8 TAE tasks (Gururangan et al. 2020), "low-resource" = <5k training examples. BERT-base/RoBERTa-base on GLUE subsampled to 1k and 5k, with a separate 1k dev set and the original dev used as test.
  - Cross-lingual: XLM-R-large on XTREME UD-POS (34 languages), WikiANN NER (40), XNLI (15), with English train/dev only.
  - LRs: TAE/GLUE FT 2e-5, adapters 1e-4. XTREME: both methods swept over {1e-5 … 5e-5}, adapter size swept over {64, 128, 256}.
  - Monolingual results are means over 5 seeds. The XTREME seed count is not stated.
  — [ACL Anthology](https://aclanthology.org/2021.acl-long.172/)
- **Representation drift (Section 2, Fig. 2).** RSA similarity to the base model is higher after adapter tuning than after FT at every layer, with most change in top layers. The authors read this as adapters "mitigating forgetting". — [ACL Anthology](https://aclanthology.org/2021.acl-long.172/)
- **TAE (Table 1, 5 seeds, mean ± std), reproduced FT\* vs adapter256.**
  - CHEMPROT (4,169 examples): 81.7 vs 82.9.
  - ACL-ARC (1,688): 65.0±3.6 vs 67.5±4.3.
  - SCIERC (3,219): 78.5 vs 80.8.
  - HYPERPARTISAN (515): 88.9±3.3 vs 90.4±4.2.
  - Average low-resource gain "1.9%".
  - High-resource tasks are essentially tied: RCT 87.0 vs 87.1; AGNEWS 93.7 vs 93.8; HELPFULNESS 69.1 vs 69.0; IMDB 95.2 vs 95.7.
  — [ACL Anthology](https://aclanthology.org/2021.acl-long.172/)
- **Training-size curve (Fig. 3, RCT and AGNEWS, 2k→full, 5 seeds).** "adapter-based tuning achieves better results when the training set is small while fine-tuning will gradually catch up". This is figure-only; no numbers are given. — [ACL Anthology](https://aclanthology.org/2021.acl-long.172/)
- **GLUE 1k/5k (Table 2, 5 seeds), average.**
  - 1k: BERT FT 69.9 vs adapter64 71.2 vs best-size adapter 72.4; RoBERTa FT 75.7 vs adapter64 76.0 vs best-size 76.4.
  - 5k: BERT 76.0 vs 76.6 / 76.7; RoBERTa 80.4 vs 80.7 / 80.8.
  - The text's "2.5% and 0.7%" 1k gains use the per-dataset optimal adapter size. With a fixed size 64 the gains are +1.3 (BERT) and +0.3 (RoBERTa). Section 3.3 gives RoBERTa gains of 0.7 (1k) and 0.4 (5k).
  — [ACL Anthology](https://aclanthology.org/2021.acl-long.172/)
- **Zero-shot cross-lingual (Table 3, XLM-R-large).**
  - Comparison: FT numbers reported by Hu et al. 2020 vs adapter256. Columns: All / Target (non-English) / Distant (non-Indo-European).
  - POS: 73.80 / 73.14 / 64.34 vs 75.82 / 75.20 / 68.05, i.e. +2.06 target, +3.71 distant.
  - NER: 65.40 / 64.87 / 58.21 vs 66.40 / 65.95 / 59.01, i.e. +1.08 / +0.80. Against their own reproduced FT (63.85 / 63.32 / 56.85) the NER gain is larger, about +2.6 / +2.2.
  - XNLI: +0.87 / +0.87.
  - The authors note these are high-resource tasks (20k, 20k, 400k training examples), yet "adapters achieve consistent performance gains even under high-resource settings on cross-lingual tasks". They attribute this to better retention of target-language knowledge from pretraining.
  — [ACL Anthology](https://aclanthology.org/2021.acl-long.172/)
- **Cross-lingual gain vs data size (Table 4, XNLI target accuracy).**
  - 5% of data: FT 75.09 vs adapter64 75.47 (+0.38).
  - 10%: 76.07 vs 76.94 (+0.87).
  - 20%: 77.64 vs 78.07 (+0.43).
  - Full data (Table 3): reproduced FT 78.64 vs adapter256 79.43 (+0.79).
  - So the cross-lingual gain is roughly flat (0.4–0.9) across data sizes rather than growing at low data. — [ACL Anthology](https://aclanthology.org/2021.acl-long.172/)
- **Adapter size (Table 5).** The optimal size depends on domain and data size. TAE-low prefers 256 (80.41 vs FT 78.52). XNLI-5% does not benefit from larger adapters. — [ACL Anthology](https://aclanthology.org/2021.acl-long.172/)
- **Learning-rate robustness (Fig. 4).**
  - Design: 20 seeds per LR over {2e-5, 4e-5, 6e-5, 8e-5, 1e-4} on CoLA/MNLI at 1k/5k.
  - FT "often collapses with learning rates larger than 4e-5" on RoBERTa; MNLI-5k FT with LR > 4e-5 is all zeros. Adapters are stable across the range.
  — [ACL Anthology](https://aclanthology.org/2021.acl-long.172/)
- **Overfitting (Fig. 5, Table 6, BERT-base).** Dev loss rises under FT but not adapters over 10k/60k steps. Mean (best) dev score across all evaluation steps: CoLA FT 54.27 (61.99) vs adapter 58.27 (62.07). Best scores are nearly equal; adapters are better on average along the trajectory. — [ACL Anthology](https://aclanthology.org/2021.acl-long.172/)
- **Limitations.**
  - Sentence-level classification only for the low-resource claims; no token-level low-data experiment.
  - Adapters (not LoRA).
  - The adapter advantage partly reflects per-task capacity selection; FT got one LR on TAE/GLUE.
  - The LR-robustness grid sits at FT's high end and adapters' low end, so FT collapse at 6e-5–1e-4 is expected.
  - No significance tests; XTREME seed counts are not reported.
  - UniPELT (Mao et al. 2022, Q3) could not reproduce consistent adapter > FT in low-resource GLUE with a fixed adapter size.

### Inferences
- He et al. predict that any PEFT advantage at 100/1,000 sentences should be small, a few points at most. They also suggest it depends on how far the target domain or language is from pretraining data. AfroXLMR-large was adapted (MAFT) to African languages, which reduces that distance, so He et al.'s mechanism predicts a smaller gain for us than for unadapted XLM-R.
- Their cross-lingual gains (1–3.7 points, largest for POS on distant languages) are the strongest prior reason to expect standard PEFT to help in our cross-lingual arm. But they are XTREME numbers with single-run or unreported seeds. At our observed 3–6 point rerun swings, a 1-point NER gain would not be detectable with 5 seeds.
- The "adapters are less LR-sensitive" result should not be cited as evidence about LoRA, or about a fair LR comparison. It comes from a shared grid, whereas our design gives each method its own grid.

### Gaps
- Exact Fig. 3 values (gain vs training size) are only in the figure, and per-language cross-lingual results (Appendix A.3) were not extracted.
- Whether the XTREME results are means over seeds is not stated in the paper.

## Q3. Evidence that PEFT is unstable or weaker with little data, needs careful tuning, or trails FT; LoRA learning-rate sensitivity; 2024–2026 systematic LoRA vs FT comparisons (multilingual/low-resource)

### Takeaway
The evidence is split by protocol. Under a strict train/dev/test split with 20 seeds (Chen et al. 2022), LoRA beats FT only on <1k-example tasks and significantly trails FT on medium (1k–10k) and high-resource tasks. With fixed, untuned LRs (UniPELT), LoRA fails outright on some tasks at 100–500 examples. LoRA's optimal LR is about 10× FT's, and LoRA is more LR-sensitive: Biderman et al. found no alternative LR within 90% of the best. Recent multilingual encoder evidence (NoDaLiDa 2025) shows LoRA r=8 trailing FT on NER by 0.7–2.7 F1. Comparisons where FT looks catastrophically bad usually involve under-tuned FT.

### Cited Findings
- **Chen et al. 2022.** Chen, Liu, Meng, Liang. "Revisiting Parameter-Efficient Tuning: Are We Really There Yet?" EMNLP 2022, pp. 2612–2626. Anthology 2022.emnlp-main.168. **[full text]** — [ACL Anthology](https://aclanthology.org/2022.emnlp-main.168/)
  - Setup: RoBERTa-base; Pfeiffer adapter, prefix tuning, LoRA (rank/α ∈ {8, 16}), BitFit vs FT on 12 GLUE/SuperGLUE tasks. Resource bands: low <1k (CB, COPA, WSC), medium 1k–10k (RTE, MRPC, WiC, STS-B, BoolQ), high >10k. Original train split 90/10 into train/dev; original dev used as test. 50 epochs with early stopping (patience 10). One LR grid {1e-6, 1e-5, 5e-5, 1e-4, 5e-4, 1e-3, 5e-3, 1e-2} for all methods. **20 seeds** for low/medium tasks, 10 for high. One-tailed t-tests (p<0.05). — [ACL Anthology](https://aclanthology.org/2022.emnlp-main.168/)
  - The "broken protocol" (Section 2, Table 1, RTE, 20 runs): early-stopping on the same set used for testing inflates PEFT. Prefix tuning gains about 10 points (57.55 → 66.19 with eval-loss stopping; 57.84 → 67.19 with accuracy stopping). LoRA goes 75.11 → 77.7 with accuracy stopping. Papers named as using that protocol include Lester et al. 2021, Vu et al. 2022, Liu et al. 2022 and Pfeiffer et al. 2021. — [ACL Anthology](https://aclanthology.org/2022.emnlp-main.168/)
  - Performance by resource band (Table 2):
    - Low-resource average: FT 62.72±4.58 vs LoRA 70.64±4.32 (significantly better), Adapter 68.95, BitFit 67.08.
    - Medium: FT 79.79±0.99 vs LoRA 77.88±2.02 (significantly worse). Example: LoRA on RTE 69.69±7.89 vs FT 73.77±3.17.
    - High: FT 91.34 vs LoRA 90.64 (significantly worse).
    - Table 3 summary for LoRA: ↗ low, ↘ medium, ↘ high.
    — [ACL Anthology](https://aclanthology.org/2022.emnlp-main.168/)
  - Instability (Section 3.3, Table 4, Fig. 4): seed spreads exceed 30 points between min and max on CB/COPA/WSC/RTE for all methods. On COPA, separate seeds for weight init vs data order each give large std: LoRA 63.60±7.93 (init), 64.60±8.56 (data order), 66.40±9.05 (global). — [ACL Anthology](https://aclanthology.org/2022.emnlp-main.168/)
  - Drivers of instability (Fig. 5, Fig. 6):
    - Fewer trainable parameters (LoRA rank 8 < 16 < 32) gives a more peaked, more stable distribution.
    - "Data size does not affect instability directly, but training steps do". With 1k vs 2k WiC samples, std curves overlap at equal step counts and fall as steps increase.
    — [ACL Anthology](https://aclanthology.org/2022.emnlp-main.168/)
  - Limitations (stated): standard deviation from 10–20 runs; simulated splits; four methods. English only.
  - Relevance: our "1,000 sentences" condition sits at the boundary where Chen et al. saw LoRA flip from better to worse than FT. Their 20-seed protocol and strict dev/test separation are the benchmark for a credible PEFT-vs-FT claim.
- **UniPELT.** Mao, Mathias, Hou, Almahairi, Ma, Han, Yih, Khabsa. "UniPELT: A Unified Framework for Parameter-Efficient Language Model Tuning." ACL 2022, pp. 6253–6264. Anthology 2022.acl-long.433. **[full text]** — [ACL Anthology](https://aclanthology.org/2022.acl-long.433/)
  - Setup: BERT-base on 8 GLUE tasks with K = 100/500/1,000 training samples, a separate 1,000-sample dev set, original dev used as test, 5 data seeds. LRs fixed from prior work, not tuned: FT 2e-5, adapter 1e-4, LoRA 5e-4 (r=8, α=2), BitFit 1e-4. 50 epochs with early stopping. — [ACL Anthology](https://aclanthology.org/2022.acl-long.433/)
  - Table 1, average over 8 tasks:
    - K=100: FT 60.02±1.84; LoRA 49.26±2.19; Adapter 58.24; BitFit 48.64.
    - K=500: FT 68.93; LoRA 65.86±4.18; Adapter 68.02.
    - K=1000: FT 71.93; LoRA 72.28; Adapter 70.95.
    — [ACL Anthology](https://aclanthology.org/2022.acl-long.433/)
  - LoRA "fails to learn effectively" on STS-B and QQP at K ∈ {100, 500}: QQP K=100 F1 0.09; STS-B K=100 49.35±21.87; STS-B K=500 65.05±26.31; QQP K=500 55.46±27.74. A footnote says tuning other hyperparameters such as LR "does not appear to alleviate the issue". Its placement is ambiguous between the prefix-tuning and LoRA paragraphs (not verified which). — [ACL Anthology](https://aclanthology.org/2022.acl-long.433/)
  - LoRA "is quite sensitive to the scaling factor" α, with no single best value across task/data settings (Fig. 3). Adapters did not consistently beat FT in low-resource settings, unlike He et al. 2021. The authors attribute the difference to He et al.'s per-task adapter-size tuning. — [ACL Anthology](https://aclanthology.org/2022.acl-long.433/)
  - Relevance: this is direct prior evidence that LoRA can trail FT by about 10 points at ~100 examples when LR and α are not tuned. It supports keeping per-method LR tuning in our 100-sentence condition, and suggests reporting α.
- **He, Zhou, Ma, Berg-Kirkpatrick, Neubig.** "Towards a Unified View of Parameter-Efficient Transfer Learning." ICLR 2022 (spotlight). arXiv:2110.04366. **[full text]** — [arXiv](https://arxiv.org/abs/2110.04366)
  - Section 4.2: existing PEFT methods are competitive on MNLI/SST-2 with <1% parameters, but "a large gap is still present if we add 5% parameters in XSum and en-ro", and the gap remains significant at >10%. — [arXiv](https://arxiv.org/abs/2110.04366)
  - Section 4.4: "any method with FFN modification outperforms all the methods with attention modification". Example: LoRA (ffn) beats LoRA (attn) by about 1 ROUGE-2 on XSum. Attention modification helps only at very small budgets (~0.1%). — [arXiv](https://arxiv.org/abs/2110.04366)
  - Relevance: harder or higher-capacity tasks expose PEFT capacity limits, and q/v-only LoRA is the weaker placement.
- **Biderman et al. 2024.** Biderman, Portes, Gonzalez Ortiz, Paul, Greengard, Jennings, King, Havens, Chiley, Frankle, Blakeney, Cunningham. "LoRA Learns Less and Forgets Less." TMLR, Aug 2024 (Featured Certification). arXiv:2405.09673. **[full text, HTML v2]** — [arXiv HTML](https://arxiv.org/html/2405.09673v2)
  - Setup: Llama-2-7B. Continued pretraining (CPT; StarCoder-Python and OpenWebMath, 20B tokens) and instruction fine-tuning (IFT; Magicoder-Evol-Instruct-110K, MetaMathQA). LoRA r ∈ {16, 64, 256} on all modules vs FT. Single runs per condition (no seed replication reported).
  - Gaps:
    - Code CPT HumanEval at 20B tokens: r=16 0.162, r=64 0.196, r=256 0.224 vs FT 0.263 (Table S1).
    - Math CPT GSM8K: r=256 0.202 vs FT 0.293 (Table S3).
    - Code IFT epoch 4: r=256 0.498 vs FT 0.470 (Table S5); FT peaks at 0.497 at epoch 8.
    - Math IFT epoch 4: r=256 0.625 vs FT 0.642 (Table S7).
    — [arXiv HTML](https://arxiv.org/html/2405.09673v2)
  - LR sensitivity (Section 4.7, Fig. S1): best LoRA LR 5e-4 (code) and 2e-4 (math) vs FT 5e-5 and 1e-5, "an order of magnitude" apart. For LoRA they "cannot find alternative learning rates that achieve at least 90%" of the best, whereas FT had 2–3 such alternatives. — [arXiv HTML](https://arxiv.org/html/2405.09673v2)
  - Recommendations: prefer LoRA for IFT over CPT; target all modules (attention-only underperforms MLP and all-module, Fig. 7); α = 2r; sweep LR in 1e-5–5e-4 and take the highest stable value. Spectral analysis: full-FT weight perturbations have rank "10–100×" typical LoRA ranks, rising with more data. — [arXiv HTML](https://arxiv.org/html/2405.09673v2)
  - Limitations: decoder LLM; generative code/math; single seeds; SVD analysis only for CPT. Also listed as an ICLR 2025 poster (search result only; not verified).
  - Relevance: the LoRA–FT gap grows with the amount of new knowledge to absorb, and LoRA's LR basin is narrow. A 3-point LoRA LR grid can miss the optimum.
- **Shuttleworth, Andreas, Torralba, Sharma.** "LoRA vs Full Fine-tuning: An Illusion of Equivalence." arXiv:2410.21228 (v3 Oct 2025; no venue listed). **[abstract only]** — [arXiv](https://arxiv.org/abs/2410.21228)
  - LoRA-trained weights acquire "intruder dimensions" (new high-ranking singular vectors) that full FT does not. These dimensions causally contribute to forgetting, and accumulate in continual learning, where LoRA performs worse. Equal test accuracy does not imply equivalent solutions. Models and tasks were not verified.
- **[2025] Thinking Machines Lab.** "LoRA Without Regret." Schulman et al., blog post, 29 Sep 2025. **Not peer-reviewed. [full text]** — [Thinking Machines](https://thinkingmachines.ai/blog/lora/)
  - Setup: Llama-3 and Qwen3 models; Tulu3, OpenThoughts3; RL on MATH/GSM8K.
  - LoRA "performs the same as full fine-tuning" on small-to-medium supervised datasets until capacity runs out. Attention-only LoRA "significantly underperforms" MLP-only, even at matched parameter count (attention-only r=256, 0.25B params, underperformed MLP-only r=128, 0.24B).
  - Optimal LoRA LR ≈ 10× FT (fitted multiplier 9.8 across 14 models), varying less than 2× between ranks 4 and 512.
  - LoRA is less tolerant of large batches.
  - Supervised results are measured in log-loss, not task metrics; no classification or token tasks.
- **[2026] Lee, Ko, Chen, Yeh.** "Learning Rate Matters: Vanilla LoRA May Suffice for LLM Fine-tuning." arXiv:2602.04998 (v2 May 2026; no venue listed). **[abstract only]** — [arXiv](https://arxiv.org/abs/2602.04998)
  - Nine LoRA variants vs vanilla LoRA with broad sweeps of LR, batch size, rank and duration. Each method prefers a different LR range. Once LR is tuned, all reach peak performance "within 1–2%" of each other. Rank effects are subtle. Single-configuration claims of improvement over LoRA "may not hold".
  - Relevance: AdaLoRA vs LoRA differences are likely within LR-tuning noise unless each gets its own LR grid, as in our design.
- **[2026] Chen, Villar, Hayou.** "Learning Rate Scaling across LoRA Ranks and Transfer to Full Finetuning." arXiv:2602.06204. **[abstract only]** — [arXiv](https://arxiv.org/abs/2602.06204)
  - Depending on initialization and the scaling factor, the optimal LoRA LR is either roughly rank-invariant or scales inversely with rank. A specific configuration allows LR transfer from LoRA to FT.
- **[2025] Oji and Kunz.** "How to Tune a Multilingual Encoder Model for Germanic Languages: A Study of PEFT, Full Fine-Tuning, and Language Adapters." NoDaLiDa/Baltic-HLT 2025, pp. 433–439. Anthology 2025.nodalida-1.47. **[full text]** — [ACL Anthology](https://aclanthology.org/2025.nodalida-1.47/)
  - Setup: mDeBERTa-v3-base (~278M); German, Swedish, Icelandic; QA, NER, ScaLA. Full FT vs LoRA (r=8, α=16, 296K params) vs Pfeiffer adapter (reduction 16, 896K), with and without language adapters. 5 epochs. LR searched 1e-4–9e-4 for PEFT (chose 3e-4) and 1e-5–9e-5 for FT (chose 2e-5). Mean ± std over five-fold cross-validation.
  - NER (Table 1, F1), FT vs LoRA:
    - Icelandic 92.35±0.31 vs 89.69±0.49 (−2.66).
    - Swedish 87.47±0.41 vs 85.16±0.32 (−2.31).
    - German 84.83±0.33 vs 84.12±0.31 (−0.71).
    - Pfeiffer adapters: 91.37 / 86.64 / 85.14.
    - The authors conclude "full fine-tuning is the best approach for NER tasks" and hypothesize that word-level tasks and lower-resource languages need more learning capacity.
  - ScaLA: LoRA trails FT by 5–6 points with higher variance (Icelandic 70.64±2.78 vs 76.17±1.32). QA: PEFT ≥ FT.
  - Language adapters give no consistent gain.
  - Limitations: only 5 epochs, which may under-train low-capacity LoRA; one LR per method; one LoRA rank.
  - Relevance to RQ1: this is the closest recent encoder analogue to our full-data NER arm, and it found a 0.7–2.7 F1 LoRA deficit. Our earlier "within 0.5 F1 once converged" result suggests the deficit there may partly reflect training length. Epoch budget should be reported.
- **Razuvayevskaya et al. 2024.** Razuvayevskaya, Wu, Leite, Heppell, Srba, Scarton, Bontcheva, Song. "Comparison between parameter-efficient techniques and full fine-tuning: A case study on multilingual news article classification." PLOS ONE 19(5): e0301738, 2024. arXiv:2308.07282. **[full text via PMC]** — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC11068208/)
  - Setup: XLM-R-large (~560M, same scale as AfroXLMR-large); LoRA on q,k,v (rank 8/8/2) and Pfeiffer adapters vs FT; SemEval-2023 Task 3 (genre, framing, persuasion), 9 languages including 3 unseen; LR and other hyperparameters tuned per method, scenario and sub-task; **3 seeds**.
  - Multilingual-joint results (Table 6):
    - Genre: FT 59.9±3.1 vs LoRA 57.9±6.3.
    - Framing: 56.7±6.1 vs 53.4±6.0.
    - Persuasion: LoRA 42.9±9.5 vs FT 41.8±8.6 (not significant).
  - Adapters beat FT in the English+translations zero-shot scenario. Differences shrink in English-only zero-shot. BitFit was dropped after an ablation because it never matched LoRA or adapters.
  - Tuned LRs were irregular (e.g. LoRA 7e-6 on genre; FT 3.4e-4 on persuasion), showing that per-method tuning can land far from "standard" ranges.
  - Relevance: on a 560M multilingual encoder, LoRA's std was about 2× FT's on one sub-task, and gaps of 2–3 points sat within one standard deviation with 3 seeds.
- **[2025] Snegha A, Sen, Pasi, Singhania, Jyothi.** "Zero-Shot Cross-Lingual Transfer using Prefix-Based Adaptation." MRL 2025, pp. 385–396. Anthology 2025.mrl-main.26; arXiv:2510.24619. **[full text]** — [ACL Anthology](https://aclanthology.org/2025.mrl-main.26/)
  - Setup: Llama-3.1-8B / Mistral-7B; English → 35+ languages; XNLI, XQuAD, Belebele, MGSM; LoRA r=4.
  - Prefix methods beat LoRA by "up to 4–6%".
  - Table 5 (XQuAD average F1): FT 37.74 vs LoRA 75.99 vs prefix 78.11. The authors note FT was run only on SQuAD and "we were unable to extensively tune hyperparameters". It is an under-tuned FT baseline.
  - Relevance: a cautionary example where FT looks catastrophic because of asymmetric tuning; decoder-only, so weakly transferable to our setup.

### Inferences
- For RQ1's low-data arm the literature points both ways, mostly according to protocol and tuning:
  - LoRA > FT at <1k examples: Chen et al. with per-method LR selection from a shared wide grid; GPT-3 MNLI-100 in Hu et al.
  - LoRA ≪ FT at 100–500 examples: UniPELT with fixed LRs.
  - A clean result at 100 and 1,000 sentences would therefore be informative, provided LR (and ideally α) is tuned per method on a dev set separate from test.
- At 100 sentences, 20 epochs gives very few optimizer steps (on the order of 100–150 at batch 16). Chen et al. and Mosbach et al. (Q5) both tie instability to too few steps, not to data size as such. Reporting steps and keeping a minimum step budget across data sizes would separate a "LoRA can't learn from 100 sentences" result from an "LoRA under-trained" result.
- Our LR grids (FT 1e-5–5e-5; LoRA 1e-4–1e-3) match the roughly 10× ratio reported by Biderman, Thinking Machines and BitFit. But they are coarse (3 points), and LoRA's narrow LR basin means the best LoRA LR may lie between grid points. If LoRA's best LR sits at a grid edge (1e-3) for some language or size, that is a flag for under-tuning.
- Recent multilingual encoder evidence (NoDaLiDa 2025; PLOS ONE 2024) supports a "small, task-dependent LoRA deficit on NER at full data". It is within 1–3 points and comparable to seed std, and NER is the task where FT tends to win.

### Gaps
- No 2024–2026 study found compares LoRA and FT on a multilingual encoder for token-level tasks across many typologically diverse low-resource languages with low-data subsamples. This appears to be an open gap.
- The Lee et al. 2026 and Chen/Villar/Hayou 2026 papers were read at abstract level only. Whether they include FT or encoder results is not verified.
- Search snippets claimed a multilingual-summarization study (arXiv:2311.08572, PaLM 2) found LoRA ≥ FT for zero-shot transfer. Not read; secondary only.

## Q4. PEFT for African languages: Masakhane benchmarks (MasakhaNER 2.0, MasakhaPOS, AfriSenti) and 2023–2026 LoRA studies

### Takeaway
Masakhane benchmark papers use full fine-tuning (fixed LR 5e-5, 5 runs) for in-language baselines. They use PEFT only for zero-shot cross-lingual transfer, via MAD-X and LT-SFT with target-language modules, where PEFT beats source-only FT by over 10 POS-accuracy points. That comparison confounds PEFT with target-language adaptation. I found no published LoRA-vs-FT comparison on MasakhaNER or MasakhaPOS. The one controlled 2026 African study is ASR: LoRA trailed FT by 1.2 WER and AdaLoRA by 0.4 WER.

### Cited Findings
- **MasakhaNER 2.0.** Adelani, Neubig, Ruder, Rijhwani, Beukman, Palen-Michel, Lignos, Alabi, Muhammad, Nabende, Dione, Bukula, Mabuya, Dossou, et al. "MasakhaNER 2.0: Africa-centric Transfer Learning for Named Entity Recognition." EMNLP 2022, pp. 4488–4508. Anthology 2022.emnlp-main.298. **[full text]** — [ACL Anthology](https://aclanthology.org/2022.emnlp-main.298/)
  - Baselines are full FT. AfroXLMR-large average F1 is 87.0±0.2 over 20 languages, "Average is over 5 runs" (Table 4).
  - Hyperparameters (Appendix J): max length 200, batch 16, gradient accumulation 2, **LR 5e-5, 50 epochs**, no per-model LR search reported.
  - A sample-efficiency appendix (Fig. 7) trains with 100 and 500 samples per language, FT only.
  - No PEFT experiments; MAD-X is only cited.
  - Relevance: the published FT reference point used one LR (5e-5), the top of our FT grid. Our per-method tuning is stricter than the benchmark's own baselines.
- **MasakhaPOS.** Dione, Adelani, Nabende, Alabi, Sindane, Buzaaba, Muhammad, et al. "MasakhaPOS: Part-of-Speech Tagging for Typologically Diverse African Languages." ACL 2023, pp. 10883–10900. Anthology 2023.acl-long.609. **[full text]** — [ACL Anthology](https://aclanthology.org/2023.acl-long.609/)
  - In-language baselines are full FT, 20 epochs, LR 5e-5. AfroXLMR-large averages 89.4 accuracy over 20 languages ("Average is over 5 runs", Table 2).
  - Cross-lingual (Section 7, Fig. 1): AfroXLMR-base; source languages from UD; average over 20 African targets; FT-Eval (source-only FT) vs LT-SFT vs MAD-X 2.0 (with target-language adapters/SFTs trained on 433KB–50.2MB of news text).
    - English source: FT-Eval 52.6, LT-SFT 63.4, MAD-X 66.0.
    - Multi-source eng+ron+wol: 56.7 / 66.8 / 68.8.
    - The authors: "MAD-X and LT-SFT gives significantly better results than FT-Eval, the performance difference is over 10% accuracy". Wolof (an African source) was best for LT-SFT. Language family and morphosyntactic match helps.
  - Adapter hyperparameters (Appendix D): task adapter LR 5e-5 (same as FT), reduction factor 4, 20 epochs. Language adapters 100 epochs / up to 100K steps.
  - Limitations: PEFT arms include target-language adaptation that FT-Eval lacks, and adapters reuse FT's LR. Cross-lingual experiments use AfroXLMR-base, not large ("We did not find XLM-R-large based adapters and SFTs online").
  - Relevance: this is the published cross-lingual reference for MasakhaPOS. It does not isolate task-only PEFT. Our LoRA cross-lingual arm (no language modules) is the missing control.
- **AfroXLMR / MAFT.** Alabi, Adelani, Mosbach, Klakow. "Adapting Pre-trained Language Models to African Languages via Multilingual Adaptive Fine-Tuning." COLING 2022. Anthology 2022.coling-1.382. **[full text]** — [ACL Anthology](https://aclanthology.org/2022.coling-1.382/)
  - Section 6, Table 8: zero-shot English (CoNLL-03) → MasakhaNER 1.0, 3 tags (PER/ORG/LOC), with MAD-X 2.0 and LT-SFT using news-domain language modules.
    - AfroXLMR-base: LT-SFT 78.8 avg F1; MAD-X 77.0.
    - XLM-R-base: 77.3 (LT-SFT) / 75.0 (MAD-X).
    - In-language fully supervised XLM-R-base: 81.2.
    - News-domain language modules beat Wikipedia ones (+4.2 MAD-X, +3.7 LT-SFT).
    - Task adapter LR 5e-5, reduction factor 8, 10 epochs.
  - Relevance: MAFT, the step that produced our backbone, and target-language PEFT stack. Composed PEFT zero-shot came within about 2.4 F1 of supervised XLM-R-base on 3-tag NER. That is a high ceiling for our cross-lingual arm, but it again needs language modules.
- **[2026] Imam, Bello, Umar, Belay, Abdulmumin, Yimam, Muhammad.** "Full Fine-Tuning vs. Parameter-Efficient Adaptation for Low-Resource African ASR: A Controlled Study with Whisper-Small." AfricaNLP 2026, pp. 197–203. Anthology 2026.africanlp-main.19. **[full text]** — [ACL Anthology](https://aclanthology.org/2026.africanlp-main.19/)
  - Setup: 10-hour NaijaVoices subset (~3.3h each for Hausa, Yorùbá, Igbo). PEFT at r=32, α=64. Macro WER (Table 1): FFT 22.1; DoRA 22.0; AdaLoRA 22.5; LoRA 23.3; IA3 25.4.
  - Only FFT and DoRA were replicated over 3 seeds (Table 2: 22.1±0.14 vs 22.0±0.13). LoRA and AdaLoRA are single runs.
  - Per-method LR was not stated in the extracted text (not verified). The 3-seed means in Table 2 exactly equal the Table 1 single-run values per language; readers should treat the replication reporting cautiously.
  - Relevance: this is the only controlled 2025–2026 African LoRA/AdaLoRA vs FT comparison found. Its ordering (LoRA < AdaLoRA < FT) and margins (0.4–1.2 WER) are small and mostly unreplicated.
- **[2026] Continual learning on AfriSenti with LoRA (r=4)/prefix tuning ("GE-PEFT", Machine Learning journal).** **[secondary: search snippet only; numbers not read]** — [Springer](https://link.springer.com/article/10.1007/s10994-026-07104-z)
- **[2026] Few-shot Hausa sentiment with LoRA on AfriBERTa vs FT XLM-R-base.** A preprint seen only in a search snippet; no numbers read. **[secondary]** — [ejournal.undip.ac.id](https://ejournal.undip.ac.id/index.php/jmasif/article/download/81053/30484)
- **AfriScience-MT [2026]: LoRA adapters (r=4/r=64) for LLM English↔African translation.** Model cards and appendix only, seen via search; no FT comparison verified. **[secondary]** — [arXiv](https://arxiv.org/pdf/2605.29741)

### Inferences
- The Masakhane literature has established that composed PEFT (language + task modules) beats source-only FT for zero-shot African NER/POS. It has not tested whether standard task-only LoRA does. Our cross-lingual arm can separate "PEFT-ness" (frozen backbone, low-rank update) from "target-language adaptation". That is a real gap, not a replication.
- Because AfroXLMR-large is already adapted to many African languages, the "unseen language" disadvantage that hurt task-only adapters in MAD-X may be smaller here. Prior work gives no direct test of this on AfroXLMR-large.
- Published Masakhane baselines use a single LR (5e-5) and 5 runs. Our per-method tuning plus 5 seeds is at least as rigorous as the benchmark's own reference numbers. Gaps under ~1 point should still not be framed as method differences given the 3–6 point rerun swings.

### Gaps
- No paper found reports LoRA or AdaLoRA on MasakhaNER 2.0 or MasakhaPOS (in-language or cross-lingual), with or without an FT comparison. Searches for AfriSenti and LoRA found no benchmark-paper PEFT results.
- No 2023–2026 African text-classification or MT LoRA-vs-FT study with verified numbers was found. The snippets above are unverified.
- MasakhaNER 2.0's 100/500-sample curves (Fig. 7) were not extracted numerically.

## Q5. Reliability of fine-tuning comparisons: seed variance, stability, statistical practice, and how many seeds PEFT papers use

### Takeaway
Seed-only variation can move BERT-scale fine-tuning results by several points, and by tens of points on small data. Weight init and data order contribute comparably, and much instability reflects too few optimisation steps rather than small data as such. Recommended practice is to report score distributions over many seeds and compare them with distribution-aware tests (e.g. Almost Stochastic Order), with tuning budgets reported. PEFT papers most often use 5 seeds; rigorous PEFT re-evaluations use 10–20.

### Cited Findings
- **Dodge et al. 2020.** Dodge, Ilharco, Schwartz, Farhadi, Hajishirzi, Smith. "Fine-Tuning Pretrained Language Models: Weight Initializations, Data Orders, and Early Stopping." arXiv:2002.06305 (preprint; no venue listed). **[full text, intro + abstract]** — [arXiv](https://arxiv.org/abs/2002.06305)
  - BERT on MRPC, RTE, CoLA, SST-2. Hundreds of runs per task vary only the seed; data for 2,100 trials released.
  - Seed-only search raised BERT from previously reported RTE 70.0/70.4 to 77.3 and CoLA 62.1/60.6 to 67.6 (Table 1), a "7% (absolute) improvement".
  - Weight initialization and data order "contribute comparably" to variance. Many small-data runs diverge partway through training. The authors give early-stopping heuristics for abandoning bad runs.
- **Mosbach et al. 2021.** Mosbach, Andriushchenko, Klakow. "On the Stability of Fine-tuning BERT: Misconceptions, Explanations, and Strong Baselines." ICLR 2021. arXiv:2006.04884. **[full text]** — [arXiv](https://arxiv.org/abs/2006.04884)
  - BERT/RoBERTa/ALBERT on RTE, MRPC, CoLA, 25 seeds.
  - Instability comes from optimisation difficulties (vanishing gradients early in training) plus generalisation differences late in training. Neither catastrophic forgetting nor small dataset size explains it.
  - 1k-sample experiment (Section 5, Fig. 3): training 3 epochs gives many failed runs. Training for the same number of iterations as on full data "almost completely recover[s] the original variance".
  - Guidelines for small datasets (Section 6): "Use small learning rates with bias correction" and "Increase the number of iterations considerably and train to (almost) zero training loss". Baseline recipe: Adam with bias correction, LR 2e-5, 20 epochs, linear warmup over the first 10% of steps then linear decay to zero. Variance reduction confirmed with Levene's test (p<0.001).
  - Relevance: supports our 20-epoch budget and the step-count point for the 100-sentence condition.
- **Reimers and Gurevych 2017.** "Reporting Score Distributions Makes a Difference: Performance Study of LSTM-networks for Sequence Tagging." EMNLP 2017, pp. 338–348. Anthology D17-1035. **[abstract only]** — [ACL Anthology](https://aclanthology.org/D17-1035/)
  - The seed alone can produce statistically significant differences between otherwise identical sequence taggers, about 1 F1 point for NER systems. Single scores are "insufficient to compare non-deterministic approaches". Report score distributions over many runs. Based on 50,000 LSTM networks.
- **Dror et al. 2018.** Dror, Baumer, Shlomov, Reichart. "The Hitchhiker's Guide to Testing Statistical Significance in Natural Language Processing." ACL 2018, pp. 1383–1392. Anthology P18-1128. **[abstract only]** — [ACL Anthology](https://aclanthology.org/P18-1128/)
  - Gives a protocol for choosing significance tests (parametric vs non-parametric, by metric and data properties). A survey of ACL/TACL 2017 papers finds significance testing often ignored or misused.
- **Dror et al. 2019.** Dror, Shlomov, Reichart. "Deep Dominance – How to Properly Compare Deep Neural Models." ACL 2019, pp. 2773–2785. Anthology P19-1266. **[abstract only]** — [ACL Anthology](https://aclanthology.org/P19-1266/)
  - Proposes an Almost Stochastic Dominance (ASO) test over score distributions across random runs, for comparing DNNs, with sequence-tagging experiments. Recommended when seeds give non-normal or high-variance distributions.
- **Dodge et al. 2019.** Dodge, Gururangan, Card, Schwartz, Smith. "Show Your Work: Improved Reporting of Experimental Results." EMNLP-IJCNLP 2019, pp. 2185–2194. Anthology D19-1224. **[abstract only]** — [ACL Anthology](https://aclanthology.org/D19-1224/)
  - Proposes "expected validation performance" as a function of tuning budget, and shows published model comparisons whose conclusions flip with more or less tuning. Relevant because FT and LoRA get equal-sized (3-point) LR grids in our design, but on different scales.
- **Bouthillier et al. 2021.** "Accounting for Variance in Machine Learning Benchmarks." arXiv:2103.03098 (the arXiv comment says "Submitted to MLSys2021"; publication there not verified). **[abstract only]** — [arXiv](https://arxiv.org/abs/2103.03098)
  - Data sampling, initialization and hyperparameter choice all "impact markedly" results. Randomizing more sources of variation per run gives a better estimator of method differences (claimed 51× cheaper than the ideal estimator).
- **PETuning-specific instability.** Chen et al. 2022 (Q3): >30-point min–max spreads on small tasks; separate init and data-order seeds each produce large std; fewer trainable parameters is more stable; more steps reduce std. UniPELT (Q3): LoRA std up to ±27 at K=500. Razuvayevskaya et al. 2024 (Q3): LoRA std ±6.3 vs FT ±3.1 on one task with 3 seeds. — [Chen et al.](https://aclanthology.org/2022.emnlp-main.168/); [UniPELT](https://aclanthology.org/2022.acl-long.433/); [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC11068208/)
- **Seed counts and reporting in the papers read here** (sources as cited above):

| Paper | Seeds/runs | Aggregate reported |
|---|---|---|
| LoRA (Hu et al. 2022) | 5 | median, best epoch on GLUE dev; FT rows copied from prior work |
| AdaLoRA (Zhang et al. 2023) | 5 | mean |
| BitFit (Ben Zaken et al. 2022) | 5 | mean ± std |
| He et al. 2021 | 5 (monolingual); 20 per LR for robustness | mean ± std; XTREME seed count not stated |
| MAD-X (Pfeiffer et al. 2020) | 5 (NER); 3 (QA/CCR) | — |
| LT-SFT (Ansell et al. 2022) | not stated | — |
| UniPELT (Mao et al. 2022) | 5 data seeds | mean ± std |
| Chen et al. 2022 | 20 (low/medium); 10 (high) | one-tailed t-tests |
| Mosbach et al. 2021 | 25 | Levene's test |
| Dodge et al. 2020 | hundreds per task | 2,100 trials released |
| MasakhaNER 2.0 / MasakhaPOS | 5 | average |
| Oji & Kunz 2025 | 5-fold CV | mean ± std |
| Razuvayevskaya et al. 2024 | 3 | mean ± std |
| Imam et al. 2026 | 3, for 2 of 5 methods | mean ± std |
| Biderman et al. 2024 | 1 per condition | — |

### Inferences
- Our 5 seeds match the modal PEFT practice, but the literature's own variance figures show 5 seeds cannot resolve the effect sizes at stake. The earlier LoRA–FT gap (≤0.5 F1) is far below the 3–6 point rerun swings, and the most rigorous PEFT re-evaluation used 20 seeds for <10k-example tasks. For the 100/1,000-sentence arms, either raise seeds (≥10–20, following Chen et al.) or report results as distributions with ASO, or a paired test over seeds × languages. Claims of LoRA "falling short" should be limited to gaps that exceed the measured noise floor.
- Chen et al. and Dodge et al. both show that init and data-order seeds contribute separately. For the low-data subsamples, the specific 100/1,000-sentence subset is a third source of variance (Bouthillier et al.). Varying the subsample along with the model seed avoids conclusions tied to one lucky subset.
- Protocol pitfalls to avoid, all documented above:
  - Early-stopping on the reported set (LoRA and AdaLoRA GLUE-dev reporting; Chen et al.'s "broken protocol").
  - Copying FT baselines from other papers instead of rerunning them (LoRA Table 2).
  - Unequal tuning effort, e.g. MRL 2025's untuned FT, or UniPELT's fixed LRs.
  - Confounding PEFT with language adaptation (MasakhaPOS, MAD-X).
  - Under-training (NoDaLiDa's 5 epochs).
  Our design (per-method dev-tuned LR, separate test, all methods rerun) avoids most of these. Remaining risks are the coarse 3-point LR grids and the small number of steps in the 100-sentence condition.

### Gaps
- Reimers & Gurevych, Dror et al. 2018/2019, Dodge et al. 2019 and Bouthillier et al. were read at abstract level. Their specific recommended thresholds (e.g. number of runs, ASO ε threshold) were not extracted here.
- No source gives a per-language seed-variance estimate for MasakhaNER 2.0 or MasakhaPOS (only the averaged ±0.2 std). Our own 3–6 point rerun swings are the only African-language noise-floor estimate in view.
