#!/usr/bin/env python3
"""Write the Step 3 batch files (bellah/batches/*.txt) from the pre-registration, so every run is listed in advance.

  b0_checks       pipeline checks before the grid (preregistration.md, Section 11, item 4) and pretraining exposure
  b1_lr_pos       learning-rate grid, POS: 12 languages x 3 methods x 3 rates, seed 1, all data
  b2a/b2b/b2c     the same for NER, in three parts of 4 languages (one Kaggle session each)
  b2e_lr_ner      the last two grid runs (swa LoRA), and the chosen-rate runs of yor, hau, wol and twi repeated on
                  T4s, because b2c ran on an L4 and every other language on T4s

Every grid run is tested on all 12 test sets and keeps its adapter and predictions: the runs at the chosen rate
become seed 1 of the all-data baselines (Section 11, item 3). Later batches (seeds 2-5, low data, transfer) are
written once the rates are chosen.

    python bellah/src/make_batches.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import masakhane_data as D  # noqa: E402

RUNS = HERE.parent / "batches"
GRID = {"full": ["1e-05", "2e-05", "5e-05"], "lora": ["1e-04", "3e-04", "1e-03"], "adalora": ["1e-04", "3e-04", "1e-03"]}
TRAIN = "python bellah/src/train.py"
ALL = " ".join(D.SAMPLE)
# [Estimate] T4 minutes per run, from the Kaggle smoke test (POS) and first-round L4 times x 2.2 (LoRA) or x 1.5 (full)
MINUTES = {("pos", "full"): 4.5, ("pos", "lora"): 3.2, ("pos", "adalora"): 3.4,
           ("ner", "full"): 42, ("ner", "lora"): 21, ("ner", "adalora"): 22}


def grid_lines(task, langs):
    lines = []
    for lang in langs:
        for method, rates in GRID.items():
            for lr in rates:
                lines.append(f"{TRAIN} --task {task} --method {method} --lr {lr} --tag {method}_lr{lr} "
                             f"--train_langs {lang} --eval_langs {ALL} --seeds 1 --out {{ROOT}}/s3_lr_{task}")
    return lines


def write(name, header, lines, task=None, est=None):
    hours = sum(MINUTES[(task, l.split("--method ")[1].split()[0])] for l in lines) / 60 if task else None
    est = est or (f"# [Estimate] about {hours:.0f} T4-hours, so about {hours / 2:.1f} hours on Kaggle's two T4s"
                  if hours else "# [Estimate] under an hour on Kaggle's two T4s")
    text = "\n".join([*header, est, f"# {len(lines)} commands. Written by bellah/src/make_batches.py.", "", *lines]) + "\n"
    (RUNS / f"{name}.txt").write_text(text, encoding="utf-8")
    print(f"{name}: {len(lines)} commands" + (f", about {hours:.1f} T4-hours [Estimate]" if hours else ""))


def main():
    RUNS.mkdir(exist_ok=True)
    check = f"{TRAIN} --train_langs swa --eval_langs swa --seeds 1 --out {{ROOT}}/s3_checks"
    write("b0_checks", [
        "# Step 3, batch 0: checks before the learning-rate grid (preregistration.md, Section 11, item 4).",
        "# 1. AdaLoRA at full length must reach its final budget (adalora_budget_reached in runs.jsonl).",
        "# 2. check_lora_a and check_lora_b are the same run (same setting and seed): scores must agree within 0.1.",
        "# 3. NER LoRA on Swahili: how long an NER run takes on a T4, to size the NER grid sessions.",
        "# 4. Pretraining exposure for the 12 languages (hau, kin, lug, swa, zul should be close to results/pppl)."],
        [f"{check} --task pos --method adalora --tag check_adalora",
         f"{check} --task pos --method lora --tag check_lora_a",
         f"{check} --task pos --method lora --tag check_lora_b",
         f"{check} --task ner --method lora --tag check_ner_lora",
         "python bellah/src/exposure.py --out {ROOT}/exposure"])
    write("b1_lr_pos", ["# Step 3, batch 1: learning-rate grid for POS (preregistration.md, Sections 3 and 11)."],
          grid_lines("pos", D.SAMPLE), "pos")
    for part, langs in zip("abc", [D.SAMPLE[0:4], D.SAMPLE[4:8], D.SAMPLE[8:12]]):
        write(f"b2{part}_lr_ner", [f"# Step 3, batch 2{part}: learning-rate grid for NER, languages {' '.join(langs)} "
                                   "(preregistration.md, Sections 3 and 11)."], grid_lines("ner", langs), "ner")
    swa = [l for l in grid_lines("ner", ["swa"]) if "--tag lora_lr3e-04" in l or "--tag lora_lr1e-03" in l]
    b2c = [l.replace("/s3_lr_ner", "/s3_seed1_t4") for l in grid_lines("ner", D.SAMPLE[8:12])]
    t4 = [l for tag in ("full_lr2e-05", "lora_lr3e-04", "adalora_lr1e-03") for l in b2c if f"--tag {tag} " in l]
    write("b2e_lr_ner", [
        "# Step 3, batch 2e (24 Dec 2026): run on Kaggle's GPU T4 x2, not on Colab or another GPU.",
        "# 1-2.  The last two runs of the NER learning-rate grid: swa with LoRA at 3e-4 and 1e-3.",
        "# 3-14. yor, hau, wol and twi at the chosen rates (full 2e-5, LoRA 3e-4, AdaLoRA 1e-3), repeated on T4s with",
        "#       the setting and seed of b2c. b2c ran on an NVIDIA L4 and the 8 Bantu languages on T4s, so a difference",
        "#       between Bantu and non-Bantu languages could come from the machine. These go to their own folder,",
        "#       s3_seed1_t4, because their run names are the same as in s3_lr_ner."],
        swa + t4, est="# [Estimate] about 9 T4-hours, so about 4.6 hours on Kaggle's two T4s")


if __name__ == "__main__":
    main()
