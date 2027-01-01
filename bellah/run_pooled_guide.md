# How to run the pooled-source batches on Kaggle

**For seeds 3, 4 and 5, use `run_last_seeds_guide.md` instead (1 January 2027).** Seeds 1 and 2 are done.

For Bellah and Whoopie. 28 December 2026, 2nd version. Rules: `preregistration.md`, Section 11, items 8 and 10.

**What changed:** the first version of this guide used Colab. The check run on Colab did not repeat our Kaggle scores (up to 3.4 points apart, limit 0.1), so the runs go to Kaggle, as item 10 says. Don't use `colab_pooled.ipynb`.

**Why these runs:** on NER, choosing the source language by typology beat choosing it by language family. But is choosing one language better than training on all of them together? These runs train LoRA on 11 languages at once and test it on the 12th, with about as much data in total as one single language.

## Who runs what

| Batch | Who | When |
|---|---|---|
| `b7_pool_ner_seed1` | Bellah | now, with the Kaggle hours that are left |
| `b7_pool_ner_seed2` | Whoopie | now, if at least 3.5 GPU hours are left; otherwise after the reset |
| `b7_pool_ner_seed3` | Whoopie | after the reset, Saturday 2 January, 2 am (Kigali time) |
| `b7_pool_ner_seed4` | Whoopie | after the reset, at the same time as seed 3 |
| `b7_pool_ner_seed5` | Bellah | after the reset |

Each batch is 12 training runs and takes **about 3 hours** on Kaggle's two T4s [Estimate]. Kaggle runs two at a time per account.

## Steps

1. Sign in to **your own** Kaggle account and check the GPU hours left this week. If a session runs out of hours, its results can be lost, so don't start with less than 3.5.
2. Open the notebook. This makes a private copy:
   <https://www.kaggle.com/kernels/welcome?src=https://github.com/WanjaWhoopie/typology-aware-peft/blob/bellah/bellah/notebooks/kaggle_batch.ipynb>
3. **Settings > Accelerator > GPU T4 x2**, and turn the **internet on**.
4. In the first code cell, set your batch, for example:

   ```python
   BATCH = "bellah/batches/b7_pool_ner_seed2.txt"
   ```

5. Under "2. Run the batch", replace the line in the cell with these three:

   ```python
   assert torch.__version__ == "2.11.0+cu130", torch.__version__
   for _ in range(2):
       !python bellah/src/run_batch.py run --batch {BATCH} --root {ROOT} --gpus {GPUS} --hours {HOURS}
   ```

   The batch runs twice because the last command can start before the last model is trained. The second time skips everything that is finished. The first line stops the run if Kaggle has changed its PyTorch version. If that happens, tell Bellah.
6. **Save Version > Save & Run All (Commit).** It runs on Kaggle's computers, so you can close the laptop.
7. After 10 minutes, open the version's log and check that training has started.

## At the end

- The log should say **13 of 13 commands finished** (12 of 12 for seeds 4 and 5) both times, with "failed: none" the second time.
- Download `bellah_results.zip` from the version's Output tab. **Whoopie:** send it to Bellah, and don't push it to GitHub.
- **Don't open or compare the test scores, and don't add them to the workbook yet.** The choices are made on the dev scores of seeds 1 to 3 and committed first.
