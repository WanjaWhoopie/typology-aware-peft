# Project status: typology-aware PEFT

**Date:** 17 December 2026. **Prepared for:** Prof. Hatem Haddad.

**Numbers:** every number comes from the result files, except those marked [Estimate].

---

## 1. What we did first (November 2026)

- **Model:** AfroXLMR-large-76L.
- **Languages:** Amharic, Hausa, Kinyarwanda, Luganda, Swahili and isiZulu. Later runs used only the four Bantu languages.
- **Tasks:** topic classification (SIB-200), named entities (MasakhaNER) and part-of-speech tagging (MasakhaPOS).
- **Methods:** full fine-tuning against LoRA, 3 seeds, tested in-language and with zero-shot transfer between languages.
- **Further experiments already run:**
  - changing how words are split: Morfessor segments and the Serengeti vocabulary;
  - training to convergence;
  - small-data runs (100 and 1,000 sentences);
  - an isiZulu name-splitting test (flawed: the name label stayed on the prefix, so a corrected version is still to do);
  - an extra masked-language-model training step;
  - a check on why Luganda is weak.

## 2. Results workbook (`results/results.xlsx`)

All of these experiments were run in November 2026 with the original code in `src/`, before the new plan.

### 2a. Sheet by sheet

| Sheet | Table | Main result |
|---|---|---|
| Tokenizer availability | Which tokenizers were built for which languages | Our model keeps XLM-R's original vocabulary: the model was further trained on all six languages, but its vocabulary was not |
| Tokenizer stats | Tokens per word | Our tokenizer splits isiZulu most: 3.01 tokens per word, against 1.39 for English. Serengeti splits least for most languages |
| | Share of words split | 88% of isiZulu words are cut into pieces |
| | Token cost vs. English | Our tokenizer needs 1.17 (Swahili) to 1.73 (Kinyarwanda) times as many tokens as English |
| | Rényi efficiency | Similar for all usable tokenizers (about 0.35–0.45) |
| | Unknown tokens | Only mBERT fails: it cannot represent Amharic (95% unknown) |
| | Cuts vs. real isiZulu morpheme boundaries | Tokenizer cuts match real isiZulu morpheme boundaries poorly: boundary F1 0.32–0.41 (our model: precision 0.41, against 0.30 for random cuts) |
| | Morfessor vs. real isiZulu boundaries | The best boundary F1 is about 0.45, so Morfessor is a rough guide at best |
| SIB-200 (topic) | In-language accuracy | 71% (Luganda) to 88% (Swahili) |
| | Zero-shot transfer | Transfer keeps 92–100% of in-language accuracy; which language is tested explains 95% of the differences |
| | LoRA minus full fine-tuning | +0.7 points, 95% CI [−1.1, +2.4]: no difference |
| NER | In-language entity F1 | Full fine-tuning 78–92; LoRA 74–91 |
| | Zero-shot transfer | 31–82 F1. isiZulu and Amharic are the hardest languages to transfer into (about half their in-language score) |
| | LoRA minus full fine-tuning | −3.3 F1. This gap later turned out to be undertraining (sheet "Converged") |
| POS | In-language accuracy | Full 89.9–98.4; LoRA 89.1–98.1 |
| | Zero-shot transfer | Bantu → Bantu 66% against Amharic/Hausa → Bantu 50%: the only family effect we found |
| | Source vs. target | The training language matters more under LoRA (0.42 vs. 0.30), but only because of the Amharic and Hausa rows; it disappears for the Bantu languages alone |
| | LoRA minus full fine-tuning | −0.8 points |
| Tokenization variants | Pooled result | Every way of changing the word splits makes things worse: NER −3.9 to −7.0 F1, POS −0.5 to −3.4, worse still in transfer |
| | Per language and per transfer pair | Losses in every language. The one exception: the Serengeti vocabulary raises NER transfer into isiZulu (+7.5 from Swahili, +7.9 from Luganda) |
| | Tokens per word | The Serengeti vocabulary cuts tokens per word by about a third (isiZulu 2.43 → 1.68) |
| | Morfessor | 1.7–2.0 morphemes per word |
| Converged and follow-ups | LoRA gap after training to convergence | NER gap shrinks from −3.0 to −0.5 F1; POS from −0.5 to −0.3 |
| | LoRA gap by training size | No clear trend (NER: about 0 at 100 sentences, −1.3 at 1,000, −0.5 with all data) |
| | isiZulu name split (*uKaunda* → *u* + *Kaunda*) | Mostly hurts transfer to and from isiZulu (−0.3 to −12), because the label stayed on the prefix: a design flaw. It also showed that rerunning the same setup can move a result by 3–6 points |
| | Extra masked-LM step | The Serengeti vocabulary still loses against a matched control (−1.5 NER, −0.9 POS); the extra step on its own changes nothing |
| Luganda diagnostics | How well the model knows each language | Luganda pseudo-perplexity is 40, against 8–15 for the others. The model knows it least, which explains its weak topic scores |
| Literature | Numbers from published papers | Collected for the literature review. Many rows still need checking against the PDFs, and most are not comparable to our setup |
| Runs | Log of every run | 396 runs, with settings, scores, memory and time |

### 2b. What each experiment did, found and means

**1. How the tokenizers cut words** (sheets "Tokenizer availability", "Tokenizer stats")
- **What we did:** compared 6 tokenizers on how they cut words in our 6 languages, and checked their cuts against real isiZulu word parts.
- **What we found:**
  - Our model cuts isiZulu words most (3 pieces per word; 88% of words cut).
  - Its cuts rarely fall where the real word parts begin and end.
- **What it means:** the project's starting point is visible: long Bantu words are chopped into pieces that ignore their structure. This alone does not show that it hurts results; experiments 4 and 6 test that.

**2. First baselines: full fine-tuning against LoRA** (sheets "SIB-200", "NER", "POS")
- **What we did:** trained both methods on 3 tasks and 6 languages, 3 seeds. Each model was tested on its own language and on every other language (zero-shot transfer).
- **What we found:**
  - LoRA matched full fine-tuning on topic classification, and was behind by 3.3 F1 on NER and 0.8 points on POS.
  - In transfer, results depend mostly on which language is tested (80–96% of the differences for NER and topics), not on which language the model learned from.
  - isiZulu and Amharic are the hardest NER targets: about half their in-language score.
  - Only POS shows a family effect: Bantu languages help each other more (66%) than Amharic or Hausa help them (50%).
- **What it means:**
  - The NER gap looked like room for a better method, but experiment 3 shows it was not.
  - Being related to the target language matters little for NER and topics. That is why the new plan records name overlap between languages and the model's familiarity with each language.

**3. Training to convergence** (sheet "Converged and follow-ups")
- **What we did:** retrained the 4 Bantu languages for longer, stopping only when the held-out score stopped improving, with the LoRA size tuned.
- **What we found:** LoRA's gap fell from −3.0 to −0.5 F1 on NER, and from −0.5 to −0.3 points on POS.
- **What it means:**
  - The first runs had stopped too early.
  - LoRA is not short of capacity. With all the training data in one language, there is almost no room left for a better PEFT method.

**4. Changing how words are split** (sheet "Tokenization variants")
- **What we did:** fed the model words cut by Morfessor (in two ways) or cut with the Serengeti vocabulary, and compared each with normal LoRA.
- **What we found:**
  - All three were worse in every language: NER −3.9 to −7.0 F1, POS −0.5 to −3.4.
  - The one exception: the Serengeti vocabulary raised NER transfer into isiZulu (+7.5 F1 from Swahili, +7.9 from Luganda).
- **What it means:**
  - Giving the model "better" word pieces does not help.
  - Caveat: these runs used the early, undertrained baseline, and the model's word vectors were frozen, so it could not adjust to the new pieces. Experiment 6 removes this caveat for Serengeti.

**5. Small amounts of training data** (sheet "Converged and follow-ups")
- **What we did:** trained on only 100 or 1,000 sentences, on the 4 Bantu languages.
- **What we found:**
  - Scores drop a lot (NER from about 90 to 72 F1 at 100 sentences).
  - LoRA's gap to full fine-tuning does not grow steadily: about 0 at 100 sentences and −1.3 at 1,000 for NER.
- **What it means:** LoRA is not especially weak with little data. The test used one fixed set of sentences and 3 seeds, which is too thin to be sure, so the new plan repeats it with 3 sets and 5 seeds.

**6. Extra practice before training** (sheet "Converged and follow-ups")
- **What we did:** after swapping in the Serengeti vocabulary, gave the model extra practice at guessing hidden words in plain text. The same practice with the original vocabulary served as a fair comparison.
- **What we found:**
  - The Serengeti vocabulary still lost: −1.5 F1 on NER and −0.9 on POS.
  - The practice step on its own changed nothing.
  - NER transfer into isiZulu rose by +9.5 F1 (from Luganda) and +12.4 (from Swahili).
- **What it means:**
  - Even with a fair chance, a new vocabulary does not help in general.
  - The isiZulu gain is the project's one real positive lead. It is probably linked to how isiZulu writes names: a prefix glued to the name, as in *uKaunda*.

**7. Splitting isiZulu names** (sheet "Converged and follow-ups")
- **What we did:** split words like *uKaunda* into *u* + *Kaunda* before training.
- **What we found:** transfer to and from isiZulu got worse (−0.3 to −12 F1).
- **What it means:**
  - The test was flawed, because the name label stayed on *u* instead of *Kaunda*, so it does not answer the question yet. A corrected version is planned (Step 7).
  - Side benefit: the other languages were barely changed, so their runs acted as repeats. Repeats of the same setup moved results by 3–6 points, so with 3 seeds, differences of 1–2 points cannot be trusted.

**8. Why Luganda is weak** (sheet "Luganda diagnostics")
- **What we did:** measured how well the model predicts ordinary text in each language (pseudo-perplexity; lower is better).
- **What we found:** Luganda scored 40, against 8–15 for the other languages. It also had the lowest topic score (71% against 84–88%).
- **What it means:** the model has simply seen little Luganda during pretraining. Its weak scores reflect that, not Luganda's grammar. Comparisons between languages must take this into account, so the new plan measures it for every language.

## 3. What worked and what did not

**Worked:**
- **Reliable code:** one training script, resumable runs and matched controls.
- **LoRA is almost as good as full fine-tuning** once trained properly: within 0.5 F1 on NER and 0.3 points on POS, using less than half the GPU memory (3.4–5.3 GB against 11.3 GB).
- **A solid negative result:** changing how words are split (Morfessor, Serengeti vocabulary) does not help.
- **One real lead:**
  - NER transfer into isiZulu improves with the Serengeti vocabulary: +9.5 and +12.4 F1 against a matched control.
  - The likely cause is how isiZulu writes names, with a prefix attached to the capitalised name (*uKaunda*).

**Did not work:**
- **No typology-aware method was built.** The method in the paper's title does not exist yet.
- **We tested where there is no room to improve:** in-language with full data, LoRA already matches full fine-tuning.
- **Too few languages:** four Bantu languages plus Amharic and Hausa cannot separate typology from language family.
- **Weak statistics:**
  - Only 3 seeds.
  - Reruns moved results by 3–6 points, so differences of 1–2 points can't be trusted.
- **Some claims in the draft don't hold up against the result files:**
  - "LoRA amplifies the source language" comes only from the Amharic and Hausa rows.
  - "Swahili → isiZulu +4.9" is really isiZulu → Swahili.
  - The POS family effect is reported without the NER and topic results, which show none.

## 4. What we propose now, and what each change fixes

**The idea.**
- **What went wrong:** the first round tried ways to help the model with morphology before checking whether the model needed help.
- **What changes:** the restart works in the opposite order:
  1. Measure where standard LoRA falls short.
  2. Check whether different languages need different LoRA setups, and whether typology predicts which setup a language needs.
  3. Only then build the typology-aware method.
- **Where the work lives:** all new work is in a separate folder, `bellah/`. The original code and results are untouched and are reused where useful, not copied.

**The four questions the restart answers:**

| Question | In plain words |
|---|---|
| RQ1 Gap | Where does standard LoRA fall short: with all the data, with little data, or when moving between languages? |
| RQ2 Signal | Do different languages need different LoRA setups, and does typology predict which one better than language family does? |
| RQ3 Method | Does a setup chosen from typology beat standard LoRA, AdaLoRA and a version given shuffled typology? |
| RQ4 Discovery | Can typology measured from plain text replace typology databases? |

**The steps, and where each stands:**

| Step | What happens | Status |
|---|---|---|
| 0 | Write down the questions, measures and pass/fail rules before any new result | Drafted (`preregistration.md`); needs your agreement |
| 1 | Choose languages that differ in typology, not just in family | Drafted (`language-table.md`); needs your agreement |
| 2 | Build training and statistics code that gives trustworthy numbers | Written; tested on CPU and in one Kaggle GPU run |
| 3 | Baselines: find where LoRA falls short (RQ1) | Not started: needs GPU time and your agreement on Steps 0–1 |
| 4 | Test whether languages need different setups (RQ2). This is the decisive test | Not started |
| 5 | Build the typology-aware method, only if Step 4 shows it can win (RQ3) | Not started |
| 6 | Measure typology from plain text (RQ4) | Not started |
| 7 | Explain why it works or fails (for example, isiZulu names) | Not started |
| 8 | Repeat on a second model, and write up | Not started |

**Gates** are pass/fail checks written down in advance:

| Gate | When | Question |
|---|---|---|
| Gate 0 | After Step 1 | Do the languages vary enough? |
| Gate A | After Step 3 | Is there room to improve? |
| Gate B | After Step 4 | Do languages need different setups, and does typology predict them? |

- **If a gate fails, we don't force a result.** If Gate B fails, for example, Step 5 is skipped and the paper becomes an analysis of where typology matters for PEFT and where it doesn't.
- **Every outcome gives a paper**, but only a working method (Gate B passes and Step 5 succeeds) supports the current title.

**What is in the folder:**
- **`start-over-research-design.md`:** the full plan.
- **`preregistration.md`:** the rules fixed in advance.
- **`language-table.md`:** the languages and their features.
- **This summary.**
- **`src/`:** the new code (data loading, training, statistics, language measurements).
- **`results/`:** the Kaggle test and the Step 1 measurements.

Each document has a Word copy, and `README.md` indexes the folder.

**Each change, and the first-round problem it fixes:**

| Change | What it fixes |
|---|---|
| **Plan with checkpoints ("gates").** Steps 0–8; check whether there is room to improve (Gate A) and whether languages need different setups (Gate B) before building any method | Building a method before knowing it can win. Every outcome still gives a paper |
| **Pre-registration** (`preregistration.md`). Questions, metrics, pass/fail rules and thresholds written down before any new result | Choosing metrics after seeing results, and reporting only the tasks that worked |
| **Language table** (`language-table.md`). Each language's features taken from WALS, Grambank and grammar papers, plus measures from the data | Classifying languages from memory, and having too few languages |
| **12 languages instead of 6:** 8 Bantu (adding isiXhosa, chiShona, chiChewa, Setswana) plus Yorùbá, Hausa, Wolof and Twi. Amharic is dropped: it is not in these datasets and uses a different script | Family and typology moving together. Wolof (noun classes) and Twi (prefixing) are non-Bantu languages that share Bantu features, so the two can be told apart |
| **Attached prefixes tested only within Bantu** (decided this week) | In these datasets only Bantu languages write prefixes attached to the verb, so this feature can't be separated from family. Setswana, which writes them separately, is compared with the other seven Bantu languages |
| **New training code** (Step 2): 5 seeds; the same training rules for every method; pinned data versions with checksums; repeatable runs; every model and prediction saved | Unreliable and unfair comparisons |
| **New baselines and controls:** AdaLoRA; LoRA restricted to groups of layers at an equal parameter budget; the method with shuffled typology features | Testing the abstract's claim about layers, and making sure a gain comes from typology rather than from structure alone |
| **Tests where there is room:** 100 and 1,000 sentences, and transfer between languages | Testing only where LoRA already matches full fine-tuning |
| **Run-level statistics and a measured noise floor** | Trusting differences smaller than what a rerun produces |

**Already checked:**
- **Kaggle test (T4 GPU):** reproduced a first-round result within noise. Swahili POS: LoRA 92.7 vs. 92.8 before; full fine-tuning 92.8 vs. 93.2. A rerun gave identical scores.
- **AdaLoRA bug:** an error found in the new AdaLoRA code was fixed and checked on CPU. A GPU check is still pending.

## 5. Decisions needed from you

1. **Confirm the restart** and the checkpoint-based plan.
2. **Attached prefixes:** confirm testing them only within Bantu, the option Bellah chose.
3. **Language sample:** 12 languages, or a lean 8 if compute is short.
4. **Learning rates:** tune them equally for every method (costs extra runs), or use fixed defaults.
5. **Pass/fail thresholds** and the other rules marked "Proposed" in `preregistration.md`.
6. **Compute** [Estimate]:
   - On free Kaggle GPUs the full plan takes about 13–19 weeks (380–560 T4-hours at 30 hours a week).
   - The lean version takes about 6–9 weeks.
   - A university cluster or cloud credits would shorten this.
7. **Target venue and submission cycle.** The 4 January 2027 deadline is not reachable with this plan.

**Details:** `bellah/start-over-research-design.md` (the plan), `bellah/language-table.md` (languages and Gate 0), `bellah/preregistration.md` (rules), `docs/research-audit-2026-12-16.md` (full audit of the first round).
