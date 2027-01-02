# How to run the last seeds on Kaggle

For Whoopie and Bellah. 1 January 2027. This replaces the table in `run_pooled_guide.md` for seeds 3, 4 and 5.

These are the last runs before the 4 January deadline. Kaggle's GPU hours come back on **Saturday 2 January at 2:00 am (Kigali time)**.

## Who runs what

| Person | Batch | What it is | Time [Estimate] |
|---|---|---|---|
| Whoopie | `b7_pool_ner_seeds3-4` | Pooled NER sources, seeds 3 and 4 (24 runs, then seed 3's dev scores) | about 6 hours |
| Whoopie | `b8_ada_seeds2-3` | AdaLoRA, seeds 2 and 3, NER and POS (48 runs) | about 9 hours |
| Bellah | `b7_pool_ner_seed5` | Pooled NER sources, seed 5 (12 runs) | about 3 hours |
| Bellah | `b8_ada_seeds4-5` | AdaLoRA, seeds 4 and 5, NER and POS (48 runs) | about 9 hours |

- **Your two batches run at the same time.** Kaggle allows two per account. Whoopie's two use about 15 of the 30 hours, Bellah's about 12.
- **Start the pooled batch first.** RQ2 can't be finished without it.
- **The single batches `b7_pool_ner_seed3` and `b7_pool_ner_seed4` are no longer needed.** `b7_pool_ner_seeds3-4` runs both. If you have already started one of them, tell Bellah before you start the new one.

## Start the first batch (Whoopie)

1. Sign in to **your own** Kaggle account and open this link. It makes a private copy of the notebook:

   <https://www.kaggle.com/kernels/welcome?src=https://github.com/WanjaWhoopie/typology-aware-peft/blob/bellah/bellah/notebooks/kaggle_last_seeds.ipynb>

   Use this new notebook, not your older copy. It has the right run cell already.
2. In **Settings > Accelerator**, choose **GPU T4 x2**. Turn the **internet on** in the same menu.
3. Check that the first code cell says:

   ```python
   BATCH = "bellah/batches/b7_pool_ner_seeds3-4.txt"
   ```

4. Click **Save Version**. Name it `b7_pool_ner_seeds3-4`, choose **Save & Run All (Commit)**, check under Advanced Settings that it runs **with GPU**, and click **Save**.

## Start the second batch straight away (Whoopie)

1. In the same notebook, change that one line to:

   ```python
   BATCH = "bellah/batches/b8_ada_seeds2-3.txt"
   ```

2. Click **Save Version** again, with the name `b8_ada_seeds2-3` and the same options.

You can close the laptop after that. Don't use "Run All" in the editor: it uses your GPU hours and stops when the page closes.

## Check after 10 minutes

Open each version's **Logs**. It may wait in a queue first, sometimes for more than an hour.

| The log should show | If it doesn't |
|---|---|
| `Tesla T4`, twice, and `GPUs: 0 1` | Set the accelerator to GPU T4 x2 and save again |
| `start 1/25` (pooled) or `start 1/50` (AdaLoRA) | Send Bellah the end of the log |
| No line that says `AssertionError` | Read that line: it says what is wrong. If it is about the PyTorch version, stop and tell Bellah |

If command 1 or 2 fails in the first minute, leave it. It is a known start-up problem, and the command runs again at the end.

## Added on 2 January: AdaLoRA seeds 4 and 5 (Whoopie)

Bellah's batches started at about 1:00 pm instead of 2:00 am. Bellah's `b8_ada_seeds4-5` runs the two seeds one after the other and should end at about 9:40 pm [Estimate]. Kaggle gives out results only when a whole session ends. Two sessions with one seed each take about 4 hours after the queue [Estimate] and about 8 of your GPU hours.

1. Open the notebook you used last night. Check that it still has **GPU T4 x2** and the **internet on**.
2. Change the one line to the first batch, then **Save Version** with the name `b8_ada_seed4`, **Save & Run All (Commit)**, with GPU:

   ```python
   BATCH = "bellah/batches/b8_ada_seed4.txt"
   ```

3. Straight away, change it to the second batch and save again with the name `b8_ada_seed5`:

   ```python
   BATCH = "bellah/batches/b8_ada_seed5.txt"
   ```

4. In the logs, look for `start 1/26`. At the end, each should say **26 of 26** commands finished, "failed: none".
5. Send Bellah both zips, named `b8_ada_seed4.zip` and `b8_ada_seed5.zip`. **Please don't push these two to GitHub:** the same runs may also come from Bellah's session, and the rows would then be there twice.

**If a seed arrives twice,** the copy that is complete first counts. This was decided before any score of these seeds was seen. The other copy is only used to check that the runs repeat.

## When they finish

1. Near the end of the log, the second line that starts with `batch bellah/batches/` should say **25 of 25** or **50 of 50** commands finished, with "failed: none".
2. Download `bellah_results.zip` from each version's **Output** tab and rename it straight away: `b7_pool_ner_seeds3-4.zip` and `b8_ada_seeds2-3.zip`.
3. Send both zips to Bellah. **Don't push the results to GitHub.** GitHub leaves out the trained weights.
4. **Don't open or compare the pooled test scores, and don't add them to the workbook.** The choices are made on the dev scores of seeds 1 to 3 and committed first (`preregistration.md`, Section 11, item 10). The AdaLoRA scores have no such rule.

If a batch stops before the end, don't start it again. Send the zip, and Bellah will make a short batch with what is missing.
