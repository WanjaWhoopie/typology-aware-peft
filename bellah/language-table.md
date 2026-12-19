# Step 1: language table and Gate 0 check

**Date:** 17 December 2026. **Status:** draft for the supervisor. No model was trained for this file.

**Numbers:** all [Observed]. They come from the pinned datasets and typology databases, computed by the two scripts below. None of them is a model result.

---

## Summary

1. **Gate 0 fails for the central feature, whatever sample we pick.**
   - In MasakhaNER 2.0 and MasakhaPOS, every Bantu language has longer verbs than every non-Bantu language: 5.75–9.42 characters vs. 2.82–5.27.
   - So writing verb prefixes attached to the verb (isiZulu *ngiyakuthanda*, one word for "I love you") occurs only in Bantu languages.
   - Setswana is the only Bantu language that writes them as separate words.
   - Adding more languages from these datasets cannot fix this: all 18 usable languages were checked.
   - Within these datasets, the effect of attached prefixes can't be separated from the effect of being Bantu.
   - **Chosen (17 December 2026): option C.** Attachment is tested only within Bantu. Details and the options considered are in "What the Gate 0 failure means" below.
2. **Adding Wolof and Twi fixes the other features.**
   - The 10-language core sample (8 Bantu, Yorùbá, Hausa) also ties three other features to family: prefixing, noun classes and type-token ratio.
   - Wolof has noun classes without being Bantu. Twi is strongly prefixing without being Bantu.
   - With both added, those three features pass.
3. **Recommended sample: 12 languages:** isiZulu, isiXhosa, chiShona, chiChewa, Kinyarwanda, Luganda, Swahili, Setswana, Yorùbá, Hausa, Wolof, Twi. A lean set of 8 also passes everything except verb length.
4. **Gaps:**
   - Kinyarwanda is in neither Grambank nor WALS 26A/31A.
   - Verb-prefix writing for chiChewa, Kinyarwanda, Luganda and Swahili is known only from our data, not yet from a grammar source.
   - Pretraining exposure has been measured for 5 of the 12 languages.

---

## How the numbers were made

| Output | Script | Inputs |
|---|---|---|
| `results/step1/language_stats.csv`, `results/step1/entity_overlap.csv` | `src/language_stats.py` | MasakhaNER 2.0 (commit `ba5843cd`), MasakhaPOS (revision `78183f7e`), AfroXLMR-large-76L tokenizer (revision `14a5ee38`) |
| `results/step1/typology_features.csv`, `results/step1/sources.json` | `src/typology_features.py` | Grambank CLDF (commit `37f73da5`, 13 April 2026), WALS CLDF (commit `81298aa2`, 28 September 2026), the stats file above, hand-coded orthography with sources |

All database files are in `data_manifest.json` with SHA-256 checksums, like the datasets.

To rerun:

```bash
python bellah/src/language_stats.py --out bellah/results/step1
```

```bash
python bellah/src/typology_features.py --sample zul xho sna nya kin lug swa tsn yor hau wol twi
```

### Measures computed from the data

| Measure | Definition | Why |
|---|---|---|
| Verb length | Mean characters per word tagged VERB in MasakhaPOS (all splits) | Long when subject, tense and object prefixes are written attached to the verb |
| Short function words | Share of words of 1–3 letters tagged AUX, PRON or PART, among all non-punctuation words | High when such markers are written as separate words |
| Type-token ratio | Distinct words per word in the first 20,000 words of NER training text | More word forms per lemma means a higher ratio; a rough measure of how much each word carries |
| Prefixed names | Share of entity mentions whose first word is a lowercase prefix plus a capital (isiZulu *eGoli*, *uKaunda*) | The isiZulu error pattern from the first round |
| Pieces per word | AfroXLMR-76L tokenizer pieces per word | A covariate, not a typology feature (design, Section 6) |
| Entity overlap | Share of a target's test mentions (type and lowercased text) found in a source's training set | Predicts NER transfer (Beukman & Fokam, 2023) |

### Rules for the database features

- **Prefixing vs. suffixing:**
  - WALS 26A where it exists.
  - Otherwise Grambank: prefix share = prefix features coded 1 / (prefix + suffix features coded 1). Prefix features are GB079, 090, 092, 094, 430, 431; suffix features are GB080, 089, 091, 093, 432, 433.
  - Prefixing if the share is above 0.6, suffixing if below 0.4, balanced otherwise.
- **Noun class or gender:**
  - WALS 31A where it exists.
  - Otherwise Grambank:
    - sex-based if GB051 = 1;
    - "noun classes" if at least one class-assignment feature is 1 (GB052, 053, 054, 192, 321) **and** at least one agreement feature is 1 (GB170, 171, 198);
    - "partial" if only one of the two sets has a 1;
    - "none" if every coded value is 0.

---

## Table 1: family and coverage

| Code | Language | WALS family / genus | Grambank (affix features coded, of 12) | AfroXLMR-76L card |
|---|---|---|---|---|
| zul | isiZulu | Niger-Congo / Bantu | 4 | listed |
| xho | isiXhosa | Niger-Congo / Bantu | 12 | listed |
| sna | chiShona | Niger-Congo / Bantu | 12 | listed |
| nya | chiChewa | Niger-Congo / Bantu | not in Grambank | listed |
| kin | Kinyarwanda | Niger-Congo / Bantu | not in Grambank | listed |
| lug | Luganda | Niger-Congo / Bantu | 7 | listed |
| swa | Swahili | Niger-Congo / Bantu | 12 | listed |
| tsn | Setswana | Niger-Congo / Bantu | 12 | listed |
| yor | Yorùbá | Niger-Congo / Defoid | not in Grambank | listed |
| hau | Hausa | Afro-Asiatic / West Chadic | 8 | listed |
| wol | Wolof | Niger-Congo / Wolof | 8 | listed |
| twi | Twi | Niger-Congo / Tano | 8 | listed |
| ibo | Igbo | Niger-Congo / Igboid | 12 | listed |
| ewe | Ewe | Niger-Congo / Gbe | 7 | listed |
| fon | Fon | Niger-Congo / Gbe | 12 | listed |
| bam | Bambara | Mande / Western Mande | 8 | listed |
| luo | Dholuo | Eastern Sudanic / Western Nilotic | 12 | listed |
| mos | Mooré | Niger-Congo / Oti-Volta | not in Grambank | listed |
| pcm | Nigerian Pidgin | Creoles and Pidgins | not in Grambank | listed |
| bbj | Ghomálá' | not in WALS | not in Grambank | not listed |

**Notes on Table 1:**
- AfroXLMR-76L coverage is read from the model card at the pinned revision.
  - Setswana is in the card's language tags (`tn`) but missing from its written list of 76 languages, so the card is inconsistent there.
  - Ghomálá' is in neither.
  - The card gives no corpus size per language.
- All 20 languages use Latin script, so script is constant in any sample from these datasets.

**Left out:**
- **Ghomálá'** (bbj): a Grassfields Bantu language, so it sits on the family boundary. It is in neither database and not listed for the model.
- **Nigerian Pidgin** (pcm): an English-based creole.

## Table 2: typology features

| Code | Verb prefixes: grammar source | Verb length (chars) | Short function words | Prefixing vs. suffixing | Noun class or gender | Type-token ratio | Prefixed names |
|---|---|---|---|---|---|---|---|
| zul | attached (MP26; K16) | 8.45 | 0.002 | prefixing (WALS 26A) | noun classes (WALS 31A) | 0.407 | 0.528 |
| xho | attached (K16) | 8.30 | 0.015 | prefixing (WALS 26A) | noun classes (Grambank) | 0.458 | 0.611 |
| sna | attached (K16) | 8.48 | 0.013 | prefixing (WALS 26A) | noun classes (WALS 31A) | 0.347 | 0.397 |
| nya | not found | 8.36 | 0.018 | – | noun classes (WALS 31A) | 0.314 | 0.001 |
| kin | not found | 7.44 | 0.112 | – | – | 0.310 | 0.000 |
| lug | not found | 9.15 | 0.010 | prefixing (WALS 26A) | noun classes (Grambank) | 0.306 | 0.000 |
| swa | not found | 9.41 | 0.017 | prefixing (WALS 26A) | noun classes (WALS 31A) | 0.220 | 0.000 |
| tsn | separate (P09; MP26) | 5.75 | 0.087 | prefixing (Grambank, share 0.8) | noun classes (Grambank) | 0.164 | 0.006 |
| yor | not found | 3.69 | 0.118 | little affixation (WALS 26A) | none (WALS 31A) | 0.140 | 0.000 |
| hau | not found | 4.77 | 0.230 | little affixation (WALS 26A) | sex-based (WALS 31A) | 0.161 | 0.000 |
| wol | not found | 4.53 | 0.177 | little affixation (WALS 26A) | noun classes (Grambank) | 0.172 | 0.000 |
| twi | not found | 4.20 | 0.076 | prefixing (WALS 26A) | partial (Grambank) | 0.200 | 0.001 |
| ibo | not found | 4.76 | 0.138 | prefixing (Grambank, share 0.75) | none (WALS 31A) | 0.170 | 0.000 |
| ewe | not found | 2.82 | 0.017 | balanced (WALS 26A) | none (WALS 31A) | 0.166 | 0.001 |
| fon | not found | 2.82 | 0.110 | – | none (Grambank) | 0.082 | 0.000 |
| bam | not found | 3.84 | 0.345 | suffixing (WALS 26A) | none (Grambank) | 0.159 | 0.000 |
| luo | not found | 5.27 | 0.070 | balanced (WALS 26A) | partial (Grambank) | 0.195 | 0.000 |
| mos | not found | 3.85 | 0.135 | suffixing (WALS 26A) | – | 0.154 | 0.001 |
| pcm | not found | 4.48 | 0.150 | – | – | 0.194 | 0.000 |
| bbj | not found | 4.11 | 0.218 | – | – | 0.214 | 0.000 |

**Reading Table 2:**
- **Grammar sources:**
  - Only MP26 and P09 state outright how prefixes are written (isiZulu attached; Setswana separate, like Sepedi).
  - K16 shows that isiXhosa and chiShona have word-length distributions that do not differ significantly from isiZulu's on the UDHR. That is corpus evidence of the same kind as our verb length, not a grammar statement.
- **chiChewa, Kinyarwanda, Luganda, Swahili:**
  - Their verbs are as long as isiZulu's or longer (7.44–9.41), so the data say their prefixes are written attached.
  - Swahili has the longest verbs of all 20 languages.
  - A grammar citation is still needed for each of the four. The design asks for written sources, not memory.
- **Non-Bantu languages:** grammar sources for prefix writing were not searched. For Gate 0 the data measure decides, and it puts every one of them below every Bantu language.
- **Twi** is "partial": Grambank codes animacy in noun class assignment (GB053) but not agreement.
- **Wolof** is "noun classes": animacy and plant status in assignment (GB053, GB054), and demonstrative and numeral agreement (GB171, GB198).

## Table 3: covariates and dataset sizes

| Code | NER train / dev / test | POS train / dev / test | Pieces per word | Pseudo-perplexity (first round) | Own-train entity overlap | Highest other source (overlap) | Tone (WALS 13A) |
|---|---|---|---|---|---|---|---|
| zul | 5848 / 836 / 1670 | 753 / 150 / 601 | 2.59 | 11.04 | 0.35 | xho (0.19) | Simple tone system |
| xho | 5718 / 817 / 1633 | 752 / 150 / 601 | 2.68 | not measured | 0.44 | zul (0.18) | – |
| sna | 6207 / 887 / 1773 | 747 / 149 / 596 | 2.56 | not measured | 0.60 | twi (0.12) | – |
| nya | 6250 / 893 / 1785 | 728 / 145 / 582 | 2.31 | not measured | 0.62 | swa (0.12) | – |
| kin | 7825 / 1118 / 2235 | 757 / 151 / 604 | 2.31 | 8.19 | 0.53 | swa (0.24) | – |
| lug | 4942 / 706 / 1412 | 733 / 146 / 586 | 2.54 | 40.04 | 0.63 | swa (0.28) | – |
| swa | 6593 / 942 / 1883 | 693 / 138 / 553 | 1.45 | 12.08 | 0.80 | pcm (0.33) | No tones |
| tsn | 3489 / 499 / 996 | 754 / 150 / 602 | 1.73 | not measured | 0.59 | zul (0.30) | – |
| yor | 6876 / 983 / 1964 | 893 / 178 / 713 | 2.90 | not measured | 0.48 | pcm (0.07) | Complex tone system |
| hau | 5716 / 816 / 1633 | 753 / 150 / 601 | 1.50 | 10.16 | 0.42 | yor (0.27) | Simple tone system |
| wol | 4593 / 656 / 1312 | 782 / 156 / 625 | 1.93 | not measured | 0.59 | ewe (0.08) | No tones |
| twi | 4240 / 605 / 1211 | 785 / 157 / 628 | 2.23 | not measured | 0.53 | pcm (0.16) | Simple tone system |
| ibo | 7634 / 1090 / 2181 | 803 / 160 / 642 | 2.31 | not measured | 0.53 | pcm (0.26) | Simple tone system |
| ewe | 3505 / 501 / 1001 | 728 / 145 / 582 | 2.35 | not measured | 0.66 | fon (0.34) | Simple tone system |
| fon | 4343 / 623 / 1228 | 810 / 161 / 646 | 2.55 | not measured | 0.51 | ewe (0.09) | – |
| bam | 4462 / 638 / 1274 | 775 / 154 / 619 | 2.39 | not measured | 0.54 | pcm (0.12) | Simple tone system |
| luo | 5161 / 737 / 1474 | 758 / 151 / 606 | 1.74 | not measured | 0.42 | swa (0.17) | Simple tone system |
| mos | 4532 / 648 / 1294 | 757 / 151 / 604 | 2.12 | not measured | 0.32 | ewe (0.11) | – |
| pcm | 5646 / 806 / 1613 | 752 / 150 / 600 | 1.30 | not measured | 0.52 | yor (0.35) | – |
| bbj | 3384 / 483 / 966 | 750 / 149 / 599 | 2.77 | not measured | 0.36 | ewe (0.07) | – |

**Reading Table 3:**
- **Pseudo-perplexity:** from the first round (`results/pppl/summary.md`): word-level, on 204 parallel SIB-200 sentences.
  - The other sample languages need the same measure before Step 3. `src/pseudo_perplexity.py` can be reused by path; it needs a GPU for about an hour [Estimate].
  - Whether SIB-200 covers all 12 sample languages is not yet checked.
- **Dataset sizes:**
  - Every POS training set has 693–893 sentences, so the design's "1,000 training sentences" regime exists for NER only.
  - NER training sizes differ by a factor of 2.2 (Setswana 3,489 vs. Kinyarwanda 7,825). Training-set size has to stay a covariate.
- **Entity overlap:**
  - The highest overlaps between different languages follow geography and the news sources, not family:
    - Swahili, Kinyarwanda and Luganda: 0.24–0.31 between them;
    - Setswana test mentions in isiZulu training: 0.30;
    - Hausa in Yorùbá: 0.27;
    - Ewe in Fon: 0.34.
  - So transfer results need entity overlap as a covariate.

---

## Gate 0 results

Rule:
- **Tied:** a feature counts as tied to family (Narrow Bantu vs. not) when no value occurs in both groups (categorical features) or the two groups' ranges do not overlap (measures).
- **Missing values:** languages without a value are left out of that feature's check and listed.
- **Grammar-source orthography:** reported, but it decides nothing yet, because no non-Bantu language has been coded. Verb length is the measure that decides.

| Feature | Core 10 | Core 10 + Wolof + Twi (12) | Lean 8 | All 18 usable |
|---|---|---|---|---|
| Verb length | **tied** (Bantu 5.75–9.42, other 3.69–4.77) | **tied** (other 3.69–4.77) | **tied** (other 3.69–4.53) | **tied** (other 2.82–5.27) |
| Prefixing vs. suffixing | **tied** (Bantu all prefixing; other all little affixation) | passes (Twi is prefixing) | passes | passes |
| Noun class or gender | **tied** (Bantu all noun classes; other none or sex-based) | passes (Wolof has noun classes) | passes | passes |
| Short function words | **tied** (Bantu 0.002–0.112, other 0.118–0.230) | passes narrowly (Twi 0.076 vs. Kinyarwanda 0.112) | passes (Bantu 0.002–0.087, other 0.076–0.177) | passes |
| Type-token ratio | **tied** (Bantu 0.164–0.458, other 0.140–0.161) | passes narrowly (Twi 0.200 and Wolof 0.172 vs. Setswana 0.164) | passes | passes |
| Prefixed names | passes | passes | passes | passes |

- **Lean 8:** isiZulu, isiXhosa, Setswana, Swahili, Luganda, Yorùbá, Wolof, Twi.
- **All 18 usable:** the 20 languages without Ghomálá' and Nigerian Pidgin.

**Prefixed names pass only formally.** The non-Bantu languages and five of the eight Bantu languages have none, so the contrast is within Bantu: isiZulu, isiXhosa and chiShona against the rest. That is a usable contrast for the isiZulu mechanism, but not one that separates typology from family.

**Missing values:**
- Prefixing: chiChewa and Kinyarwanda.
- Noun class or gender: Kinyarwanda.

## What the Gate 0 failure means

Verb-prefix attachment is the feature the paper's premise rests on ("morphologically rich" here mostly means long words built from attached prefixes). In these two datasets it varies only inside Bantu, and there through one language, Setswana. Three ways forward, for the supervisor to choose:

| Option | What it does | Cost [Estimate] | Weakness |
|---|---|---|---|
| **A. Change the writing, keep the language** | Rewrite isiZulu (and isiXhosa) with verb prefixes split off as separate words, and Setswana with them joined. Run the Step 4 comparisons on both versions. Family is held fixed by construction, so a change in the preferred setup can only come from the writing. | Two to three extra languages' worth of Step 4 runs; a prefix segmenter per rewritten language (the design assumes gold segmentation exists for isiZulu; not yet confirmed) | Rewritten text is unlike the model's pretraining text, so pretraining exposure changes too. Report pseudo-perplexity of both versions. |
| **B. Add Bantu languages with separate prefixes** | Find NER or POS data for Sepedi or Sesotho, which write prefixes separately like Setswana (MP26 states this for Sepedi) | Data search; new data may differ in domain, tags and size | Not checked: which datasets exist, their licence and tag sets. More separate-prefix languages are still Bantu, so family remains tied for verb length. |
| **C. Keep attachment as a within-Bantu contrast only** | Pre-register that attachment cannot be separated from family with these data. Test it only as Setswana vs. the other seven Bantu languages, and rest RQ2's typology-vs-family test on the features that pass (prefixing, noun classes, type-token ratio, prefixed names). | None | One language on one side: a Setswana result can't be told apart from anything else particular to Setswana. |

**Chosen on 17 December 2026: option C** (to be agreed with the supervisor; decision D1 in `preregistration.md`).
- **The within-Bantu test:**
  - Across the 8 Bantu languages, verb length is correlated with each outcome. Every correlation is repeated without Setswana.
  - Setswana is also compared with the other seven.
  - The full rule is in `preregistration.md`, Section 7.
- **Across families, attachment is left out.** Verb length and short function words both measure attachment, so neither goes into the Gate B comparison of typology with family. Short function words pass Gate 0 only narrowly, and they measure the same writing property.
- **What this gives up:**
  - No result can say attachment acts apart from family.
  - A result that rests on Setswana can't be told apart from anything else particular to Setswana.
  - A and B stay open if the supervisor prefers one of them.

---

## Recommended sample

| Role | Languages | Gate 0 job |
|---|---|---|
| Bantu, prefixes attached | isiZulu, isiXhosa, chiShona, chiChewa, Kinyarwanda, Luganda, Swahili | Main targets; isiZulu, isiXhosa and chiShona also carry prefixed names |
| Bantu, prefixes separate | Setswana | The only within-Bantu contrast for attachment |
| Non-Bantu, little affixation | Yorùbá, Hausa | Contrast on morphology; Hausa has sex-based gender |
| Non-Bantu, noun classes | Wolof | Breaks the noun-class tie |
| Non-Bantu, prefixing | Twi | Breaks the prefixing tie |

- **Lean 8:** isiZulu, isiXhosa, Setswana, Swahili, Luganda, Yorùbá, Wolof, Twi.
  - It keeps both kinds of prefix writing, the prefixed-name contrast, the Bantu language with the lowest pretraining exposure (Luganda) and both tie-breakers.
  - It drops chiShona, chiChewa, Kinyarwanda and Hausa.
- **Compute:** the full plan was estimated for 10 languages, so the 12-language sample costs about 20% more [Estimate].

---

## Still to do before the sample is final

1. Grammar sources for how chiChewa, Kinyarwanda, Luganda and Swahili write verb prefixes. Someone who knows these languages may know the standard references faster than a search.
2. Kinyarwanda's prefixing and noun-class values: it is in neither database, so they need a grammar source.
3. Pseudo-perplexity for the seven sample languages without it (GPU, start of Step 3), and a check that SIB-200 covers them.
4. Morphemes per word (design, Section 6) is not computed yet. Type-token ratio stands in for it here; the Morfessor estimate belongs to Step 6, or earlier if the Step 4 predictor needs it.
5. Corpus size per language for AfroXLMR-76L: not on the model card; check the paper.

---

## Sources

- **MP26:** Marais, L. & Pretorius, L. (2026). [Word segmentation for UD: a comparison of isiZulu and Sepedi](https://aclanthology.org/2026.udw-1.10/). UDW 2026, pp. 116–127.
  - Says isiZulu is conjunctive.
  - Says Sepedi is disjunctive and that Setswana shares Sepedi's disjunctive orthography.
- **P09:** Pretorius, R., Berg, A., Pretorius, L. & Viljoen, B. (2009). [Setswana tokenisation and computational verb morphology: facing the challenge of a disjunctive orthography](https://aclanthology.org/W09-0710/). AfLaT 2009, pp. 66–73.
- **K16:** Keet, C. M. (2016). [An assessment of orthographic similarity measures for several African languages](https://arxiv.org/abs/1608.03065). arXiv:1608.03065.
  - UDHR word-length distributions.
  - Finds no significant difference between isiZulu, isiXhosa, isiNdebele, chiShona and Runyankore.
- **Further reading (abstract read, full text not yet):** Prinsloo, D. J. & de Schryver, G.-M. (2002). [Towards an 11 × 11 array for the degree of conjunctivism/disjunctivism of the South African languages](https://doi.org/10.53228/njas.v11i2.359). Nordic Journal of African Studies 11(2).
- **Grambank:** CLDF release on GitHub, commit `37f73da55cf8b426c82383f46a972bc59ce6cf76` (Skirgård et al., 2023, Science Advances).
- **WALS:** CLDF release on GitHub, commit `81298aa26d01fdc11b769bcc7fa87ad9e43d7ccd` (Dryer & Haspelmath, eds., WALS Online). Features 26A, 30A, 31A, 13A.
- **AfroXLMR-large-76L:** [model card](https://huggingface.co/Davlan/afro-xlmr-large-76L/blob/14a5ee38911f7f9992cf7a1c5fcd1588d9d14319/README.md) at the pinned revision.
