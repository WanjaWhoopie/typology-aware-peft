# How to run the seed batches on Kaggle

For Whoopie, from Bellah. 25 December 2026.

## What to run

| Batch | What it is | Kaggle time | Who |
|---|---|---|---|
| `b3_seed2` | 48 training runs with seed 2 | 9 to 10 hours | Whoopie |
| `b3_seed3` | The same 48 runs with seed 3 | 9 to 10 hours | Whoopie |
| `b2f_seed1_t4` | 12 of your Colab runs again, on Kaggle's GPUs | 4 to 5 hours | Whoopie |
| `b3_seed4` and `b3_seed5` | The same 48 runs with seeds 4 and 5 | 9 to 10 hours each | Bellah |

- **When:** any time after **2 am on Saturday 26 December** (Kigali time), when Kaggle gives you 30 new GPU hours. Your three batches need about 23 to 25 of them.
- **Your time:** about 15 minutes to start them, and 5 minutes for each one at the end. They run on Kaggle's computers, so you can close your laptop.
- **If you already ran b2f,** or it is running now, skip it here.

**Why we need them.** So far every setting has been trained once. A second training with a different random seed gives a slightly different score, so one run can't show whether a gap between two methods is real or luck. Five seeds let us measure that. Each seed covers full fine-tuning and LoRA, on named entity recognition and part-of-speech tagging, in all 12 languages.

**Why Kaggle and not Colab.** Seed 1 for eight languages ran on Kaggle's T4 GPUs. A different GPU can change the scores slightly, so everything we compare has to run on **GPU T4 x2**. That is also why b2f repeats your Colab runs.

## Before you start

1. Wait for my message that the new batch files are on GitHub. The runs can't start without them.
2. Use **your own** Kaggle account. Kaggle allows one account per person.
3. Your phone number must be verified in your Kaggle settings. Without that, Kaggle won't let you turn on the GPU or the internet.

## Start seed 2

1. **Open the notebook.** Sign in to Kaggle, then open this link. It makes a private copy in your account:

   <https://www.kaggle.com/kernels/welcome?src=https://github.com/WanjaWhoopie/typology-aware-peft/blob/bellah/bellah/notebooks/kaggle_batch.ipynb>

2. **Turn on the GPUs.** In the **Settings** menu, choose **Accelerator**, then **GPU T4 x2**. It must be "T4 x2".

3. **Turn on the internet.** It is in the **Settings** menu, or under **Session options** in the right-hand panel.

4. **Change one line.** In the first code cell, set the batch to seed 2:

   ```
   BATCH = "bellah/batches/b3_seed2.txt"
   ```

   Leave everything else as it is, including `HOURS = 10.5`.

5. **Start it.** Click **Save Version** (top right) and check these before you click **Save**:
   - Version Name: `b3_seed2`
   - Version Type: **Save & Run All (Commit)**
   - Advanced Settings: **Run with GPU for this session**

Don't use the "Run All" button in the editor. That kind of run stops if you close the page, and it uses up your GPU hours too.

## Start seed 3

You don't have to wait for seed 2 to finish. In the same notebook:

1. Change the same line to:

   ```
   BATCH = "bellah/batches/b3_seed3.txt"
   ```

2. Click **Save Version** again, with the Version Name `b3_seed3` and the same options as before.

If Kaggle says you have too many GPU sessions, wait until seed 2 finishes and then do this.

## Then start b2f

When one of the two has finished, do the same once more with this line and the Version Name `b2f_seed1_t4`:

```
BATCH = "bellah/batches/b2f_seed1_t4.txt"
```

## Check that each one started properly

About 5 minutes after starting a batch, open it from **View Active Events** (bottom left) and look at its log. You should see:

| Line in the log | What it means |
|---|---|
| `Tesla T4`, twice | It is on the right GPUs. If you see any other name, stop the run and set the accelerator again |
| `GPUs: 0 1` | Both GPUs are on. If it only says `GPUs: 0`, stop the run and set the accelerator again |
| `[gpu 0] start 1/50` and `[gpu 1] start 2/50` | Training has started (`1/12` and `2/12` for b2f) |
| `--seeds 2` in those lines | It is the right seed (`--seeds 3` for the seed 3 batch) |

You may see red pip messages about `litellm`, `datasets` or `gradio`. They are harmless.

## When a batch finishes

1. Open the notebook, choose the version by its name, and go to its **Logs** tab. Near the end is a line that starts with `batch bellah/batches/`. It says how many commands finished.
2. Go to that version's **Output** tab and download **`bellah_results.zip`**.
3. Rename it straight away, because every batch gives a file with the same name:
   - `bellah_results_seed2.zip`
   - `bellah_results_seed3.zip`
   - `bellah_results_b2f.zip`
4. Share it with me through Google Drive, and send me the line from step 1.

Please send the zips and don't add the results to GitHub. GitHub leaves out the trained adapter files, and we need them for later steps. Please don't unzip or edit the files either. I'll check them and add them to our results.

## If something goes wrong

- **`No such file or directory: 'bellah/batches/b3_seed2.txt'`.** The batch files aren't on GitHub yet. Tell me, then start again once I've pushed them.
- **Run 1 or 2 of a seed batch says `FAILED` in the first minute.** This is a known start-up problem. Those two runs are listed again at the end of the batch, so it fixes itself. That is also why the log counts 50 commands for 48 runs.
- **Any other run says `FAILED`.** Let the rest finish and send me the zip.
- **It stopped before all 50 were done.** Don't start it again. Send me the zip, and I'll make a short batch with only the missing runs.
- **Everything stopped in the first few minutes.** Send me a screenshot of the end of the log. The usual cause is that the internet or the GPUs are off.
- **It is waiting in a queue.** This is normal. It has taken up to 40 minutes before.

Please keep the notebook **private**, since the results aren't published yet.
