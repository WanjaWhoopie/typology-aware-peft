# Transfer-language selection and cross-lingual transfer for African languages (Masakhane line and general predictors of transfer)

Scope note. Coverage runs through December 2026. Every paper marked "full text read" was read in full from the ACL Anthology or arXiv PDF; numbers are quoted with the table or section where they appear. "Abstract only" means only the abstract or first page was read; "secondary" means the claim comes from another paper's description. arXiv IDs not checked in this session are marked "not verified". Papers from 2025–2026 are tagged **[2025]** or **[2026]**.

Language codes used below: zul isiZulu, xho isiXhosa, sna chiShona, nya Chichewa, tsn Setswana, kin Kinyarwanda, lug Luganda, swa Kiswahili, yor Yoruba, hau Hausa, wol Wolof, twi Twi, eng English, ron Romanian, pcm Nigerian Pidgin.

---

## Q1. Lin et al. 2019, "Choosing Transfer Languages for Cross-Lingual Learning" (LangRank): features, tasks, and which features mattered

### Takeaway
LangRank, a gradient-boosted ranker over dataset features and URIEL distances, beat every single-feature heuristic on all four tasks. No one feature type dominated: dataset statistics mattered most for MT and POS, geographic and syntactic distance for entity linking (EL), and geographic distance, genetic distance and word overlap for dependency parsing. Syntactic (typological) distance on its own was a weak heuristic for POS and parsing.

### Cited Findings
- **Citation (full text read):** Yu-Hsiang Lin, Chian-Yu Chen, Jean Lee, Zirui Li, Yuyan Zhang, Mengzhou Xia, Shruti Rijhwani, Junxian He, Zhisong Zhang, Xuezhe Ma, Antonios Anastasopoulos, Patrick Littell, Graham Neubig. "Choosing Transfer Languages for Cross-Lingual Learning." *Proceedings of ACL 2019*, pp. 3125–3135, Florence. Anthology P19-1301. arXiv ID not verified. — [ACL Anthology P19-1301](https://aclanthology.org/P19-1301/)
- **Tasks and setup (§5.1):**
  - MT: attention seq2seq on the TED corpus, 54 task × 54 transfer languages, 2,862 pairs.
  - EL: character LSTM, 9 low-resource task languages × 53 transfer languages, zero-shot.
  - POS: BiLSTM-CNN-CRF **without pretrained embeddings** on UD v2.2, with the 26 lowest-resource languages as tasks and 60 transfer languages, 1,545 pairs. Training is joint over task and transfer data where task data exists.
  - DEP: biaffine parser, 30 UD languages, 870 pairs, zero-shot with aligned embeddings.
  - Evaluation is leave-one-language-out, scored with NDCG@3. — [Lin et al. 2019](https://aclanthology.org/P19-1301/)
- **Features (§3):**
  - Dataset-dependent: transfer dataset size, size ratio (transfer/task), type-token-ratio distance, word overlap, subword overlap.
  - Dataset-independent, from URIEL: geographic, genetic (Glottolog tree), inventory (PHOIBLE), syntactic (mostly WALS), phonological, and featural distance. — [Lin et al. 2019](https://aclanthology.org/P19-1301/)
- **Ranker:** GBDT (LightGBM) trained with LambdaRank (§4). — [Lin et al. 2019](https://aclanthology.org/P19-1301/)
- **Table 1, average NDCG@3 (MT / EL / POS / DEP):**
  - LangRank, all features: 51.1 / 63.0 / 28.9 / 65.0
  - LangRank, dataset features only: 53.7 / 17.0 / 26.5 / 65.0
  - LangRank, URIEL features only: 32.6 / 58.1 / 16.6 / 59.6
  - Single-feature baselines:
    - genetic: 24.2 / 50.9 / 14.8 / 32.0
    - syntactic: 14.8 / 46.4 / **4.1** / 22.9
    - featural: 10.1 / 47.5 / 5.7 / 13.9
    - phonological: 3.0 / 4.0 / 9.8 / 43.4
    - inventory: 8.5 / 41.3 / 2.4 / 23.5
    - geographic: 15.1 / 49.5 / 15.7 / 46.4
    - word overlap: 28.6 / 30.7 / 13.4 / 52.3
    - subword overlap (MT only): 29.2
    - size ratio: 3.7 / 0.3 / 9.5 / 24.8
  - For MT and POS, the best LangRank was "almost double" the best single-feature baseline (§6.1). — [Lin et al. 2019](https://aclanthology.org/P19-1301/)
- **Feature importance (§6.2, Fig. 3), measured as how often a feature is chosen as a split:**
  - MT: dataset size ratio and word overlap matter most.
  - POS: the two most important features are dataset size and TTR distance.
  - EL: geographic and syntactic distance (EL has no sentence-level dataset features).
  - DEP: geographic and genetic distance stand out, together with word overlap.
  - Fig. 4 shows a sample MT tree in which genetic distance below 0.43 gives a high rank regardless of dataset size. — [Lin et al. 2019](https://aclanthology.org/P19-1301/)
- **URIEL-only LangRank still beat all heuristic baselines on all tasks** (§6.1). The authors argue it is useful before any target data is collected. — [Lin et al. 2019](https://aclanthology.org/P19-1301/)
- **Limitations:**
  - The models predate pretrained multilingual encoders, and POS used no pretrained embeddings.
  - Split-count importance is not causal.
  - The authors warn the rankers "may not generalize well on a different set of languages or on other NLP tasks" (§6.2).
  - No Bantu-internal pairs are analysed. — [Lin et al. 2019](https://aclanthology.org/P19-1301/)

### Inferences
- For RQ2, the founding paper does not show that typology beats family. On POS, syntactic distance as a single heuristic (4.1) was far worse than genetic (14.8) or geographic (15.7) distance. Typology only helps in combination with other features.
- LangRank's POS findings come from training without a pretrained model, so they may not carry over to AfroXLMR plus PEFT. MasakhaNER 2.0 and MasakhaPOS (below) reuse the feature set, but not the POS conclusions.

### Gaps
- Exact feature-importance values exist only as a bar chart (Fig. 3) and could not be extracted as numbers.

---

## Q2. Lauscher et al. 2020, "From Zero to Hero": typological similarity and pretraining size vs transfer for low-level and high-level tasks

### Takeaway
With English as the only source, zero-shot transfer on low-level tasks (POS, DEP) correlates most with structural/typological proximity. High-level tasks (XNLI, XQuAD) correlate most with the size of the target's pretraining corpus. For NER with XLM-R, however, syntactic similarity correlated only weakly (r=0.49). Phonological similarity (0.80) and geography (0.77) were much stronger. A few hundred target sentences gave large gains on low-level tasks.

### Cited Findings
- **Citation (full text read):** Anne Lauscher, Vinit Ravishankar, Ivan Vulić, Goran Glavaš. "From Zero to Hero: On the Limitations of Zero-Shot Language Transfer with Multilingual Transformers." *Proceedings of EMNLP 2020*, pp. 4483–4499. Anthology 2020.emnlp-main.363. arXiv ID not verified. — [ACL Anthology 2020.emnlp-main.363](https://aclanthology.org/2020.emnlp-main.363/)
- **Setup (§2–3):**
  - Models: mBERT and XLM-R.
  - Source: English only.
  - Low-level tasks: UD DEP and POS, and WikiANN NER, on 12 targets from 8 families. High-level tasks: XNLI and XQuAD.
  - Predictors: lang2vec similarity for SYN, PHON, INV, FAM and GEO, plus SIZE (the target's share of CC-100 for XLM-R, or of Wikipedia for mBERT). — [Lauscher et al. 2020](https://aclanthology.org/2020.emnlp-main.363/)
- **Table 2, correlation of zero-shot score with each factor (Pearson/Spearman), XLM-R rows:**

  | Task | SYN | PHON | INV | FAM | GEO | SIZE |
  |---|---|---|---|---|---|---|
  | DEP | .77/.78 | .83/.77 | .46/−.04 | .68/.61 | .80/.81 | .62/.47 |
  | POS | .68/.79 | .81/.81 | .38/.02 | .58/.74 | .80/.73 | .54/.46 |
  | NER | **.49/.49** | **.80/.83** | .27/.14 | .47/.55 | .77/.81 | .37/.35 |
  | XNLI | .88/.90 | .29/.27 | .31/−.11 | .63/.54 | .54/.74 | .70/.76 |
  | XQuAD | .69/.53 | .85/.81 | .62/−.01 | .81/.54 | .43/.50 | .81/.55 |

  - The mBERT POS row is SYN .90/.87 and FAM .82/.80. — [Lauscher et al. 2020, Table 2](https://aclanthology.org/2020.emnlp-main.363/)
- **Text (§3):**
  - "the zero-shot performance for low-level syntactic tasks – POS and DEP – highly correlates with syntactic language similarity (SYN)."
  - PHON "correlates best with transfer performance with XLM-R, for all tasks except XNLI."
  - SIZE correlates highly for the high-level tasks and less for DEP, POS and NER. — [Lauscher et al. 2020](https://aclanthology.org/2020.emnlp-main.363/)
- **Meta-regression (Table 3, greedy forward selection with LOOCV over only 11–14 targets):**
  - POS-XLM-R selects PHON (.75) and GEO (.25), r=.77.
  - POS-mBERT selects SYN (.99), r=.94.
  - NER selects PHON alone for both models.
  - XNLI-XLM-R selects SYN (.51) and SIZE (.49).
  - Core conclusion: pretraining size is the stronger predictor for high-level tasks, "whereas the results in lower-level tasks are more affected by typological language proximity." — [Lauscher et al. 2020, Table 3](https://aclanthology.org/2020.emnlp-main.363/)
- **Few-shot (§4, Table 4):** with up to k=1,000 target sentences, average gains on low-level tasks were:
  - mBERT: from 10 points (NER) to 30 points (DEP).
  - XLM-R: from 8 points (NER) to 35 points (DEP).
  - Ten target sentences alone gave up to 17 points on DEP and 15 on POS.
  - High-level gains were only 2.52–4.57 points.
  - "More distant target languages benefit much more from the few-shot data." — [Lauscher et al. 2020](https://aclanthology.org/2020.emnlp-main.363/)
- **Limitations, as the authors state:** features are "mutually quite correlated" (for example, languages close to English also have larger corpora). There is one source language, and no African languages are among the targets. — [Lauscher et al. 2020](https://aclanthology.org/2020.emnlp-main.363/)

### Inferences
- "Typology" in lang2vec covers SYN, PHON and INV. For XLM-R the phonological vector, not syntax, was the best single typological predictor on POS and NER. PHON and GEO are themselves correlated with areal and genetic closeness, so a typology-vs-family comparison has to control for that collinearity (Lauscher et al. note it).
- NER is the task where syntactic similarity mattered least. That fits the Masakhane finding (Q5) that geography and entity overlap drive NER transfer.

### Gaps
- No Bantu targets, and only English as source. Whether a morphological typology feature (such as prefixing or noun-class marking) predicts transfer was not tested.

---

## Q3. de Vries, Wieling and Nissim 2022: predictors of POS transfer across 65 sources × 105 targets

### Takeaway
In a mixed-effects model of 65×105 XLM-R POS transfer pairs, the strongest predictor was whether the **target** language was in XLM-R's pretraining data (+19.2 points). Next came lexical-phonetic distance (LDND) and same language family (+6.8). Same SOV word order, a typological feature, added only +1.3. The target language accounted for more than three times the variance the source did.

### Cited Findings
- **Citation (full text read):** Wietse de Vries, Martijn Wieling, Malvina Nissim. "Make the Best of Cross-lingual Transfer: Evidence from POS Tagging with over 100 Languages." *Proceedings of ACL 2022 (Vol. 1: Long Papers)*, pp. 7676–7685. Anthology 2022.acl-long.529. — [ACL Anthology 2022.acl-long.529](https://aclanthology.org/2022.acl-long.529/)
- **Setup (§2):** XLM-R base fine-tuned on UD 2.8 POS. There are 105 target languages, 65 of which also serve as sources. A linear mixed-effects model has random intercepts for source, target and target family. Candidate predictors:
  - shared family, writing system and its type, and SOV word order;
  - source and target inclusion in pretraining;
  - ASJP LDND distance;
  - source training-set size. — [de Vries et al. 2022](https://aclanthology.org/2022.acl-long.529/)
- **Table 1, fixed-effect coefficients (accuracy points; all p<0.01):**
  - target pre-trained: 19.2
  - LDND distance (scaled 0–1): −12.7
  - both pre-trained: 7.4
  - same family: 6.8
  - source pre-trained: 5.6
  - same writing-system type: 3.6
  - same writing system: 1.4
  - **same SOV word order: 1.3**
  - Standard errors were garbled in the text extraction and are not reported here. — [de Vries et al. 2022, Table 1](https://aclanthology.org/2022.acl-long.529/)
- **Variance:** marginal R²=47.1% and conditional R²=91.1%. "The variance explained by the target language was more than three times as high as the variance explained by the source language" (§3). — [de Vries et al. 2022](https://aclanthology.org/2022.acl-long.529/)
- **Best sources (§5.3):**
  - Romanian is the best average source (67.2%), then Swedish (65.9%). English ranks 19th of 65 (62.4%).
  - Per target family, the best source comes from a **different** family in 23 of 30 families.
  - Of the 12 non-pretrained source languages, nine (including Wolof) are in the bottom 25%.
  - These results motivated MasakhaPOS to try Romanian as a source. — [de Vries et al. 2022](https://aclanthology.org/2022.acl-long.529/)
- **Recommendations (§5.1):** a good source should be in pretraining with the same script, or have a mutually intelligible relative there. It should do well within its own language, use the same type of writing system, and have more than about 200 training sentences. — [de Vries et al. 2022](https://aclanthology.org/2022.acl-long.529/)
- **Limitations:** African coverage is thin (Niger-Congo appears as one source family, Wolof). The authors say Indo-European dominance biases the averages. — [de Vries et al. 2022](https://aclanthology.org/2022.acl-long.529/)

### Inferences
- This is the clearest evidence that family beats a coarse typological feature (word order) for POS. Word order is one WALS feature, though, not a full typology vector.
- "Target explains three times more variance than source" matches the earlier round's observation that the test language explained most of the variation. That pattern is the norm in this literature, so RQ2 analyses should model the target as a random effect (as de Vries did) before attributing variance to source typology.
- Pretraining inclusion is the dominant confound. Of the 12 study languages, AfroXLMR's 20-language MAFT set covers zul, xho, sna, nya, kin, swa, yor and hau, but not tsn, lug, wol or twi (see Q7). A typology effect estimated without a "target in MAFT data" covariate could be a pretraining effect.

### Gaps
- No Bantu languages were in UD 2.8 as POS sources, so the paper says nothing about Bantu-to-Bantu transfer.

---

## Q4. Philippy et al. 2023 survey of factors in cross-lingual transfer, and similar surveys

### Takeaway
The title and venue are verified as ACL 2023 (long). The review groups factors into five categories: linguistic similarity, lexical overlap, model architecture, pretraining settings and pretraining data. It concludes that syntax may be overestimated, that lexical overlap is not sufficient alone, and that target pretraining size matters more for high-level tasks. It calls for studying how factors interact.

### Cited Findings
- **Citation (full text read):** Fred Philippy, Siwen Guo, Shohreh Haddadan. "Towards a Common Understanding of Contributing Factors for Cross-Lingual Transfer in Multilingual Language Models: A Review." *Proceedings of ACL 2023 (Vol. 1: Long Papers)*, pp. 5877–5891. Anthology 2023.acl-long.323. — [ACL Anthology 2023.acl-long.323](https://aclanthology.org/2023.acl-long.323/)
- **Linguistic similarity (§3.1 conclusion):** prior work suggests syntax is the most important linguistic factor. The authors "hypothesize that its impact may be overestimated when assessed by randomly permutating or inversing word order," because such changes do not occur in natural languages. Geographic, genetic and phonological similarity are also identified as contributors, and the authors stress studying the "distinct interplay" among them. — [Philippy et al. 2023](https://aclanthology.org/2023.acl-long.323/)
- **Lexical overlap (§3.2):** overlap is "particularly important when the pre-training corpus for the source language is small or when the word order between the source and target languages is dissimilar," but it is "not a sufficient standalone factor." Transfer works across scripts with zero overlap. — [Philippy et al. 2023](https://aclanthology.org/2023.acl-long.323/)
- **Pretraining data (§3.5):** target-language pretraining corpus size is crucial, but "more important for higher-level than for lower-level tasks." — [Philippy et al. 2023](https://aclanthology.org/2023.acl-long.323/)
- **Overall (§5):** all factors matter in different settings and some change the importance of others. Lexical overlap and word order matter more for low-level tasks. The authors suggest organising multilingual pretraining around the distribution of linguistic features, such as morphological diversity, rather than around languages. — [Philippy et al. 2023](https://aclanthology.org/2023.acl-long.323/)
- **Limitations, as the authors state:** selection and publication bias, and methods too heterogeneous for generalisable conclusions. — [Philippy et al. 2023](https://aclanthology.org/2023.acl-long.323/)
- **[2025] Similar large-scale analysis (full text read):** Verena Blaschke, Masha Fedzechkina, Maartje ter Hoeve. "Analyzing the Effect of Linguistic Similarity on Cross-Lingual Transfer: Tasks and Experimental Setups Matter." *Findings of ACL 2025*, pp. 8653–8684. Anthology 2025.findings-acl.454; arXiv 2501.14491. — [ACL Anthology 2025.findings-acl.454](https://aclanthology.org/2025.findings-acl.454/)
  - Setup: 263 languages, with POS tagging, dependency parsing and topic classification. Abstract versions differ (263 vs 266 languages); 263 is the count in the published PDF. — [Blaschke et al. 2025](https://aclanthology.org/2025.findings-acl.454/)
  - §5.1, mean correlations: parsing is best predicted by lang2vec syntactic similarity (r_avg=0.57), then Grambank (0.42). POS is weaker: syntactic r_avg=0.37 and word overlap 0.33. Correlations rise when only targets in mBERT pretraining are counted (syntactic 0.69 for parsing, 0.46 for POS). — [Blaschke et al. 2025](https://aclanthology.org/2025.findings-acl.454/)
  - The authors note that Lin et al. 2019 and Xia et al. 2020 "find syntactic similarity to be relatively unimportant" for POS and parsing. They attribute the disagreement to differences in language sets and setup. — [Blaschke et al. 2025](https://aclanthology.org/2025.findings-acl.454/)
  - Fig. 4: "all closely related languages are syntactically similar," while unrelated languages can be either. Family and syntax are therefore collinear at the high-similarity end. — [Blaschke et al. 2025](https://aclanthology.org/2025.findings-acl.454/)
  - Mixed-effects models with source and target random effects show most similarity variables significant, "even ... both grammatical similarity measures (syn, gb)" independently. — [Blaschke et al. 2025](https://aclanthology.org/2025.findings-acl.454/)

### Inferences
- Across these surveys, the consensus is "it depends on task and setup". Typology (syntactic) features are among the best predictors for POS and parsing in large samples (Blaschke), but not consistently (Lin, Xia). For NER, overlap and geography dominate (Q5).
- Blaschke's collinearity point means a test of typology vs family needs pairs where the two disagree. Examples are a related but typologically divergent pair, or an unrelated but typologically similar one. Within a Bantu-heavy set they mostly agree, which limits statistical power for RQ2.

### Gaps
- No survey focused on African languages was found. Philippy et al. predate the Masakhane POS results and the 2025–2026 African selection studies.

---

## Q5. MasakhaNER 1.0 (TACL 2021) and MasakhaNER 2.0 (EMNLP 2022): transfer experiments, the "+14 F1" claim, predictive features, best sources for Bantu targets, and PEFT

### Takeaway
Both "+14" claims are **absolute F1 points**, not percent. MasakhaNER 2.0 is the key paper. It fine-tuned mDeBERTaV3 (not AfroXLMR) on each of 42 source datasets and ran zero-shot transfer to 20 African languages. The best source averaged 71.3 F1 against 56.9 for English (+14.4 points). LangRank's most important features were **geographic distance and entity overlap**, not typology, and dataset size did not matter. Neither paper used PEFT methods for transfer.

### Cited Findings
- **MasakhaNER 1.0 citation (full text read):** David Ifeoluwa Adelani, Jade Abbott, Graham Neubig, Daniel D'souza, Julia Kreutzer, Constantine Lignos, Chester Palen-Michel, Happy Buzaaba, Shruti Rijhwani, Sebastian Ruder, Stephen Mayhew, et al. "MasakhaNER: Named Entity Recognition for African Languages." *TACL* vol. 9, pp. 1116–1131, 2021. DOI 10.1162/tacl_a_00416. Anthology 2021.tacl-1.66. — [ACL Anthology 2021.tacl-1.66](https://aclanthology.org/2021.tacl-1.66/)
  - **Setup (§5.2.2):** 10 languages (amh, hau, ibo, kin, lug, luo, pcm, swa, wol, yor), so the only Bantu languages are kin, lug and swa. Zero-shot sources are English CoNLL-03 (14K sentences), pcm, swa and hau, with XLM-R. No adapters or PEFT. — [MasakhaNER 1.0](https://aclanthology.org/2021.tacl-1.66/)
  - **Table 7, zero-shot F1 averaged over ibo, kin, lug, luo, wol and yor:** eng-CoNLL 37.15; pcm 36.81; swa 52.32; hau 53.14. The text says swa beats eng "with an improvement of over 14 F1 on average" (+15.2 points). It says hau improves "over 16%" on eng, but the numbers show a 16.0-point gap, so the paper mixes points and percent. — [MasakhaNER 1.0, §6.3.2, Table 7](https://aclanthology.org/2021.tacl-1.66/)
  - Kinyarwanda and Luganda F1 by source: kin is 38.17 from eng, 58.44 from swa and 59.10 from hau. lug is 39.45 from eng, 57.65 from swa and 59.78 from hau. — [MasakhaNER 1.0, Table 7](https://aclanthology.org/2021.tacl-1.66/)
  - Main finding: "the closer the source and target languages are geographically, the better the performance." pcm, trained on 2K sentences, matches eng-CoNLL, trained on 14K. — [MasakhaNER 1.0](https://aclanthology.org/2021.tacl-1.66/)
- **MasakhaNER 2.0 citation (full text read):** David Ifeoluwa Adelani, Graham Neubig, Sebastian Ruder, Shruti Rijhwani, Michael Beukman, Chester Palen-Michel, Constantine Lignos, Jesujoba O. Alabi, Shamsuddeen H. Muhammad, Peter Nabende, Cheikh M. Bamba Dione, Andiswa Bukula, Rooweither Mabuya, et al. "MasakhaNER 2.0: Africa-centric Transfer Learning for Named Entity Recognition." *Proceedings of EMNLP 2022*, pp. 4488–4508. Anthology 2022.emnlp-main.298. arXiv ID not verified. — [ACL Anthology 2022.emnlp-main.298](https://aclanthology.org/2022.emnlp-main.298/)
  - **Setup (§6.1):**
    - Model: mDeBERTaV3, fine-tuned on each of 42 NER datasets (21 African), limited to PER, ORG and LOC.
    - Evaluation: zero-shot transfer to the 20 MasakhaNER 2.0 test sets.
    - Ranker: LangRank (Lin et al. 2019) with lang2vec dgeo, dgen, dinv, dsyn, dpho and dfea, plus dataset size, size ratio and entity overlap, trained leave-one-out. — [MasakhaNER 2.0](https://aclanthology.org/2022.emnlp-main.298/)
  - **The "+14":** "choosing the best transfer language improves zero-shot F1 scores by an average of 14 points across 20 languages compared to using English" (abstract). Table 6 averages: eng 56.9; best transfer language 71.3; second best 68.8 (+14 and +12 points); co-training the top-2 languages 73.1; LangRank top-1 64.2; LangRank top-2 co-trained 69.8; in-language 87.3. — [MasakhaNER 2.0, §6.3, Table 6](https://aclanthology.org/2022.emnlp-main.298/)
  - **Features:** "The most important features for the selection of best language by LangRank are geographic distance (dgeo) and entity overlap (eo)." dgeo was in the top-3 features for 15 best and 16 second-best transfer languages; eo for 11–13. "Interestingly, dataset size was not among the most important features." Entity overlap correlates with transfer F1 at Spearman R=0.6 (Appendix F, Fig. 4), or 0.49 with the token-level overlap used in the ranker. Conclusion: "geographical distance and entity overlap contribute most effectively to transfer performance." — [MasakhaNER 2.0, §6.3, App. F](https://aclanthology.org/2022.emnlp-main.298/)
  - **LangRank accuracy:** it put the true best language in its top-2 for 13 of 20 targets. It missed fon, ibo, kin, lug, luo, nya and swa, four of which are Bantu. Example: the best source for lug is kin (81 F1), but LangRank chose luo (76 F1). — [MasakhaNER 2.0, §6.3](https://aclanthology.org/2022.emnlp-main.298/)
  - **Source averages (§6.2):** non-African sources average 51.7 F1 and African sources 57.3. The best single source on average is sna (64), then yor (63). Among non-African sources the best are deu and fin. "sna, xho, and zul have very good transfer among themselves due to both syntactic and geographical closeness." — [MasakhaNER 2.0](https://aclanthology.org/2022.emnlp-main.298/)
  - **Table 6, by target (best 2 sources → best F1 / second F1 / eng F1 / in-language F1):**

    | Target | Best 2 sources | Best | Second | eng | In-language |
    |---|---|---|---|---|---|
    | zul | xho, sna | 82.1 | 69.4 | **44.7** | 88.6 |
    | xho | zul, sna | 83.7 | 74.0 | **24.5** | 90.8 |
    | sna | zul, xho | 77.5 | 74.5 | **37.1** | 96.0 |
    | nya | swa, nld | 81.8 | 81.7 | 80.1 | 93.5 |
    | tsn | deu, swa | 73.3 | 73.1 | 65.8 | 88.7 |
    | kin | hau, swa | 71.1 | 70.6 | 67.4 | 89.5 |
    | lug | kin, nya | 81.1 | 80.0 | 76.5 | 91.5 |
    | swa | deu, ara | 88.7 | 88.1 | 87.9 | 94.6 |
    | hau | pcm, yor | 75.9 | 74.3 | 72.4 | 86.9 |
    | yor | hau, pcm | 50.3 | 48.8 | 40.4 | 88.3 |
    | wol | fon, mos | 62.0 | 58.9 | 44.8 | 85.2 |
    | twi | swa, nya | 61.0 | 61.9* | 49.5 | 82.0 |

    *For twi, the printed table lists the second-best F1 (61.9) above the best (61.0), so the column order may be inconsistent. The prose (§6.2) says nya and tsn "prefer deu", but Table 6 gives swa and nld for nya. — [MasakhaNER 2.0, Table 6](https://aclanthology.org/2022.emnlp-main.298/)
  - **Southern Bantu capitalisation (§3.2):** "chiShona, isiXhosa and isiZulu capitalize proper names after the noun class prefix... This characteristic may limit transfer from languages without this feature as NER models overfit on capitalization." — [MasakhaNER 2.0](https://aclanthology.org/2022.emnlp-main.298/)
  - **Sample efficiency (§6.4, Fig. 3):** training on 100 target sentences gives under 50 F1, and 500 gives over 75 F1. Zero-shot from the best transfer language is "very close to annotating 500 samples in most cases." — [MasakhaNER 2.0](https://aclanthology.org/2022.emnlp-main.298/)
  - **In-language baselines (Table 4):** AfroXLMR-large is the best PLM at 87.0 average F1, ahead of mDeBERTaV3 by 1.3, RemBERT by 2.0 and AfriBERTa by 4.0. Per language: zul 90.6, xho 89.9, sna 96.2, nya 92.4, tsn 89.4, kin 87.5, lug 89.6, swa 92.7, hau 87.4, yor 89.3, wol 86.8, twi 81.1. — [MasakhaNER 2.0, Table 4](https://aclanthology.org/2022.emnlp-main.298/)
  - **PEFT:** no adapter, MAD-X or LoRA transfer experiments appear in either MasakhaNER paper. Transfer is full fine-tuning of mDeBERTaV3 (2.0) or XLM-R (1.0). The MAD-X/LT-SFT results on MasakhaNER 1.0 are in Alabi et al. 2022 (Q7). — [MasakhaNER 2.0](https://aclanthology.org/2022.emnlp-main.298/)
- **[2023] Follow-up on MasakhaNER 1.0 (full text read):** Michael Beukman, Manuel Fokam. "Analysing Cross-Lingual Transfer in Low-Resourced African Named Entity Recognition." *IJCNLP-AACL 2023 (Vol. 1)*, pp. 199–224. Anthology 2023.ijcnlp-main.14; arXiv 2309.05311. — [ACL Anthology 2023.ijcnlp-main.14](https://aclanthology.org/2023.ijcnlp-main.14/)
  - Setup: XLM-R-base, with or without language-adaptive fine-tuning (LAFT), on the 10 MasakhaNER 1.0 languages, averaged over 5 seeds.
  - Pearson correlation with transfer F1 (Table 2 and App. C.8): **data overlap R=0.73** (p=3.5e-16). Genetic distance −0.30 (p=0.004), the strongest language feature. Syntactic distance −0.23 (p=0.028). Geographic distance −0.21 (p=0.050, counted as not significant). Phonological −0.02, inventory −0.06 and featural −0.0. Source dataset size 0.23.
  - The authors add that most overlapping tokens are English words, and that overlap need not be causal, since Amharic has zero overlap and still transfers.
  - LAFT on a large source-language corpus hurts transfer: R=−0.82 between LAFT dataset size and the transfer gain. — [Beukman & Fokam 2023](https://aclanthology.org/2023.ijcnlp-main.14/)

### Inferences
- **The earlier isiZulu round in context:** NER transfer into isiZulu at 40–53 F1 is close to MasakhaNER 2.0's English→zul zero-shot (44.7 with mDeBERTaV3). It is far below xho→zul (82.1) and below sna→zul (69.4). The capitalisation note gives a mechanism, and the repository's "isiZulu capital split" work is relevant to it. If isiXhosa was not among the earlier sources, a ~30-point gap is expected from the published numbers.
- For NER, the African evidence points to **geography and entity overlap over typology** in two independent analyses (MasakhaNER 2.0 LangRank; Beukman's correlations). In Beukman, syntactic distance (−0.23) was weaker than genetic distance (−0.30). RQ2 as posed ("typology predicts better than family") has prior evidence **against** it for NER, which a pre-registered test should state.
- For Bantu targets, the best sources are not uniformly Bantu. kin's best was hau, tsn's was deu and swa's was deu or ara. Data, script, domain and entity overlap seem to override family for several East and Southern Bantu targets with mDeBERTaV3.

### Gaps
- MasakhaNER 2.0 does not report standalone typology correlations (only LangRank feature counts). Its transfer runs use mDeBERTaV3, not AfroXLMR-large or the 76L variant, so source rankings may shift with an Africa-adapted encoder.

---

## Q6. MasakhaPOS (Dione et al., ACL 2023): transfer findings by family and morphosyntax, PEFT methods, best sources

### Takeaway
Transfer used AfroXLMR-**base** with full fine-tuning (FT-Eval), MAD-X 2.0 adapters and LT-SFT sparse fine-tuning. Both PEFT methods beat full fine-tuning by more than 10 accuracy points for every source. Wolof transferred best to non-Bantu Niger-Congo targets. chiShona transferred best to Bantu targets, which the authors attribute to shared rich morphology. They conclude that matching "language family and morphosyntactic properties" works best for POS.

### Cited Findings
- **Citation (full text read):** Cheikh M. Bamba Dione, David Ifeoluwa Adelani, Peter Nabende, Jesujoba O. Alabi, Thapelo Sindane, Happy Buzaaba, Shamsuddeen Hassan Muhammad, Chris Chinenye Emezue, Perez Ogayo, Anuoluwapo Aremu, et al. "MasakhaPOS: Part-of-Speech Tagging for Typologically Diverse African Languages." *Proceedings of ACL 2023 (Vol. 1: Long Papers)*, pp. 10883–10900. Anthology 2023.acl-long.609. arXiv ID not verified. — [ACL Anthology 2023.acl-long.609](https://aclanthology.org/2023.acl-long.609/)
- **Setup (§7.1):**
  - Sources: UD languages afr, ara, eng, fra, pcm, ron and wol. They were chosen by UD availability, proximity to Africa and family, with ron added because de Vries et al. found it the best UD source.
  - Backbone: AfroXLMR-base. The authors found no XLM-R-large adapters or SFTs online, and training them was too costly.
  - PEFT recipe: language adapters/SFTs are trained on small news-domain monolingual corpora (433KB–50.2MB), a task adapter/SFT on source labels, and the language module is swapped at test time. — [MasakhaPOS](https://aclanthology.org/2023.acl-long.609/)
- **PEFT vs full fine-tuning (§7.2, Fig. 1, Table 4):** "MAD-X and LT-SFT gives significantly better results than FT-Eval, the performance difference is over 10% accuracy on all languages." MAD-X beat LT-SFT especially with ron (+3.5), fra (+3.2), pcm (+2.9) and eng (+2.6) as sources. Average accuracy over 20 languages:
  - eng source: FT-Eval 52.6 / LT-SFT 63.4 / MAD-X 66.0
  - ron source: 53.1 / 63.5 / 67.0
  - eng+ron+wol multi-source: 56.7 / 66.8 / 68.8
  - eng+ron+wol+sna multi-source (Table 9): 61.1 / 72.1 / 71.8 — [MasakhaPOS, Table 4, Table 9](https://aclanthology.org/2023.acl-long.609/)
- **MAD-X depends on corpus size:** a wol adapter trained on 2.5MB of news only (MAD-X (N)) scored 45.2 average, below FT-Eval. Adding 2.7MB of Wikipedia (N+W) raised it to 65.7. — [MasakhaPOS, §7.2](https://aclanthology.org/2023.acl-long.609/)
- **Family and morphosyntax (§7.2):** wol transfers better than eng or ron to non-Bantu Niger-Congo languages (bbj, ewe, fon, ibo, mos, twi, yor), despite having 1.2k training sentences against 8k for ron and 12.5k for eng. "wol was not the best source language for Bantu languages probably because of the difference in language characteristics... Bantu languages are very morphologically-rich while non-Bantu Niger-Congo languages (like wol) are not. Our further analysis shows that sna was better in transferring to Bantu languages." Appendix G adds that kin and swa were tried as sources and "their performance was worse than sna." — [MasakhaPOS](https://aclanthology.org/2023.acl-long.609/)
- **Bantu-target accuracy by source (Tables 4 and 9, AfroXLMR-base; FT-Eval / MAD-X):**

  | Target | eng | sna | Best multi-source |
  |---|---|---|---|
  | zul | 48.8 / 60.9 | 67.9 / 69.8 | eng-ron-wol-sna LT-SFT 70.2 |
  | xho | 45.9 / 57.1 | 59.5 / 61.8 | |
  | kin | 63.9 / 70.9 | 73.7 / 75.0 | |
  | lug | 57.8 / 65.7 | 75.0 / 79.2 | |
  | nya | 59.0 / 70.1 | 69.3 / 70.6 | |
  | swa | 56.9 / 61.2 | 63.4 / 63.2 | |
  | tsn | 49.4 / 49.8 | 48.9 / 52.7 | |

  - Twi gets its best result from wol with LT-SFT (56.2), against 35.9 from eng with FT-Eval. — [MasakhaPOS, Tables 4 and 9](https://aclanthology.org/2023.acl-long.609/)
- **In-language:** AfroXLMR-large averages 89.4 accuracy across the 20 languages (Table 2). — [MasakhaPOS, Table 2](https://aclanthology.org/2023.acl-long.609/)
- **Conclusion (§8):** transfer "is particularly effective when pre-training includes a language that shares typological features with the target languages." — [MasakhaPOS](https://aclanthology.org/2023.acl-long.609/)
- **Limitations, as the authors state:** the paper covers the POS task only, and the best source "may not be the same for other NLP tasks". Data is news-domain only. Afro-Asiatic and Nilo-Saharan have one language each. — [MasakhaPOS, §9](https://aclanthology.org/2023.acl-long.609/)

### Inferences
- MasakhaPOS is the strongest African evidence that **morphosyntactic or typological similarity** matters for POS. Its evidence is qualitative: family (Bantu vs non-Bantu) and morphology are perfectly confounded in its source set, so it cannot separate typology from family, which is what RQ2 needs.
- tsn barely improves with any source (about 49–55). One plausible explanation, not tested by the authors, is that Setswana's disjunctive orthography segments words differently from conjunctively written zul, xho and sna. If so, orthographic convention is a typology-adjacent feature to encode alongside URIEL.
- Its PEFT methods are modular language plus task adapters (MAD-X, LT-SFT), not LoRA or AdaLoRA. The +10-point gain over full fine-tuning comes mostly from **target-language adaptation modules**, which a plain task-only LoRA does not have. That difference matters when comparing LoRA with full fine-tuning on these datasets.

### Gaps
- No MasakhaPOS transfer experiments use AfroXLMR-large or the 76L variant. Per-language in-language accuracies for AfroXLMR-large could not be confidently aligned to columns in the extracted Table 2.

---

## Q7. AfroXLMR and multilingual adaptive fine-tuning (MAFT), the 76L variant, and related African encoders

### Takeaway
AfroXLMR-large is XLM-R-large after MAFT on 17 African languages plus English, French and Arabic. It improved MasakhaNER 1.0 (plus xho) F1 by about 2.6–2.8 points over XLM-R-large. AfroXLMR-76 (SIB-200, EACL 2024) extends MAFT to 61 African languages with at least 10MB of text, plus NLLB-translated synthetic data for 34 low-data languages (21GB total). The exact language list and vocabulary changes of the Hugging Face "afro-xlmr-large-76L" checkpoint are not documented in the card.

### Cited Findings
- **Citation (full text read):** Jesujoba O. Alabi, David Ifeoluwa Adelani, Marius Mosbach, Dietrich Klakow. "Adapting Pre-trained Language Models to African Languages via Multilingual Adaptive Fine-Tuning." *Proceedings of COLING 2022*, pp. 4336–4349. Anthology 2022.coling-1.382. arXiv ID not verified. — [ACL Anthology 2022.coling-1.382](https://aclanthology.org/2022.coling-1.382/)
  - **Languages (§3.1):** the 17 African languages are Afrikaans, Amharic, Hausa, Igbo, Malagasy, Chichewa, Oromo, Naija, Kinyarwanda, Kirundi, Shona, Somali, Sesotho, Swahili, isiXhosa, Yorùbá and isiZulu, plus Arabic, French and English. Sources are mC4, BBC, VOA and African news sites. — [Alabi et al. 2022](https://aclanthology.org/2022.coling-1.382/)
  - **Method:** MLM continued pretraining with the original objective. Vocabulary reduction (removing non-African-script tokens, about 50% smaller) was applied only to the small model, AfroXLMR-small. AfroXLMR-large is "MAFT to XLM-R-large using the same training setup as XLM-R-base" (§5.4). — [Alabi et al. 2022](https://aclanthology.org/2022.coling-1.382/)
  - **NER (Table 7, average F1 over 13 languages):** XLM-R-large 80.8; XLM-R-large+LAFT (13 separate models) 83.2; AfroXLMR-large 83.4. The text says "+2.8 F1", but the table difference is 2.6, a minor inconsistency. The largest gains (+3.5 to +6.3) were for yor, luo, lug, kin, ibo and amh, including lug, luo and wol, which were not in MAFT. xho went from 72.4 to 72.9. — [Alabi et al. 2022, §5.4, Table 7](https://aclanthology.org/2022.coling-1.382/)
  - **PEFT zero-shot from English CoNLL-03 to MasakhaNER 1.0 (Table 8, average F1 excluding amh):** AfroXLMR-base with MAD-X 2.0 (news-domain language adapters) 77.0; AfroXLMR-base with LT-SFT 78.8; XLM-R-base with LT-SFT 77.3; mBERT with MAD-X (Wikipedia adapters) 69.9; fully supervised XLM-R-base 81.2. News-domain language modules beat Wikipedia ones by +4.2 (MAD-X) and +3.7 (LT-SFT). LT-SFT on AfroXLMR-base "sometimes give[s] better performance than the fully-supervised setting (e.g. ... kin and lug, wol yor)." These are 3-tag results (PER, ORG, LOC). — [Alabi et al. 2022, §6, Table 8](https://aclanthology.org/2022.coling-1.382/)
- **AfroXLMR-61 and AfroXLMR-76 (full text read):** David Ifeoluwa Adelani, Hannah Liu, Xiaoyu Shen, Nikita Vassilyev, Jesujoba O. Alabi, Yanke Mao, Haonan Gao, En-Shiun Annie Lee. "SIB-200: A Simple, Inclusive, and Big Evaluation Dataset for Topic Classification in 200+ Languages and Dialects." *Proceedings of EACL 2024* (18th Conference of the EACL); arXiv 2309.07445. Anthology page numbers not verified. — [arXiv 2309.07445](https://arxiv.org/abs/2309.07445)
  - **Appendix B:** AfroXLMR-61 is MAFT on 61 African languages with at least 10MB each (AfroXLMR corpus, MT560, Flores-200, Wikipedia; 17GB). AfroXLMR-76 adds NLLB translations of English news commentary (over 600k sentences) into 34 languages with under 10MB, 18 of which are already among the 61. The total is 21GB. — [SIB-200, App. B](https://arxiv.org/abs/2309.07445)
  - **SIB-200 Africa-centric average accuracy (Table 5):** AfroXLMR 68.4, AfroXLMR-61 70.7, AfroXLMR-76 74.1. AfroXLMR-76 gains most over AfroXLMR for Nilotic (+7.9), Atlantic-Congo (+7.4) and Mande (+4.5). AfroXLMR-61 gains +3.4 on average. — [SIB-200, §4](https://arxiv.org/abs/2309.07445)
  - **Appendix F:** a separate "AfroXLMR-76-script" adds 20K new SentencePiece tokens for N'ko and Tifinagh before MAFT. — [SIB-200, App. F](https://arxiv.org/abs/2309.07445)
- **Hugging Face card for Davlan/afro-xlmr-large-76L:** "an MLM adaptation of the expanded XLM-R-large model on 76 languages" from mC4, Wikipedia and OPUS, including 4 high-resource languages (not named). The card lists about 0.6B parameters and an MIT licence, cites SIB-200, and **gives no benchmark numbers and no language list**. — [HF model card](https://huggingface.co/Davlan/afro-xlmr-large-76L)
- **Related encoders (secondary; from citing papers, originals not read):**
  - AfriBERTa (Ogueji, Zhu & Lin, "Small data? No problem!...", MRL Workshop 2021, pp. 116–126): 126M parameters, 11 African languages, about 1GB of pretraining data. — [MasakhaNER 2.0, Table 3](https://aclanthology.org/2022.emnlp-main.298/); [SIB-200](https://arxiv.org/abs/2309.07445)
  - SERENGETI (Adebara et al., Findings of ACL 2023, pp. 1498–1537): 517 African languages and varieties; 278M parameters per SIB-200. — [RAIL 2026 paper](https://aclanthology.org/2026.rail-1.4/); [SIB-200](https://arxiv.org/abs/2309.07445)
- **Pretraining coverage of MasakhaNER 2.0 languages (Table 3):** XLM-R covers hau, swa and xho. AfroXLMR-base/large (20 languages) covers hau, ibo, kin, nya, pcm, sna, swa, xho, yor and zul. AfriBERTa covers hau, ibo, kin, pcm, swa and yor. — [MasakhaNER 2.0, Table 3](https://aclanthology.org/2022.emnlp-main.298/)

### Inferences
- For the 12 study languages, the original 20-language AfroXLMR-large saw zul, xho, sna, nya, kin, swa, yor and hau, but **not tsn, lug, wol or twi**. Sesotho, a close relative of Setswana, was included. Whether the 76L checkpoint adds tsn, lug, wol and twi is likely (they are larger African languages) but **not verified**. This must be checked because target inclusion in pretraining is the strongest known predictor (de Vries: +19.2 points; Idris et al. 2026: 25–27% higher F1).
- The card's "expanded XLM-R-large" and its ~0.6B parameter count, against 550M for XLM-R-large, are consistent with an expanded vocabulary such as the 20K-token script extension. This is an inference, not confirmed.
- The arithmetic in SIB-200 (61 languages plus 16 new) gives 77 African languages, while the card says 76 languages including 4 high-resource ones. The exact composition is unresolved.

### Gaps
- No paper found reports MasakhaNER 2.0 or MasakhaPOS results specifically for afro-xlmr-large-76L. No LoRA or AdaLoRA transfer results on AfroXLMR were found within this scope; PEFT-specific literature was outside this brief.

---

## Q8. 2023–2026 work on source-language selection among African/Bantu languages: does typology help?

### Takeaway
A burst of 2026 work, mostly from one group (Idris, Eiselen and Mitra) plus a Runyankore study, finds that informed selection beats random or English selection. No 2023–2026 African study shows syntactic typology beating family or geography:
- Geography leads for NER and POS in multi-source selection.
- Model-embedding similarity matches or beats URIEL in most setups.
- For AfroXLM-R specifically, URIEL **genetic** distance was the better predictor.
- In the Runyankore study, typology (URIEL syntax plus phonology) was moderately predictive (ρ≈0.4–0.53) but weaker than embedding measures.

### Cited Findings
- **[2026] Idris, Eiselen & Mitra (full text read).** "Comparing Source Language Selection Strategies for Multi-Source Cross-Lingual Transfer to African Languages." *RAIL 2026 @ LREC 2026*, pp. 31–40. Anthology 2026.rail-1.4. — [ACL Anthology 2026.rail-1.4](https://aclanthology.org/2026.rail-1.4/)
  - Setup: random, genetic (URIEL), geographic (URIEL) and embedding-similarity (cosine gap on FLORES-200) selection of K=3 sources. Data: MasakhaNER 2.0, MasakhaPOS and AfriSenti. Targets: hau, yor, swa, ibo and kin. Models: AfriBERTa, AfroXLMR and SERENGETI. Source pool: 19 languages for NER and POS. Each run is single and full fine-tuning. **Syntactic typology was not tested as a strategy.** — [Idris et al. 2026a](https://aclanthology.org/2026.rail-1.4/)
  - Table 2 averages (NER F1 / POS accuracy / sentiment F1): geographic .673 / .711 / .427; genetic .645 / .677 / .489; embedding .644 / .694 / .505; random .638 / .632 / .451. For AfroXLMR alone, **genetic beat geographic on NER (.707 vs .693)** and was close on POS (.711 vs .726). — [Idris et al. 2026a, Tables 2–3](https://aclanthology.org/2026.rail-1.4/)
  - Increasing K from 3 to 5 added 4.1 (NER) and 2.5 (POS) points. Embedding selection "concentrates on the Bantu cluster, providing redundant structural signal," whereas geographic selection gives structurally diverse regional sources (§4.3). — [Idris et al. 2026a](https://aclanthology.org/2026.rail-1.4/)
  - Limitation, as the authors state: total training data is not controlled. — [Idris et al. 2026a, §6](https://aclanthology.org/2026.rail-1.4/)
- **[2026] Idris, Mitra & Eiselen (full text read).** "Can Embedding Similarity Predict Cross-Lingual Transfer? A Systematic Study on African Languages." arXiv 2601.03168 (preprint). — [arXiv 2601.03168](https://arxiv.org/abs/2601.03168)
  - Setup: 816 single-seed runs over 12 languages (kin, lug, swa, xho, zul, wol, ibo, yor, amh, hau, luo, bam). Data: MasakhaNER 2.0 (132 pairs), MasakhaPOS (110 pairs) and AfriSenti. Models: AfriBERTa, AfroXLM-R (550M, the 17-language version) and SERENGETI. — [Idris et al. 2026b](https://arxiv.org/abs/2601.03168)
  - Cosine-gap and retrieval metrics predict transfer at ρ=0.4–0.6. Signs reverse when results are pooled across models (Simpson's paradox), so metrics must be validated per model. — [Idris et al. 2026b](https://arxiv.org/abs/2601.03168)
  - **Table 7, |ρ| of URIEL genetic distance vs cosine gap.** NER: AfriBERTa .27 vs .60, AfroXLM-R **.43 vs .37**, SERENGETI .40 vs .51. POS: AfriBERTa .45 vs .56, AfroXLM-R **.65 vs .49**, SERENGETI .45 vs .47. "For AfroXLM-R, consider URIEL linguistic features." Only genetic distance is reported in the comparison, although five URIEL distances (including syntactic) are described in the method. — [Idris et al. 2026b, §5.9, Table 7](https://arxiv.org/abs/2601.03168)
  - Seen targets get 25–27% higher F1 than unseen ones, and target inclusion matters more than source inclusion (§5.8). — [Idris et al. 2026b](https://arxiv.org/abs/2601.03168)
- **[2026] Idris, Eiselen & Mitra, Budget-Xfer (abstract only).** arXiv 2603.27651. Over 288 experiments with NER and sentiment on hau, yor and swa, multi-source beats single-source (Cohen's d 0.80–1.98) under a fixed data budget. Differences among multi-source strategies are non-significant, and random selection beat similarity-based selection for NER. — [arXiv 2603.27651](https://arxiv.org/abs/2603.27651)
- **[2026] Asiimwe, Meyer & Buys, "RunyaNER: Auxiliary Language Selection for Runyankore NER" (full text read).** arXiv 2609.37543 (preprint). — [arXiv 2609.37543](https://arxiv.org/abs/2609.37543)
  - Runyankore is a Great Lakes Bantu language not in AfroXLMR's MAFT set. Setup: 20 auxiliary languages; mBERT, XLM-R and Afro-XLMR; zero-shot and bilingual fine-tuning. — [RunyaNER](https://arxiv.org/abs/2609.37543)
  - "The strongest transfer consistently comes from Great Lakes Bantu languages (Luganda and Kinyarwanda), which are geographically and genealogically related." — [RunyaNER, §4.2](https://arxiv.org/abs/2609.37543)
  - **Table 4, Spearman ρ with NER F1 (n=20), URIEL syntactic plus phonological vectors**, columns mBERT 0-shot / multi, XLM-R 0-shot / multi, Afro-XLMR 0-shot / multi:
    - URIEL: 0.53\* / 0.51\* / 0.41 / 0.51\* / 0.52\* / 0.10
    - Embedding cosine: 0.60\*\* / 0.57\*\* / 0.64\*\* / 0.63\*\* / 0.49\* / 0.24
    - LinguaMeta (metadata): 0.24 / 0.34 / 0.34 / 0.18 / 0.56\* / 0.25
    - Conclusion: embedding measures are "a stronger predictor of transfer than metadata or typology." — [RunyaNER, §5.2, Table 4](https://arxiv.org/abs/2609.37543)
- **[2026] Ng, Rifandi, Khan & Lee, "Language Distances are Practical for Equitable Cross-Lingual Transfer" (partly read).** arXiv 2609.32331. The study covers 10 tasks including MasakhaNER, with XLM-R and mT5. Individual URIEL distances (typological, genetic, geographic) are task-dependent and least equitable across resource levels. Averaged "composite" distances reduce the inequality, and trained rankers (LightGBM, an MLP) nearly remove it. The authors recommend trained rankers when task transfer scores exist and composite distances otherwise. — [arXiv 2609.32331](https://arxiv.org/abs/2609.32331)

### Inferences
- **For RQ2:** recent African evidence favours geography (NER, POS), data or entity overlap (NER), genetic distance (with AfroXLM-R) or model embeddings over standalone syntactic typology. No study isolates morphological typology (noun-class system, prefixing/agglutination, conjunctive vs disjunctive orthography) as a source-selection feature among Bantu languages with AfroXLMR-large. That is a real gap, but the null or negative prior should be stated, and the hypothesis may be better framed as "does typology add predictive power beyond family and geography" (incremental R² or a likelihood-ratio test), not "typology beats family".
- The AfroXLM-R-specific results (genetic |ρ| .43 for NER and .65 for POS) suggest that AfroXLMR's MAFT language set makes genetic relatedness unusually predictive. Any typology test on AfroXLMR-large-76L needs family as a baseline covariate.
- Multi-source transfer (K=3–5) consistently helps (MasakhaNER 2.0 co-training +about 2–3 points; MasakhaPOS multi-source; RAIL K=5). A single-source design leaves performance on the table.
- None of the 2023–2026 selection studies use PEFT (LoRA, AdaLoRA or adapters) as the transfer mechanism. All use full fine-tuning, except MasakhaPOS and Alabi with MAD-X and LT-SFT. Whether selection rankings hold under LoRA rank-8 q/v adaptation is unstudied in this literature.

### Gaps
- The AfriSUD treebank paper (arXiv 2606.12708) appeared in search results with a claim that structurally closer sources transfer better for parsing. It was not opened and is unverified.
- Lim et al. (2024) on K=3 multi-source transfer is cited secondhand in RAIL 2026 and was not read.
- Budget-Xfer was read at abstract level only.
- No 2025–2026 study using isiZulu or isiXhosa as a transfer target with typology features was found beyond Idris et al. 2026b (genetic distance only).

---

## Q9 (synthesis). Which factors predict transfer success, and does typology beat family, geography or data overlap?

### Takeaway
Across general and African studies, the most consistent predictors are:
1. Whether the target, or a close relative, is in the encoder's pretraining data. This is the largest effect.
2. Data or entity overlap, especially for NER.
3. Geography and genetic relatedness.

Syntactic typology is a good predictor mainly for syntactic tasks (POS, parsing) in large, diverse samples (Lauscher; Blaschke). It is weak for NER (Lauscher r=.49; Beukman −0.23) and has never been shown to beat family in an African or Bantu setting.

### Cited Findings
- Pretraining inclusion of the target gives +19.2 POS accuracy points, the largest effect. — [de Vries et al. 2022, Table 1](https://aclanthology.org/2022.acl-long.529/)
- Seen African targets get 25–27% higher F1 than unseen ones. — [Idris et al. 2026b](https://arxiv.org/abs/2601.03168)
- For African NER, geography and entity overlap are the top LangRank features, and dataset size is not. — [MasakhaNER 2.0](https://aclanthology.org/2022.emnlp-main.298/)
- Data overlap correlates at R=0.73, genetic distance at −0.30, syntactic at −0.23 and geographic at −0.21. — [Beukman & Fokam 2023](https://aclanthology.org/2023.ijcnlp-main.14/)
- Same family adds +6.8 points against +1.3 for matched SOV order (POS). — [de Vries et al. 2022](https://aclanthology.org/2022.acl-long.529/)
- Syntactic similarity is the best single predictor for POS (r_avg .37) and parsing (.57), but closely related languages are always syntactically similar. — [Blaschke et al. 2025](https://aclanthology.org/2025.findings-acl.454/)
- With XLM-R, NER correlates with PHON (.80) and GEO (.77) far more than SYN (.49). For POS, PHON and GEO are selected over SYN in the meta-regression. — [Lauscher et al. 2020](https://aclanthology.org/2020.emnlp-main.363/)
- The match in family plus morphosyntax (Bantu vs non-Bantu) explains the best POS sources (sna for Bantu targets, wol for non-Bantu ones). — [MasakhaPOS](https://aclanthology.org/2023.acl-long.609/)
- Geographic selection is best for African NER and POS multi-source transfer. Genetic selection is best for AfroXLMR NER. — [Idris et al. 2026a](https://aclanthology.org/2026.rail-1.4/)

### Inferences
- A defensible version of RQ2: "Do morphological and typological features add explanatory power for source selection beyond family, geography, entity overlap and pretraining inclusion, under PEFT?" The prior literature makes "typology alone beats family" unlikely to hold, especially for NER.
- Design implications drawn from these studies:
  - Use mixed-effects models with target random effects (de Vries; Blaschke).
  - Include pretraining-inclusion and entity-overlap covariates (de Vries; MasakhaNER 2.0; Beukman).
  - Validate per model (Idris et al. 2026b on Simpson's paradox).
  - Include xho→zul and sna→zul pairs as positive controls. Published zero-shot NER is 82.1 and 69.4 F1 with mDeBERTaV3.

### Gaps
- No study found tests typology vs family for **PEFT-based** transfer (LoRA, AdaLoRA) on African languages. No study uses AfroXLMR-large-76L for transfer-language analysis.
