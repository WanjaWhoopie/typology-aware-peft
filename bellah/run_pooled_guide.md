# How to run the pooled-source batches on Colab

For Whoopie, from Bellah. 28 December 2026. Rules: `preregistration.md`, Section 11, items 8 and 10.

**Why:** on NER, choosing the source language by typology beat choosing it by language family. But is choosing one language better than training on all of them together? These runs train LoRA on 11 languages at once and test it on the 12th, with about as much data in total as one single language.

## What to run

| Batches | Runs | Time on one T4 [Estimate] |
|---|---|---|
| `b7_check_t4` | 1, a check that Colab gives the same scores as Kaggle | 15 minutes |
| `b7_pool_ner_seed1` to `b7_pool_ner_seed5` | 12 each, 60 in total | 5.5 h each, about 28 h in total |

- The notebook is already set to all of them, in order. You don't need to change any cell.
- **It takes more than one session.** Colab Pro stops a session after 24 hours at most. Run all again and it carries on.
- **Compute units:** check your balance first (Runtime > View resources). It also shows how many units a T4 uses per hour. If there isn't enough for 28 hours, tell Bellah. Seeds 1 to 3 come first because the choices need them.
- **Aim to finish by 31 December.**

## Steps

1. Wait for Bellah's message that the files are on GitHub.
2. Open the notebook with the Google account that has Colab Pro:
   <https://colab.research.google.com/github/WanjaWhoopie/typology-aware-peft/blob/bellah/bellah/notebooks/colab_pooled.ipynb>
3. **Runtime > Change runtime type > T4 GPU.** Last time it was an L4. This time it must be a T4, because we compare these runs with models trained on T4s.
4. **Runtime > Run all**, and allow Google Drive.
5. **After about 25 minutes, look at section 2.** It must say **CHECK PASSED**. If it says CHECK FAILED, the notebook stops by itself. Send Bellah those lines, and don't run the batches.
6. **After the first training run** ("done 1/13"), look at the time. It should be about 25 minutes. If it is much slower, tell Bellah.
7. Leave the tab open, and the laptop awake and plugged in.

## If it stops

Nothing finished is lost, because every run is saved to Drive.
1. Reconnect and check that it is still a **T4**.
2. **Run all** again. Finished runs and the check are skipped.

## At the end

- "What finished" should say **COMPLETE** for all five batches. If not, Run all again.
- The six zips are in `MyDrive/typology-aware-peft/rq2_pooled/`. Send them to Bellah, and don't push them to GitHub.
- You can send seeds 1 to 3 as soon as they are complete. To make their zips early, set `BATCHES` to those three and Run all.
- **Don't delete the folders on Drive,** these or the ones from the placement runs. They hold the only copy of the trained adapters.
- **Don't open or compare the test scores, and don't add them to the workbook yet.** The choices are made on dev scores and committed first.
- If you stop early, use **Runtime > Disconnect and delete runtime**, or it keeps using units.

## If the check fails

The batches then run on Kaggle (GPU T4 x2) with `kaggle_batch.ipynb`, after the hours reset on Saturday 2 January at 2 am. That is about 3 hours per seed [Estimate]. In your copy of the notebook, run the batch cell twice, because the last command can start before the last model is trained. Bellah will send the steps.
