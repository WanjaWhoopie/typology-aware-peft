# How to run the LoRA placement batches on Colab

For Bellah and Whoopie. 27 December 2026. Rules: `preregistration.md`, Section 11, item 8.

**Why:** RQ2 asks whether the best place to put LoRA in the model differs between languages. We train LoRA in six placements, all with the same number of trainable weights (feed-forward has 6% fewer), and compare them.

## Who runs what

**First: POS (Whoopie, on her Colab Pro).** The notebook is already set to these five batches, so `BATCHES` needs no change.

| Who | `BATCHES` | Time on one L4 [Estimate] | Compute units [Estimate] |
|---|---|---|---|
| Whoopie | `["b6_place_pos_seed1", "b6_place_pos_seed2", "b6_place_pos_seed3", "b6_place_pos_seed4", "b6_place_pos_seed5"]` | 13 h | 20 to 25 |

**Then: NER, only if Bellah and Whoopie agree to go ahead.** It is too much for one person before 31 December, and needs a second Colab account with paid units.

| Who | `BATCHES` | Time on one L4 [Estimate] | Compute units [Estimate] |
|---|---|---|---|
| Whoopie | `["b6_place_ner_seed1", "b6_place_ner_seed2"]` | 33 h | 50 to 65 |
| Bellah | `["b6_place_ner_seed3", "b6_place_ner_seed4", "b6_place_ner_seed5"]` | 49 h | 75 to 95 |

- **Before starting,** check your balance in Colab (Runtime > View resources). When the units run out, the session stops.
- **Deadline:** 31 December. A task counts only when all 5 seeds are complete.
- Each person uses their own Google account.

## Steps

1. Wait until the batch files are on GitHub.
2. Open the notebook with the Google account that has the Colab units:
   <https://colab.research.google.com/github/WanjaWhoopie/typology-aware-peft/blob/bellah/bellah/notebooks/colab_placement.ipynb>
3. **Runtime > Change runtime type > L4 GPU.** Not a T4, not an A100. The notebook stops on any other GPU, because scores from different GPU types can't be compared.
4. In the first code cell, set `BATCHES` to your list.
5. **Runtime > Run all**, and allow Google Drive.
6. **Time check, after the first command ends** ("done 1/7"): it should take about 25 minutes for POS or 2 to 3 hours for NER. If it is much slower, tell Bellah before going on.
7. Leave the tab open, and the laptop awake and plugged in.

## If it stops

Colab can disconnect at any time. Nothing finished is lost, because every run is saved to Drive.
1. Reconnect and check that it is still an **L4**.
2. **Run all** again. Finished runs are skipped, and it goes on from there.

## At the end

- "What finished" should say **COMPLETE** for every batch. If not, Run all again.
- The zips are in `MyDrive/typology-aware-peft/rq2_placement/`, one per batch. **Whoopie:** send them to Bellah, and don't push them to GitHub.
- **Don't delete the folders on Drive.** They hold the only copy of the trained adapters.
- The last cell releases the GPU. If you stop early, use **Runtime > Disconnect and delete runtime**, or it keeps using units.
- **Don't compare the placements' test scores yet.** The choices are made on dev scores and committed first.
