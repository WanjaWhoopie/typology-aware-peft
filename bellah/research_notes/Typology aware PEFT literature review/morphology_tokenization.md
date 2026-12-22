# Morphological complexity, subword tokenization and model performance, with a focus on agglutinative and Bantu languages and morphology-aware modelling

Notes compiled 21 Dec 2026. Coverage runs to Dec 2026. Work from 2025 and 2026 is tagged **[2025]** or **[2026]**.

Verification labels:
- **Full text read**: I extracted and read the PDF or HTML myself. Table and section pointers refer to that version.
- **Abstract only**: I saw only the abstract or landing page.
- **Secondary / snippet**: the claim comes from a search snippet or from another paper's description.

Where an Anthology ID could not be confirmed, it is marked "not verified". Read the arXiv versions noted here; a camera-ready may differ in numbers.

Study context, used only for the "relevance" notes:
- Model and methods: AfroXLMR-large-76L, which uses XLM-R's SentencePiece Unigram vocabulary, trained with LoRA, AdaLoRA and full fine-tuning.
- Data: MasakhaNER 2.0 and MasakhaPOS for 12 languages.
- Prior observations:
  - The tokenizer splits 88% of isiZulu words, rarely at morpheme boundaries.
  - Morfessor-segmented input or a swapped vocabulary lowered NER F1 by 3.9–7.0.
  - A different vocabulary raised NER transfer into isiZulu by 9.5–12.4 F1.

---

## Q1. Does morphological complexity explain worse model performance? (Gerz 2018; Park 2021; Arnett & Bergen 2025; Poelman et al. 2025)

### Takeaway
Morphology predicts language-modelling difficulty in word-level and BPE-based LMs: Gerz et al. found TTR r = 0.83 with perplexity, and Park et al. found BPE surprisal correlates ρ = 0.80 with type count. The effect shrinks a lot with character, Morfessor or FST units, and with byte-premium-matched training data (Arnett & Bergen). Poelman et al. (EMNLP 2025) show that every recent "morphology does or doesn't matter" conclusion is confounded by language set, tokenizer, data size and the perplexity metric. The defensible position for 2026 is that coarse morphological type is not an established cause of performance gaps. Data quantity and tokenizer, and possibly token-bigram ambiguity, are the better-supported proximate factors. None of the four core papers evaluates NER or POS, and only Arnett & Bergen (Zulu, one data point) and Park (a few Niger-Congo Bibles, including Shona) touch Bantu.

### Cited Findings

**Gerz, Vulić, Ponti, Reichart & Korhonen (2018).** "On the Relation between Linguistic Typology and (Limitations of) Multilingual Language Modeling." EMNLP 2018, pp. 316–327, Anthology D18-1029. **Full text read.** — [ACL Anthology](https://aclanthology.org/D18-1029/)
- **Setup.**
  - 50 languages from Wikipedia (Polyglot), chosen to add isolating, agglutinative and introflexive languages. The first 40K sentences per language were split 34K/3K/3K (§4).
  - Full-vocabulary, word-level prediction compared three models: KN5 n-gram, LSTM, and Char-CNN-LSTM (character-aware input, word output).
  - No Bantu language appears in the sample, judging by the language list in the extracted text. — [ACL Anthology](https://aclanthology.org/D18-1029/)
- **Corpus statistics predict perplexity.** Type-to-token ratio correlates with perplexity at Pearson r = 0.83 (p < 0.001); vocabulary size correlates more weakly at r = 0.64 (§6, "Results"). — [ACL Anthology](https://aclanthology.org/D18-1029/)
- **Coarse morphological type also predicts perplexity:** one-way ANOVA η² = 0.37 (p < 0.001). — [ACL Anthology](https://aclanthology.org/D18-1029/)
- **Fine-grained WALS-style features.**
  - Inflectional synthesis: medium effect, η² = 0.21.
  - Fusion: weak effect, η² = 0.09.
  - Exponence of nouns and verbs relates weakly to the gain from character input (η² = 0.07 and 0.04). — [ACL Anthology](https://aclanthology.org/D18-1029/)
- **Character input always helps.** Char-CNN-LSTM is best for 48 of 50 languages and beats the LSTM for 50 of 50 (§6). — [ACL Anthology](https://aclanthology.org/D18-1029/)
- **Table 3 type averages.** As I parse the extracted text (column alignment should be checked against the PDF), Char-CNN-LSTM test perplexity and TTR by type are:

  | Type | Perplexity | TTR |
  |---|---|---|
  | Isolating | ≈326 | 0.05 |
  | Fusional | ≈618 | 0.11 |
  | Introflexive | ≈1386 | 0.14 |
  | Agglutinative | ≈1727 | 0.16 |

  — [ACL Anthology](https://aclanthology.org/D18-1029/)
- **Limitations.**
  - The word-level, closed-unit setup builds data sparsity directly into the metric.
  - Corpora are comparable but not parallel.
  - Training-token counts are not controlled. Arnett & Bergen re-analysed the data and found the morphological-type effect survives that control: F(3,45) = 5.221, p = 0.004. — [arXiv 2411.14198](https://arxiv.org/abs/2411.14198)
- **Relevance.** This is the canonical "agglutinative = harder" citation. It concerns word-level perplexity, not subword-based NER or POS, so cite it as motivation, not as evidence for encoder fine-tuning.

**Park, Zhang, Haley, Steimel, Liu & Schwartz (2021).** "Morphology Matters: A Multilingual Language Modeling Analysis." TACL 9:261–276 (citation as given in Poelman et al.'s reference list). Read as arXiv 2012.06262. **Full text read.** — [arXiv](https://arxiv.org/abs/2012.06262)
- **Setup.**
  - 145 Bible translations in 92 languages from 22 families. Six are Niger-Congo; Shona is the one named in the text, which corrected a mis-coding of it.
  - LSTM LMs were trained on character, BPE, Morfessor, FST+BPE and FST+Morfessor segmentations.
  - The metric is surprisal per verse.
  - Morphology is measured two ways: 12 WALS features, and corpus measures (types, TTR, MATTR, mean word length).
  - Benjamini–Hochberg control gives a significance threshold of p ≤ 0.027. — [arXiv](https://arxiv.org/abs/2012.06262)
- **Character models vs BPE models (§5.1).**
  - With character models, no WALS feature is significantly associated with surprisal.
  - With BPE models, half the features are, including 21A Exponence and 23A Locus of Marking. — [arXiv](https://arxiv.org/abs/2012.06262)
- **Table 5: Spearman correlations with surprisal.** BPE correlates strongly with every corpus measure (p < 10⁻¹⁶). Morfessor correlations are moderate, and character-model correlations are weak or non-significant.

  | Measure | BPE | Morfessor | Character |
  |---|---|---|---|
  | Types | 0.80 | 0.50 | (no value in extracted text) |
  | TTR | 0.76 | 0.44 | (no value in extracted text) |
  | MATTR | 0.68 | 0.39 | 0.17* |
  | MLW | 0.61 | 0.30 | 0.06 (not significant) |

  — [arXiv](https://arxiv.org/abs/2012.06262)
- **Segmentation comparisons (§5.2, Fig. 1–2).**
  - Morfessor gives lower surprisal than BPE for 66 of 92 languages, and is worse than character units for only 12 of 92.
  - FST-based segmentation (FST+BPE or FST+Morfessor) gives the best surprisal for all 7 languages with an FST: Plains Cree, German, English, Finnish, Indonesian, Cuzco Quechua and Turkish. None is Bantu.
  - BPE beat characters only slightly, for 49 of 92 languages. — [arXiv](https://arxiv.org/abs/2012.06262)
- **Prefixing (§5.2).** For Morfessor models, WALS 26A "Prefixing vs. Suffixing" stays significant. Strongly prefixing languages have *lower* median surprisal than weakly suffixing ones. — [arXiv](https://arxiv.org/abs/2012.06262)
- **Limitations.** Results are intrinsic LM surprisal from LSTMs trained from scratch on a single domain (the Bible). FST coverage is 7 languages. There are no downstream tasks.
- **Relevance.**
  - The Morfessor gains are from *training from scratch* on Morfessor units. They do not imply that feeding Morfessor-segmented text to a model pretrained on SentencePiece units will help, which is consistent with the earlier-round observation of −3.9 to −7.0 F1.
  - The 26A result is a reminder that prefixing (as in Bantu) is not automatically "harder".

**Arnett & Bergen (2025).** "Why do language models perform worse for morphologically complex languages?" COLING 2025, pp. 6607–6623 (pages from Poelman et al.'s reference list; Anthology ID not verified). Read as arXiv 2411.14198v1; the camera-ready may differ. **Full text read.** **[2025]** — [arXiv](https://arxiv.org/abs/2411.14198)
- **They first confirm the gap exists, three ways.**
  - Re-analysis of Gerz et al. (§3.1): see above.
  - Multilingual models (§3.2): XGLM, BLOOM, mT0, MaLA and LLaMA2 on XStoryCloze, XCOPA, XNLI, XWinograd and SIB-200. Morphological type adds explanatory power after controlling for training-data proportion, family, model and task: χ²(3) = 149.16, p < 0.001.
  - Monolingual models (§3.3): 1,989 models from Chang et al. (2023) covering 252 languages, at 4.6M–29.5M parameters and 1M–1B tokens. Type is significant (χ²(3) = 28.809, p < 0.001), and still significant after adding family (χ²(3) = 3.3324, p = 0.02). — [arXiv](https://arxiv.org/abs/2411.14198)
- **H1, morphological alignment (§4).** MorphScore is introduced: for 22 languages, the recall of a single annotated morpheme boundary, taken from UD or UniMorph.
  - Agglutinative languages score *higher* than fusional ones: 66.3% vs 53.3% (t(20.874) = 2.950, p = .008).
  - MorphScore does not correlate with perplexity (F(1,13) = 0.323, p = 0.580).
  - Fertility and word length explain almost none of the MorphScore difference (adjusted R² = 0.021).
  - **Zulu** is the only Bantu language. It is labelled agglutinative, uses UniMorph data, and scores **0.541** with the Chang et al. monolingual SentencePiece tokenizer (Appendix A, Table 3). — [arXiv](https://arxiv.org/abs/2411.14198)
- **H2, tokenization quality (§5).** These tests use 63 languages and FLORES-200.
  - Agglutinative languages have higher corpus token count (sequences are 3.5% longer), but CTC does not correlate with perplexity (F(1,190) = 2.05, p = 0.154).
  - Rényi entropy is worse for agglutinative languages (0.547 vs 0.488) but explains little. In a partR2 analysis, morphological type has R² = 0.100 and Rényi entropy R² = 0.030, against a full-model R² of 0.144. — [arXiv](https://arxiv.org/abs/2411.14198)
- **H3, data measurement (§6).** The Goldfish models were trained on byte-premium-scaled data.
  - Perplexity is agglutinative 143.62 vs fusional 132.63, with t(137.36) = 1.180 and p = 0.077. The authors call this "not statistically significant".
  - They conclude: "no language is harder or easier for a language model to learn on the basis of its morphological typology", and that differences come from dataset size. — [arXiv](https://arxiv.org/abs/2411.14198)
- **Limitations (authors' own).**
  - Few languages have type annotations.
  - MorphScore checks one boundary per word, mixes inflectional and derivational boundaries, and draws on heterogeneous UD and UniMorph sources.
  - The byte-premium difference across types is only marginal (p = 0.0518). — [arXiv](https://arxiv.org/abs/2411.14198)
- **Relevance.**
  - This is the strongest "morphology is not the cause" citation.
  - For isiZulu, Zulu's 0.541 is below the agglutinative mean, but it rests on one boundary per word and a monolingual tokenizer, not XLM-R.

**Poelman, Bauwens & de Lhoneux (2025).** "Confounding Factors in Relating Model Performance to Morphology." EMNLP 2025 (main), pp. 7262–7287, Anthology 2025.emnlp-main.369, arXiv 2511.01380. **Full text read.** **[2025]** An extended abstract appeared at the MRL 2025 workshop (2025.mrl-main.14; secondary). — [ACL Anthology](https://aclanthology.org/2025.emnlp-main.369/); [arXiv](https://arxiv.org/abs/2511.01380)
- **Six confounds a valid experiment must control (§3).**
  1. The language set must stay constant across hypotheses.
  2. Coarse groupings need in-group agreement to be justified.
  3. The tokenization algorithm and its hyperparameters (ULM is more morphologically aligned than BPE).
  4. Vocabulary size relative to the data size for the tokenizer and for the LM.
  5. Corpus domain and comparability.
  6. The performance metric, including whether it is comparable across languages.

  — [arXiv](https://arxiv.org/abs/2511.01380)
- **Table 3a/3b: Arnett & Bergen's three hypotheses rest on different setups.**
  - Language sets differ: H1 uses 22 languages; H2 reports 63 but has 53; H3 reports 154 but has 149, because nulls were silently dropped in R. Only 3 languages appear in all three tests.
  - Tokenizers also differ: 32k vocabulary on 10k lines for H1 and H2, versus 50k on 100 MiB for H3. "Multiple experimental variables change per hypothesis, making it impossible to know what caused observed effects." — [arXiv](https://arxiv.org/abs/2511.01380)
- **MorphScore and alignment (§4.1).**
  - MorphScore is recall of a stem–suffix boundary, not full alignment.
  - Using MorphyNet full segmentations with Goldfish ULM tokenizers, suffix–suffix boundaries are missed much more often than stem–suffix boundaries, at an unpredictable rate (Table 1).
  - English (fusional) has the second-highest MorphScore, and five fusional languages outscore Turkish. — [arXiv](https://arxiv.org/abs/2511.01380)
- **Byte-premium conclusion (§4.3).**
  - Concluding from a p-value of 0.077 that there is no gap is not supported.
  - Because the byte-premium scaling, tokenizers, model sizes and languages all changed at once, the effect of byte premium cannot be isolated.
  - Comparing monolingual perplexities across different test sets and tokenizers is invalid in general (§4.4). — [arXiv](https://arxiv.org/abs/2511.01380)
- **New metrics (§5).** Token-bigram metrics (accessor variety, accessor uniqueness, entropic efficiency) are proposed and computed on EuroParl (21 languages) and FineWeb (63 languages).
  - Accessor variety recovers coarse groupings, with agglutinative languages highest, and reveals gradients within fusional languages.
  - Token-unigram metrics (MATTR, mean token length, Rényi efficiency) look "rather even" across languages on large corpora.
  - The authors "agree and re-confirm that token unigram metrics are poor explanations for the gap" but "disagree with the conclusion that dataset size explains away modeling difficulty caused by morphology" (Conclusion). — [arXiv](https://arxiv.org/abs/2511.01380)
- **Limitations.** There are no downstream tasks. Reference segmentations are scarce. The language sample is European-heavy, and no Bantu language is analysed.
- **Relevance.** Any claim in this study that "isiZulu is hard because it is agglutinative" will draw this critique. Keep tokenizer, data size and metric fixed when comparing languages, and avoid coarse binary type labels.

**Mielke et al. (2019)** reportedly found no difference between agglutinative and fusional languages. **Secondary**: I saw only Poelman et al.'s and Arnett & Bergen's descriptions and did not read the paper. — [arXiv 2511.01380](https://arxiv.org/abs/2511.01380)

### Inferences
- Across the four papers, the morphology effect is largest with word-level or BPE units (Gerz; Park, Table 5). It shrinks with character, Morfessor or FST units (Park) and with data matched by byte premium (Arnett & Bergen). So "morphology hurts" is at least partly "this unit or data choice handles morphology badly". This supports framing the study as being about how the model is adapted to typology, not about typology being inherently hard.
- None of these studies tests encoder fine-tuning on token-classification tasks (NER, POS). Extrapolating from them to MasakhaNER or MasakhaPOS requires care, and the study fills a real gap by testing it directly.
- Following Poelman et al., any cross-language comparison in the study should hold fixed the tokenizer, the training-set size (or report it as a covariate), and the metric (per-language F1 on the same split protocol). Prefer gradient typology features, such as WALS 26A prefixing, noun-class count, or Nakashole's MoI (Q5), over a binary agglutinative/fusional label.

### Gaps
- None of the four papers includes isiXhosa, chiShona, Chichewa, Setswana, Kinyarwanda, Luganda or Kiswahili with a morphological analysis. Zulu appears only as one MorphScore value. Park's Niger-Congo Bibles are not broken out by language in the text I read.
- The COLING 2025 camera-ready of Arnett & Bergen may differ from arXiv v1. I did not compare them, and its Anthology ID is not verified.
- I did not read Mielke et al. (2019) or Cotterell et al. (2018) directly.

---

## Q2. Tokenizer quality and downstream performance: fertility and continued words, unfairness across languages, and morphologically aligned tokenization (including null results)

### Takeaway
- In Rust et al. (ACL 2021), tokenizer quality (fertility and the proportion of continued words) is roughly as important as pretraining size for downstream performance. That holds mainly for QA and dependency parsing; NER and POS were the least tokenizer-sensitive tasks (ρ ≈ 0.28 and 0.09).
- Petrov et al. (NeurIPS 2023) show large cross-language length premiums, but attribute them to tokenizer training data and scripts, not to morphology.
- Evidence that morphologically aligned tokenization helps downstream is mixed, and weakens at scale:
  - Positive: Hofmann 2021 and 2022 (English, word-level semantic tasks); MorphPiece (English, preliminary); Vemula 2025 (Telugu, moderate for POS and NER).
  - Null or negative: Arnett, Hudspeth & O'Connor 2025 (70 languages, R² ≈ 0.02 with a *negative* slope); Lopardo et al. 2026 (no single intrinsic metric predicts downstream performance).

### Cited Findings

**Rust, Pfeiffer, Vulić, Ruder & Gurevych (2021).** "How Good is Your Tokenizer? On the Monolingual Performance of Multilingual Language Models." ACL-IJCNLP 2021 (Anthology ID not verified). Read as arXiv 2012.15613v2. **Full text read.** — [arXiv](https://arxiv.org/abs/2012.15613)
- **Setup.**
  - 9 languages: AR, EN, FI, ID, JA, KO, RU, TR, ZH.
  - 5 tasks: NER, sentiment analysis, QA, dependency parsing (UDP) and POS.
  - mBERT is compared with monolingual BERTs.
  - To disentangle data from tokenizer, new monolingual models were trained on identical data with a monolingual or the mBERT tokenizer. mBERT was also given a monolingual tokenizer, with new embeddings and continued training.
  - Two metrics, both following Ács 2019: **subword fertility**, the mean number of subwords per word, and **proportion of continued words**, the share of words split into two or more pieces. — [arXiv](https://arxiv.org/abs/2012.15613)
- **Fertility (§4.2, Fig. 1).** mBERT's fertility is similar to the monolingual models' for EN, ID, JA and ZH, but much higher for AR, FI, KO, RU and TR. Its proportion of continued words is more than twice the monolingual model's for ID. — [arXiv](https://arxiv.org/abs/2012.15613)
- **Monolingual tokenizer results (§4.3, Table 3).**
  - The monolingual tokenizer wins in 38 of 48 task × model × language settings.
  - Replacing only mBERT's tokenizer improves mBERT in 20 of 24 language–task settings.
  - For NER, models with multilingual tokenizers score "competitively or higher … in half of the cases".
  - POS shows the smallest gap, at most 0.4% accuracy.
  - The largest gaps are QA (6.1 EM / 4.4 F1 in ID), SA (2.2% in TR) and NER (1.7 F1 in AR). — [arXiv](https://arxiv.org/abs/2012.15613)
- **Correlation analysis (Fig. 3, read from extracted figure text).** Spearman ρ between a relative decrease in continued-word proportion (and in fertility) and the relative gain in downstream performance:

  | Predictor | All | NER | POS | QA | SA | UDP |
  |---|---|---|---|---|---|---|
  | Continued-word proportion / fertility | 0.36 | 0.28 | 0.09 | 0.69 | 0.37 | 0.48 |
  | Pretraining size | 0.38 | 0.21 | 0.50 | 0.62 | 0.39 | 0.65 |

  The text says the correlation "is weaker for NER and POS tagging". — [arXiv](https://arxiv.org/abs/2012.15613)
- **Adapters (§4.4, Table 4).** Adapters improve on mBERT in 18 of 24 settings, "13 of which can be attributed to the improved … tokenizer". — [arXiv](https://arxiv.org/abs/2012.15613)
- **Limitations.** There are few data points for the correlations (the authors say so), no African languages, and only mBERT (not XLM-R) as the multilingual model.
- **Relevance.**
  - The "88% of isiZulu words split" figure is Rust's *proportion of continued words*, so report it under that name, alongside fertility.
  - Rust's NER and POS results predict small and inconsistent effects from input-level changes, which is consistent with the earlier-round null and negative input manipulations.

**Petrov, La Malfa, Torr & Bibi (2023).** "Language Model Tokenizers Introduce Unfairness Between Languages." NeurIPS 2023, arXiv 2305.15425. **Full text read.** — [arXiv](https://arxiv.org/abs/2305.15425)
- **Setup.** The *tokenization premium* is the ratio of token counts for parallel FLORES-200 sentences, relative to English.
- **Findings.**
  - Premiums reach up to 15× (Shan, for ChatGPT/GPT-4's cl100k).
  - Byte- and character-level models still show more than 4× differences.
  - For XLM-R (Table 4): Shan 4.43, Kabiyè 2.98, Central Kanuri 2.60 and Uyghur 1.41, against English 1.00. — [arXiv](https://arxiv.org/abs/2305.15425)
- **No morphology analysis.** The disparities are attributed to tokenizer training data and script, not morphology. The paper argues for "multilingual tokenization parity". — [arXiv](https://arxiv.org/abs/2305.15425)
- **Limitation for this study.** The main tables list no Bantu language for XLM-R. Zulu appears only in Fig. 2, the RoBERTa timing plot.
- **Relevance.** Use Petrov as the citation for cost and length disparity, not for morphology.

**Hofmann, Pierrehumbert & Schütze (2021).** "Superbizarre Is Not Superb: Derivational Morphology Improves BERT's Interpretation of Complex Words." ACL-IJCNLP 2021, Anthology 2021.acl-long.279. **Full text read.** — [ACL Anthology](https://aclanthology.org/2021.acl-long.279/)
- **Setup.** BERT is fine-tuned to predict a semantic class (sentiment or topicality) for English derivatives from Amazon, ArXiv and Reddit. WordPiece segmentation is compared with derivational segmentation (DelBERT), which uses BERT's existing vocabulary. Results are averaged over 20 seeds. — [ACL Anthology](https://aclanthology.org/2021.acl-long.279/)
- **Results (Table 2, test F1, DelBERT vs BERT).** Amazon .639 vs .624; ArXiv .723 vs .700; Reddit .701 vs .664. — [ACL Anthology](https://aclanthology.org/2021.acl-long.279/)
- **Prefixes vs suffixes.** DelBERT's accuracy gain is almost twice as large for **prefixes** (µ = .023) as for suffixes (µ = .013), a significant difference (Welch t(82.97) = 2.94, p < .01). — [ACL Anthology](https://aclanthology.org/2021.acl-long.279/)
- **Limitation.** English only, derivational morphology only, word-level probing tasks.
- **Relevance.**
  - The larger benefit for prefixed words matters for prefix-heavy Bantu morphology. It suggests misalignment at the *left* edge may be especially costly.
  - The intervention re-segmented into existing vocabulary items, which differs from the earlier-round Morfessor input.

**Hofmann, Schütze & Pierrehumbert (2022).** "An Embarrassingly Simple Method to Mitigate Undesirable Properties of Pretrained Language Model Tokenizers" (FLOTA). ACL 2022 (short), pp. 385–393. **Abstract only.** — [ACL Anthology](https://aclanthology.org/2022.acl-short.43/)
- FLOTA keeps the pretrained vocabulary but segments greedily by longest tokens to preserve morphological structure. It is reported to improve text classification for BERT, GPT-2 and XLNet, and robustness to whitespace noise. I did not verify numbers or languages. — [ACL Anthology](https://aclanthology.org/2022.acl-short.43/)
- **Relevance.** FLOTA is a precedent for changing segmentation at fine-tuning time without retraining the vocabulary. A FLOTA-style ablation on isiZulu NER would test the "change the input" route without introducing out-of-vocabulary units.

**Jabbar (2023).** "MorphPiece: A Linguistic Tokenizer for Large Language Models." arXiv 2307.07262, labelled "Preliminary work. Under review". **Full text skimmed.** — [arXiv](https://arxiv.org/abs/2307.07262)
- A tokenizer partly based on MorphyNet morphological segmentation is used to train a GPT-2-size model, MorphGPT, from scratch. It is compared with OpenAI's released GPT-2 on perplexity, zero-shot GLUE, MTEB and FLOTA. The paper reports "comparable or superior performance … despite being trained for about half the training iterations". — [arXiv](https://arxiv.org/abs/2307.07262)
- **Limitations.**
  - English only.
  - The baseline is the released GPT-2, which was trained on WebText for an estimated 400–500k steps (§4), not a same-data BPE control. The tokenizer effect is therefore confounded with training differences (my reading).

**Batsuren, Vylomova, Dankers, Delgerbaatar, Uzan, Pinter & Bella (2024).** "Evaluating Subword Tokenization: Alien Subword Composition and OOV Generalization Challenge." arXiv 2404.13292; venue not stated on the arXiv page. **Abstract only.** — [arXiv](https://arxiv.org/abs/2404.13292)
- The UniMorph Labeller (reported 98% accuracy) classifies tokenizations as "morphological" or "alien". On an OOV generalization benchmark, "alien" tokenization generalizes worse than morphological tokenization for semantic compositionality in ALBERT, BERT, RoBERTa and DeBERTa. — [arXiv](https://arxiv.org/abs/2404.13292)

**Arnett, Hudspeth & O'Connor (2025).** "Evaluating Morphological Alignment of Tokenizers in 70 Languages." arXiv 2507.06378, ICML 2025 Tokenization Workshop per the ICML virtual-site listing. **Most of the HTML full text read** (about 100k of 108k characters). **[2025]** — [arXiv](https://arxiv.org/abs/2507.06378); [ICML](https://icml.cc/virtual/2025/47773)
- **Setup.**
  - MorphScore is revised to report boundary precision and recall and subword-level precision, recall and F1, with optional frequency weighting and optional inclusion of one-token words.
  - Datasets cover 86 languages, 70 of which are analysed.
  - Tokenizers: BLOOM, Gemma3, Llama2, Llama3 and XGLM.
  - Seven tasks, including XCOPA, XNLI, SIB-200 and MultiBLiMP. — [arXiv](https://arxiv.org/abs/2507.06378)
- **Results.**
  - Recall adds explanatory power beyond parameters and data proportion (χ²(1) = 391.42, p < 0.001), but explains R² = 0.024 of performance variance. Precision explains R² = 0.005.
  - The relationship is **negative**: better alignment goes with slightly worse performance (Fig. 2).
  - Conclusion: alignment "does not explain very much variance in model performance". — [arXiv](https://arxiv.org/abs/2507.06378)
- **Limitations.**
  - European languages are over-represented. No Bantu language is included; the only African entries are Wolof and Afrikaans.
  - Only large decoder LMs are studied, with no encoders or XLM-R.
  - Morphology coverage is mostly inflectional.
- **Relevance.** This is the main 2025 null result: misalignment with morphemes, as in the 88% observation, should not be presented as a demonstrated cause of low scores.

**Vemula, Sharma & Krishnamurthy (2025).** "Rethinking Tokenization for Rich Morphology: The Dominance of Unigram over BPE and Morphological Alignment." IJCNLP-AACL 2025 Student Research Workshop (2025.ijcnlp-srw.20), arXiv 2508.08424. **Abstract only.** **[2025]** — [arXiv](https://arxiv.org/abs/2508.08424); [ACL Anthology](https://aclanthology.org/2025.ijcnlp-srw.20)
- **Setup.** A gold Telugu segmentation set (600 derivational and 7,000 inflectional forms); Telugu is compared with Hindi and English; BERT-style models.
- **Findings (abstract).**
  - Tokenizer *algorithm* is the most significant factor, with Unigram beating BPE in most settings.
  - Alignment correlates positively but **moderately** with POS, NER and dependency parsing.
  - Morphological pre-segmentation "significantly boost[s]" BPE but **not Unigram**. — [arXiv](https://arxiv.org/abs/2508.08424)
- **Relevance.** XLM-R and AfroXLMR use a SentencePiece Unigram model. This abstract-level finding predicts that Morfessor-style pre-segmentation will not help a Unigram-vocabulary model, which matches the earlier-round result.

**Lopardo, Salim, Srivastava, Jiang, Sharma & Arnett (2026).** "No Single Tokenizer Feature Reliably Predicts Downstream Language Model Performance." arXiv 2610.21679 (Oct 2026); accepted to Findings of EMNLP 2026 per the arXiv comments. **Abstract only.** **[2026]** — [arXiv](https://arxiv.org/abs/2610.21679)
- About 200 LMs trained on 9 languages were tested. None of the proposed intrinsic tokenizer metrics "consistently predicts downstream performance" across model families, tasks and languages. A new linguistically grounded metric is proposed. The abstract does not say which metrics were tested. — [arXiv](https://arxiv.org/abs/2610.21679)

**XLM-V (Liang, Gonen, Mao, Hou, Goyal, Ghazvininejad, Zettlemoyer & Khabsa, 2023).** "XLM-V: Overcoming the Vocabulary Bottleneck in Multilingual Masked Language Models." EMNLP 2023, arXiv 2301.10472. **Abstract only.** — [arXiv](https://arxiv.org/abs/2301.10472)
- A one-million-token vocabulary that allocates per-language capacity gives shorter, "more semantically meaningful" tokenizations. The abstract reports that XLM-V beats XLM-R by **11.2% absolute on MasakhaNER**, and by 5.8% on AmericasNLI. — [arXiv](https://arxiv.org/abs/2301.10472)
- **Relevance.** Vocabulary capacity matters a lot for African NER *when the model is pretrained with that vocabulary*. This contrasts with swapping vocabularies at fine-tuning time.

**Ács, Kádár & Kornai (2021).** "Subword Pooling Makes a Difference." EACL 2021, Anthology 2021.eacl-main.194, arXiv 2102.10864. **Abstract only / secondary.** — [ACL Anthology](https://aclanthology.org/2021.eacl-main.194/)
- **Setup.** mBERT and XLM-R on 9 typologically diverse languages, for morphological probing, POS and NER.
- **Findings (abstract).**
  - For morphological tasks, the common first-subword pooling performs worst and attention pooling best.
  - For POS and NER, a small LSTM over the subwords works best.
  - mBERT beats XLM-R on NER in all 9 languages. — [ACL Anthology](https://aclanthology.org/2021.eacl-main.194/)
- **Relevance.** This is a fine-tuning-configuration lever that interacts with typology; see the Q4 and Q5 inferences.

**Positive and null precedents listed by Arnett & Bergen (§2.2; secondary, not individually verified).**
- Morphologically aligned tokenization helped for English, Korean, Latvian, Arabic, Japanese, Hebrew, Kinyarwanda (KinyaBERT) and Uyghur.
- No benefit was found for German and Czech, Nepali, Sinhala and Kazakh (Saleva & Lignos 2021), Korean, Turkish and Spanish.
- Uzan et al. (2024) report that BPE, best on compression, has the least morphological tokens. — [arXiv 2411.14198](https://arxiv.org/abs/2411.14198)

**Snippet-level 2026 items (not opened).** **[2026]**
- arXiv 2608.17325, on jointly optimizing tokenization and LM. Per the snippet, ULM performs better downstream and recovers more morphologically aligned subwords. — [arXiv](https://arxiv.org/pdf/2608.17325v1)
- arXiv 2601.18536, which proposes an IBM-Model-1 alignment between subwords and morpho-syntactic features. — [arXiv](https://arxiv.org/html/2601.18536)

### Inferences
- Across studies, NER and POS are among the *least* tokenizer-sensitive downstream tasks (Rust Fig. 3; Ács for pooling). Better segmentation alone is not expected to move token-classification F1 much. Configuration choices downstream of the tokenizer (pooling, label alignment, which layers and modules are adapted) are plausible higher-leverage places for typology to act. This supports the study's hypothesis but is not evidence for it.
- "Morphologically aligned input helps" holds mostly when (a) models are pretrained with that segmentation (Park, KinyaBERT, MorphPiece, XLM-V), or (b) the re-segmentation uses existing vocabulary items (DelBERT, FLOTA). The earlier-round manipulation, foreign Morfessor units or a different vocabulary on a model pretrained with SentencePiece Unigram, falls into neither case. The literature therefore predicts the observed drop of −3.9 to −7.0 F1.
- Report the 88% figure as Rust's "proportion of continued words" together with fertility. If alignment is claimed, measure boundary *precision and recall* (Arnett, Hudspeth & O'Connor 2025) against gold Nguni segmentations (Moeng 2021; Gaustad & Puttkammer 2022). Separate the prefix–stem boundary from the others, because MorphScore-style metrics mostly test stem–suffix boundaries (Poelman §4.1).

### Gaps
- No study I found measures morphological alignment of the *XLM-R or AfroXLMR* SentencePiece vocabulary for any Bantu language. The 88% isiZulu observation appears to have no direct precedent.
- I did not open full texts of FLOTA, Batsuren 2024, Vemula 2025, XLM-V, Ács 2021 or Lopardo 2026, so their numbers come from abstracts.
- I did not verify Goldman et al. (2024) on compression vs performance, Schmidt et al. (2024) "Tokenization Is More Than Compression", or Ali et al. (2024) "Tokenizer Choice…". They are relevant to the compression debate but were not checked.

---

## Q3. Bantu and Nguni specifics: KinyaBERT, Meyer & Buys, Nguni segmentation resources, and tokenization of Bantu languages in multilingual models

### Takeaway
- KinyaBERT shows that morphology helps Kinyarwanda NER only when built into the architecture and pretraining. It reaches 77.2 test F1, against 74.8 for a same-data BPE BERT. Simply feeding morpheme sequences to a standard BERT (BERT_MORPHO, 72.8) did *worse* than BPE.
- For Nguni languages:
  - Supervised surface segmentation is essentially solved (CRF F1 ≈ 97% for isiZulu; Moeng et al. 2021).
  - Standard unsupervised subword tokenizers recover under half of isiZulu morpheme boundaries (ULM F1 44.5, BPE 41.9; Meyer & Buys 2022).
  - Learned segmentation gives only small LM gains (BPC 1.21 vs 1.22).
- Recent fertility audits (2025–2026) consistently put Nguni languages among the most fragmented, at about 2.6–2.75 tokens per word on modern LLM tokenizers. None measures XLM-R, and none separates tokenizer effects from data scarcity.

### Cited Findings

**Nzeyimana & Niyongabo Rubungo (2022).** "KinyaBERT: a Morphology-aware Kinyarwanda Language Model." ACL 2022 (long), Anthology 2022.acl-long.367, arXiv 2203.08459. **Full text read.** — [ACL Anthology](https://aclanthology.org/2022.acl-long.367/); [arXiv](https://arxiv.org/abs/2203.08459)
- **Morphological analyzer (§2.1).** A rule-based analyzer outputs, for each word, a stem, zero or more affixes and a POS tag. A classifier trained on a stemming dataset disambiguates competing analyses, and a phrase-level POS tagger with hand-set precedence weights is added. BPE is used only for tokens the analyzer cannot handle, such as misspellings and foreign words. — [arXiv](https://arxiv.org/abs/2203.08459)
- **Two-tier architecture (§2.2, Fig. 1).**
  - A small morphology encoder runs over each word's units: POS tag, stem and affixes, with no positional encoding across morphemes.
  - Its outputs are concatenated with the stem embedding and fed to a sentence-level transformer.
  - The pretraining objective predicts stems and affixes. KinyaBERT_ADR predicts affixes individually (101M parameters); KinyaBERT_ASC predicts affix sets (105M; 34K sets). — [arXiv](https://arxiv.org/abs/2203.08459)
- **Training data and baselines.** Pretraining used 2.4 GB of Kinyarwanda (390M tokens, 16M sentences; Table 2) for 32K steps. Baselines were BERT_BPE (120M, same data), BERT_MORPHO (127M, the morpheme sequence fed to a standard BERT, with 30% masking) and XLM-R base (270M, not pretrained on Kinyarwanda). Each result averages 10 fine-tuning runs. — [arXiv](https://arxiv.org/abs/2203.08459)
- **Table 4, NER on the MasakhaNER 1.0 Kinyarwanda subset (micro F1).**

  | Model | Test F1 | Dev F1 |
  |---|---|---|
  | XLM-R | 71.8 ± 1.5 | 80.3 |
  | BERT_BPE | 74.8 ± 0.8 | 83.4 |
  | BERT_MORPHO | 72.8 ± 0.9 | 83.2 |
  | **KinyaBERT_ADR** | **77.2 ± 1.0** | 87.1 |
  | KinyaBERT_ASC | 76.3 ± 0.5 | 86.2 |

  — [arXiv](https://arxiv.org/abs/2203.08459)
- **Inconsistent gain figure.** §4 says KinyaBERT_ADR is "about 3.2% better average F1" (77.2/74.8 = +3.2% relative, +2.4 absolute), while the abstract says "by 2% in F1". Cite the table values. — [arXiv](https://arxiv.org/abs/2203.08459)
- **Other tasks.**
  - Machine-translated GLUE: KinyaBERT_ASC is +4.3% average over the strongest baseline.
  - NEWS classification (Table 5, test): BERT_BPE 88.3 vs KinyaBERT 88.0, so there is no test gain.
  - Ablation (Table 6): STEM→STEM (no affixes) reaches NER dev 86.6, against 87.1 for ADR. Affix information helps on large tasks and is "mixed" on others. — [arXiv](https://arxiv.org/abs/2203.08459)
- **The authors' key point:** "having just a morphological analyzer is not enough: BERT_MORPHO still under-performs even though it uses morphological tokenization." — [arXiv](https://arxiv.org/abs/2203.08459)
- **Limitations.** It needs a hand-built analyzer for one language. The multilingual baseline is XLM-R base without Kinyarwanda. Gains are modest on classification.
- **Relevance.**
  - This is the closest within-family precedent for the earlier-round finding that morpheme-segmented input to a standard transformer underperforms subword input on NER (BERT_MORPHO −2.0 F1 vs BPE).
  - Morphology helped only when the model was *built and pretrained* around it.

**Meyer & Buys (2022).** "Subword Segmental Language Modelling for Nguni Languages." Findings of EMNLP 2022 (venue as given in the brief; Anthology ID not verified), arXiv 2210.06525. **Full text read.** — [arXiv](https://arxiv.org/abs/2210.06525)
- **Model.** The SSLM learns segmentation jointly with autoregressive LM training by marginalising over segmentations. Each segment's probability mixes a character generator and a lexicon (§3).
- **Data.** isiXhosa, isiZulu, isiNdebele and Siswati, with isiZulu at 3.1M training tokens (Table 3).
- **Language-modelling results (Table 2, test BPC; lower is better).**

  | Language | Char-LSTM | BPE-LSTM | ULM-LSTM | SSLM |
  |---|---|---|---|---|
  | isiZulu | 1.26 | 1.22 | 1.27 | **1.21** |
  | Average | 1.32 | 1.30 | 1.31 | **1.28** |

  SSLM is best on average but within about 0.02 BPC of BPE. — [arXiv](https://arxiv.org/abs/2210.06525)
- **Morpheme boundary identification (Table 5).** Evaluated against NCHLT gold annotations of about 3,500 words per language. Boundary F1 for **isiZulu**:

  | Method | Boundary F1 |
  |---|---|
  | BPE | 41.88 |
  | ULM | 44.52 |
  | Morfessor | 34.54 |
  | Entropy-based Transformer | 50.79 |
  | SSLM | 49.95 |
  | Word-level SSLM | **59.49** |

  — [arXiv](https://arxiv.org/abs/2210.06525)
- **Limitations.** Intrinsic evaluation only, with no downstream NER or POS. Monolingual models trained from scratch. Small corpora.
- **Relevance.**
  - A monolingual Unigram tokenizer, the same algorithm family as XLM-R's, recovers only about 44.5 F1 of isiZulu morpheme boundaries. This supports the 88% / "rarely at morpheme boundaries" observation from an independent source.
  - Learning better segmentation buys little in LM quality.

**Moeng, Reay, Daniels & Buys (2021).** "Canonical and Surface Morphological Segmentation for Nguni Languages." arXiv 2104.00767; published venue not verified (possibly SACAIR 2021). **Full text read.** — [arXiv](https://arxiv.org/abs/2104.00767)
- **Data.** NCHLT annotated corpora. isiZulu has 17,778 / 1,777 / 3,298 train/dev/test words (Table 1). 45% of words' canonical segmentations differ from their surface segmentation. — [arXiv](https://arxiv.org/abs/2104.00767)
- **Surface segmentation (Table 4).** A feature-based CRF reaches 97.35 F1 for isiZulu (97.14 average over 4 languages), against 96.64 for a Bi-LSTM-CRF.
- **Canonical segmentation (Table 2).** A Transformer reaches 74.06 F1 for isiZulu (72.54 average).
- **Unsupervised.** An entropy-based character LSTM does not beat Morfessor, and on some languages neither beats a random baseline. — [arXiv](https://arxiv.org/abs/2104.00767)
- **Relevance.** A near-gold isiZulu, isiXhosa, isiNdebele and Siswati surface segmenter exists. Use it to *measure* the alignment of AfroXLMR's tokens with prefix and stem boundaries, as a diagnostic, rather than as model input.

**Gaustad & Puttkammer (2022).** "Linguistically annotated dataset for four official South African languages with a conjunctive orthography: IsiNdebele, isiXhosa, isiZulu, and Siswati." *Data in Brief* 41:107994, DOI 10.1016/j.dib.2022.107994. **Secondary / snippet only**; I did not read the full text. — [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8914324/)
- Per search snippets:
  - Government-domain (gov.za) text, parallel with English.
  - Three annotation layers: morphology, POS and lemma.
  - Released under CC BY 4.0 with train/test splits.
  - At least about 50k tokens per language.
  - Also in the SADiLaR repository (handle 20.500.12185/546). — [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8914324/); [SADiLaR](https://repo.sadilar.org/handle/20.500.12185/546)

**MasakhaPOS (Dione, Adelani, Nabende, Alabi, et al., 2023).** "MasakhaPOS: Part-of-Speech Tagging for Typologically Diverse African Languages." ACL 2023 (Anthology ID not verified), arXiv 2305.13989. **Full text read for §5 and the transfer sections.** — [arXiv](https://arxiv.org/abs/2305.13989)
- **Annotation decisions on word boundaries (§5.1).**
  - The UD "syntactic word" is the unit. Agglutinated forms such as chiShona *ndakazomuona* ('I eventually saw him': subject concord, aspect, auxiliary, object concord, stem) are kept as one token, because UD "does not attempt to segment words into morphemes".
  - Clitics are split in Hausa, Igbo, **isiZulu**, Kinyarwanda, Wolof and Yorùbá where they correspond to separate syntactic words.
  - In **Setswana**, the reverse problem arises: multitoken words such as relative markers ("yo o"), from its disjunctive orthography. — [arXiv](https://arxiv.org/abs/2305.13989)
- **Noun-class prefixes (§3).** In isiXhosa, "adding the class prefix can change the grammatical category of the word". — [arXiv](https://arxiv.org/abs/2305.13989)
- **Zero-shot transfer with PEFT (§7, Table 4).**
  - MAD-X and LT-SFT beat plain fine-tuning transfer by more than 10% accuracy on all languages.
  - The best source languages were eng, ron and wol. Wolof is better for non-Bantu West African targets.
  - Multi-source MAD-X reaches 68.8% average.
  - MAD-X is sensitive to the size of the language-adapter corpus. — [arXiv](https://arxiv.org/abs/2305.13989)
- **Relevance.**
  - The orthographic convention, conjunctive Nguni versus disjunctive Setswana, changes what one "word" is. That is a typology-relevant variable for both tokenization statistics and token-classification labels in the 12-language set.
  - PEFT already gives large transfer gains on MasakhaPOS.

**Lundin, Zhang, Karim, Louzan, Wei, Carroll & Adelani (2025/2026).** "The Token Tax: Systematic Bias in Multilingual Tokenization." arXiv 2509.05486. Listed in AfricaNLP 2026 proceedings as 2026.africanlp-main.10 (per search result; Anthology page not opened). **HTML full text read via summary extraction.** **[2025/2026]** — [arXiv](https://arxiv.org/abs/2509.05486); [ACL Anthology](https://aclanthology.org/2026.africanlp-main.10)
- **Setup.** 16 African languages on AfriMMLU. Fertility is measured as tokens per word with each model's own tokenizer, for 10 models in the regressions (11 evaluated); o1 is excluded because its tokenizer is not public.
- **Fertility values.** Reported examples: Zulu 2.6, Swahili 2.8. — [arXiv](https://arxiv.org/abs/2509.05486)
- **Results (Table 1, §4.2).**
  - All 50 model × subject slopes of accuracy on fertility are negative, ranging from −0.002 to −0.185.
  - 24 of 50 are significant at p < .05, and 12 survive FDR correction.
  - R² ranges from 0.000 to 0.523, with 14 regressions below 0.10. — [arXiv](https://arxiv.org/abs/2509.05486)
- **Caveat stated by the authors.** Fertility is "not independent of language resource level", so tokenization effects cannot be separated from data availability. The analysis is correlational. — [arXiv](https://arxiv.org/abs/2509.05486)
- **Morphology claim (§5.2).** Agglutinative Swahili and Zulu have higher fertility than more analytic languages. This is attributed to BPE tokenizers trained mostly on European text splitting affixes. — [arXiv](https://arxiv.org/abs/2509.05486)

**Somide (2026).** "The African Language Tax." arXiv 2606.24460, single-author preprint, not peer-reviewed. **HTML read (about the first 100k characters).** **[2026]** — [arXiv](https://arxiv.org/abs/2606.24460)
- **Setup.** 11 tokenizers on FLORES-200, including o200k, Llama, Gemma, Qwen, BLOOM and Aya. XLM-R is **not** included.
- **Fertility with o200k_base (Table 6.6).**

  | Language | Fertility | Language | Fertility |
  |---|---|---|---|
  | Zulu | 2.75 | Twi | 1.91 |
  | Xhosa | 2.70 | Swahili | 1.87 |
  | Shona | 2.62 | Wolof | 1.85 |
  | Luganda | 2.52 | Hausa | 1.64 |
  | Kinyarwanda | 2.29 | English | 1.22 |
  | Yoruba | 2.26 | | |

  Chichewa and Setswana are absent. — [arXiv](https://arxiv.org/abs/2606.24460)
- **Interpretation (§7.3).** Bantu languages "cluster in the 2–3 range", which the author attributes to "dense noun-class prefix-suffix morphology". The author presents this as an observed pattern needing dedicated study, and warns that UAX-29 word counts can inflate fertility for agglutinative languages (§9.5). — [arXiv](https://arxiv.org/abs/2606.24460)

**Morphology-aware Bantu work found but not verified in depth.** **[2025–2026]**
- Shona spaCy morphological analyzer (arXiv 2511.16680; snippet). — [arXiv](https://arxiv.org/html/2511.16680v1)
- A Luganda byte-level BPE tokenizer preprint (arXiv 2610.22529; snippet). — [arXiv](https://arxiv.org/html/2610.22529v1)
- Zero-shot noun-class discovery for Giriama via Swahili transfer (Mutisya & Mugane, arXiv 2604.22723; abstract only). — [arXiv](https://arxiv.org/abs/2604.22723)
- Cross-lingual noun-class embedding similarity above 0.83 across 14 Bantu languages (Mutisya & Mugane, arXiv 2604.22730; abstract only). — [arXiv](https://arxiv.org/abs/2604.22730)

### Inferences
- The Nguni evidence points one way. Off-the-shelf subword tokenizers misalign with morphemes: ULM about 44.5 boundary F1 on isiZulu, and 88% of words continued in the earlier round. Yet in-language NER with AfroXLMR-large is already high (isiZulu 90.6 F1; see Q4), and pipelines that substitute morphological input do not beat subword input unless the model is pretrained for it (KinyaBERT's BERT_MORPHO). Misalignment is real but not, by itself, a bottleneck for in-language NER. The more plausible locus of difficulty is transfer, consistent with the earlier-round +9.5–12.4 F1 transfer effect.
- The study can contribute what is missing: a measured alignment profile of the *XLM-R/AfroXLMR* vocabulary on isiZulu and isiXhosa, using Moeng/NCHLT gold surface segmentations. Report prefix–stem boundary recall and precision separately, and relate it to per-language PEFT gains.

### Gaps
- I found no published study of *XLM-R or AfroXLMR* tokenization quality (fertility, continued words, alignment) for isiZulu, isiXhosa, Kinyarwanda or Luganda specifically. The 2025–2026 audits cover GPT, Llama and Gemma-family tokenizers.
- I did not read Gaustad & Puttkammer 2022 in full. Moeng 2021's and Meyer & Buys' Anthology or Springer IDs are not verified.
- Follow-ups by Nzeyimana (2023–2024) applying morphological modelling to MT and other tasks were not checked.

---

## Q4. NER in Bantu languages with prefixed proper nouns (isiZulu u-, o-, e-, ku- and similar)

### Takeaway
MasakhaNER 2.0 (EMNLP 2022) is the only source I found that discusses this explicitly. It states that chiShona, isiXhosa and isiZulu "capitalize proper names after the noun class prefix" (for example uSipho), and that this "may limit transfer from languages without this feature as NER models overfit on capitalization". Its numbers bear this out:
- Zero-shot from MasakhaNER 1.0 languages, which include no Southern Bantu, yields only 42.5–56.9 F1 on sna and xho, and 64.3–69.9 on zul.
- Joint training that includes those languages reaches 89.7–95.9.
- In-language AfroXLMR-large isiZulu NER is 90.6 F1.
- The best transfer sources for zul are xho and sna.

I found no study that isolates the prefix effect experimentally, for example by stripping or normalising prefixes, or that analyses how the subword tokenizer splits prefixed names.

### Cited Findings

**Adelani et al. (2022).** "MasakhaNER 2.0: Africa-centric Transfer Learning for Named Entity Recognition." EMNLP 2022, arXiv 2210.12391v2. **Full text read** for §3, §5–6 and Appendix B. — [arXiv](https://arxiv.org/abs/2210.12391)
- **Language description (§3, "Morphology and Noun classes").**
  - 16 of the 20 languages "employ strong prefixing or suffixing inflections" (WALS).
  - 12 use 6–20 noun classes, including all the Bantu languages.
  - "Three of our languages from the Southern Bantu family (chiShona, isiXhosa and isiZulu) capitalize proper names after the noun class prefix … This characteristic may limit transfer from languages without this feature as NER models overfit on capitalization (Mayhew et al., 2019)." — [arXiv](https://arxiv.org/abs/2210.12391)
- **Appendix B.2.1, prefixes.** In isiZulu, noun class 1a, used for proper names and kinship and profession nouns, takes the prefix **u-** with no allomorphs: *uSipho*, *ugogo*. Its plural class 2a takes **o-**: *oSipho*, 'Sipho and company'. — [arXiv](https://arxiv.org/abs/2210.12391)
- **Appendix B.2.2, capitalization.** Four capitalization patterns occur in isiXhosa and isiZulu (citing Priatama et al. 2022): initial, mixed (prefix capitalized and stem capitalized), internal (prefix lowercase, stem capitalized) and all-caps. — [arXiv](https://arxiv.org/abs/2210.12391)
- **Table 4, in-language NER F1 (average of 5 runs).**

  | Language | AfroXLMR-large | XLM-R-large |
  |---|---|---|
  | zul | **90.6** | 86.7 |
  | xho | 89.9 | 88.1 |
  | sna | 96.2 | |
  | nya | 92.4 | |
  | tsn | 89.4 | |
  | kin | 87.5 | |
  | lug | 89.6 | |
  | swa | 92.7 | |
  | yor | 89.3 | |
  | hau | 87.4 | |
  | wol | 86.8 | |
  | twi | 81.1 | |
  | Average (20 languages) | 87.0 | |

  mBERT and AfriBERTa were 6–12 F1 worse than XLM-R-base on bbj, wol and zul (§5.2). — [arXiv](https://arxiv.org/abs/2210.12391)
- **Table 5, AfroXLMR-large trained multilingually, tested on the MasakhaNER 2.0 test set.**

  | Training setting | zul | xho | sna |
  |---|---|---|---|
  | (a) MasakhaNER 1.0 languages and data | 69.9 | 56.9 | 49.6 |
  | (b) MasakhaNER 1.0 languages, 2.0 data | 64.3 | 47.4 | 42.5 |
  | (c) All 20 languages | 90.7 | 89.7 | 95.9 |

  The authors note a gap of about 15–17 F1 versus setting (c), "especially for Southern Bantu languages like sna and xho". — [arXiv](https://arxiv.org/abs/2210.12391)
- **Single-source transfer (§6, Fig. 2).**
  - "sna, xho, and zul have very good transfer among themselves due to both syntactic and geographical closeness."
  - Average transfer from non-African sources is 51.7 F1, against 57.3 from African sources. The best single source overall is sna (64 F1).
  - nya and tsn prefer transfer from German, and swa from German or Arabic.
  - Table 6 lists xho and sna as the top-2 transfer languages for zul. I did not reliably align the per-cell values from the extracted text. — [arXiv](https://arxiv.org/abs/2210.12391)
- **Error analysis (§5.3.1).**
  - All models struggle with zero-frequency entities, and AfroXLMR-large is "significantly better" at them.
  - Two-token entities are easier than entities of four or more words.
  - PER and LOC are easier than ORG and DATE, by up to 5%. — [arXiv](https://arxiv.org/abs/2210.12391)
- **Limitations.**
  - The capitalization and prefix explanation is asserted, citing Mayhew et al. 2019, not tested with an ablation.
  - The paper does not discuss how the tokenizer segments prefixed names, or annotation-span conventions for prefixed tokens. In word-level CoNLL format, the whole orthographic word *uSipho* carries the B-PER label; that is my inference, not a statement in the paper.

**Mayhew et al. (2019)** on NER models over-relying on capitalization is cited by MasakhaNER 2.0. **Secondary**; I did not read the paper. — [arXiv 2210.12391](https://arxiv.org/abs/2210.12391)

**Nakashole (2025)**, discussed in Q5, reports a related finding on noun-class recognition. Models trained on dictionary-style data drop sharply on Wikipedia data, which contains more proper names and locatives (classes 16–18): Zulu 92.5 → 76.1 and Xhosa 88.7 → 78.3 (§6.2). **Full text read.** **[2025]** — [ACL Anthology](https://aclanthology.org/2025.acl-long.1059/)

### Inferences
- The earlier-round observation, that a different vocabulary raised NER transfer into isiZulu by 9.5–12.4 F1, possibly via *uKaunda*-style prefixes, lines up with MasakhaNER 2.0's explanation:
  - Southern Bantu NER transfers poorly from languages without prefixed capitalised names.
  - It transfers well among sna, xho and zul.
  - The study can be the first to test the mechanism directly.
- Concrete, testable mechanisms, all inferences:
  - (a) With first-subword label assignment, the default Hugging Face token-classification recipe, the representation that carries the label for *uKaunda* is whatever piece starts the word. That piece may be "u" or "uK" (the class 1a prefix) rather than the name stem. This interacts with the Ács et al. 2021 finding that first-subword pooling is the worst choice for morphological information.
  - (b) A source language whose entities begin with a capital letter teaches a "capital at word onset" cue that never fires on *uKaunda*. That is the Mayhew-style capitalization over-reliance invoked by MasakhaNER 2.0.
  - Both are typology-driven *fine-tuning configuration* choices (pooling and label alignment, source-language selection, prefix-aware augmentation) rather than input re-segmentation. They fit the study's hypothesis.
- Because in-language isiZulu NER is already about 90.6 F1, effects of typology-aware configuration are more likely to appear in low-data and cross-lingual transfer settings than in full-data in-language training.

### Gaps
- I found no paper that (i) ablates noun-class prefixes or prefix capitalization in Bantu NER, (ii) reports how XLM-R or AfroXLMR tokenizes prefixed proper nouns, or (iii) compares first-subword with last-subword or pooled labelling for Bantu NER.
- I did not check the older South African NER corpora (NCHLT; Eiselen 2016) or Loubser & Puttkammer 2020 for annotation conventions on prefixed names.
- I did not read Mayhew et al. 2019 or Priatama et al. 2022 directly.

---

## Q5. Work linking morphological type to how much fine-tuning or adaptation helps (vocabulary adaptation, PEFT, typology-guided adaptation)

### Takeaway
- The closest prior work is Nakashole (ACL 2025, Outstanding Paper), "Typology-Guided Adaptation in Multilingual Models". It defines a Morphological Index (MoI) of noun-class prefix richness for Bantu languages and uses it to route inputs in a mixture-of-experts. Its numbers:
  - 92.0% average noun-class recognition, against 79.8% for token-overlap routing and 89.9% for a single model.
  - +14.7 points for Swahili (low MoI) over the morphology-only model.
  - No change for Zulu (high MoI).
- That study used full fine-tuning of mT5-XL on a dictionary-style word task, with no PEFT, NER or POS.
- Otherwise, the literature shows the following:
  - Larger tokenizer and vocabulary gains for morphologically richer languages when retraining (Rust; XLM-V on MasakhaNER, +11.2 absolute; abstract only).
  - Large PEFT transfer gains on African POS with no typology analysis (MasakhaPOS).
- I found no study that tests whether morphological type modulates LoRA or AdaLoRA effectiveness, or the best PEFT configuration, for token classification.

### Cited Findings

**Nakashole (2025).** "Typology-Guided Adaptation in Multilingual Models." ACL 2025 (long), pp. 21819–21835, Anthology 2025.acl-long.1059; the landing page lists an Outstanding Paper award. **Full text read.** **[2025]** — [ACL Anthology](https://aclanthology.org/2025.acl-long.1059/)
- **The Morphological Index.** MoI sums the prefix lengths across a language's Bleek–Meinhof noun classes. Zulu is high (long, distinct prefixes) and Swahili low (short, reused prefixes); the cutoff is 50 (§5–6). — [ACL Anthology](https://aclanthology.org/2025.acl-long.1059/)
- **Task.** Noun Class Recognition (NCR) is a 22-way classification of words (random baseline 4.5%), using DictionaryNCR and WikiNCR data. Table 5 covers 8 Bantu languages: Kwanyama, Luganda, Ndonga, Shona, Swahili, Umbundu, Xhosa and Zulu. Sotho and Herero are held out for zero-shot testing. — [ACL Anthology](https://aclanthology.org/2025.acl-long.1059/)
- **Model.** Full fine-tuning of mT5-XL (3.7B; learning rate 5e-5, batch 16, FP16). MoI-MoE routes high-MoI inputs to a morphology-driven expert and low-MoI inputs to a semantics-driven expert. It is compared with rules, prefix masking, semantics-only and morphology-only models, a monolithic model, and a token-overlap-routed MoE (§6). — [ACL Anthology](https://aclanthology.org/2025.acl-long.1059/)
- **Main results.**
  - MoI-MoE averages 92.0%, against 79.8% for the token-overlap MoE and 89.91% for the monolithic model.
  - Swahili: 94.80% vs 80.07% for the morphology-only model (+14.7).
  - Zulu: 92.48% vs 92.78%, essentially unchanged.
  - Rule-based (prefix-only) accuracy correlates with MoI at r = 0.75 (Fig. 6).
  - The gain from adding semantics correlates with MoI at r = −0.736 (Fig. 7).
  - Zero-shot results improve: Herero 74.1% (vs 71.9%) and Sotho 60.6% (vs 52.11%). — [ACL Anthology](https://aclanthology.org/2025.acl-long.1059/)
- **Downstream check.** Fine-tuning AfroXLMR-large on Swahili MasakhaPOS with a noun-class-expanded tagset moves accuracy from 93.5% to 91.7% on about 800 sentences. The text calls this "only a 1.0% drop", which does not match the numbers given (1.8 points). — [ACL Anthology](https://aclanthology.org/2025.acl-long.1059/)
- **Limitations.**
  - A word-level task largely built from dictionaries, with a large drop on Wikipedia text (Zulu 92.5 → 76.1).
  - Only two experts.
  - Full fine-tuning, not PEFT.
  - No NER.
- **Relevance.** This is the direct precedent for "typology should shape the adaptation configuration rather than the input". The study can cite it as motivation and position itself as extending the idea to PEFT configuration (rank, target modules, AdaLoRA budget) and to sentence-level token-classification tasks (NER, POS) across 12 languages. MoI is an off-the-shelf gradient typology feature for the eight Bantu languages in the study.

**Rust et al. (2021)** (see Q2). Languages with higher mBERT fertility (AR, FI, KO, RU, TR) gain consistently from a dedicated tokenizer, and adapters plus a new tokenizer close much of the monolingual gap (§4.4, Table 4). This is indirect evidence that richer morphology benefits more from *vocabulary* adaptation, but the effect is weakest for NER and POS. — [arXiv](https://arxiv.org/abs/2012.15613)

**XLM-V (2023)** (see Q2). +11.2 absolute on MasakhaNER from a larger, per-language vocabulary (abstract only). This is the largest reported vocabulary effect on African NER, obtained through *pretraining* with the new vocabulary. — [arXiv](https://arxiv.org/abs/2301.10472)

**MasakhaPOS (2023)** (see Q3). PEFT methods (MAD-X, LT-SFT) beat full-model zero-shot transfer by more than 10% accuracy for all 20 languages, but the paper does not analyse gains by morphological type. — [arXiv](https://arxiv.org/abs/2305.13989)

**Aduah & Meyer (2025).** "Designing and Contextualising Probes for African Languages." arXiv 2505.10081. **Abstract only.** **[2025]** — [arXiv](https://arxiv.org/abs/2505.10081)
- Layer-wise probes for 6 African languages, with control tasks built on MasakhaPOS.
- African-adapted PLMs encode more target-language linguistic information than massively multilingual PLMs.
- Token-level syntactic information concentrates in middle-to-last layers. — [arXiv](https://arxiv.org/abs/2505.10081)

**Bashkir PEFT study (2026).** arXiv 2605.04948, a LoRA vs QLoRA study for Bashkir, an agglutinative Turkic language. Per the snippet, outcomes "depend heavily on architecture and tokenizer choice". **Snippet only.** **[2026]** — [arXiv](https://arxiv.org/pdf/2605.04948)

### Inferences
- The study's hypothesis, that typology should shape PEFT configuration, has one strong conceptual precedent (Nakashole 2025: typology-routed experts, Bantu, prefix-based MoI). The PEFT and NER/POS combination appears unexplored in what I could find. That is the novelty claim, worded as "to our knowledge".
- Candidate typology-driven configuration levers suggested by this literature, all inferences to be tested, not established findings:
  1. Subword pooling and label alignment for prefixing languages (Ács 2021; MasakhaNER 2.0 prefix and capitalization).
  2. Which layers or modules receive LoRA or AdaLoRA budget (Aduah & Meyer: syntax in middle-to-last layers).
  3. Source-language choice for transfer by shared prefix-capitalization orthography (MasakhaNER 2.0, §6).
  4. Gradient typology features (MoI, WALS 26A, noun-class count, conjunctive vs disjunctive orthography) as predictors of per-language PEFT gains, rather than a binary agglutinative label (Poelman et al.).
- Given Arnett & Bergen and Poelman et al., any per-language correlation between typology and PEFT gain should control for AfroXLMR pretraining data per language and for training-set size. Otherwise typology will be confounded with resource level.

### Gaps
- I found no study testing whether LoRA rank, target modules or AdaLoRA budget should differ by morphological type, for any language family.
- I did not verify typology-conditioned adapter work, such as UDapter (Üstün et al. 2020), MAD-G (Ansell et al. 2021) or Hyper-X, in this pass. These generate adapters from URIEL typology vectors and are the PEFT-side precedents to cite; they are likely covered in the PEFT literature notes and need checking.
- I did not verify Lauscher et al. (2020) "From Zero to Hero", which relates transfer success to typological similarity versus pretraining size for low-level tasks such as POS.
- No independent replication of Nakashole's MoI exists that I could find.
