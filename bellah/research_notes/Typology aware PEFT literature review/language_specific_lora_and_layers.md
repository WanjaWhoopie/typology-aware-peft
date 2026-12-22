# Language-specific and family-grouped PEFT, LoRA rank/placement allocation, and layer specialization in multilingual encoders

Scope note. Coverage runs to December 2026. 2025-2026 work is tagged **[2025]** or **[2026]**. How each claim was checked:
- **FULL**: I read the full paper (PDF text or arXiv HTML) in this pass.
- **PARTIAL**: I read the abstract plus targeted sections.
- **ABSTRACT ONLY**: I saw only the abstract or a listing.
- **SECONDARY**: the claim comes from a search snippet, another paper's reference list, or a summary.

Venues come from the arXiv comment field, the PDF header, or the ACL Anthology unless marked "not verified". Where a table or figure is cited, the number was read from the extracted paper text.

Study context these notes are written against: AfroXLMR-large-76L (24 layers, XLM-R-large lineage). Methods are LoRA (r=8 on query and value), AdaLoRA and full fine-tuning, on MasakhaNER 2.0 and MasakhaPOS in 12 African languages. RQ2 asks whether the best LoRA configuration (layers, size) differs per language, and whether typology predicts it better than family. RQ3 asks whether a typology-chosen configuration beats LoRA, AdaLoRA and a shuffled-typology control. An earlier round found that all ranks scored about the same.

---

## Key question 1: Family-based PEFT (Faisal & Anastasopoulos 2022; Chronopoulou et al. 2023; FedLFC 2024) and what drives their gains

### Takeaway
Grouping PEFT modules by language family helps reliably in one setting: very-low-resource or unseen languages trained jointly with relatives, where related languages share adapter parameters. Two of the three papers ran a random or counterfactual grouping control.
- Faisal & Anastasopoulos: the random tree loses clearly on dependency parsing but nearly ties on POS.
- Chronopoulou et al.: random grouping is no better than one shared adapter.

The gains come from parameter sharing and cross-lingual transfer. A typology-chosen per-language configuration in RQ2/RQ3 is a hyperparameter choice, not a sharing scheme, so it does not inherit that mechanism.

### Cited Findings

#### Faisal & Anastasopoulos (2022) — FULL
- **Citation.** Fahim Faisal and Antonios Anastasopoulos. "Phylogeny-Inspired Adaptation of Multilingual Models to New Languages." Proceedings of AACL-IJCNLP 2022 (Main), pp. 434–452. Anthology ID 2022.aacl-main.34; DOI 10.18653/v1/2022.aacl-main.34; arXiv:2205.09634 — [ACL Anthology](https://aclanthology.org/2022.aacl-main.34); [arXiv](https://arxiv.org/abs/2205.09634)
- **Setup** — [arXiv](https://arxiv.org/abs/2205.09634)
  - Language adapters (AdapterHub, "standard adapter architectures") are stacked in a phylogenetic hierarchy: Family → Genus → Language ([FGL]), with a task adapter on top ([FGLT]). They are trained jointly with MLM on unlabelled text. Each batch holds a single language, and that language's batch updates the F, G and L adapters on its path.
  - Task adapters are trained on a high-resource source: English, or Estonian for Uralic. Evaluation is zero-shot cross-lingual transfer.
  - Models: mBERT for dependency parsing (UD v2.9, 31 languages) and POS. XLM-R for AmericasNLI (4 languages).
  - Families: Germanic, Uralic, Tupian, Uto-Aztecan.
  - Baselines: [T] (task adapter only) and [LT] (MAD-X-style language plus task adapter).
- **Main result (Table 2, averages over unseen languages)** — [arXiv](https://arxiv.org/abs/2205.09634)
  - DEP UAS, Germanic: [T] 52.5, [LT] 50.8, [FGLT] 60.1.
  - DEP UAS, Uralic: 36.9, 41.1, 50.5.
  - DEP UAS, Tupian: 24.1, 19.0, 23.8. No gain on mBERT.
  - POS F1, Germanic: 51.1, 57.9, 73.3.
  - POS F1, Uralic: 41.9, 47.5, 54.7.
  - POS F1, Tupian: 9.9, 13.2, 12.6.
  - NLI accuracy, Uto-Aztecan: 39.6, 41.3, 41.8. Tupian: 45.3, 44.4, 46.3.
  - [FGLT] improves in 10 of 12 task-family settings. The abstract reports more than 20% relative improvement over baselines.
- **Where the gain comes from (Table 4, Uralic DEP, matched adapter parameter count of 885,312)** — [arXiv](https://arxiv.org/abs/2205.09634)
  - Average UAS: [LT] 47.98, [LLLT] (three stacked language-specific adapters) 47.04, [FGLT] 51.98.
  - The authors conclude that depth alone helps only high-resource languages. For 7 of 8 unseen low-resource languages, [LLLT] is worse than [LT]. The sharing in [FGLT] gives "almost 5 UAS points higher on average" on unseen languages.
- **Random-tree control (Table 6)** — [arXiv](https://arxiv.org/abs/2205.09634)
  - A counterfactual, typologically diverse random hierarchy was tested on Faroese, Komi-Zyrian and Kaapor.
  - DEP average UAS: [T] 40.51, [LT] 41.07, phylogenetic [FGLT] 48.29, random-tree [FGLT] 39.59. The random tree is worse than both baselines.
  - POS average: [T] 36.50, [LT] 41.01, phylogenetic 45.91, random tree 45.43. On Kaapor the random tree is best (13.66 vs 7.10), though all scores there are very low.
  - The authors call the DEP result "to a large extent conclusive". For POS, the random-tree adapters "do indeed outperform the baselines".
- **Other findings.**
  - Adding an Indo-European root adapter ([RFGL]) hurt dependency parsing for almost all languages (Table 14). The authors' explanation is that IE groups are "too typologically different from each other". — [arXiv](https://arxiv.org/abs/2205.09634)
  - Upsampling low-resource languages lifted Uralic DEP average UAS from 53.27 to 58.26 (Table 5). — [arXiv](https://arxiv.org/abs/2205.09634)
- **Limitations (from the paper and my reading).**
  - The setting is zero-shot transfer with MLM-trained language adapters, not supervised in-language fine-tuning.
  - Tupian gave no gain on mBERT.
  - Only 3 languages were tested in the random-tree control.
  - I found no reported seeds or significance tests in the main tables.
- **Relevance.**
  - RQ3: this is the closest precedent for a shuffled-typology control. A structured grouping beat a counterfactual one on a syntactic task (DEP), but nearly tied on POS, the analogue of MasakhaPOS.
  - RQ2: the family effect works through sharing parameters among related languages, not through choosing different per-language configurations.

#### Chronopoulou, Stojanovski & Fraser (2023) — FULL (arXiv camera-ready)
- **Citation.** Alexandra Chronopoulou, Dario Stojanovski, Alexander Fraser. "Language-Family Adapters for Low-Resource Multilingual Neural Machine Translation." LoResMT 2023 (workshop at EACL 2023), arXiv:2209.15236 — [arXiv](https://arxiv.org/abs/2209.15236)
  - Page range 59–72 is SECONDARY, from FedLFC's reference list ([FedLFC](https://aclanthology.org/2024.findings-naacl.98)).
  - The Anthology ID was not verified.
- **Setup** — [arXiv](https://arxiv.org/abs/2209.15236)
  - Model: mBART-50 (680M) kept frozen. Bottleneck adapters (dimension 512) trained on parallel data, en→xx.
  - Data: 17 languages on TED, 16 on OPUS-100. Three groups: Balto-Slavic, Austronesian, Indo-Iranian, with families taken from WALS.
  - Baselines: LANG-AGNOSTIC (one adapter for all languages) and LANG-PAIR (one adapter per pair).
- **Results** — [arXiv](https://arxiv.org/abs/2209.15236)
  - OPUS-100 average BLEU (Table 2): lang-pair 20.3, lang-agnostic 18.6, lang-family 21.3. That is +1.0 over pair and +2.7 over agnostic.
  - TED average BLEU: 20.3, 19.2, 20.7 (+0.4 / +1.5).
  - Parameters (Table 3): agnostic 27M, family 81M, pair 432M.
  - By group: family ≈ lang-pair on Balto-Slavic (<0.5 BLEU apart), but more than +2 BLEU over both baselines on Austronesian and Indo-Iranian (§6.1, Fig. 2).
- **Grouping control (Table 5, OPUS-100 average BLEU)** — [arXiv](https://arxiv.org/abs/2209.15236)
  - Linguistic family 21.3; data-driven GMM clusters of XLM-R-base sentence embeddings 19.4; random groups 18.4.
  - Random groups score below even the single shared adapter (18.6).
  - GMM failed partly because it put Belarusian with Indo-Iranian languages, which the authors attribute to domain mismatch.
- **Limitations.** MT only, en→xx only, one model. No seeds reported for the grouping ablation (my reading). — [arXiv](https://arxiv.org/abs/2209.15236)
- **Relevance.**
  - RQ3: a second precedent showing linguistically informed grouping beats random grouping.
  - Also a caution: data-driven similarity from an XLM-R encoder grouped languages worse than genealogical family.

#### FedLFC — Guo et al. (2024) — FULL
- **Citation.** Zhihan Guo, Yifei Zhang, Zhuo Zhang, Zenglin Xu, Irwin King. "FedLFC: Towards Efficient Federated Multilingual Modeling with LoRA-based Language Family Clustering." Findings of NAACL 2024, pp. 1519–1528. Anthology 2024.findings-naacl.98; DOI 10.18653/v1/2024.findings-naacl.98 — [ACL Anthology](https://aclanthology.org/2024.findings-naacl.98)
- **Setup** — [ACL Anthology](https://aclanthology.org/2024.findings-naacl.98)
  - Each language is one federated client. LoRA updates are averaged with FedAvg within language-family clusters instead of across all clients (Eq. 4). One LoRA is kept per family and used at inference.
  - Models:
    - Language modelling: distilbert-base-multilingual-cased ("mBERT").
    - MT: M2M100-418M.
    - Text classification: XLM-R base.
  - LoRA: r=64, alpha 32, dropout 0.1 (Appendix A.2). Target modules are not stated.
  - Families (Fig. 3): Germanic (en, de); Italic (es, fr, pt); Balto-Slavic (ru, pl, cs, lt); Sino-Tibetan (zh); Uralic (fi); Afro-Asiatic (ar); Japonic (ja).
- **Results** — [ACL Anthology](https://aclanthology.org/2024.findings-naacl.98)
  - Europarl LM perplexity, average (Table 1): FedAvg+LoRA 8.9 → FedLFC 7.1. UN corpus: 7.5 → 6.4.
  - MT BLEU, UN average (Table 2): 29.5 → 32.9. MTNT: 33.2 → 33.8.
  - Text classification accuracy, average (Table 3): 87.3 → 88.7.
  - The largest perplexity drops were Ar (8.1→6.1), Cs (8.8→6.1), Lt (11.3→6.3) and Fi (9.3→6.4). The authors read this as family clustering helping lower-resource languages most.
- **Limitations (stated).**
  - Only BERT, M2M100 and XLM-R were tested.
  - Equal data per language.
  - Only family clustering was tried: "there are other kinds of clustering strategy, such as gradients clustering, random clustering … we only choose language family clustering". So there is **no random-cluster control**.
- **My observation.** Fi (Uralic) and Ar (Afro-Asiatic) are singleton clusters (Fig. 3). Their large gains therefore come from isolation (effectively a language-specific LoRA), not from family sharing. FedLFC does not separate "family sharing" from "not sharing with unrelated languages". — [ACL Anthology](https://aclanthology.org/2024.findings-naacl.98)
- **Relevance.** RQ3: an example of why a shuffled or random grouping control is needed. Without one, family and isolation effects are confounded.

#### Related family or tree methods (lower confidence)
- **FedHLT** (Guo et al., "Efficient federated low-rank adaption with hierarchical language tree for multilingual modeling", WWW '24) extends the idea to a hierarchical language tree. SECONDARY: seen only in FedLFC's reference list. — [FedLFC refs](https://aclanthology.org/2024.findings-naacl.98)

### Inferences
- In all three papers, the family benefit comes from sharing parameters across related languages under joint training: MLM adapters, multilingual MT, or federated averaging. The benefit is largest for unseen or very-low-resource languages. RQ2/RQ3 as described fine-tune each language separately on its own labelled data. A typology-chosen configuration there changes per-language hyperparameters but shares no parameters, so the mechanism behind the prior gains is absent. This is a substantive difference to state explicitly when positioning the study.
- Precedent supports a structured-vs-random grouping control. But the one task-matched data point, Faisal's POS random tree (45.43 vs 45.91), suggests POS may not discriminate between structured and random groupings. A null on MasakhaPOS would be consistent with prior work.
- Two signs suggest "family" is too coarse:
  - Faisal: an IE root adapter hurts because the groups under it are typologically diverse.
  - Chronopoulou: family gains were concentrated in the families furthest from English.

  Both are indirect motivation for testing typology against family (RQ2). Neither study tests typological features directly.

### Gaps
- None of the three papers covers African languages, NER, or in-language supervised fine-tuning of an Africa-adapted encoder.
- No family-PEFT paper found reports multi-seed significance for the family-vs-random contrast.
- Chronopoulou's Anthology ID and page range were not verified directly. The page range comes from FedLFC's reference list.
- Typology-conditioned adapter generation (UDapter, MAD-G, Hyper-X) is the closest prior work for RQ3's "typology-chosen" idea. It was not examined in this strand and should be covered and verified elsewhere.

---

## Key question 2: Language-specific LoRA (LSLo; FedLing; MoLGE; mixture-of-LoRA-experts grouping languages; X-LoRA) — what sets each language's subspace size, and any layer-level findings

### Takeaway
The strongest direct evidence (LSLo, EMNLP 2024) finds that a language's subspace size tracks its **resource level**: high- and medium-resource languages need rank 2 with 90% pruning, very-low-resource languages need rank 8–64. Family relatedness to a high-resource language matters secondarily.

The layer and module pattern is similar across languages. In LSLo, the FFN matrices (fc1/fc2) of the top encoder layers dominate for all 12 languages, Wolof included. FedP2EFT **[2025; AAAI-26]**, which includes MasakhaNEWS African languages, independently finds **language-agnostic LoRA rank structures**: only the scales differ.

Mixture-of-experts work that groups languages puts language-specific capacity in the **upper (and sometimes lower) layers**, again as a shared design rule rather than one that varies per language.

### Cited Findings

#### LSLo — Cao et al. (2024) — FULL
- **Citation.** Zhe Cao, Zhi Qu, Hidetaka Kamigaito, Taro Watanabe. "Exploring Intrinsic Language-specific Subspaces in Fine-tuning Multilingual Neural Machine Translation." EMNLP 2024 (Main), pp. 21142–21157. Anthology 2024.emnlp-main.1177; arXiv:2409.05224 — [ACL Anthology](https://aclanthology.org/2024.emnlp-main.1177); [arXiv](https://arxiv.org/abs/2409.05224)
- **Setup** — [arXiv](https://arxiv.org/abs/2409.05224)
  - Model: M2M-124 615M, fine-tuned many-to-many on the FLORES-101 dev set (997 sentences per language). Evaluated on devtest with spBLEU.
  - lang12 has four languages per resource tier:
    - High: en, fr, it, de.
    - Medium: nl, zh, ja, ko.
    - Very-low: oc, or, sd, **wo** (Wolof).
  - LSLo means one LoRA per language with hard routing, plus:
    - "Weight Learning" to choose source- vs target-indexing per layer.
    - Layer-wise cross-language pruning to estimate each language's subspace demand (Eq. 6).
    - A Gradual Pruning Schedule (GPS).
- **What sets subspace size (§6.2, Fig. 2).** "The intrinsic subspace for each language is highly correlated with the resource type." Very-low-resource languages need more parameters. — [arXiv](https://arxiv.org/abs/2409.05224)
  - Exceptions: Dutch needs less because of its large bitext (82.4M). Occitan needs less despite only 5.11K bitext, because it shares the Romance family with fr and it — "similar languages can benefit more from cross-language learning".
  - The authors say they "observed similar tendencies in all layers" (Appendix C).
- **Rank sweep (Table 1, lang12; uniform rank for all languages)** — [arXiv](https://arxiv.org/abs/2409.05224)

  | Rank (all languages) | AVG spBLEU | H2H | V2V |
  |---|---|---|---|
  | 4 | 15.03 | 30.15 | 5.66 |
  | 8 | 14.86 | 28.49 | 6.94 |
  | 16 | 14.55 | 25.90 | 8.46 |
  | 64 | 13.40 | 21.91 | 9.96 |
  | Full fine-tuning (reference) | 15.43 | — | — |

  - A uniform rank trades high-resource against low-resource quality.
- **Per-tier ranks (Table 1)** — [arXiv](https://arxiv.org/abs/2409.05224)
  - 2;2;8 + WL + GPS(0.9): 16.73 at 15.3M parameters, +1.3 over full fine-tuning. H2H goes from −2.47 to +1.37 relative to full fine-tuning.
  - 2;2;64 + GPS(0.9): 17.70.
  - lang30 (Table 2): 2;2;8;8 + WL + GPS(0.9) scores 13.86 vs 11.61 for full fine-tuning (+2.25) at 46M parameters.
- **Layer and module findings** — [arXiv](https://arxiv.org/abs/2409.05224)
  - Weight Learning (Fig. 1): the first 9 encoder layers prefer source-indexing and the last 3 prefer target-indexing.
  - §7.3 (Fig. 4, Appendix D Fig. 6): "a clear trend across all 12 languages: fc1 and fc2 play a more important role", especially "in the top layers of the encoder".
  - LSLo on fc1/fc2 only beat LSLo on all modules and LSLo on attention only at a similar budget (Table 4).
  - §7.2: high-resource degradation under full fine-tuning is due to over-fitting (H2H peaks after epoch 1), not only to interference.
- **Limitations (stated).** Resource tiers are a "relatively coarse classification". One model. MT only.
- **Relevance to RQ2.** This is the most direct prior test of "does each language need a different LoRA size". The answer was yes in multilingual MT, explained by resource level. Placement (FFN, top encoder layers) was common to all languages, Wolof included.

#### FedP2EFT — Lee et al. (2025; AAAI-26) — FULL (main text) **[2025]**
- **Citation.** Royson Lee, Minyoung Kim, Fady Rezk, Rui Li, Stylianos I. Venieris, Timothy Hospedales. "FedP2EFT: Federated Learning to Personalize PEFT for Multilingual LLMs." AAAI-26 (40th AAAI Conference on Artificial Intelligence), per the arXiv comment. arXiv:2502.04387 — [arXiv](https://arxiv.org/abs/2502.04387)
- **Setup** — [arXiv](https://arxiv.org/abs/2502.04387)
  - A federated "personalization strategy generator" (an MLP over client metadata: layer-wise feature means and SDs) predicts per-layer LoRA rank masks λ via Bayesian sparse rank selection. It decides which layers get LoRA and at what rank.
  - Tasks and models:
    - XNLI and MasakhaNEWS with mBERT.
    - Fed-Aya with Llama-3.2-3B, plus Llama-3.1-8B in the appendix.
- **Results** — [arXiv](https://arxiv.org/abs/2502.04387)
  - FedP2EFT beats LoRA, AdaLoRA, BayesTune-LoRA and FedL2P on most languages.
  - MasakhaNEWS, r=2, seen clients (Table 1). Each cell is LoRA → AdaLoRA → FedP2EFT accuracy:

    | Language | LoRA | AdaLoRA | FedP2EFT |
    |---|---|---|---|
    | xho | 69.1 | 69.6 | 76.3 |
    | yor | 79.2 | 78.9 | 82.1 |
    | sna | 78.8 | 78.8 | 81.3 |
    | lug | 67.6 | 67.6 | 69.1 |
    | swa | 79.0 | 78.6 | 84.7 |
    | hau | 75.8 | 75.0 | 79.7 |

  - Non-federated rank selection (AdaLoRA, BT-LoRA) "tend[s] to overfit and/or struggle to learn an optimal rank structure given the limited number of samples in each client".
- **Key finding for RQ2 (§4.7).** "FedP2EFT learns language-agnostic rank structures … depending on the task and the base model, the rank structure of λ is fixed across languages." — [arXiv](https://arxiv.org/abs/2502.04387)
  - At r=2 it allocates rank to dense (FFN) layers rather than attention. At r=16 it allocates more to query or value, depending on the setup.
  - Only rank-wise scales differ. Their cross-language distances partly follow relatedness (ur–ar; tir–amh, Appendix Fig. 15). But unrelated zh and vi also sit close to Indo-European languages (Fig. 4).
- **Limitations (stated).** Weak zero-shot transfer to languages without similar languages in the seen pool (e.g., Russian). Dependence on each client's predominant language.
- **Relevance.**
  - RQ2: the strongest recent evidence that the best *placement* is language-invariant, including for Bantu languages (xho, sna, lug, swa) and Yoruba and Hausa.
  - RQ3: AdaLoRA ≈ LoRA in low-data per-language settings, which is a realistic expectation for the AdaLoRA baseline.

#### FedLing — Luo et al. (2026) — ABSTRACT ONLY / SECONDARY **[2026]**
- **Citation.** Xiaorui Luo, Hongbo Yin, Ziyu Chen, Yin Zhang. "FedLing: Linguistic-Structure-Aware Federated Learning for Fair Multilingual LLM Adaptation." Findings of EMNLP 2026. Anthology 2026.findings-emnlp.440 — [ACL Anthology](https://aclanthology.org/2026.findings-emnlp.440/)
  - The title, authors, venue and ID were confirmed on the Anthology author page — [author page](https://aclanthology.org/people/xiaorui-luo/)
- **Method (abstract via search snippet; SECONDARY)** — [ACL Anthology](https://aclanthology.org/2026.findings-emnlp.440/)
  - Typology-conditioned spectral routing of client LoRA updates into "linguistically transferable consensus subspaces" and "language-specific divergence subspaces".
  - A continuous "typological isolation score" protects languages without close federation neighbours.
  - A fairness proxy reallocates upload bandwidth.
- **Reported results (abstract, SECONDARY).** Across 40 languages: +7.9 average ROUGE-L and +11.6 ROUGE-L on low-resource languages over FedAvg, 52% variance reduction, 35% upload savings. — [ACL Anthology](https://aclanthology.org/2026.findings-emnlp.440/)
- **Not verified.** Full text was not read. Unknown: which typology features are used, whether a shuffled-typology or family-only ablation exists, the base LLM, and which languages are included.
- **Relevance.** Concurrent work that uses typology to condition LoRA updates. It is the closest published analogue to RQ3's "typology-chosen configuration", but it operates in federated aggregation rather than per-language configuration choice. Its ablations must be checked before claiming novelty.

#### Language-grouped mixture-of-experts and mixture-of-LoRA work
- **MoLGE — Lee, Chung, Choi & Kang (2026) [2026] — ABSTRACT ONLY**
  - **Citation.** Sangmin Lee, Woojin Chung, Woongjib Choi, Hong-Goo Kang. "MoLGE: Mixture of Language Group Experts for Efficient Scaling of Massively Multilingual Speech Recognition." arXiv:2607.24030; "Accepted to COLM 2026" (arXiv comment) — [arXiv](https://arxiv.org/abs/2607.24030)
  - This is **speech recognition** on self-supervised speech models, **not text**.
  - It assigns expert modules to clusters of similar languages, grouped by "linguistic and data-driven criteria", with hierarchical LoRA over acoustic and linguistic components. Evaluated on 495 languages.
  - A search-engine summary (SECONDARY) says shared LoRA sits in lower layers and Mixture-of-LoRA-Experts only in upper layers, "where language-dependent representations sit". I did not verify this on the abstract page. — [search result / arXiv](https://arxiv.org/pdf/2607.24030)
  - No numbers verified.
- **Mixture of Language Family Experts — Zheng et al. (ICLR 2025) [2025] — PARTIAL**
  - **Citation.** Guorui Zheng, Xidong Wang, Juhao Liang, Nuo Chen, Yuping Zheng, Benyou Wang. "Efficiently Democratizing Medical LLMs for 50 Languages via a Mixture of Language Family Experts." ICLR 2025 (PDF header). arXiv:2410.10626 — [arXiv](https://arxiv.org/abs/2410.10626)
  - Routing analysis shows a **"Spread Out in the End"** pattern: "earlier layers concentrate cross-lingual information flow, the later layers exhibit language-specific divergence".
  - This led to Post-MoE, with sparse routing only in later layers. "The architecture with MoE extended in the last two layers achieves the best performance" (Fig. 4).
  - To reach 50 languages they use **language-family experts** instead of per-language experts.
- **LayerMoE — Zhang et al. (ACL 2025) [2025] — ABSTRACT ONLY**
  - **Citation.** Xue Zhang, Yunlong Liang, Fandong Meng, Songming Zhang, Yufeng Chen, Jinan Xu. "Less, but Better: Efficient Multilingual Expansion for LLMs via Layer-wise Mixture-of-Experts." ACL 2025 (Main), per the arXiv comment. arXiv:2505.22582 — [arXiv](https://arxiv.org/abs/2505.22582)
  - Layers differ in cross-language representation similarity. They allocate new-language experts per layer as "the higher similarity, the fewer experts".
  - Reports outperforming the previous state of the art "with 60% fewer experts". A capacity-allocation signal that is per layer, not per language family.
- **MoE-LPR — Zhou et al. (2024) — ABSTRACT ONLY**
  - **Citation.** Hao Zhou, Zhijun Wang, Shujian Huang, Xin Huang, Xue Han, Junlan Feng. "MoE-LPR: Multilingual Extension of Large Language Models through Mixture-of-Experts with Language Priors Routing." arXiv:2408.11396. Venue not verified — [arXiv](https://arxiv.org/abs/2408.11396)
  - Upcycles to MoE with frozen original parameters, then uses language-prior routing with under 1% replay. A language-specific routing precedent, but not family- or typology-based.
- **X-LoRA — Buehler & Buehler (2024) — ABSTRACT ONLY**
  - **Citation.** Eric L. Buehler, Markus J. Buehler. "X-LoRA: Mixture of Low-Rank Adapter Experts, a Flexible Framework for Large Language Models with Applications in Protein Mechanics and Molecular Design." arXiv:2402.07148. Venue not verified — [arXiv](https://arxiv.org/abs/2402.07148)
  - Not multilingual: a domain-expert LoRA mixture. Cite only as a generic mixture-of-LoRA reference.

#### Language-specific layers in MT — Pires et al. (ACL 2023) — FULL (key sections)
- **Citation.** Telmo Pessoa Pires, Robin M. Schmidt, Yi-Hsiu Liao, Stephan Peitz. "Learning Language-Specific Layers for Multilingual Machine Translation." ACL 2023 (arXiv comment). arXiv:2305.02665 — [arXiv](https://arxiv.org/abs/2305.02665)
- **Findings** — [arXiv](https://arxiv.org/abs/2305.02665)
  - Neural-architecture-search-style mixing weights over shared, source and target sub-layers in a 16-layer encoder converge to:
    - source-specific weights near the bottom,
    - target-specific weights near the top,
    - shared layers in between (Fig. 3, averaged over 3 runs).
  - Best found architecture: layers 3–4 source-indexed and layers 13–15 target-indexed (Fig. 2).
  - Gains: +1.3 chrF (+1.5 spBLEU) with a separate decoder; +1.9 chrF (+2.2 spBLEU) with a shared decoder.
  - The language set includes European languages, CJK and Swahili (footnote 8).
- **Relevance.** RQ2: one learned placement pattern worked for all languages. Capacity was split by *role* (source vs target) and *depth*, not by language type.

### Inferences
- Across LSLo, FedP2EFT, Pires et al. and the MoE papers, the evidence points one way:
  - *Where* language-specific capacity helps (FFN; bottom and top layers in encoder-decoders; upper layers in decoders) is largely **shared across languages**.
  - *How much* capacity a language needs varies, mainly with **resource level and pretraining coverage**.

  For RQ2 on AfroXLMR-large-76L, this predicts small between-language differences in the best configuration. Where differences appear, data size and pretraining coverage are a strong competing explanation to typology. A resource covariate (AfroXLMR pretraining tokens per language; MasakhaNER/POS train size) should be included as a third predictor alongside typology and family.
- LSLo's Occitan case shows family can shrink the needed subspace when a close relative is high-resource. Among the 12 study languages, such relatives exist mainly inside Bantu (Kiswahili and the Nguni pair isiZulu/isiXhosa). Yoruba, Hausa, Wolof and Twi have no close high-resource relative in the set.
- The current configuration (q,v only) departs from three findings that favour FFN placement: LSLo §7.3, FedP2EFT r=2 allocation, and AdaLoRA Fig. 1 (Key question 3). The RQ2 search space should include FFN (and possibly output) matrices, not just which layers carry q/v LoRA.
- FedLing is the closest concurrent "typology-conditioned LoRA" work. Its novelty boundary relative to RQ3 can only be judged once its ablations are read.

### Gaps
- The FedLing full text was not read: method details, typology features, controls and languages are unknown.
- MoLGE's layer placement claim is SECONDARY. No numbers were verified, and it is a speech paper.
- No language-specific-LoRA study was found that uses African languages for NER or POS with an encoder, or that tests typology rather than resource level as the predictor of subspace size.
- LSLo's per-layer, per-language demand maps (Appendix C/D) exist only as figures. "Similar tendencies in all layers" is the authors' summary.

---

## Key question 3: Rank and placement allocation (AdaLoRA; LoRA; AdapterDrop; LoRA-drop; layer-selection studies) — and does the best placement differ by task or language?

### Takeaway
Rank barely matters in most reports:
- LoRA: r=1 ≈ r=64 on GPT-3.
- AdaLoRA's own LoRA baselines: r=2 ≈ r=8 on GLUE.
- "Which LoRA?" 2026: non-monotonic rank effects.

Placement matters more, and consistently favours **FFN matrices and upper layers** for task adaptation. AdaLoRA's learned rank goes to FFN and top layers, "consistent across budget levels, tasks and models".

For multilingual adaptation, several 2024–2026 studies favour the **outermost (bottom and top) layers**.

Placement *does* differ by task in LoRA-drop and surgical fine-tuning. It largely does *not* differ by language in FedP2EFT, LSLo and "Which LoRA?". Random layer selection is often close to importance-based selection, within about 1 point (LoRA-drop).

### Cited Findings

#### LoRA — Hu et al. (2021/2022) — FULL (§7)
- **Citation.** Edward Hu, Yelong Shen, Phillip Wallis, Zeyuan Allen-Zhu, Yuanzhi Li, Shean Wang, Lu Wang, Weizhu Chen. "LoRA: Low-Rank Adaptation of Large Language Models." arXiv:2106.09685. ICLR 2022 (venue from general knowledge; not re-verified this pass) — [arXiv](https://arxiv.org/abs/2106.09685)
- **Which matrices (Table 5; GPT-3 175B, 18M parameter budget; WikiSQL / MNLI accuracy)** — [arXiv](https://arxiv.org/abs/2106.09685)

  | Matrices adapted | Rank | WikiSQL | MNLI |
  |---|---|---|---|
  | Wq | 8 | 70.4 | 91.0 |
  | Wk | 8 | 70.0 | 90.8 |
  | Wv | 8 | 73.0 | 91.0 |
  | Wo | 8 | 73.2 | 91.3 |
  | Wq, Wv | 4 | 73.7 | 91.3 |
  | Wq, Wk, Wv, Wo | 2 | 73.7 | 91.7 |

- **Which rank (Table 6, Wq+Wv)** — [arXiv](https://arxiv.org/abs/2106.09685)
  - WikiSQL: r=1 73.4, r=2 73.3, r=4 73.7, r=8 73.8, r=64 73.5.
  - MNLI: 91.3, 91.4, 91.3, 91.6, 91.4.
  - The authors: "a rank as small as one suffices".
- **Caveat (footnote 6).** "if the downstream task were in a different language than the one used for pre-training, retraining the entire model … could certainly outperform LoRA with a small r." — [arXiv](https://arxiv.org/abs/2106.09685)
- **Relevance.** Explains the study's flat rank results. The footnote is the paper's own caveat for language shift, but AfroXLMR has already been adapted to these languages, which weakens the caveat here.

#### AdaLoRA — Zhang et al. (ICLR 2023) — FULL (key sections)
- **Citation.** Qingru Zhang, Minshuo Chen, Alexander Bukharin, Nikos Karampatziakis, Pengcheng He, Yu Cheng, Weizhu Chen, Tuo Zhao. "AdaLoRA: Adaptive Budget Allocation for Parameter-Efficient Fine-Tuning." ICLR 2023. arXiv:2303.10512 — [arXiv](https://arxiv.org/abs/2303.10512)
- **What it allocates.** SVD-parameterised increments P Λ Q. Singular values are pruned by a sensitivity-based importance score, so rank is redistributed across weight matrices and layers under a global budget. — [arXiv](https://arxiv.org/abs/2303.10512)
- **Motivating study (Fig. 1; DeBERTaV3-base, 0.28M budget, MNLI-m)** — [arXiv](https://arxiv.org/abs/2303.10512)
  - LoRA on a single matrix type: Wq 88.58, Wk 88.98, Wv 89.36, Wo 89.28, Wf1 89.91, Wf2 89.99.
  - LoRA on selected layers only: layers 1–3 77.87; 4–6 85.82; 7–9 88.15; 10–12 88.6.
- **Learned allocation (Fig. 3).** "AdaLoRA always prefers to allocating more budget to FFNs and top layers", and the distribution "is consistent across different budget levels, tasks and models". — [arXiv](https://arxiv.org/abs/2303.10512)
- **GLUE average (Table 1)** — [arXiv](https://arxiv.org/abs/2303.10512)
  - Full fine-tuning (184M parameters): 88.09.
  - LoRA r=8 (1.33M): 88.34. AdaLoRA (1.27M): 89.31.
  - LoRA r=2 (0.33M): 88.15. Only 0.19 below LoRA r=8.
- **Limitations.**
  - English only (GLUE, SQuAD, XSum/CNN-DM).
  - Its LoRA baselines spread rank over more matrices than q,v (exact targets not re-verified).
  - The Fig. 1 layer study tunes each layer block in isolation.
- **Relevance.** RQ3 baseline. Its importance signal is task-driven and found to be task- and model-invariant, so it is unlikely to produce language-specific allocations on its own.

#### AdapterDrop — Rücklé et al. (EMNLP 2021) — FULL (key sections)
- **Citation.** Andreas Rücklé, Gregor Geigle, Max Glockner, Tilman Beck, Jonas Pfeiffer, Nils Reimers, Iryna Gurevych. "AdapterDrop: On the Efficiency of Adapters in Transformers." EMNLP 2021 (arXiv comment). arXiv:2010.11918 — [arXiv](https://arxiv.org/abs/2010.11918)
- **Findings (RoBERTa-base, GLUE dev)** — [arXiv](https://arxiv.org/abs/2010.11918)
  - Dropping adapters from the first 5 layers keeps 97.1% of performance (specialised) or 95.4% (robust), averaged over 8 tasks (Table 8).
  - This makes inference 39% faster for 8 simultaneous tasks.
  - The premise: "lower layers often have a small impact on the task performances".
- **Relevance.** Lower layers are expendable for English task adaptation. This contrasts with the multilingual work below, where bottom layers carry language-specific processing.

#### LoRA-drop — Zhou et al. (2024) — FULL (key sections)
- **Citation.** Hongyun Zhou, Xiangyu Lu, Wang Xu, Conghui Zhu, Tiejun Zhao, Muyun Yang. "LoRA-drop: Efficient LoRA Parameter Pruning based on Output Evaluation." arXiv:2402.07721. Peer-reviewed venue not verified — [arXiv](https://arxiv.org/abs/2402.07721)
- **Method.** Importance of each layer's LoRA = mean squared norm of ΔW·x on a 10% sample. Keep the top layers until cumulative importance reaches T=0.9. The other layers share one LoRA. — [arXiv](https://arxiv.org/abs/2402.07721)
- **Findings** — [arXiv](https://arxiv.org/abs/2402.07721)
  - Comparable to LoRA with about 50% of LoRA parameters.
  - Importance distributions **differ across GLUE tasks** (Fig. 4, Fig. 11). They are stable across sample proportions: for query LoRA on RTE, layer 10 is always most important and layers 7–9 are consistently high (Fig. 5).
  - Threshold sweep (Table 4, 4-task average): full LoRA (12/12 layers) 82.0; T=0.9 (about 5 query and 7 value layers kept) 82.1; T=0.7 (4/4 layers) 80.6.
- **Ablation (Table 5, RoBERTa-base GLUE average)** — [arXiv](https://arxiv.org/abs/2402.07721)

  | Variant | GLUE avg |
  |---|---|
  | LoRA-drop | 86.5 |
  | Without sharing | 85.8 |
  | Inverse importance | 85.5 |
  | Random layer choice | 85.6 |
  | Top-k | 86.0 |
  | Standard LoRA (Table 1, for reference) | 86.1 |

- **Relevance.**
  - RQ3: placement effects in PEFT are often about 1 point or less on average and noisy across tasks (RTE drives much of the spread). Multi-seed designs are needed to separate typology-chosen from random placement.
  - The study's shuffled control resembles the "random" row here.

#### MoLA — Gao et al. (2024) — PARTIAL
- **Citation.** Chongyang Gao, Kezhen Chen, Jinmeng Rao, Baochen Sun, Ruibo Liu, Daiyi Peng, Yawen Zhang, Xiaoyuan Guo, Jie Yang, VS Subrahmanian. "Higher Layers Need More LoRA Experts." arXiv:2402.08562. Venue not verified — [arXiv](https://arxiv.org/abs/2402.08562)
- **Findings** — [arXiv](https://arxiv.org/abs/2402.08562)
  - With a fixed total of LoRA experts (32-layer LLM; allocations 8642 / 2468 / 8228 / 5555 per 8-layer block), giving more experts to higher layers works best.
  - "Experts in lower layers are more similar to each other and thus exhibit more redundancy."
  - Total trainable parameters: 105.6M (1.5%).
  - English NLP and commonsense QA only.

#### Surgical fine-tuning — Lee et al. (ICLR 2023) — PARTIAL
- **Citation.** Yoonho Lee, Annie S. Chen, Fahim Tajwar, Ananya Kumar, Huaxiu Yao, Percy Liang, et al. "Surgical Fine-Tuning Improves Adaptation to Distribution Shifts." ICLR 2023. arXiv:2210.11466 — [arXiv](https://arxiv.org/abs/2210.11466)
- **Findings** — [arXiv](https://arxiv.org/abs/2210.11466)
  - "The type of distribution shift influences which subset is more effective to tune."
  - First block for input-level shift (CIFAR-C), later blocks for feature-level shift, last layer for output-level shift.
  - Tuning one block beats full fine-tuning "by almost 3% on average on unseen corrupted images".
  - Mostly vision.
- **Relevance.** The best general argument that the *type* of shift should decide placement. Lexical and morphological differences between languages are an input-level shift, which would predict lower layers. This is an inference for NLP and not tested there.

#### Multilingual layer-selection studies (2025–2026)
- **"Which LoRA?" (2026)** — see Key question 5. LoRA on only the correlated layers (22–27 and/or 30–31 of Llama-3.1-8B) "under-performs compared to LoRA fine-tuning of all layers" (Table 13). — [arXiv](https://arxiv.org/abs/2606.10428)
- **CogSym — Salim, Ku & Pao (2026) [2026] — PARTIAL (arXiv HTML, read through the fetch tool's summary)**
  - **Citation.** Luis Frentzen Salim, Lun-Wei Ku, Hsing-Kuo Kenneth Pao. "Positional Cognitive Specialization: Where Do LLMs Learn To Comprehend and Speak Your Language?" AAAI-26 (AAAI OJS listing, SECONDARY via search). arXiv:2604.00923 — [arXiv](https://arxiv.org/abs/2604.00923); [AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/40568)
  - Llama 2 7B on Javanese and Sundanese.
  - Front layers drive comprehension (translating out of the new language). Rear layers drive production. Moving tuned layers toward the centre degrades performance (Fig. 5).
  - Tuning the outermost 25% of layers comes "within 2–3%" of full fine-tuning (abstract). The body claims it "matches or outperforms", which is internally inconsistent.
  - LoRA (r=128) shows the same front/rear pattern (Fig. 8).
  - AlphaLoRA and language-specific-neuron-count layer selection performed poorly (Fig. 6).
  - Only two Austronesian languages, so no test of language-type variation.
- **LayRA — Owodunni & Kumar (2025) [2025] — ABSTRACT ONLY**
  - **Citation.** Abraham Toluwase Owodunni, Sachin Kumar. "Continually Adding New Languages to Multilingual Language Models." arXiv:2509.11414 — [arXiv](https://arxiv.org/abs/2509.11414)
  - LoRA on "selected initial and final layers" gives the best trade-off between preserving old languages and learning new ones (Galician, Swahili, Urdu).
  - "Which LoRA?" reports that this result (first ten and last two layers sufficient) did not carry over to instruction tuning. — [Which LoRA?](https://arxiv.org/abs/2606.10428)
- **Sparse language-neuron fine-tuning — Gurgurov et al. (2025) [2025] — ABSTRACT ONLY**
  - **Citation.** Daniil Gurgurov, Tanja Baeumel, Josef van Genabith, Simon Ostermann. "Sparse Subnetwork Enhancement for Underrepresented Languages in Large Language Models." arXiv:2510.13580 (preprint) — [arXiv](https://arxiv.org/abs/2510.13580)
  - Fine-tuning only LAPE-identified language neurons (0.2–1% of parameters) beats full fine-tuning, FFN-only, LoRA, IA³ and **random-subset** baselines on 12 mid- and low-resource languages (Llama-3.1-8B, Mistral-Nemo-12B, Aya-Expanse-8B).
  - Reports "asymmetric roles of FFN projections".

#### Unreliable source flagged
- A Zenodo record, "LoRA Rank Variation in Early-Layer Fine-Tuning and Cross-Lingual Alignment for Low-Resource African Languages" (18 June 2026), is self-described as an "Autonomous synthesis report generated by Assignee Research" from an "autonomous research lab". It is not peer reviewed and gives no quantitative results. **Do not cite it as evidence.** — [Zenodo](https://zenodo.org/record/20741641)

### Inferences
- The flat rank results in the earlier round match the literature: Hu Table 6, AdaLoRA Table 1, "Which LoRA?" Table 5, and FedP2EFT's AdaLoRA ≈ LoRA. LSLo's strong rank sensitivity arose in joint many-to-many MT, where rank interacts with cross-language interference and very-low-resource generation. Neither applies to per-language NER/POS on an Africa-adapted encoder.
  - So RQ2's search should vary **placement (layers × matrix types, including FFN)** more than rank.
  - Rank should still be reported as a factor expected to be null.
- Two placement families recur:
  - Task adaptation in English encoders: FFN plus top layers (AdaLoRA, MoLA, LoRA-drop's upper-layer importance; AdapterDrop's expendable bottom layers).
  - Language adaptation in multilingual models: outermost layers, bottom and top (CogSym, LayRA, Bandarkar, Tang; see Key question 4).

  NER and POS in already-covered languages are mostly task adaptation. A typology-driven hypothesis would therefore have to predict *deviations* from FFN plus top layers for particular languages, for example more lower-layer capacity for agglutinative Bantu languages with long words split into many subwords. No prior paper tests this.
- Placement differs by task (LoRA-drop Fig. 4; surgical fine-tuning). The evidence that it differs by language is weak or negative (FedP2EFT §4.7; LSLo Appendix C/D; "Which LoRA?" three-stage pattern shared across Urdu, Swahili and Hindi). Any between-language difference found in RQ2 should be tested against a task-only (language-pooled) configuration as the null model.
- Effect sizes in placement studies are small (about 1 point averaged) with task-dependent noise. RQ3 should pre-register multi-seed comparisons and equivalence bounds against the shuffled control.

### Gaps
- No study found that allocates LoRA rank or placement **per language for sequence labelling (NER/POS) in an encoder**.
- No study found that uses typological features (as opposed to resource level, learned metadata or representation similarity) to choose layers.
- AdaLoRA's rank maps are for DeBERTaV3-base and BART on English. No published AdaLoRA rank map for XLM-R-large or AfroXLMR was found.
- Peer-reviewed venues for LoRA-drop and MoLA, and the OpenReview IDs for ICLR papers, were not verified.

---

## Key question 4: Layer specialization in multilingual encoders (Tenney 2019; de Vries 2020; Libovický 2020; Muller 2021; Tang 2024; Zhao 2024) — and does any work show the layers that matter differ by language type?

### Takeaway
Three things are established:
- Encoders follow a rough "pipeline": POS earliest, then syntax, then NER and semantics.
- Multilingual models peak earlier than monolingual ones.
- Lower multilingual layers align languages, while upper layers are more task-specific and language-agnostic in encoders. In LLMs, language-specific neurons concentrate in the **bottom and top** layers.

Across these papers the layer *pattern* is described as similar across the tested languages. Related languages share more neurons. **No study was found that shows, in a single multilingual encoder, that the important layers differ by morphological type (agglutinative vs isolating).** The closest evidence (Otmakhova et al. 2022) compares separate monolingual models and is confounded by model differences.

### Cited Findings

#### Tenney, Das & Pavlick (ACL 2019) — FULL (abstract, §3–4)
- **Citation.** Ian Tenney, Dipanjan Das, Ellie Pavlick. "BERT Rediscovers the Classical NLP Pipeline." ACL 2019, pp. 4593–4601. arXiv:1905.05950 — [arXiv](https://arxiv.org/abs/1905.05950)
- **Findings** — [arXiv](https://arxiv.org/abs/1905.05950)
  - Edge probing with scalar mixing on 24-layer BERT-large (same depth as AfroXLMR-large).
  - "POS tags processed earliest, followed by constituents, dependencies, semantic roles, and coreference". The abstract ordering is "POS tagging, parsing, NER, semantic roles, then coreference".
  - The model "can and often does adjust this pipeline dynamically".
  - The per-task centre-of-gravity and expected-layer values appear only in Fig. 1. I did not extract numbers.
  - English only.

#### de Vries, van Cranenburgh & Nissim (Findings of EMNLP 2020) — FULL (key sections)
- **Citation.** Wietse de Vries, Andreas van Cranenburgh, Malvina Nissim. "What's so special about BERT's layers? A closer look at the NLP pipeline in monolingual and multilingual models." Findings of EMNLP 2020. DOI 10.18653/v1/2020.findings-emnlp.389; arXiv:2004.06499 — [ACL Anthology](https://aclanthology.org/2020.findings-emnlp.389); [arXiv](https://arxiv.org/abs/2004.06499)
- **Findings** — [arXiv](https://arxiv.org/abs/2004.06499)
  - Probes BERTje (Dutch) vs mBERT on Dutch POS (2 treebanks), dependencies, NER (CoNLL-2002) and coreference.
  - Both roughly follow the pipeline, but "the most informative mBERT layers are consistently earlier layers than in monolingual models".
  - Information is spread across layers. Closed-class POS is learned in about the first six layers and plateaus (Figs. 1, 4–5).
- **Limitation.** One language. The difference is between models, not language types.

#### Libovický, Rosa & Fraser (Findings of EMNLP 2020) — PARTIAL
- **Citation.** Jindřich Libovický, Rudolf Rosa, Alexander Fraser. "On the Language Neutrality of Pre-trained Multilingual Representations." Findings of EMNLP 2020 (arXiv comment). arXiv:2004.05160 — [arXiv](https://arxiv.org/abs/2004.05160)
- **Findings** — [arXiv](https://arxiv.org/abs/2004.05160)
  - Language ID from mean-pooled representations at the best layer (Table 1): .960 for mBERT, .950 for XLM-R. Per-language centring reduces this to .853 and .846.
  - Clustering language centroids against genealogical families, V-measure averaged across layers (Table 2): mBERT 82.4, XLM-R **69.3**, random 62.1.
  - The authors: XLM-R "has worse performance in capturing language similarity".
- **Relevance.** XLM-R-lineage representations encode family relatively weakly, only 7 V-points above random. Family may therefore be a weak proxy for how AfroXLMR internally groups languages. This motivates testing typology, and possibly a representation-similarity predictor, against family in RQ2.

#### Muller, Elazar, Sagot & Seddah (EACL 2021) — FULL (key sections)
- **Citation.** Benjamin Muller, Yanai Elazar, Benoît Sagot, Djamé Seddah. "First Align, then Predict: Understanding the Cross-Lingual Ability of Multilingual BERT." EACL 2021 (arXiv comment). arXiv:2101.11109 — [arXiv](https://arxiv.org/abs/2101.11109)
- **Setup.** mBERT. POS and parsing on UD, NER on WikiANN. Sources en, ru, ar plus 14 typologically diverse targets. RANDOM-INIT ablation of layer blocks, plus CKA similarity. — [arXiv](https://arxiv.org/abs/2101.11109)
- **Findings** — [arXiv](https://arxiv.org/abs/2101.11109)
  - mBERT behaves as "a multilingual encoder followed by a task-specific language-agnostic predictor".
  - En→Ru NER F1 (Fig. 2): standard 58.28; re-initialising layers 0–3 gives 34.66; layers 4–7 gives 52.03; layers 8–11 gives 59.12.
  - Cross-lingual CKA rises to layer 5 (about 78% for all three tasks) and then falls (Fig. 1).
  - Spearman correlation between cross-lingual similarity and the cross-lingual transfer gap (fine-tuned models): 0.76 parsing, 0.75 POS, 0.47 NER.
  - Re-initialising lower layers only moderately affects same-language performance.
- **Relevance.**
  - For zero-shot transfer, lower layers matter. For in-language fine-tuning (the study's setting), upper layers can even be re-initialised.
  - This predicts that per-language LoRA for NER/POS mainly needs upper-layer capacity, unless a language is poorly aligned in the lower layers.

#### Tang et al. (ACL 2024) — PARTIAL
- **Citation.** Tianyi Tang, Wenyang Luo, Haoyang Huang, Dongdong Zhang, Xiaolei Wang, Wayne Xin Zhao, Furu Wei, Ji-Rong Wen. "Language-Specific Neurons: The Key to Multilingual Capabilities in Large Language Models." ACL 2024 (arXiv comment). arXiv:2402.16438 — [arXiv](https://arxiv.org/abs/2402.16438)
- **Findings** — [arXiv](https://arxiv.org/abs/2402.16438)
  - LAPE (language activation probability entropy) on LLaMA-2 7B/13B/70B, BLOOM, Mistral and others, with 7 languages (en, zh, fr, es, vi, id, ja).
  - Language-specific neurons are "predominantly located in the bottom and top layers". Deactivating them sharply degrades that language (Fig. 2, perplexity change matrices).
  - zh and ja share about 25% of their specific neurons, attributed to shared characters.
  - Larger models have neurons more specialised to single languages.
- **Limitation.** Decoder LLMs. No African languages.

#### Zhao et al. (NeurIPS 2024) — PARTIAL
- **Citation.** Yiran Zhao, Wenxuan Zhang, Guizhen Chen, Kenji Kawaguchi, Lidong Bing. "How do Large Language Models Handle Multilingualism?" NeurIPS 2024 (PDF footer). arXiv:2402.18815 — [arXiv](https://arxiv.org/abs/2402.18815)
- **Findings** — [arXiv](https://arxiv.org/abs/2402.18815)
  - MWork workflow: understand and convert to English in early layers, reason in English in middle layers, generate in the original language at the end.
  - Language-specific neurons are about 0.1% of parameters. Languages "within the same family, such as Spanish, French, and English, demonstrate more overlap" (§2.4).
  - Fine-tuning only those neurons with 400 documents gives +3.6% on high-resource and +2.3% on low-resource languages. The low-resource set (Vi, Th, Ar, Sw) gains +2.2% (Table 6).

#### Kudugunta et al. (EMNLP 2019) — PARTIAL
- **Citation.** Sneha Kudugunta, Ankur Bapna, Isaac Caswell, Naveen Arivazhagan, Orhan Firat. "Investigating Multilingual NMT Representations at Scale." EMNLP 2019 (arXiv comment). arXiv:1909.02197 — [arXiv](https://arxiv.org/abs/1909.02197)
- **Findings** — [arXiv](https://arxiv.org/abs/1909.02197)
  - SVCCA on a 103-language NMT model, which includes ha, ig, ny, sn, sw, xh, yo, zu and st.
  - "Encoder representations of different languages cluster based on linguistic similarity" (family or branch, with script effects; Figs. 3–4).
  - Source representations depend on the target language. High-resource and similar languages are more robust when fine-tuning.

#### Stańczak et al. (NAACL 2022) — PARTIAL
- **Citation.** Karolina Stańczak, Edoardo Ponti, Lucas Torroba Hennigen, Ryan Cotterell, Isabelle Augenstein. "Same Neurons, Different Languages: Probing Morphosyntax in Multilingual Pre-trained Models." NAACL 2022 (Main). arXiv:2205.02023 — [arXiv](https://arxiv.org/abs/2205.02023)
- **Findings** — [arXiv](https://arxiv.org/abs/2205.02023)
  - Covers 43 languages and 14 morphosyntactic categories with mBERT, XLM-R-base and XLM-R-large.
  - Cross-lingual overlap of the top-50 neurons is significant. It is larger for pairs "in the same genus or with similar typological features" and with more pretraining data. It decreases as a category has more values.
  - Probing uses **the last layer only**, so this says nothing about which layers.

#### Foroutan et al. (2022) — ABSTRACT ONLY
- **Citation.** Negar Foroutan, Mohammadreza Banaei, Rémi Lebret, Antoine Bosselut, Karl Aberer. "Discovering Language-neutral Sub-networks in Multilingual Language Models." arXiv:2205.12672. Venue believed to be Findings of EMNLP 2022, not verified — [arXiv](https://arxiv.org/abs/2205.12672)
- **Findings.** Lottery-ticket subnetworks for 11 typologically diverse languages across 3 tasks are "topologically similar (i.e., language-neutral)" and transfer as initialisations with limited degradation. — [arXiv](https://arxiv.org/abs/2205.12672)
- **Relevance.** A negative or null precedent for RQ2: language-optimal sparse structures largely coincide.

#### Otmakhova, Verspoor & Lau (SIGTYP 2022) — FULL (key sections)
- **Citation.** Yulia Otmakhova, Karin Verspoor, Jey Han Lau. "Cross-linguistic comparison of linguistic feature encoding in BERT models for typologically different languages." SIGTYP 2022, pp. 27–35 — [ACL Anthology](https://aclanthology.org/2022.sigtyp-1.4)
- **Findings** — [ACL Anthology](https://aclanthology.org/2022.sigtyp-1.4)
  - Layer-wise probes on English (analytic), Korean (agglutinative) and Russian (fusional).
  - "Languages differ in layers where such encoding happens". "The Russian model needed more layers to achieve its optimal performance, while both Korean and English ones showed their best results at much earlier layers". The authors attribute this to Russian's more complex morphology and syntax.
  - The best accuracy is often not at the last layer.
- **Critical limitation.** It uses **separate monolingual models** (BERT-base-cased for English; RuBERT, initialised from mBERT; a Korean BERT), with probes on frozen layers trained for 1 epoch. Language type is confounded with model. The authors note they "compared only two languages at a time".
- **Relevance.** The only direct test found of layer-by-type differences, and it is weak. It also points the opposite way from the naive "agglutinative needs more" hypothesis: Korean peaked early.

#### Ács et al. (Natural Language Engineering) — ABSTRACT ONLY
- **Citation.** Judit Ács, Endre Hamerlik, Roy Schwartz, Noah A. Smith, András Kornai. "Morphosyntactic Probing of Multilingual BERT Models." Natural Language Engineering (year 2023 not verified). arXiv:2306.06205 — [arXiv](https://arxiv.org/abs/2306.06205)
- **Findings.** 247 probing tasks across 42 languages from 10 families. mBERT and XLM-R do well. The headline is that preceding context holds more disambiguating information than following context. The dataset is heavily European (Slavic is about one third). Layer-by-morphological-type results were not examined in this pass. — [arXiv](https://arxiv.org/abs/2306.06205)

#### Outermost-layer language specialisation in LLMs (2025)
- **Layer swapping — Bandarkar et al. (ICLR 2025, Spotlight) [2025] — PARTIAL**
  - **Citation.** Lucas Bandarkar, Benjamin Muller, Pritish Yuvraj, Rui Hou, Nayan Singhal, Hongjiang Lv, Bing Liu. "Layer Swapping for Zero-Shot Cross-Lingual Transfer in Large Language Models." ICLR 2025. arXiv:2410.01335 — [arXiv](https://arxiv.org/abs/2410.01335)
  - In Llama 3.1 8B, language-expert SFT updates concentrate in attention parameters of "the first couple layers (bottom) and the last couple layers (top)" (Fig. 2).
  - Reverting the first five and last two layers of math experts does not lose math performance.
  - Swapping the top and bottom layers from a language expert into a math expert improves MGSM by about 10% across Swahili, Telugu, Bengali and Japanese. Swahili averages 32.4–32.8 vs 24.8 for the language expert and 24.7 for the math expert (Table 1).
- **Medical MoE "Spread Out in the End" (ICLR 2025)** — later layers diverge by language. — [arXiv](https://arxiv.org/abs/2410.10626)

### Inferences
- For a 24-layer XLM-R-large-derived encoder fine-tuned in-language on NER and POS, the literature predicts the following (all extrapolated; none tested on AfroXLMR):
  - POS information is concentrated in lower-middle layers (Tenney; de Vries: closed-class POS learned in about the first six layers in a 12-layer mBERT).
  - NER information sits higher (Tenney).
  - Cross-lingual alignment sits in the lower third (Muller).
  - Task-specific prediction sits in the upper layers (Muller; AdaLoRA).
- This suggests a **task-driven** placement contrast (POS lower or middle, NER upper) that could easily be larger than any language-driven contrast. RQ2 should estimate task × layer and language × layer interactions separately.
- The literature consistently reports similar layer profiles across tested languages:
  - Tang: 7 languages.
  - Zhao: ~6.
  - "Which LoRA?": 3.
  - LSLo: 12, including Wolof.
  - FedP2EFT: 15–16, including xho, sna, lug, swa, yor, hau.

  Relatedness affects how much neurons or rank magnitudes *overlap* (Stańczak, Zhao, FedP2EFT), not *where* capacity sits. A typology hypothesis about *where* has no direct prior support. That makes RQ2 novel, but also makes a null result likely and publishable if well powered.
- Libovický's V-measure result (XLM-R 69.3 vs random 62.1) together with Chronopoulou's GMM result suggest XLM-R-family representations group languages only loosely by genealogy. Family may be a weak predictor for reasons unrelated to typology. This strengthens the case for including a resource predictor and a shuffled-label control.

### Gaps
- **No study found** that measures, within one multilingual encoder, whether layer importance or best PEFT placement differs between agglutinative (e.g., Bantu noun-class and verb-extension morphology) and isolating or analytic languages (e.g., Yoruba). This is the central open gap RQ2 addresses.
- No layer-wise probing study of AfroXLMR or Serengeti on Bantu vs non-Bantu languages was found in this pass. It may exist under other terms; not searched exhaustively.
- Tenney's numeric expected-layer values and Kudugunta's specific African-language clusters were not extracted; both are figures only.
- Ács et al.'s layer-wise and per-family results were not read.

---

## Key question 5: "Which LoRA? An Empirical Study on the Effectiveness of LoRA Techniques During Multilingual Instruction Tuning" (arXiv 2606.10428, 2026) — verify setup and findings

### Takeaway
Verified as a real arXiv preprint [2026], posted 9 June 2026 with no stated venue. On Llama-3.1-8B (and Llama-3.2-3B and Qwen3-8B), with XNLI (Urdu, Swahili, Hindi) and TyDiQA (Swahili, Bengali, Telugu), LoRA, DoRA, AdaLoRA, PiSSA and VeRA show **no significant differences in target-language performance** (ANOVA p=0.89).

Rank effects were non-monotonic. Restricting LoRA to the "important" layers found by representation analysis **underperformed all-layer LoRA**. This is a clean recent null result for both "fancier LoRA" (relevant to RQ3's AdaLoRA arm) and "layer-targeted LoRA" (relevant to RQ2).

### Cited Findings
- **Citation.** Thamali Wijewardhana, Napoleon H. Reyes, Surangika Ranathunga (Massey University). "Which LoRA? An Empirical Study on the Effectiveness of LoRA Techniques During Multilingual Instruction Tuning." arXiv:2606.10428v1, 9 June 2026, CC BY 4.0. No venue or acceptance stated. FULL (HTML) — [arXiv](https://arxiv.org/abs/2606.10428)
- **Setup** — [arXiv HTML](https://arxiv.org/html/2606.10428)
  - Models: Llama-3.1-8B base (main), Llama-3.2-3B, Qwen3-8B.
  - Variants:

    | Variant | Rank | Target modules | Trainable params |
    |---|---|---|---|
    | LoRA | 8 | all-linear | 0.26% |
    | DoRA | 16 | q, k, v, up, down | 0.36% |
    | DoRA* | 8 | all-linear | 0.27% |
    | VeRA | 1024 | all-linear | 0.02% |
    | AdaLoRA | 8 (initial 12) | all-linear | 0.26% |
    | PiSSA | 8 | all-linear | 0.26% |

  - "All except DoRA converge to an optimal rank of 8" during hyperparameter tuning, over r ∈ {4, 8, 16, 32}.
  - English instruction data mixed with 0%, 1%, 10% or 50% target-language data.
  - XNLI: 5,000 training examples. TyDiQA-GoldP: 3,000.
  - Metric: micro-F1, reported as English / target language.
- **Main result** — [arXiv HTML](https://arxiv.org/html/2606.10428)
  - No significant target-language difference among variants across all mixing ratios (F=0.33, p=0.89).
  - English differs significantly (F=5.14, p=0.0002). Tukey HSD gives "LoRA = DoRA = DoRA* = AdaLoRA > PiSSA > VeRA".
  - Table 2 (1% target-language data, best): LoRA best for Urdu (TL F1 67.18), DoRA* for Swahili (65.52), DoRA for Hindi (75.86).
  - Other models (Table 4): Qwen3-8B target-language p=0.65. VeRA is significantly worse in English.
  - TyDiQA (Table 6): target-language p=0.30, English p=0.10.
  - Swahili TyDiQA, LoRA vs AdaLoRA: 83.49/82.94 vs 82.34/82.77.
- **Rank sweep (Table 5; Llama-3.1-8B XNLI; average F1 English / target language)** — [arXiv HTML](https://arxiv.org/html/2606.10428)

  | Variant | r=8 | r=16 | r=32 |
  |---|---|---|---|
  | LoRA | 89.47 / 67.87 | 89.18 / 64.15 | 89.82 / 68.76 |
  | AdaLoRA | 89.15 / 65.71 | 88.39 / 61.86 | 89.14 / 68.30 |

  - "TL performance uniformly degrades at rank 16 relative to Rank 8, while rank 32 yields peak TL performance across nearly all variants."
  - Alpha was re-tuned per rank (Table 12), a possible confound.
  - The earlier search-snippet claim that "all converge to r=8" refers to the hyperparameter search, not to Table 5. The two statements are not contradictory.
- **Layer analysis (§4.5, Appendix F)** — [arXiv HTML](https://arxiv.org/html/2606.10428)
  - Logit-lens decoding with language ID (CLD3, robustness check with Lingua), following Zhao et al. 2024.
  - All LoRA variants converge on the same three-stage pattern: "Reason in English, Translate at Exit".
  - Target-language ratio in layers 30–31 and English ratio in layers 22–27 correlate positively with target-language F1 (p<0.05).
  - But LoRA only on those layers underperformed all-layer LoRA (Table 13). For layers 22–31, target-language F1 was Ur 51.73, Sw 50.89, Hi 55.54.
  - The authors state this contradicts Owodunni & Kumar (2025).
- **Limitations (stated).** 3B–8B models only. Two tasks (NLI, QA). Four mixing ratios. Forgetting measured in English only. Only Hugging Face-supported variants. — [arXiv HTML](https://arxiv.org/html/2606.10428)

### Inferences
- This supports two expectations for the study:
  - AdaLoRA ≈ LoRA (RQ3 baseline parity), already seen in FedP2EFT on MasakhaNEWS.
  - Layer importance found by *representation analysis* does not automatically become a better *LoRA placement*.

  If RQ3's typology-chosen configuration selects layers by a representational or typological criterion, this paper is the most recent cautionary precedent. The comparison should include an "all layers, same budget" arm as well as the shuffled-typology arm.
- The non-monotonic rank curve (r16 < r8 < r32 on the target language), with alpha re-tuned per rank, is another instance of rank effects being within noise. It fits the study's earlier flat-rank finding.
- It differs from the study in several ways: decoder LLMs, instruction tuning, NLI/QA classification, only one African language (Swahili), and multilingual mixing rather than per-language fine-tuning. Cite it as convergent evidence, not as a replication.

### Gaps
- The full Table 9 (per-language, per-rank detail) and Appendix F per-language layer curves were not extracted.
- It is not stated whether the layer-restricted runs (Table 13) used the same data ratio as the all-layer baseline they are compared against.
- No venue or peer review as of this pass.
