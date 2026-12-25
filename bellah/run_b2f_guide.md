# How to run batch b2f on Kaggle

For Whoopie, from Bellah. 25 December 2026.

## What this is

Batch **b2f** has 12 training runs on named entity recognition: Yoruba, Hausa, Wolof and Twi, with three methods each. They repeat 12 of your Colab runs, this time on Kaggle's GPUs.

Your two Swahili runs (b2e) are in and passed our checks. They settled the last learning rate, so they don't need to be run again.

- **Your time:** about 10 minutes to start it, and 5 minutes at the end.
- **Kaggle's time:** 4 to 5 hours. It runs on Kaggle's computers, so you can close your laptop.
- **When:** please start it by **7 pm on Friday 25 December**. This week's unused GPU hours are lost when Kaggle resets them at 2 am on 26 December (Kigali time).

## Why these need to run on Kaggle

**Your Colab runs were good.** All 36 finished and passed our checks, and we used them to choose the learning rates.

**The only problem is the type of GPU.** Colab gave you an NVIDIA L4 with a newer version of PyTorch. The other eight languages ran on Kaggle's T4 GPUs. The same run can score slightly differently on a different GPU.

**That matters because of which languages you had.** Yoruba, Hausa, Wolof and Twi are our only four non-Bantu languages, and the other eight are all Bantu:

| Languages | GPU so far |
|---|---|
| 8 Bantu languages | Kaggle T4 |
| 4 non-Bantu languages | Colab L4 |

Our paper compares these groups. If they score differently, we couldn't say whether the reason is the language or the GPU. With every language on a T4, that doubt goes away.

**Only 12 of your 36 runs need repeating.** They are the ones at the best learning rate for each method, and they become the first of the five repeats (seeds) behind the paper's baseline scores. The other 24 were only needed to choose those rates, so they stay as they are.

So please run this one **on Kaggle with GPU T4 x2, not on Colab**, even if Colab is faster.

## Before you start

1. Wait for my message that the new batch file is on GitHub. The run can't start without it.
2. Use **your own** Kaggle account. Kaggle allows one account per person.
3. Your phone number must be verified in your Kaggle settings. Without that, Kaggle won't let you turn on the GPU or the internet.
4. You need at least **6 GPU hours** left this week.
5. Don't run any other GPU notebook until this one finishes.

## Start the run

1. **Open the notebook.** Sign in to Kaggle, then open this link. It makes a private copy in your account:

   <https://www.kaggle.com/kernels/welcome?src=https://github.com/WanjaWhoopie/typology-aware-peft/blob/bellah/bellah/notebooks/kaggle_batch.ipynb>

2. **Turn on the GPUs.** In the **Settings** menu, choose **Accelerator**, then **GPU T4 x2**. It must be "T4 x2".

3. **Turn on the internet.** It is in the **Settings** menu, or under **Session options** in the right-hand panel.

4. **Change one line.** In the first code cell, change `b0_checks` to `b2f_seed1_t4`, so that the line reads:

   ```
   BATCH = "bellah/batches/b2f_seed1_t4.txt"
   ```

   Leave everything else as it is, including `HOURS = 10.5`.

5. **Start it.** Click **Save Version** (top right) and check these before you click **Save**:
   - Version Name: `b2f_seed1_t4`
   - Version Type: **Save & Run All (Commit)**
   - Advanced Settings: **Run with GPU for this session**

Don't use the "Run All" button in the editor. That kind of run stops if you close the page.

## Check that it started properly

After about 5 minutes, open the running version from **View Active Events** (bottom left) and look at its log. You should see:

| Line in the log | What it means |
|---|---|
| `Tesla T4`, twice | It is on the right GPUs. If you see any other name, stop the run and go back to step 2 |
| `GPUs: 0 1` | Both GPUs are on. If it only says `GPUs: 0`, stop the run and go back to step 2 |
| `[gpu 0] start 1/12` and `[gpu 1] start 2/12` | Training has started |

You may see red pip messages about `litellm`, `datasets` or `gradio`. They are harmless.

## When it finishes

1. Open the notebook, go to the **Logs** tab and find the line near the end that starts with `batch bellah/batches/b2f_seed1_t4.txt:`. It says how many of the 12 runs finished.
2. Go to the **Output** tab and download **`bellah_results.zip`**.
3. Rename it `bellah_results_b2f.zip` and share it with me through Google Drive.
4. Send me the line from step 1 as well.

Please don't unzip or edit the file. I'll check it and add it to our results.

## If something goes wrong

- **`No such file or directory: 'bellah/batches/b2f_seed1_t4.txt'`.** The batch file isn't on GitHub yet. Tell me, then start again once I've pushed it.
- **A run says `FAILED` in the first minute.** This is a known start-up problem that sometimes hits one run. Let the others finish and send me the zip.
- **Everything stopped in the first few minutes.** Send me a screenshot of the end of the log. The usual cause is that the internet or the GPUs are off.
- **It is waiting in a queue.** This is normal. It has taken up to 40 minutes before.
- **You can't start it by 7 pm on 25 December.** Start it any time after 2 am on 26 December instead, with your new GPU hours. The results will be just as useful.

Please keep the notebook **private**, since the results aren't published yet.
