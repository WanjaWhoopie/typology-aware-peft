# Presentation notes: what earlier work tells us

**For:** `literature_summary_tables.pdf` (3 pages: Table 1 on pages 1–2, Table 2 on page 3).
**Length:** about 15 minutes [Estimate].

**How to use these notes.** Each section has three parts:
- **Say:** what to tell the room, in plain words.
- **Terms:** short explanations of the technical words in that row. Use them if someone asks, or say them in passing.
- **If asked:** likely questions, with answers.

All numbers in the tables are the papers' own. About 60 of the headline numbers were checked against the papers' texts. Results marked "our earlier round" are this project's own November results, not published work.

---

## Opening (1 minute)

**Say**
- "Before running more experiments, we checked what others have already done. We looked at six areas of earlier work, about 130 papers in total."
- "Table 1 groups that work into seven strands. Table 2 lines it up against our four research questions: what's already known, what's new in our study, and the main risk."
- "The short version has three parts:
  - nobody has done exactly what we propose;
  - what others found makes a positive result less likely in some places;
  - it tells us which controls and baselines we need."

**Terms**
- **PEFT (parameter-efficient fine-tuning):** training a small add-on instead of the whole model. **LoRA** is the most common kind. In our setup it trains 0.14% of the model's weights.
- **Typology:** how a language builds its words and sentences, for example prefixes, noun classes and word order.
- **Family:** which languages a language descends from, for example Bantu.

---

## Table 1, row 1: Morphology and subword tokenization (2 minutes)

**Say**
- "Models don't read whole words. They read pieces from a fixed vocabulary. In isiZulu, 88% of words get split into pieces [our earlier round], and the splits rarely match the real word parts."
- "The natural assumption is that this is why models do worse on languages like isiZulu. The literature says that isn't proven. A 2025 study puts the gap down to the amount of training data. A follow-up the same year showed those studies mix several causes together, so neither side is settled."
- "More useful for us: NER and POS are the tasks *least* affected by how words are split."
- "KinyaBERT is the key precedent. Giving a normal model the word parts made NER *worse*, 72.8 against 74.8. Only a model built and pretrained around word parts gained, reaching 77.2. That matches what happened to us in November: feeding in word parts lowered our NER scores by 3.9 to 7.0 points."
- "One open question we could answer: MasakhaNER 2.0 noticed that isiZulu, isiXhosa and chiShona write names with a capital letter *after* a prefix, as in *uSipho*. They suggested this hurts transfer from other languages, but never tested it."

**Terms**
- **Morpheme:** the smallest meaningful part of a word. isiZulu *ngi-ya-ku-thand-a* is "I – (present) – you – love – (final vowel)", meaning "I love you".
- **Subword tokenizer:** the part of the model that splits text into vocabulary pieces before the model sees it. **Unigram** is the splitting method XLM-R and AfroXLMR use.
- **"Recovers 44.5% of morpheme boundaries":** compared with where linguists put the boundaries between word parts, the tokenizer's splits score 44.5 out of 100 (boundary F1).
- **ρ (rho), Spearman correlation:** measures whether two things rise together. 0 means unrelated and 1 means perfectly linked. ρ = 0.28 for NER and 0.09 for POS mean a better tokenizer barely predicts a better score on these tasks.
- **p-value (p = 0.077):** the chance of seeing a difference this large if there were really none. The usual cut-off is 0.05, so 0.077 counts as "not significant". But "not significant" does not prove there is no difference, which is exactly the critics' point.
- **Confounded:** two possible causes changed together, so you can't tell which one produced the result.
- **KinyaBERT's two-tier model:**
  - The first part reads each word's morphemes, supplied by a separate tool that analyses word structure, and builds one summary per word.
  - The second part reads the sentence as a sequence of those word summaries.
  - It was pretrained from scratch on Kinyarwanda.

**If asked**
- *"So word structure doesn't matter?"* It isn't proven to be the cause of the gap. And changing the model's input doesn't help unless the model was pretrained for that input. That's why our plan changes the add-on, not the input.
- *"Is our weak isiZulu transfer related to the prefixed names?"* Possibly. Our NER transfer into isiZulu reached 40–53 F1 [our earlier round]. That's close to what MasakhaNER 2.0 reports for training on English and testing on isiZulu (44.7, with a different model). We could test the prefix explanation, but it isn't in the plan yet.

---

## Row 2: The closest precedent (1 minute)

**Say**
- "The work closest to our idea is Nakashole, ACL 2025, which won an Outstanding Paper award."
- "It measured how heavily each Bantu language uses noun-class prefixes, and used that score to decide which part of the model handles each input. It worked: 92.0% accuracy, against 79.8% for a simpler routing method and 89.9% for a single undivided model."
- "But it is quite different from our study. It retrains the whole model, a much larger one, on a word-level task: deciding which noun class a word belongs to. It doesn't use LoRA, NER or POS."
- "So it shows that a measure of Bantu structure *can* guide adaptation. It doesn't do what we propose."

**Terms**
- **Noun class:** Bantu nouns fall into many classes, a bit like grammatical gender but with 10–20 classes, each marked by a prefix: *umu-ntu* "person", *aba-ntu* "people". The class controls agreement on verbs and adjectives across the sentence.
- **Morphological Index:** Nakashole's score for how much a language relies on prefixes to mark noun class, built from the lengths of its prefixes.
- **Mixture of experts and routing:** the model contains several sub-networks ("experts"). A "router" decides which expert handles each input. Here the router uses the Morphological Index.
- **mT5-XL:** Google's multilingual model with about 3.7 billion weights, roughly 6–7 times larger than ours (559 million).
- **Full fine-tuning:** retraining every weight of the model.

**If asked**
- *"Does this paper already do our study?"* No. The task is different (classifying single nouns), the method is different (full fine-tuning plus routing), and there is no PEFT. We cite it as the closest precedent. Its score covers 5 of our 8 Bantu languages (Luganda, Shona, Swahili, Xhosa, Zulu), so it could even serve as a graded within-Bantu measure.

---

## Row 3: Typological databases (1.5 minutes)

**Say**
- "To use typology, a method needs values for each language. The standard databases are mostly empty:
  - WALS has values in only about 15% of its cells;
  - URIEL+ is about 87% missing;
  - URIEL has no typological values at all for 31% of its languages."
- "Grambank, the newest database, has no entry for Kinyarwanda, Chichewa or Yoruba."
- "Where our eight Bantu languages *are* coded, they look nearly identical: the same word order, all prefixing (Kiswahili only weakly), all with many noun classes. Kinyarwanda isn't even coded for prefixing or noun classes in WALS."
- "Missing values are usually filled in by copying from related or nearby languages. So 'typology' quietly turns into 'family'."
- "The consequence for us: database typology can't tell our Bantu languages apart. The within-Bantu test needs typology measured from text, which is RQ4."

**Terms**
- **WALS (World Atlas of Language Structures):** linguists' database of 192 features, such as word order and prefixing, for about 2,660 languages. Most cells are empty.
- **Grambank:** a newer database with 195 features for about 2,467 languages, 24% missing.
- **URIEL / lang2vec:** a tool that turns WALS and other sources into number vectors that NLP models can use.
- **Imputation:** filling missing values with estimates, here taken from related or nearby languages.
- **SVO:** subject–verb–object word order, as in English and all our Bantu languages.

**If asked**
- *"Why test verb-prefix attachment only within Bantu?"* Across families, any difference in typology is also a difference in family, so the two can't be separated. Inside Bantu, family is held constant, so an effect can be attributed to the feature. But that needs values that actually differ between Bantu languages, and the databases don't provide them.

---

## Row 4: Typology used to guide the add-on (2 minutes)

**Say**
- "Several groups have fed typology into add-ons: UDapter, MAD-G, Hyper-X, LinguAlchemy and ZGUL."
- "The overall pattern is gains that are 'consistent but modest', mostly for languages with *no* training data. Where a language does have data, a language label learned during training did as well as typology: 87.3 against 87.1."
- "There are negative results too:
  - UDapter's typology version *lowered* NER on unseen languages (65.6 against 67.4).
  - In MAD-G, an add-on built for English worked as well as the one built for the correct language.
  - ZGUL lost on Kinyarwanda and Luganda."
- "Two things nobody has done. First, all of them used typology to *generate* the add-on's weights. None used it to *choose* where the add-on goes or how large it is, which is our idea. Second, almost nobody checked their method against *shuffled* typology. Among studies that combine typology with LoRA, only FedLing (2026) has random and family controls."

**Terms**
- **Adapter:** a small trainable block inserted into each layer of the model. It is an older PEFT method; LoRA is a newer kind.
- **Generating weights:** a separate "generator" network reads a language's typology values and outputs that language's add-on weights.
- **Seen vs unseen languages:** a seen language has training data for the task. An unseen language has none, so the model is tested on it zero-shot.
- **LAS (labelled attachment score):** the accuracy measure for dependency parsing, the task of finding which word each word depends on, and how.
- **Learned language embedding:** a set of numbers for each language that the model learns during training, instead of taking values from linguists' databases.
- **Shuffled-typology control:** each language is given *another* language's real typology values. If the method does just as well with the wrong values, its gains came from giving languages different settings, not from the typology itself.

**If asked**
- *"Is FedLing a threat to our novelty claim?"* It is the closest typology-plus-LoRA paper with proper controls. But it works in federated training of large text-generation models, not per-language fine-tuning on NER and POS. We haven't yet read its full ablation results, and we should before submitting.

---

## Row 5: Choosing which languages to learn from (2 minutes)

**Say**
- "The second use of typology in our plan is choosing which languages a low-resource language should learn from."
- "What predicts good transfer, from the largest effect down:
  - the target language being in the model's original pretraining: +19.2 POS points;
  - being in the same family: +6.8;
  - having the same word order, a typology feature: only +1.3."
- "For African NER, picking the best source language instead of English adds 14 F1 points (71.3 against 56.9). The best predictors are geography, shared names and overlap between the datasets."
- "Close relatives transfer best: training on isiXhosa and testing on isiZulu reaches 82.1 F1."
- "So for NER, earlier evidence goes *against* typology beating family. A better question is whether typology adds anything *on top of* family, geography and pretraining."

**Terms**
- **Transfer, source and target:** train on one language (the source) and test on another (the target).
- **Pretraining coverage:** whether a language was in the text the model originally learned from. For AfroXLMR-large-76L, the model's documentation doesn't list its languages, so we don't know whether Setswana, Luganda, Wolof and Twi were included.
- **Entity overlap:** the same names appearing in both datasets. This is common in news data, which keeps mentioning the same countries and politicians.
- **R = 0.73:** a correlation (0 none, 1 perfect) between dataset overlap and transfer score. 0.73 is strong.
- **"+6.8 points":** from a statistical model that estimates each factor's effect while holding the others fixed.

**If asked**
- *"Should we drop typology for choosing source languages?"* No, but reframe the question: does typology add predictive power beyond family, geography, overlap and pretraining? We would also include isiXhosa → isiZulu and chiShona → isiZulu as known-good pairs, to check that our transfer setup works.

---

## Row 6: Where LoRA goes and how big (1.5 minutes)

**Say**
- "RQ2 asks whether different languages need different LoRA setups. The literature says:
  - **size barely matters**, which matches our November finding that every LoRA size scored about the same;
  - **placement matters more**: LoRA on the feed-forward weights beats LoRA on query and value at the same size."
- "FedP2EFT (AAAI 2026) learned a separate size for each layer, for each language. The pattern across layers came out largely the same for every language; only the total changed. A second study, LSLo, found the total a language needs follows how much data it has."
- "No study shows that the layers that matter differ by word-structure type."
- "Two implications. There's a real risk RQ2 comes back with no difference. And our default setup, LoRA on query and value only, is the weakest placement in this literature, so we should consider adding feed-forward placement."

**Terms**
- **LoRA rank (size):** LoRA learns a change to a weight matrix as the product of two thin matrices. The rank (8 in our setup) is how thin they are. Higher rank means more capacity.
- **Query and value matrices:** two of the four weight matrices in each layer's *attention* part, which decides which words pay attention to which. Query and value is the default placement from the original LoRA paper.
- **Feed-forward matrices:** the two large weight matrices that follow attention in each layer. In our model they hold about two-thirds of each layer's weights.
- **Equal parameter budget:** both setups train the same number of weights, so the comparison is fair.
- **Federated learning:** training spread across many devices without pooling their data. This is FedP2EFT's setting.
- **Null result:** no detectable difference between the conditions compared.

**If asked**
- *"Why did we choose query and value?"* It's the original LoRA paper's default and the most common choice. Adding feed-forward placement would change the pre-registered design, so it needs a dated amendment. That is a decision for this meeting.

---

## Row 7: LoRA against full fine-tuning, and reliability (1.5 minutes)

**Say**
- "With all the training data, LoRA roughly matches full fine-tuning on English tasks. Ours did too in November: within 0.5 F1 on NER and 0.3 on POS, once trained long enough."
- "With little data, the answer depends on how the comparison is run. With each method's learning rate tuned, LoRA came out ahead (70.6 against 62.7). With one fixed learning rate for both, LoRA was well behind (49.3 against 60.0). That's why our Step 3 tunes the learning rate separately for each method."
- "The Masakhane benchmark papers report only full fine-tuning. So our LoRA and AdaLoRA results on MasakhaNER 2.0 and MasakhaPOS would be the first."
- "On reliability: careful studies use 10–25 seeds. Our reruns moved by 3–6 points [our earlier round], while most effects in this literature are about 1 point. Five seeds may not be enough for the low-data runs."

**Terms**
- **Learning rate:** how large a step the model takes when it learns. LoRA usually needs a rate about 10 times higher than full fine-tuning, so using one rate for both makes one of them look bad.
- **Epoch and optimiser step:**
  - An epoch is one pass through the training data.
  - An optimiser step is one weight update, made after each batch.
  - With 100 sentences and batches of 16, that is about 7 steps per epoch, so 20 epochs is only about 140 steps. That is very little training.
- **Seed:** the random starting point of a run. The same experiment with a different seed gives a slightly different score.
- **Effect size:** how large the difference between two methods is.
- **Noise floor:** how much scores move from the seed alone. Differences smaller than this can't be trusted.
- **Protocol:** the exact training recipe: learning rate, number of epochs, number of seeds, and how the best checkpoint is chosen.
- **AdaLoRA:** a version of LoRA that starts with more capacity and, during training, moves it to the places where it matters most.

**If asked**
- *"Do we need more seeds?"* Probably for the 100- and 1,000-sentence runs, but it costs GPU time, and Kaggle gives about 30 hours a week. That's a decision for this meeting.

---

## Table 2: What our study adds, question by question (2 minutes)

**Say**
- **RQ1, where standard LoRA falls short:**
  - *New:* the first comparison of LoRA, AdaLoRA and full fine-tuning on African NER and POS, in all three situations: all the data, little data, and transfer.
  - *Risk:* with 100 sentences there are very few training steps, so under-training could look like a LoRA weakness. *Remedy:* set a minimum number of steps.
- **RQ2, whether languages need different setups and typology predicts them:**
  - *Known:* the layer pattern looks the same across languages, the amount needed follows data size, and family and geography beat typology for NER.
  - *New:* a per-language setup chosen by typology, for NER and POS.
  - *Risk:* a likely null result, with typology and family hard to separate.
- **RQ3, whether a typology-chosen setup wins:**
  - *New:* the shuffled-typology control, and typology *choosing* the setup rather than building weights.
  - *Risk:* effects of about 1 point hidden under 3–6 points of run-to-run noise.
- **RQ4, typology from text:**
  - *Known:* whether a language prefixes or suffixes can be measured from text with 85.6% accuracy, but it is weakest on prefixing languages, which is exactly the Bantu case.
  - *New:* checking text-based measures on Bantu languages.
  - *Risk:* few database values to check them against.

**Terms**
- **Family-balanced accuracy:** accuracy computed so that a large family can't dominate the score and related languages can't help each other. It is a stricter test than plain accuracy.
- **Prefixing vs suffixing:** whether grammar is added before the word stem (Bantu: *ngi-ya-ku-thanda*) or after it (Turkish, Finnish).

---

## Closing (1 minute)

**Say**
- "Three takeaways:
  - **The gap is real.** Nobody has tested whether typology should choose the LoRA setup.
  - **Earlier work makes a positive result less likely in some places.** That is why the controls matter: shuffled typology, a family-only baseline, and pretraining coverage.
  - **Statistical power is the main risk, not novelty.**"
- "Even if typology turns out not to matter, the study is still publishable. It would be the first controlled test of this idea, the first LoRA and AdaLoRA baselines on MasakhaNER 2.0 and MasakhaPOS, and a measured noise level for African NER and POS."
- "Possible design changes to discuss:
  1. Add feed-forward LoRA placement to the comparison.
  2. Use more seeds for the 100- and 1,000-sentence runs.
  3. Add a family-only baseline.
  4. Set a minimum number of training steps for small data.
  5. Before submitting, read FedLing's full results and confirm which languages AfroXLMR-large-76L was trained on."

**If asked**
- *"How reliable are these numbers?"* Each number is the paper's own. About 60 headline numbers were checked against the papers' texts. The full review (`Typology aware PEFT literature review.docx`) labels every citation by how closely it was read: full text, sections, abstract only or secondary.
