# Typological databases in NLP (coverage and gaps for African and Bantu languages) and data-driven typology

Notes compiled 21 Dec 2026. Search was by topic only. Evidence labels used below:
- **[checked]**: I counted or read it myself from the database's own data (the CLDF exports on GitHub, streamed on 21 Dec 2026) or its website.
- **[full text]**: I read the relevant part of the paper itself.
- **[abstract only]**: I saw only the abstract or landing page.
- **[secondary]**: the claim comes from another paper, a review or a search snippet.
- **[2025]** / **[2026]**: marks recent work.

Language codes: WALS uses its own 3-letter codes, and Grambank and Glottolog use glottocodes. Where they differ from the study's ISO codes, I give both.

---

## Q1. WALS and Grambank: size, missing data, and coverage of the 12 study languages and the features of interest

### Takeaway
WALS is about 85% empty and Grambank about 24% empty. Coverage of the 12 study languages is patchy in both:
- **Grambank has no entry at all for Kinyarwanda, Chichewa or Yoruba.** Its Zulu entry codes only 42 of 195 features, and both verbal-affix features (GB079, GB080) are missing.
- **WALS does have Kinyarwanda** (34 datapoints), but not for 26A (prefixing vs suffixing) or 30A (number of genders). WALS Tswana has only 5 datapoints.
- **Neither database codes Twi separately.** Both code Akan.

Where the 8 Bantu languages are coded, they get nearly identical values: SVO, prefixing, and 5 or more non-sex-based genders. So for this sample, database typology mostly separates Bantu from non-Bantu, which is the same split as language family.

### Cited Findings

**WALS: database facts**
- **Edition and citation.** WALS Online is edited by Dryer and Haspelmath and was compiled "by a team of 55 authors". The homepage refers to the 2013 edition and gives the citation form "WALS Online (v2020.x)". It asks users to cite individual chapters unless they use more than 25 chapters. [checked] — [WALS Online](https://wals.info/)
- **Size and missing data, counted from the WALS CLDF data.** [checked] — [cldf-datasets/wals](https://github.com/cldf-datasets/wals)
  - 192 features.
  - 2,660 languages with at least one value, and 76,475 datapoints.
  - The filled share of the language × feature matrix is 76,475 / (2,660 × 192) = 15.0%, so about 85% is missing.
  - The median language has 19 features coded; the mean is 28.75.
  - 140 of the 192 features are coded for fewer than 500 languages.
- **Published comparisons.**
  - The SIGTYP 2020 task paper gives WALS as "2679 languages and … 192 feature categories" and calls it sparse and skewed. [full text] — [Bjerva et al. 2020](https://aclanthology.org/2020.sigtyp-1.1/)
  - The Grambank paper cites WALS as having "84% missing data (see fig. S1)". [full text] — [Skirgård et al. 2023](https://doi.org/10.1126/sciadv.adg6175)
- **How many languages each relevant feature covers.** [checked] — [cldf-datasets/wals](https://github.com/cldf-datasets/wals)
  - 26A Prefixing vs. Suffixing: 969
  - 30A Number of Genders: 257 (31A and 32A also 257)
  - 81A Order of S, O and V: 1,376
  - 22A Inflectional Synthesis of the Verb: 145
  - 29A Subject marking syncretism: 198
  - 49A Number of cases: 261
  - 112A Negative morphemes: 1,157
- **Bantu in WALS.** The Bantu genus has 141 language entries. This includes dialect entries such as "Zulu (Northern)" and "Zulu (Southern)", which have one datapoint each. [checked] — [cldf-datasets/wals languages.csv](https://github.com/cldf-datasets/wals)
- **How 26A is built.** Values come from an index of 10 inflectional affix types, turned into five categories plus "little affixation". Only the category labels are published, not the counts behind them. The chapter excludes derivational affixes and clitics. [full text] — [Hammarström 2021](https://aclanthology.org/2021.sigtyp-1.8/)
- **Note on the WALS website.** Language pages load their tables with JavaScript, so a plain fetch shows zero rows. I therefore used the CLDF export and cross-checked one value on the site: Zulu 26A = "Strong prefixing", sourced to Poulos and Bosch (1997). [checked] — [WALS datapoint 26A/zul](https://wals.info/datapoint/26A/wals_code_zul)

**Grambank: database facts**
- **Citation.** Skirgård, H., Haynie, H. J., Blasi, D. E., Hammarström, H., et al. (incl. Haspelmath, M., Greenhill, S. J., Atkinson, Q. D., Gray, R. D.). 2023. "Grambank reveals the importance of genealogical constraints on linguistic diversity and highlights the impact of language loss." *Science Advances* 9(16): eadg6175. DOI 10.1126/sciadv.adg6175. Open-access copy: [Melbourne repository](https://minerva-access.unimelb.edu.au/server/api/core/bitstreams/0d4cf51e-6537-4dfc-b00a-f300cf9fba54/content). [full text]
- **Size.** [full text] — [Skirgård et al. 2023](https://doi.org/10.1126/sciadv.adg6175)
  - Version 1.0 has 2,467 language varieties, including 70 dialects of 46 languages, giving 2,430 unique languages.
  - It has 195 features and "over 400,000 data points".
  - It covers 215 language families and 101 isolates.
- **Missing data and coding.** [full text] — same source
  - "Grambank contains 24% missing data, which can be compared to 84% in WALS."
  - Every feature is binary except 6 multistate word-order features. Splitting those gives 201 binary features.
  - For the paper's own analyses, the authors dropped features and languages with more than 25% missing data, leaving 1,509 languages and 113 binary features. They imputed the remaining 4% with missForest (out-of-bag error 14%).
- **Main finding.** Genealogy has a large effect on grammatical features. The two main axes of variation correspond to "fusion" (PC1) and "noun class/gender" (PC2). Bantu languages form a tight cluster in this space ("share a bright turquoise" in Fig. 2). [full text] — same source
- **My counts from the Grambank CLDF data.** [checked] — [grambank/grambank CLDF](https://github.com/grambank/grambank)
  - 2,467 languages, 441,663 value rows, of which 362,025 are known and 79,638 are coded "?".
  - The known share of the full 2,467 × 195 matrix is 75.3%, which matches the paper's 24% missing.
  - 166 Narrow Bantu languages are coded.
- **Kinyarwanda is absent.** The Grambank page for glottocode kiny1244 returns HTTP 404. [checked] — [grambank.clld.org/languages/kiny1244](https://grambank.clld.org/languages/kiny1244)
- **Closest coded relative.** In Glottolog, Kinyarwanda's parent node is rwan1241 (path …/grea1289/west2842/kivu1239/rwan1241/kiny1244). Ha (haaa1252) sits under the same node and is well coded in Grambank (187 known values). [checked] — [Glottolog kiny1244](https://glottolog.org/resource/languoid/id/kiny1244); [Grambank languages.csv](https://github.com/grambank/grambank)

**Coverage of the 12 study languages** [checked from the [WALS CLDF](https://github.com/cldf-datasets/wals) and [Grambank CLDF](https://github.com/grambank/grambank) data, 21 Dec 2026]

In the Grambank column, "known" counts features coded 0/1 and "?" counts features coded as unknown. Features not listed at all are uncoded. A dash in the WALS feature columns means the feature is not coded for that language.

| Study code | WALS code (ISO in WALS) | WALS datapoints | 26A | 30A | 81A | Grambank glottocode | Grambank known / "?" (of 195) |
|---|---|---|---|---|---|---|---|
| zul | zul (zul) | 142 | Strong prefixing | 5+ | SVO | zulu1248 | **42 / 2** (very sparse) |
| xho | xho (xho) | 36 | Strong prefixing | – | SVO | xhos1239 | 141 / 54 |
| sna | shn (sna) | 48 | Strong prefixing | 5+ | SVO | shon1251 | 182 / 13 |
| nya | cic (nya) | 45 | – | 5+ | SVO | **absent** (nyan1308) | – |
| tsn | tsw (tsn) | **5** | – | – | – | tswa1253 | 178 / 17 |
| kin | kin (kin) | 34 | – | – | SVO | **absent** (kiny1244) | – (sibling Ha haaa1252: 187 / 8) |
| lug | lda (lug) | 41 | Strong prefixing | – | – | gand1255 | 148 / 24 |
| swa | swa (**swh**) | 142 | Weakly prefixing | 5+ | SVO | swah1253 | 178 / 17 |
| yor | yor (yor) | 140 | Little affixation | None | SVO | **absent** (yoru1245) | – |
| hau | hau (hau) | 148 | Little affixation | Two | SVO | haus1257 | 91 / 9 |
| wol | wlf (wol; glottocode nucl1347) | 80 | Little affixation | – | SVO | nucl1347 | 134 / 7 |
| twi | **no Twi entry**; Akan akn (aka) | 67 | Strong prefixing | – | SVO | **no Twi entry**; Akan akan1250 | 57 / 1 |

Further values from the same data [checked]:
- **WALS 31A, 32A and 22A.**
  - Zulu, Shona, Chichewa and Swahili: 31A "Non-sex-based" gender and 32A "Semantic and formal" assignment.
  - Hausa: 31A "Sex-based".
  - Yoruba: 31A "No gender".
  - 22A (verb synthesis): Zulu and Swahili "4–5 categories per word". Yoruba and Hausa are recorded as "6–7 categories per word". That value looks unusual for Yoruba and should be checked against the 22A chapter before it is used.
- **Grambank gender and verbal person-marking features.** All seven coded Bantu entries (Zulu, Xhosa, Shona, Tswana, Ganda, Swahili, and Ha as a Kinyarwanda proxy) have the same values:
  - GB051 (sex-based gender) = 0
  - GB053 (animacy-based gender) = 1
  - GB090 / GB092 (S and A arguments marked by a verb prefix) = 1
  - GB089 (S argument marked by a verb suffix) = 0
  - GB131 / GB133 (verb-initial / verb-final) = 0, and GB132 (verb-medial) = 1
- **Grambank gaps on the features of interest.**
  - Zulu has no value for GB079/GB080 (verbal prefixes / suffixes) or for GB170/GB171/GB198/GB321 (gender agreement and unpredictable gender).
  - Hausa has "?" for GB079, GB080, GB089, GB090 and GB092.
  - Akan has no word-order features (GB131–133).
- **Non-Bantu contrasts.**
  - Hausa: GB051 = 1 (sex-based gender).
  - Wolof: GB053 = 1 and GB094 = 0.
  - Akan (Twi): prefixing for S and A (GB090 = GB092 = 1).

### Inferences
- **Correct the "Kinyarwanda missing" statement.** Kinyarwanda is absent from Grambank. It is present in WALS, but WALS has no value for it on 26A or 30A. Chichewa and Yoruba are also absent from Grambank, Tswana is nearly empty in WALS, and Grambank's Zulu entry is very sparse.
- **Code mapping can silently fail.** WALS lists Swahili as ISO swh, not swa. Twi exists only as Akan (aka/akan1250). Wolof's glottocode is nucl1347, not wolo1247. Any pipeline keyed on ISO 639-3 codes (e.g., lang2vec) may return empty vectors for swa and twi unless the codes are mapped. I did not check this directly in lang2vec.
- **Relevance to RQ2.** On WALS 26A/30A/81A and on the Grambank gender and verbal person-marking features above, the 8 Bantu languages either share the same value or are missing it. Database features therefore cannot tell the Bantu languages apart for choosing per-language LoRA settings. Between Bantu and non-Bantu they act mostly as a family indicator, with one exception: Akan (Twi) is coded "Strong prefixing" in WALS, like Bantu. Any typology-based rule should be compared against a family-only rule.
- **Proxies for the missing languages.** Ha (rwan1241 sibling) could stand in for Kinyarwanda, and an N-zone Bantu language for Chichewa. Grambank codes Nsenga (nsen1242), Tonga (Zambia) (tong1318) and Yao (yaoo1241). Using a proxy amounts to imputing values from a relative, so it brings in family information and must be reported as such.

### Gaps
- I could not verify which WALS or Grambank release the GitHub master branch corresponds to (e.g., WALS v2020.3 vs v2020.4, Grambank v1.0.x). Values could differ slightly from tagged releases.
- I did not open the WALS 22A chapter to confirm the Yoruba and Hausa "6–7 categories" values.
- Grambank's online language pages were not opened for each language. The counts come from the CLDF data only; the 404 for Kinyarwanda is from the website.

---

## Q2. URIEL/lang2vec, its missing-value handling, and the URIEL+ extensions (2025, 2026)

### Takeaway
URIEL/lang2vec turns WALS, SSWL, Ethnologue prose and PHOIBLE into binary vectors. Coverage is low: syntax_wals covers 44% and syntax_avg 34%. Its "100%-coverage" kNN vectors are filled in from genetically and geographically close languages, so they carry family information. Toossi et al. (2024) confirm that 31.24% of URIEL's 4,005 languages have no typological data, and that its distances use undocumented default values. URIEL+ (COLING 2025) adds Grambank and other sources but is still 87% missing. Its LREC 2026 extension fills gaps by copying values from parent languages in the family tree, which makes "typological" vectors even more genealogical.

### Cited Findings

**URIEL and lang2vec (Littell et al. 2017)**
- **Citation.** Littell, P., Mortensen, D. R., Lin, K., Kairis, K., Turner, C., Levin, L. 2017. "URIEL and lang2vec: Representing languages as typological, geographical, and phylogenetic vectors." *EACL 2017 (Vol. 2, Short Papers)*, pp. 8–14, Valencia. [full text] — [ACL Anthology E17-2002](https://aclanthology.org/E17-2002/)
- **Sources.** URIEL draws on WALS, SSWL, Ethnologue (whose prose descriptions are text-mined) and PHOIBLE (seven inventory databases). Family vectors come from Glottolog, plus geography vectors. All values are normalized to [0, 1]. Features are not mutually exclusive: S_SVO and S_SOV can both be 1. Missing values are output as "--". [full text] — [Littell et al. 2017](https://aclanthology.org/E17-2002/)
- **Coverage per vector set (Littell et al. 2017, Table 2).** [full text] — same source

  | Vector set | Languages | Features | Coverage |
  |---|---|---|---|
  | syntax_wals | 1,808 | 98 | 44% |
  | syntax_sswl | 230 | 33 | 84% |
  | syntax_ethnologue | 1,336 | 30 | 45% |
  | syntax_avg | 2,654 | 103 | 34% |
  | syntax_knn | 7,970 | 103 | 100% |
  | phonology_wals | 832 | 27 | 64% |
  | phonology_avg | 1,296 | 28 | 42% |
  | phonology_knn | 7,970 | 28 | 100% |
  | inventory_phoible_* | – | 158 | – |
  | inventory_avg | 1,715 | 158 | – |

- **How kNN imputation works.** The paper describes taking "an average of genetic, geographical, and feature distances between languages" and running a "weighted 10-nearest-neighbors classification". This gives 92.93% accuracy in 10-fold cross-validation. Full details were deferred to a "future article". [full text] — [Littell et al. 2017](https://aclanthology.org/E17-2002/)
- **Feature sets in the lang2vec package.** [checked README] — [lang2vec GitHub](https://github.com/antonisa/lang2vec)
  - syntax_wals, phonology_wals, syntax_sswl, syntax_ethnologue, phonology_ethnologue, inventory_ethnologue, and inventory_phoible_{aa, gm, saphon, spa, ph, ra, upsid}.
  - The *_average and *_knn sets, plus fam, geo, id, and `learned`. The learned vectors are 512-dimensional and cover 1,017 languages, from Malaviya et al. 2017.
  - Precomputed distances cover 8,070 languages. The README does not explain how the averages or kNN predictions are computed.

**Toossi et al. 2024 (verification of the 31% figure)**
- **Citation.** Toossi, H., Huai, G. Q., Liu, J., Khiu, E., Doğruöz, A. S., Lee, E.-S. A. 2024. "A Reproducibility Study on Quantifying Language Similarity: The Impact of Missing Values in the URIEL Knowledge Base." *NAACL 2024 Student Research Workshop*, pp. 233–241. DOI 10.18653/v1/2024.naacl-srw.25. arXiv 2405.11125. [full text] — [ACL Anthology](https://aclanthology.org/2024.naacl-srw.25/); [arXiv HTML](https://arxiv.org/html/2405.11125v1)
- **The 31% figure is verified.** Section 3.2 states that "1,251 (31.24%) languages have no feature information at all", meaning their syntax, phonology and inventory union vectors are all empty. The base is URIEL's 4,005 languages (16,040,025 pairwise distances). [full text] — [Toossi et al. 2024](https://arxiv.org/html/2405.11125v1)
- **Empty union vectors by type.** Syntax 1,735 (43.32%), phonology 2,914 (72.76%), inventory 2,534 (63.27%). [full text] — same source
- **Reproducibility of URIEL's precomputed distances (Section 3.1, Table 1).** [full text] — same source
  - With union vectors and regularized angular distance, the published distances can mostly be reproduced: syntax 93.36%, phonology 95.42%, inventory 99.45%.
  - With cosine distance, only 23.90%, 61.62% and 40.04% reproduce.
  - kNN-based distances are "largely irreproducible": 2.46%, 2.53% and 9.70%.
  - The best-matching rule is that fully empty vectors are treated as all 1s and partially missing values as 0. The authors say there is "no clear justification for this approach" and recommend returning NaN instead.
- **No African-specific statistics.** The paper reports none. It stresses that missing coverage hurts low-resource languages most. [full text] — same source

**URIEL+ (COLING 2025)** [2025]
- **Citation.** Khan, A., Shipton, M., Anugraha, D., Duan, K., Hoang, P. H., Khiu, E., Doğruöz, A. S., Lee, E.-S. A. 2025. "URIEL+: Enhancing Linguistic Inclusion and Usability in a Typological and Multilingual Knowledge Base." *COLING 2025*, pp. 6937–6952, Abu Dhabi. arXiv 2409.18472. Code: [URIELPlus](https://github.com/Masonshipton25/URIELPlus). [full text, arXiv v3] — [ACL Anthology](https://aclanthology.org/2025.coling-main.463/); [arXiv HTML](https://arxiv.org/html/2409.18472v3)
- **New sources.** Grambank, APiCS, eWAVE and BDPROTO are added, and SAPhon is updated. Together they add 2,898 languages, 2,858 of them low-resource. Total coverage is 8,071 languages, of which 4,366 can be used for distances (+9.01%). [full text] — same source
- **Default values in the original URIEL.** Of URIEL's 4,005 distance-capable languages, only 2,724 had actual data; 1,281 relied on default values. [full text] — same source
- **Coverage gains and remaining missing data.** [full text] — same source
  - Languages with syntactic data rise from 2,269 to 3,730, and with phonological data from 1,089 to 2,530.
  - Even so, 87% of values are still missing: morphological 85.73%, syntactic 91.25%, phonological 81.88%, inventory 77.06%.
  - After integration there are 474 syntactic, 133 morphological, 30 phonological and 163 inventory features.
- **How sources are merged.** "Union" takes the maximum value across sources and "average" takes the mean. Users can also choose a single source. [full text] — same source
- **Imputation results (20% of known values hidden and re-imputed, union data).** SoftImpute is chosen as the default. [full text] — same source

  | Method | F1 | Accuracy |
  |---|---|---|
  | Mean | 0.6354 | – |
  | MIDASpy | 0.7238 | – |
  | kNN (k = 9) | 0.7717 | – |
  | SoftImpute | 0.7980 | 0.8875 |

- **Downstream gains are small.** [full text] — same source
  - LangRank NDCG@3: POS 22.9 → 24.6, MT 42.55 → 45.45, DEP 71.7 → 72.85, EL 66.50 → 66.80.
  - LinguAlchemy on MasakhaNews (African news classification): accuracy 76.13 → 76.43 (+0.39%).
  - Agreement with linguists' distances: Kendall τ rises from −0.05 to 0.19, but this is not significant (p = 0.307).

**LREC 2026 extension of URIEL+** [2026]
- **Citation.** Shipton, M., Ng, Y. H., Khan, A., Hoang, P. H., Lu, X., Doğruöz, A. S., Lee, E.-S. A. 2026. "Simple Additions, Substantial Gains: Expanding Scripts, Languages, and Lineage Coverage in URIEL+." *LREC 2026*, pp. 11045–11059, Palma de Mallorca. arXiv 2510.27183. [full text, arXiv v1] — [ACL Anthology 2026.lrec-1.863](https://aclanthology.org/2026.lrec-1.863/); [arXiv HTML](https://arxiv.org/html/2510.27183v1)
- **What it adds.** [full text] — same source
  - Script vectors for 7,488 languages, built from ScriptSource.
  - 18,710 more languages from Glottolog.
  - "Lineage imputation": it "fills missing values in child languages by copying feature values from their immediate parent". This is propagated through the Glottolog tree to 26,449 child languages from 13,372 parents.
  - It is justified by 89.8% parent–child agreement on typological features. The paper calls it a "phylogenetic regulariser" (Section 4.3).
- **Results.** [full text] — same source
  - Imputation F1 rises from 0.7966 to 0.8970.
  - Typological sparsity is still 78–92%. Overall sparsity is 84% for low-resource languages, against 56% for medium-resource and 51% for high-resource languages.
  - Downstream effects are mixed. POS improves by up to +38% and Taxi1500 by up to +15.7%, but MT drops by 11.7–15.8% in some setups.
  - No African-specific benchmarks are reported.

### Inferences
- **Relevance to RQ2.** If source languages or LoRA settings are chosen from lang2vec syntax_knn, or from URIEL+ with SoftImpute or lineage imputation, then for languages with little coverage (Tswana, Kinyarwanda, Twi, and Chichewa in Grambank) the "typology" signal is partly an echo of family and geography. Imputed and observed features should be reported separately, and a family/geography-only baseline should be included.
- **Relevance to RQ4.** The 87–92% missing rate, even after URIEL+, is the strongest published reason to measure typology from text.

### Gaps
- I did not run lang2vec to check whether zul, xho, sna, nya, tsn, kin, lug, swa/swh, yor, hau, wol and twi/aka return non-empty syntax_wals vectors. This needs a local check.
- I did not open the URIEL feature-name list, so I have not verified whether URIEL syntax features include a prefixing/suffixing tendency or the number of genders.

---

## Q3. Bantu-specific comparative grammar resources (BMV and others)

### Takeaway
The main Bantu-specific resource is the Bantu Morphosyntactic Variation (BMV) database: Marten et al. 2018 at SOAS, built on the 142-parameter list of Guérois, Gibson & Marten (2017). It records fine-grained variation that WALS and Grambank do not, such as object marking, the augment and agreement. However, its data page requires a login, its reported size varies between sources (more than 40, about 76, about 120, or 140 languages), and I could not confirm which of the 8 study languages it covers. Grambank's 166 Narrow Bantu languages are currently the largest openly downloadable source of coded Bantu grammar.

### Cited Findings
- **The parameter list.** Guérois, R., Gibson, H., Marten, L. 2017. *Parameters of Bantu morphosyntactic variation: Draft master list.* Alpha version, last amended 28 Dec 2017, SOAS (Leverhulme-funded project). It contains 142 surface-level parameters across 12 domains. [secondary: search snippet; PDF not opened] — [Parameters PDF](https://bantu.soas.ac.uk/img/Guerois_et_al_2017_Parameters.pdf); [Zenodo 3958997](https://zenodo.org/record/3958997)
- **The database is not openly accessible.** The project site says Bantu has "about 450 languages" and links a "LanguageData" database, but that page shows only a username and password form. There is no public language list or licence. [checked] — [bantu.soas.ac.uk](https://bantu.soas.ac.uk/); [LanguageData](https://bantu.soas.ac.uk/LanguageData)
- **Reported sample size varies by source.** Snippets give "more than forty", "some 120" and "140 languages". [secondary, conflicting] — [search results incl. SOAS repository](https://soas-repository.worktribe.com/OutputFile/428391)
- **The 2025 book and its 2026 review.** Bloom Ström, E.-M., Gibson, H., Guérois, R., Marten, L. (eds.) 2025. *Morphosyntactic Variation in Bantu.* Oxford University Press. The 2026 review (Harvey, LINGUIST List 37.1878) reports: [secondary]
  - Chapter 5 uses the BMV "full sample" of 76 languages, with at least two from each Guthrie zone and "a bias toward languages from the eastern group".
  - Chapter 2 compares 19 East African languages.
  - Parameters are coded with three values ("Null (unknown/missing); no; yes").
  - Chapter 9 finds the parameter values "do not capture important differences" among Malawian languages, which is relevant for Chichewa.
  - The reviewer found the parameters useful for elicitation but limited for analysis.
  - Source: [LINGUIST List 37.1878](https://linguistlist.org/issues/37/1878/)
- **Precursor.** Marten, Kula & Thwala (2007) proposed 19 descriptive parameters for comparing Bantu languages. [secondary: search snippet]
- **Grambank's Bantu coverage.** Grambank codes 166 Narrow Bantu (narr1281) languages. Among them: Ha (sibling of Kinyarwanda, rwan1241), Nyankole, Ganda, Swahili, Zulu, Xhosa, Shona and Tswana. N- and P-zone languages include Nsenga, Tonga (Zambia), Yao, Bemba and Makhuwa. [checked] — [Grambank CLDF](https://github.com/grambank/grambank)

### Inferences
- **Relevance to RQ2.** BMV-style parameters (object-marker slots, agreement patterns, augment) are the kind of fine within-Bantu variation that WALS and Grambank flatten. They are the only database route to tell the 8 Bantu languages apart. Access would have to be requested from the SOAS project team.

### Gaps
- I could not verify BMV's language list, licence, or whether it covers Kinyarwanda, Zulu, Xhosa, Shona, Chichewa, Tswana, Ganda or Swahili. The SOAS eprints host did not resolve, and the database requires a login.
- I did not find other open comparative Bantu grammar databases with coded features (as opposed to lexical reconstruction databases). This needs a dedicated search.

---

## Q4. Predicting typology from text or from model representations (raw-text typology for RQ4)

### Takeaway
- **Prediction from other features.** Filling in a language's missing features from its known features works reasonably well, but systems struggle when few features are known or when related and nearby languages are excluded. The best SIGTYP 2020 system reached only 75% macro accuracy.
- **Prediction from text.** Language vectors learned from text add little beyond genealogical and geographic neighbours. Malaviya et al. (2017) found the learned vectors alone scored below a geo+genetic kNN.
- **Direct measurement from text.** Measuring features straight from parallel text does work for some features: affixation type at 85.6% family-balanced accuracy, and object–verb order. But it is weakest on prefixing languages, which includes our Bantu languages.
- **LLMs (2026).** On their own, LLMs do not beat majority baselines.

### Cited Findings

**Malaviya, Neubig & Littell 2017**
- **Citation.** Malaviya, C., Neubig, G., Littell, P. 2017. "Learning Language Representations for Typology Prediction." *EMNLP 2017*, pp. 2529–2535. DOI 10.18653/v1/D17-1268. [full text] — [ACL Anthology D17-1268](https://aclanthology.org/D17-1268/)
- **Method.** A many-to-one NMT model translates 1,017 languages into English, using Bible translations scraped from bible.com (20.6M sentences). Language vectors (MTVec, and MTCell, the mean encoder cell state) are fed to logistic regression. [full text] — same source
- **Results (Table 1, accuracy).** [full text] — same source

  | Feature class | Majority class | 3-NN geo+genetic | MT vectors only | MT vectors + 3-NN |
  |---|---|---|---|---|
  | Syntax | 69.91 | 83.07 | 77.11 | 86.33 |
  | Phonology | 77.92 | 86.59 | 85.77 | 89.04 |
  | Inventory | 85.17 | 90.68 | 90.06 | 91.03 |

**Bjerva & Augenstein 2018**
- **Citation.** Bjerva, J., Augenstein, I. 2018. "From Phonology to Syntax: Unsupervised Linguistic Typology at Different Levels with Language Embeddings." *NAACL-HLT 2018*, pp. 907–916. DOI 10.18653/v1/N18-1083. [abstract only] — [ACL Anthology N18-1083](https://aclanthology.org/N18-1083/)
- **Main claims.** The paper covers more than 800 languages. Language embeddings are learned through grapheme-to-phoneme conversion, phoneme reconstruction, morphological inflection and POS tagging. The abstract states that only "100 out of over 7,000 languages" are fully covered in WALS. Embeddings differ depending on the task, and they predict WALS features "with high accuracy", including for unseen families. The numbers were not verified. [abstract only] — same source

**SIGTYP 2020 shared task**
- **Citation.** Bjerva, J., Salesky, E., Mielke, S. J., Chaudhary, A., Celano, G. G. A., Ponti, E. M., Vylomova, E., Cotterell, R., Augenstein, I. 2020. "SIGTYP 2020 Shared Task: Prediction of Typological Features." *Proc. 2nd SIGTYP Workshop*, pp. 1–11. arXiv 2010.08246. [full text] — [ACL Anthology 2020.sigtyp-1.1](https://aclanthology.org/2020.sigtyp-1.1/)
- **Setup.** [full text] — same source
  - Data: WALS languages with more than 3 features, and features present in more than 9 languages; split 90/5/5.
  - Controlled test set: six held-out genera (Mayan, Tucanoan, Madang, Mahakiranti, Northern Pama-Nyungan, and Nilotic for Africa) plus a random 10%.
  - Every training language in the same genus, or spoken within 1,000 km of a test language, was removed, leaving 1,250 training languages.
  - The test set has 149 languages and 2,417 feature values to predict, with 5–95% of each language's features hidden.
  - The metric is accuracy averaged per language, then per genus, then overall.
- **Results.** [full text] — same source
  - There were 8 submissions from 5 teams.
  - ÚFAL won the constrained track (feature-correlation estimation ensembled with a neural model) and was best overall. CrossLingference won the unconstrained track (phylogenies inferred from ASJP Swadesh lists).
  - "The best system only achieved a macro-averaged accuracy of 75%."
  - Systems that use feature correlations do best, but "struggle with predicting feature values for languages where few features are known".
  - The hardest features are those with rare values. Systems biased toward frequent values over-predict SVO.

**Östling & Kurfalı 2023**
- **Citation.** Östling, R., Kurfalı, M. 2023. "Language Embeddings Sometimes Contain Typological Generalizations." *Computational Linguistics* 49(4): 1003–1051. DOI 10.1162/coli_a_00491. arXiv 2301.08115. [full text] — [ACL Anthology 2023.cl-4.6](https://aclanthology.org/2023.cl-4.6/)
- **Setup.** Bible translations in 1,295 languages. [full text] — same source
  - Language vectors compared: word and character LMs, NMT (to and from English), noun and verb reinflection models, an encoder, the Malaviya MTVec/MTCell vectors, mBERT and XLM-R.
  - They are evaluated with L2 logistic regression under cross-validation that keeps related languages apart.
  - Reference labels come from URIEL/WALS and from features projected from 35 UD-annotated translations to 1,664 low-resource translations.
- **Measuring affixation type directly from text (Section 5.5).** [full text] — same source
  - Method: sample 1,000 same-paradigm word pairs per part of speech and locate the Levenshtein edits. A pair counts as prefixing if all edits fall in the first half of the word, and as suffixing if all fall in the second half.
  - Against WALS 26A this gives family-balanced accuracy of 85.6% and mean F1 0.798.
  - The score is "pulled down mainly by the low performance for identifying prefixing languages (recall 74% and precision 65%)".
- **What the learned vectors capture.** [full text] — same source
  - Word-LM vectors encode object–verb order. Reinflection models encode overall prefixing vs suffixing, but "no models are able to single out the position of affixes for specific grammatical categories".
  - Word-LM F1 across all languages (Table 4): adjective–noun 0.639, numeral–noun 0.762, relative clause–noun 0.648.
  - Subject–verb order is hard to project from text (F1 0.673).
  - Most models "do not appear to have made linguistically meaningful generalizations". Naive cross-validation that lets related languages into training produces spurious detections (Section 8.3).
- **Training-data bias in pretrained models.** In mBERT's training data, only four languages use noun–numeral order (Malagasy, Swahili, Burmese, Newari). Worldwide, 608 of 1,087 languages (56%) do. [full text] — same source

**Hammarström 2021**
- **Citation.** Hammarström, H. 2021. "Measuring Prefixation and Suffixation in the Languages of the World." *Proc. 3rd SIGTYP Workshop*, pp. 81–89. DOI 10.18653/v1/2021.sigtyp-1.8. [full text] — [ACL Anthology 2021.sigtyp-1.8](https://aclanthology.org/2021.sigtyp-1.8/)
- **Three measures compared.** [full text] — same source
  - Humans reading grammars: Dryer 26A, 948 languages.
  - Machines reading grammars: counting the terms "prefix" and "suffix" across grammars of 4,287 languages.
  - Machines reading raw text: substring counts in New Testament translations of 1,030 languages.
- **Agreement.** [full text] — same source
  - Suffix ratios range from 0.51 to 0.68. The raw-text measure is about 0.51, showing almost no suffix preference.
  - All three measures correlate at r > 0.5. Agreement on prefix vs suffix direction is about 0.7.
  - Östling & Kurfalı report the grammar-mining agreement with Dryer as 75% over 917 languages. [secondary] — [Östling & Kurfalı 2023](https://aclanthology.org/2023.cl-4.6/)

**Word-order prediction by fine-tuned language models (Baylor et al. 2023)**
- Fine-tuned models predicted WALS 81A from English Wikipedia text. Accuracy: majority baseline 52.16%, BERT 59.05%, RoBERTa 52.16%, XLM 56.11%. [full text, ar5iv] — [Baylor, Ploeger & Bjerva 2023, arXiv 2310.13440](https://arxiv.org/abs/2310.13440)

**LLM-era work** [2026]
- **WALS as a multiple-choice benchmark.** Arčon, T., Klemen, M., Robnik-Šikonja, M., Dobrovoljc, K., et al. 2026. "Evaluating Metalinguistic Knowledge in Large Language Models across the World's Languages." arXiv 2602.02182 (preprint, no venue stated). [abstract only] — [arXiv](https://arxiv.org/abs/2602.02182)
  - Covers 192 WALS features and 2,660 languages.
  - The best model, GPT-4o, scores 0.367. No model beats the majority-class baseline.
  - Resource indicators (Wikipedia size, corpus availability) predict accuracy better than genealogy or geography.
- **In-context prediction with neighbour evidence.** Wang, Q., Ng, Y. H., Khan, A., Lee, E.-S. A. 2026. "Typological Feature Prediction with Large Language Models: An In-Context Learning Approach." arXiv 2609.03775, accepted to EMNLP 2026. [abstract only] — [arXiv](https://arxiv.org/abs/2609.03775)
  - Uses URIEL+ and Glottolog. "Zero-shot prompting is insufficient." Adding phylogenetic and geographic neighbour evidence lets LLMs beat the baselines.
- **Retrieval from grammar books.** Hus, J., Anastasopoulos, A. 2026. "A RAG Approach for Typological Database Completion." *Proc. 8th SIGTYP Workshop*, pp. 39–49, Rabat. DOI 10.18653/v1/2026.sigtyp-main.7. [abstract only] — [ACL Anthology](https://aclanthology.org/2026.sigtyp-main.7/)
  - Retrieves from grammar books to fill Grambank values, tested on 5 low-resource languages. The abstract gives no numbers.

### Inferences
- **Relevance to RQ4: the measurement already exists.** Methods for measuring prefixing vs suffixing from raw or parallel text exist: Hammarström's raw-text measure and Östling & Kurfalı's Levenshtein paradigm method. Their accuracy against WALS is about 70–86%, and they are weakest on prefixing languages.
- **Bantu is a hard case for these methods.** Bantu verbs carry several prefixes (subject, tense, object) plus suffixes (final vowel, extensions), and Swahili is coded "weakly prefixing". A raw-text affix measure on Bantu should be checked against WALS 26A for the 5 Bantu languages that have a value (Zulu, Xhosa, Shona, Luganda, Swahili) before it is trusted for Kinyarwanda, Chichewa and Tswana.
- **Relevance to RQ4: what counts as evidence.** Evidence that typology is "recoverable from representations" only counts if the evaluation holds out the language's family. Malaviya et al. 2017 did not apply such a family hold-out, and Östling & Kurfalı show that naive cross-validation inflates results.

### Gaps
- I did not read the full papers for Bjerva & Augenstein 2018 numbers, Wang et al. 2026 results, or Hus & Anastasopoulos 2026 results.
- I found no study that measures noun-class or gender systems from raw text for Bantu languages.
- I found no published evaluation of raw-text affix measures restricted to African or Bantu languages.

---

## Q5. What do learned language representations encode: family or typology?

### Takeaway
The evidence is mixed and depends on the method:
- Bjerva et al. (2019) report that structural similarity correlates best with similarity between language representations, and treat genetic relatedness as a confounder.
- Choenni & Shutova (2022) find typological properties encoded jointly for similar languages, but their language sample is small and Indo-European.
- Östling & Kurfalı (2023) show that most apparent typology disappears under family-controlled evaluation. Clustering of language vectors by family is not evidence of typological generalization.
- 2026 work suggests multilingual models are organized first by script and surface form.

### Cited Findings
- **Bjerva et al. 2019.** Bjerva, J., Östling, R., Han Veiga, M., Tiedemann, J., Augenstein, I. 2019. "What Do Language Representations Really Represent?" *Computational Linguistics* 45(2): 381–389. DOI 10.1162/coli_a_00351. [abstract only] — [ACL Anthology J19-2006](https://aclanthology.org/J19-2006/)
  - Structural similarity "found to correlate most strongly with language representation similarity". Genetic relationships "appears to be a confounding factor".
  - The representations come from LMs trained on text translated into English. I did not verify the corpus name.
- **Choenni & Shutova 2022.** Choenni, R., Shutova, E. 2022. "Investigating Language Relationships in Multilingual Sentence Encoders Through the Lens of Linguistic Typology." *Computational Linguistics* 48(3): 635–672. DOI 10.1162/coli_a_00444. [abstract only] — [ACL Anthology 2022.cl-3.5](https://aclanthology.org/2022.cl-3.5/)
  - Models probed: LASER, mBERT, XLM and XLM-R. Properties are "encoded jointly across typologically similar languages" in mBERT and XLM-R, and the pattern differs with pretraining strategy.
  - Östling & Kurfalı note that the study used seven pairs of closely related Indo-European languages. Sentence-level F1 was high, "although at a language level many features are consistently predicted incorrectly". [secondary] — [Östling & Kurfalı 2023](https://aclanthology.org/2023.cl-4.6/)
  - The earlier preprint used 25 WALS-based probing tasks. Typological information was spread across layers in mBERT and XLM-R, and concentrated in lower layers of LASER and XLM. [secondary: search snippet] — [arXiv 2009.12862](https://arxiv.org/abs/2009.12862)
- **Östling & Kurfalı 2023 on family clustering.** That language vectors cluster like family trees (Östling & Tiedemann 2017; Oncevay et al. 2020; Tan et al. 2019) "do[es] not reveal much about whether linguistic generalizations are made by the model". [full text] — [Östling & Kurfalı 2023](https://aclanthology.org/2023.cl-4.6/)
- **Verma et al. 2026** [2026]. Verma, A. A. K., Chatterjee, A., Gupta, M., Chakraborty, T. 2026. "Multilingual Language Models Encode Script Over Linguistic Structure." arXiv 2604.05090, accepted at ACL 2026 Main. [abstract only] — [arXiv](https://arxiv.org/abs/2604.05090)
  - Language-associated units (found with LAPE and sparse autoencoders) are "strongly conditioned on orthography". Romanized input yields "near-disjoint representations".
  - Typological structure becomes more accessible in deeper layers.
- **Malaviya et al. 2017 (see Q4).** Their NMT-derived vectors alone predict syntax worse (77.11) than a geo+genetic 3-NN (83.07). [full text] — [Malaviya et al. 2017](https://aclanthology.org/D17-1268/)

### Inferences
- **Relevance to RQ2 and RQ4.** All 12 study languages are written in Latin script, so the script effect reported by Verma et al. (2026) is held roughly constant. Within Bantu, however, shared vocabulary and noun-class prefixes make family and typology hard to separate. Any representation-based typology measure needs a family-held-out control.

### Gaps
- I found no 2023–2026 probing study that includes the study's Bantu languages, or that probes noun class or prefixing in African languages.
- Methods and numbers for the 2026 papers in this section are from abstracts only.

---

## Q6. Known criticisms of using database typology in NLP

### Takeaway
The main criticisms are:
- Values are forced into categories or binarized.
- WALS and Grambank disagree with each other: exact agreement is only 58% for word order.
- Missing values are filled with undocumented defaults or with values from relatives (Toossi et al. 2024; URIEL+ 2025/2026).
- Downstream gains are small.
- "Typological diversity" claims in NLP are poorly defined.
- The prediction work is not aligned with what linguists need.

### Cited Findings
- **WALS vs Grambank disagreement (Baylor, Ploeger & Bjerva 2023).** Baylor, E., Ploeger, E., Bjerva, J. 2023. "The Past, Present, and Future of Typological Databases in NLP." Accepted to Findings of EMNLP 2023 according to arXiv; I did not verify the Anthology ID. [full text via ar5iv] — [arXiv 2310.13440](https://arxiv.org/abs/2310.13440)
  - **Agreement rates (Table 2).** Exact agreement on word order averages 58.12%; "soft" agreement, where the WALS label is a subset of the Grambank labels, is 98.04%. Noun–adjective order agrees 80.13%, reduplication 20.0%, and the overall mean is 69.04%. Word-order agreement is 7.84% in South America.
  - **Treebank variation (UD).** The share of noun–adjective order in English UD is about 31% in one treebank and 1–2% in others. French ranges from about 28% to 72%.
  - **Diagnosis.** Many disagreements stem from the "discrete, categorical nature" of the databases. They also note that typology in NLP has had "only limited effects", citing Ponti et al. 2019 and Üstün et al. 2022.
- **Gradient word-order typology (Baylor, Ploeger & Bjerva 2024).** "Multilingual Gradient Word-Order Typology from Universal Dependencies." *EACL 2024 (Short)*, pp. 42–49. arXiv 2402.01513. [abstract/snippet] — [ACL Anthology 2024.eacl-short.6](https://aclanthology.org/2024.eacl-short.6/)
  - They replace categorical adjective–noun order with proportions counted in UD treebanks, and argue WALS and Grambank are "inconsistent and contradictory".
- **"Typological diversity" claims (Ploeger et al. 2024).** Ploeger, E., Poelman, W., de Lhoneux, M., Bjerva, J. 2024. "What is 'Typological Diversity' in NLP?" *EMNLP 2024*, pp. 5681–5700. DOI 10.18653/v1/2024.emnlp-main.326. [abstract/snippet] — [ACL Anthology](https://aclanthology.org/2024.emnlp-main.326/)
  - They find no shared definition or criteria for typological diversity claims, and propose metrics such as mean pairwise distance and feature inclusion. Skewed language selection can inflate reported multilingual performance.
- **Misalignment with linguists (Bjerva 2024).** Bjerva, J. 2024. "The Role of Typological Feature Prediction in NLP and Linguistics." *Computational Linguistics* 50(2): 781–794. DOI 10.1162/coli_a_00498. [abstract only] — [ACL Anthology 2024.cl-2.8](https://aclanthology.org/2024.cl-2.8/)
  - Feature prediction "suffers from a lack of interdisciplinary alignment". The paper draws on a survey of typologists.
- **Undocumented defaults.** URIEL's distances rely on undocumented defaults, and 1,281 of its 4,005 distance languages used default values. Even URIEL+ is 87% missing. [full text] — [Toossi et al. 2024](https://arxiv.org/html/2405.11125v1); [Khan et al. 2025](https://arxiv.org/html/2409.18472v3)
- **Family information leaking into imputed values.** [full text] — [Littell et al. 2017](https://aclanthology.org/E17-2002/); [Shipton et al. 2026](https://arxiv.org/html/2510.27183v1)
  - URIEL's kNN fills values from "genetic, geographical, and feature distances".
  - URIEL+ (LREC 2026) copies parent values down the Glottolog tree, and its authors note this "may reinforce existing typological biases from well-documented languages".
- **Strong family signal in grammar itself.** Grammatical features carry a strong genealogical signal (Grambank's main finding). Grambank's own analyses needed binarization, cropping to languages and features with at most 25% missing data, and missForest imputation (out-of-bag error 14%). [full text] — [Skirgård et al. 2023](https://doi.org/10.1126/sciadv.adg6175)
- **False positives without family control.** Evaluations that do not hold out related languages give spurious "typology" detections. [full text] — [Östling & Kurfalı 2023](https://aclanthology.org/2023.cl-4.6/)
- **Coarse parameters within Bantu.** Even Bantu-specific parameters "do not capture important differences" among Malawian languages. [secondary] — [LINGUIST List 37.1878](https://linguistlist.org/issues/37/1878/)

### Inferences
- **Relevance to RQ2.** A defensible design would do four things:
  1. Use observed (not imputed) features only, reporting which languages have them.
  2. Compare typology-based LoRA and source-language choices against a family-only control and a geography-only control.
  3. Report language diversity metrics in the style of Ploeger et al. (2024).
  4. Treat the 8 Bantu languages as nearly identical at database resolution.
- **Relevance to RQ4.** Gradient measures counted from text, such as prefix/suffix ratios or noun-class prefix entropy, are the direction both linguists and the NLP critiques point to. Bantu morphology is exactly where categorical values lose the most information.

### Gaps
- Bibliographic details for Ponti et al. 2019 and Üstün et al. 2022 were not re-verified in this session; they are cited via Baylor et al. 2023.
- Universal Dependencies treebank availability for the 12 study languages, needed for gradient measures in the style of Baylor et al., was not checked.
