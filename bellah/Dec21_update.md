# Typology-aware fine-tuning for African languages: where the project stands

**Date:** 21 December 2026.

**Paper:** "Typology-Aware Parameter-Efficient Transfer Learning for Morphologically Rich Low-Resource Languages".

**How to read this:**
- Sections 1–3 explain the project and why it was restarted.
- Sections 4–5 explain the new plan.
- Sections 6–7 say what has been done since and what it means.
- Sections 8–10 cover the gaps, the next steps and the decisions needed.
- Key terms are explained in a table at the end of Section 1.

---

## 1. What the project is about

**The problem.**
- Large language models now cover many African languages, but they work less well on many of them than on English.
- One suspected reason is word structure. Many African languages, especially the Bantu family, build long words from many parts.
  - isiZulu *ngiyakuthanda* is one word that means "I love you".
  - The model's tokenizer chops such words into pieces that ignore their real parts.

**The tool.**
- Adapting a large model to a task (for example, finding names in text) normally means retraining all its weights. That is called full fine-tuning.
- Our model, AfroXLMR-large, has about 559 million weights. Retraining all of them is expensive.
- *Parameter-efficient fine-tuning* (PEFT) trains a small add-on instead and leaves the model itself unchanged.
- The most common add-on is **LoRA**. In our setup it trains 0.14% of the weights and needs 4.6 GB of GPU memory instead of 11.3 GB.

**The idea in the paper.**
- Languages differ in how they build words and sentences. Linguists call this their *typology*.
  - Some put grammar at the front of words (prefixes).
  - Some sort nouns into many classes.
  - Some barely change their words at all.
- The paper proposes that typology should decide **how the add-on is set up** for each language. That covers two things:
  - **Where in the model** the add-on's trainable weights go. The model has 24 layers, and different layers are thought to handle different levels of language.
  - **Which other languages** a model should learn from when a language has little data of its own.
- This is "typology-aware PEFT": a setup chosen from a language's structure rather than one setup for every language.

**How we measure it.**
- **Two tasks:**
  - **Named-entity recognition (NER):** find the names of people, organisations, places and dates. Scored by F1, from 0 to 100.
  - **Part-of-speech tagging (POS):** label every word as noun, verb and so on. Scored by accuracy, from 0 to 100.
- **Data:** MasakhaNER 2.0 and MasakhaPOS, standard public datasets for African languages.
- **Three situations:**
  - all the training data for a language;
  - very little training data (100 or 1,000 sentences);
  - *transfer*: training on one language and testing on another.

**Key terms**

| Term | Meaning |
|---|---|
| Full fine-tuning | Retraining every weight of the model for the task. The strongest and most expensive option |
| LoRA | A small add-on trained instead of the whole model |
| AdaLoRA | A version of LoRA that decides by itself during training where to put its weights. It is the main existing competitor to a typology-aware method |
| Typology | How a language builds words and sentences, for example prefixes and noun classes |
| Family | Which languages a language descends from, for example Bantu |
| Dev and test data | Two held-back parts of each dataset. Choices are made on *dev*; final results are reported on *test*, which is never used for choosing |
| Seed | The random starting point of a run. The same experiment with different seeds gives slightly different scores |
| Noise floor | How much scores move between seeds or reruns. Differences smaller than this cannot be trusted |
| Learning rate | How large a step the model takes when it learns. Too small and it learns slowly; too large and it becomes unstable |

---

## 2. What was done first (November 2026)

About 400 training runs on 6 languages (Amharic, Hausa, Kinyarwanda, Luganda, Swahili, isiZulu), 3 tasks, and both full fine-tuning and LoRA, with 3 seeds each.

| Experiment | What we found |
|---|---|
| How the tokenizer cuts words | It cuts 88% of isiZulu words into pieces, about 3 per word, and the cuts rarely match the real word parts |
| LoRA against full fine-tuning | At first LoRA was about 3 F1 behind on NER. Trained for longer, the gap shrank to 0.5 F1 on NER and 0.3 on POS. The first gap was undertraining |
| LoRA size | Every size tried scored about the same. Bigger add-ons did not help |
| Feeding word parts to the model (Morfessor splits, a different vocabulary) | Worse in every language: 3.9 to 7.0 F1 lower on NER |
| Little training data | Scores drop a lot (NER from about 90 to 72 F1 with 100 sentences), but LoRA was not especially worse than full fine-tuning |
| Transfer between languages | Much weaker: NER into isiZulu reached only 40–53 F1. Which language was *tested* explained most of the differences |
| One positive lead | A different vocabulary raised NER transfer into isiZulu by 9.5–12.4 F1. This is probably linked to how isiZulu writes names with a prefix attached (*uKaunda*) |
| Rerunning the same setup | Scores moved by up to 3–6 points, so differences of 1–2 points could not be trusted |

---

## 3. Why that was not enough

The first round answered questions *around* the paper's idea, but not the idea itself. Five problems explain why.

1. **No typology-aware method was built.** The method in the paper's title does not exist yet.
2. **We never checked whether the idea could work.**
   - A typology-aware setup can only help if different languages actually need different setups.
   - That was never tested. The one hint we had (every LoRA size scores the same) argues against it.
3. **We tested where there was no room to improve.**
   - With all the data in one language, LoRA already matches full fine-tuning.
   - So no new method could show a gain there.
   - The real weak spots are little data and transfer, and those were barely explored.
4. **Typology and family could not be separated.**
   - With four Bantu languages and two others, any difference could be "because they are Bantu" rather than "because of their structure".
   - Amharic also uses a different script, which adds a third explanation.
5. **The statistics were too weak.**
   - Only 3 seeds were used, and the noise was never measured.
   - Gaps were interpreted before training had converged (the 3-point NER gap above).

---

## 4. The new plan

**The idea: work in the opposite order.**
1. First measure where standard LoRA falls short.
2. Then check whether different languages need different setups, and whether typology predicts which one.
3. Only then build the typology-aware method, if the evidence says it can win.

**Four research questions**

| Question | In plain words |
|---|---|
| RQ1 Gap | Where does standard LoRA fall short: with all the data, with little data, or when moving between languages? |
| RQ2 Signal | Do different languages need different LoRA setups, and does typology predict which one better than family does? |
| RQ3 Method | Does a setup chosen from typology beat standard LoRA, AdaLoRA, and the same method given *shuffled* (wrong) typology? |
| RQ4 Discovery | Can typology be measured from plain text instead of being looked up in linguistic databases? |

**Steps and checkpoints ("gates")**
- Each gate is a pass/fail rule written down before any result is seen.
- If a gate fails, we do not force a result. The paper changes shape instead.

| Step | What happens | Gate after it |
|---|---|---|
| 0 | Write down the questions, measures and pass/fail rules | |
| 1 | Choose languages that differ in typology, not just in family | **Gate 0:** do the languages vary enough? |
| 2 | Build training code that gives trustworthy, repeatable numbers | |
| 3 | Baselines: full fine-tuning, LoRA and AdaLoRA in every situation, to find where LoRA falls short (RQ1) | **Gate A:** is there room to improve? |
| 4 | Test whether languages need different setups and whether typology predicts it (RQ2). The decisive test | **Gate B:** can a typology-aware method win at all? |
| 5 | Build the typology-aware method (RQ3), only where Gate B passed | |
| 6 | Measure typology from plain text (RQ4) | |
| 7 | Explain the results, for example the isiZulu name pattern | |
| 8 | Repeat on a second model and write up | |

**Every outcome gives a paper.**
- If Gate B passes and the method works, the paper is the method in the title.
- If Gate B fails, the paper becomes an analysis: typology does not call for special setups, and here is where it does matter.
- Either way, the result is honest and publishable. But only the first outcome supports the current title.

---

## 5. What makes the new results trustworthy

Each safeguard answers one of the problems in Section 3.

| Safeguard | Problem it fixes |
|---|---|
| **Pre-registration:** questions, measures, thresholds and pass rules written down and agreed (17 December) before any new result | Choosing what to report after seeing the results |
| **12 languages instead of 6:** isiZulu, isiXhosa, chiShona, chiChewa, Setswana, Kinyarwanda, Luganda and Kiswahili (8 Bantu), plus Yorùbá, Hausa, Wolof and Twi | Typology and family moving together. Wolof has noun classes and Twi uses many prefixes, although neither is Bantu, so the two explanations can be told apart |
| **Typology taken from linguistic databases (WALS, Grambank) and grammar sources,** not from memory | Classifying languages by guesswork |
| **The same tuning effort for every method,** including the learning rate | Unfair comparisons, like the undertrained first runs |
| **5 seeds instead of 3, and a measured noise floor** | Trusting differences that a rerun could produce |
| **Repeatable runs:** pinned data and model versions, deterministic settings, every model and prediction saved | Results nobody can reproduce or recheck |
| **Tests where there is room:** little data and transfer, not only all data | Testing only where LoRA already matches full fine-tuning |
| **A shuffled-typology control:** the method is also run with wrong typology | A gain that comes from the method's structure rather than from typology. Published work has found that random structure can help as much as linguistic structure |

---

## 6. What has been done since 17 December

All computing runs on Kaggle's free GPUs: two NVIDIA T4s, 30 hours a week. So far that is 168 training runs over 26 hours.

### Step 0: Pre-registration (done)
- Written and agreed on 17 December. Every threshold was fixed before any new result existed.

### Step 1: Choosing the languages, and Gate 0 (done)
- **What:** for each candidate language, we recorded its structural features from databases and measured others from the data.
  - Examples: how many prefixes it uses, whether it has noun classes, how long its verbs are, and whether it writes prefixes attached to names (*uKaunda*).
- **Why:** if a feature only ever appears in Bantu languages, its effect cannot be separated from "being Bantu".
- **Result:**
  - Adding Wolof and Twi fixed this for most features.
  - One central feature failed: writing verb prefixes attached to the verb (*ngiyakuthanda*). In these datasets only Bantu languages do this, and no choice of languages can change that.
- **What we decided:** this feature is tested only *within* Bantu. Setswana, which writes its prefixes as separate words, is compared with the other seven Bantu languages.

### Step 2: Training code (done)
- **What:** new training code with the safeguards of Section 5, tested on a Kaggle GPU.
- **Result:** it reproduced a first-round score within noise. On Swahili POS, LoRA scored 92.7 against 92.8 in November.

### Step 3a: Checks before the main runs (done, 19 December)
- **AdaLoRA works on a GPU.** It ends with the same number of trainable weights as LoRA, which keeps the comparison fair.
- **Runs repeat exactly.** The same run done twice gave identical scores (93.56 dev and 92.73 test both times). Any later difference between runs comes from seeds and settings, not from the machine.
- **How well the model knows each language.**
  - **What:** we measured how well the model predicts ordinary text in each language (pseudo-perplexity; lower means better known).
  - **Why:** a language can score badly simply because the model saw little of it during pretraining. That must not be mistaken for an effect of its structure.

  | Language | Score |
  |---|---|
  | Setswana | 7.1 |
  | Kinyarwanda | 8.2 |
  | Hausa | 10.2 |
  | isiZulu | 11.1 |
  | chiShona | 11.2 |
  | Twi | 11.9 |
  | Yorùbá | 12.0 |
  | Kiswahili | 12.1 |
  | chiChewa | 12.7 |
  | isiXhosa | 18.8 |
  | Luganda | 40.0 |
  | Wolof | 51.1 |

  - **New finding:** the model knows Wolof least, even less than Luganda.
  - **Why it matters:** Wolof is one of the two languages that separate typology from family, so this measure will be used as a control for its results.

### Step 3b: Choosing the learning rate for each method (POS done, NER 56% done)
- **What:**
  - Each method (full fine-tuning, LoRA, AdaLoRA) was trained at 3 learning rates, on all 12 languages.
  - The rate with the best average *dev* score is chosen. The rule was written down before the runs.
- **Why:**
  - In the first round, LoRA looked weak only because it was undertrained.
  - Giving every method the same tuning effort stops one method from looking good or bad just because its settings suit it better.
- **POS result** (average dev accuracy over the 12 languages):

  | Method | Lowest rate | Middle rate | Highest rate | Chosen |
  |---|---|---|---|---|
  | Full fine-tuning | 1e-5: 91.94 | 2e-5: **92.03** | 5e-5: 91.99 | 2e-5 |
  | LoRA | 1e-4: 91.10 | 3e-4: 91.90 | 1e-3: **92.12** | 1e-3 |
  | AdaLoRA | 1e-4: 85.04 | 3e-4: 90.28 | 1e-3: **91.96** | 1e-3 |

- **NER:**
  - 60 of 108 runs are done. Six languages are complete.
  - The rates will be chosen once all 12 are in.
- **Reused later:** each of these runs was also tested on all 12 languages. The runs at the chosen rates become the first of the 5 seeds of the baselines, so no computing is wasted.

---

## 7. What the results mean so far

**What we can say:**
- **The training setup is trustworthy.**
  - Reruns are identical.
  - Every one of the 168 runs passed the checks: same code version, pinned model and data, nothing failed silently.
- **With all the data, the three methods end up close once each is tuned.** On POS they are within 0.2 points.
  - This agrees with the first round.
  - It suggests there is little room to improve in that situation, which is why the new plan also tests little data and transfer.
- **The model's familiarity with a language varies a lot** (7 to 51). This has to be controlled for whenever languages are compared.

**What we cannot say yet:**
- **No research question is answered.** The first answer comes at Gate A, after all baseline runs with 5 seeds.
- **The 0.2-point figure is not a final result.** It comes from dev scores and one seed, and each number is the best of three rates.
- **The test scores have not been looked at on purpose.** They are read only once all 5 seeds exist, so that they cannot influence any choice.
- **Nothing is known yet about typology.** That is Step 4.

---

## 8. Gaps and risks

1. **AdaLoRA may be under-tuned.**
   - Its score was still rising steeply at the highest learning rate we tried: +1.7 points from the middle rate on POS.
   - It also often reached its best score only in the last epochs of training.
   - The new method must beat AdaLoRA, so an under-tuned AdaLoRA would make the new method look better than it really is.
   - Adding one higher rate costs about 13 GPU-hours. Because the change comes after seeing dev results, it needs a dated entry in the pre-registration.
2. **Computing time sets the pace.**
   - Some runs take much longer than planned. An NER run takes about 52 minutes with full fine-tuning (42 planned) and 34 with AdaLoRA (22 planned).
   - On Kaggle's free 30 hours a week, Step 3 alone takes several more weeks.
3. **Attached verb prefixes can only be tested within Bantu** (Step 1). Any claim about them is limited to Bantu languages.
4. **Few languages for the decisive test.** With 12 languages, Gate B has little statistical power. A real but small effect could be missed.
5. **Some features are incomplete.**
   - Kinyarwanda is missing from the main typology databases.
   - For four languages, how they write verb prefixes is known only from our data, not yet from a grammar source.
6. **One piece of software is not pinned.**
   - The training library downloads some GPU code while running, and its version is not recorded.
   - Every run so far used the same library versions, but this needs checking before the final runs.

---

## 9. Next steps and timing

All timings are estimates on Kaggle's free quota, which resets each Saturday.

| Step | Size | When |
|---|---|---|
| Finish the NER learning-rate grid | 48 runs, about 14 Kaggle hours | 26–27 December |
| Baselines: seeds 2–5 at the chosen rates, all data, both tasks | 288 runs, about 100 GPU-hours | Until about 10 January |
| Baselines with little data (100 and 1,000 sentences, 3 different samples each) | To be sized | After that |
| Gate A: is there room to improve, and where? | Analysis only | Late January at the earliest |
| Step 4, the decisive test (Gate B) | About 1.5 weeks of computing | After Gate A |

---

## 10. Decisions needed

1. **AdaLoRA's learning rate.** Add one higher rate (3e-3) for LoRA and AdaLoRA, with a dated change to the pre-registration? Or keep the current choice and report it as a limitation?
2. **Computing.** Is there GPU access beyond Kaggle, such as a university cluster? It would bring Gate A forward by weeks.
   - To keep comparisons fair, another machine should take over whole steps (for example, all the little-data runs), not parts of one step.
3. **Verb prefixes within Bantu only.** We have taken the approval of 17 December to cover this choice. Please confirm.
