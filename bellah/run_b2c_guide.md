# How to run batch b2c on Kaggle

For Whoopie, from Bellah. December 2026.

## What this is

We are finding the best learning rate for each training method (full fine-tuning, LoRA and AdaLoRA) on named entity recognition. 70 of the 108 runs are done. Batch **b2c** is the next 36: Yoruba, Hausa, Wolof and Twi, with three methods and three learning rates each.

My Kaggle GPU hours are used up until 26 December. Running b2c on your account means we don't have to wait.

- **Your time:** about 10 minutes to start it, and 5 minutes at the end.
- **Kaggle's time:** about 11 hours. It runs on Kaggle's computers, so you can close your laptop.

## Before you start

1. Use **your own** Kaggle account. Kaggle allows one account per person, so please don't share logins or make a second account.
2. Your phone number must be verified in your Kaggle settings. Without that, Kaggle won't let you turn on the GPU or the internet.
3. You need at least **12 GPU hours** left this week. Kaggle gives 30 a week.
4. Don't run any other GPU notebook until this one finishes.

## Start the run

1. **Open the notebook.** Sign in to Kaggle, then open this link. It makes a private copy in your account:

   <https://www.kaggle.com/kernels/welcome?src=https://github.com/WanjaWhoopie/typology-aware-peft/blob/bellah/bellah/notebooks/kaggle_batch.ipynb>

2. **Turn on the GPUs.** In the **Settings** menu, choose **Accelerator**, then **GPU T4 x2**. It must be "T4 x2". With one GPU the batch won't finish in time.

3. **Turn on the internet.** It is in the **Settings** menu, or under **Session options** in the right-hand panel.

4. **Change one line.** In the first code cell, change `b0_checks` to `b2c_lr_ner`, so that the line reads:

   ```
   BATCH = "bellah/batches/b2c_lr_ner.txt"
   ```

   Leave everything else as it is, including `HOURS = 10.5`.

5. **Start it.** Click **Save Version** (top right) and check these before you click **Save**:
   - Version Name: `b2c_lr_ner`
   - Version Type: **Save & Run All (Commit)**
   - Advanced Settings: **Run with GPU for this session**

Don't use the "Run All" button in the editor. That kind of run stops if you close the page.

## Check that it started properly

After about 5 minutes, open the running version from **View Active Events** (bottom left) and look at its log. You should see:

| Line in the log | What it means |
|---|---|
| `commit 38fc70d...` | It has the right code. If the code is different, tell me before going on |
| `GPUs: 0 1` | Both GPUs are on. If it only says `GPUs: 0`, stop the run and go back to step 2 |
| `[gpu 0] start 1/36` and `[gpu 1] start 2/36` | Training has started |

You may see red pip messages about `litellm`, `datasets` or `gradio`. They are harmless.

## When it finishes

1. Open the notebook, go to the **Logs** tab and find the line near the end that starts with `batch bellah/batches/b2c_lr_ner.txt:`. It says how many of the 36 runs finished.
2. Go to the **Output** tab and download **`bellah_results.zip`** (about 150 MB).
3. Rename it `bellah_results_b2c.zip` and share it with me through Google Drive. It is too big for email or GitHub.
4. Send me the line from step 1 as well.

Please don't unzip or edit the file. I'll check it and add it to our results.

## If something goes wrong

- **Some runs are listed as "not started".** This is expected. The notebook stops starting new runs after 10.5 hours, so that it finishes before Kaggle's 12-hour limit. Send me the zip anyway and I'll do the rest.
- **Some runs are listed as "failed".** Send me the zip anyway. It includes the logs, so we can see what happened.
- **It stopped in the first few minutes.** Send me a screenshot of the end of the log. The usual cause is that the internet or the GPUs are off.
- **It is waiting in a queue.** This is normal. It has taken up to 40 minutes before.

Please keep the notebook **private**, since the results aren't published yet.
