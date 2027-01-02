#!/usr/bin/env python3
"""Write the Step 3 batch files (bellah/batches/*.txt) from the pre-registration, so every run is listed in advance.

  b0_checks       pipeline checks before the grid (preregistration.md, Section 11, item 4) and pretraining exposure
  b1_lr_pos       learning-rate grid, POS: 12 languages x 3 methods x 3 rates, seed 1, all data
  b2a/b2b/b2c     the same for NER, in three parts of 4 languages (one Kaggle session each)
  b2f_seed1_t4    the chosen-rate NER runs of yor, hau, wol and twi repeated on T4s, because b2c ran on an L4 and
                  every other language on T4s (Section 11, items 5 and 6)
  b3_seed2 .. 5   seeds 2-5 of the all-data baselines at the chosen rates: full fine-tuning and LoRA, NER and POS,
                  12 languages, one Kaggle session per seed (Section 11, item 3). AdaLoRA's seeds are in b8
  b4_n100_seed1 .. 3  100 training sentences: full fine-tuning and LoRA, NER and POS, 12 languages, 3 subsets, one
                  Kaggle session per seed (Section 11, item 7: up to 100 epochs, patience 20)
  b5_rq2_dev      RQ2, source: dev scores of the 72 all-data LoRA models of seeds 1-3 (Section 11, item 8). Kaggle T4s,
                  with the models uploaded as a private dataset (rq2.py pack)
  b6_place_*      RQ2, placement: six LoRA placements at equal budget, 12 languages, one batch per task and seed, all
                  on Colab L4s (Section 11, item 8)
  b7_pool_ner_*   RQ2, source, second stage: LoRA trained on the other 11 languages together, for each of the 12 target
                  languages, one batch per seed, on T4s (Section 11, items 8 and 10). b7_check_t4 repeats one Kaggle
                  run first, to show that the machine gives the same scores. b7_pool_dev_ner_seed1 scores seed 1 on dev
                  in its own session, because the time limit stopped the training session before that command.
                  b7_pool_ner_seeds3-4 is seeds 3 and 4 in one session
  b8_ada_seeds2-3, 4-5  seeds 2-5 of AdaLoRA at the chosen rate, all data, NER and POS, 12 languages, two seeds per
                  Kaggle session (Section 11, item 3)

b2e_lr_ner (the last two grid runs, swa LoRA) was copied by hand from b2b_lr_ner and is not written here.

Every grid run is tested on all 12 test sets and keeps its adapter and predictions: the runs at the chosen rate
become seed 1 of the all-data baselines (Section 11, item 3). Later batches are added here when
their turn comes.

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

# Chosen on dev from the grid (README.md, batches b1 and b2e)
CHOSEN = {("ner", "full"): "2e-05", ("ner", "lora"): "3e-04", ("pos", "full"): "2e-05", ("pos", "lora"): "1e-03"}
ADA_LR = "1e-03"  # AdaLoRA's rate, chosen for both tasks (README.md, batches b1 and b2e)
LONGEST_FIRST = "kin nya yor swa wol sna zul twi hau lug xho tsn".split()  # by full fine-tuning time on NER, seed 1


def grid_lines(task, langs):
    lines = []
    for lang in langs:
        for method, rates in GRID.items():
            for lr in rates:
                lines.append(f"{TRAIN} --task {task} --method {method} --lr {lr} --tag {method}_lr{lr} "
                             f"--train_langs {lang} --eval_langs {ALL} --seeds 1 --out {{ROOT}}/s3_lr_{task}")
    return lines


def seed_lines(seed):
    """One seed of the all-data baselines, longest runs first so both GPUs finish together. Two short runs go first,
    because one of the first two jobs of a session can die in a start-up race (README.md, batch b1). They are listed
    again at the end: train.py skips them there if they finished, and runs them if they did not."""
    lines = [f"{TRAIN} --task {task} --method {method} --lr {lr} --tag {method}_lr{lr} --train_langs {lang} "
             f"--eval_langs {ALL} --seeds {seed} --out {{ROOT}}/s3_base_{task}"
             for (task, method), lr in CHOSEN.items() for lang in LONGEST_FIRST]
    first = lines[-2:]
    return first + lines[:-2] + first


def ada_lines(seeds):
    """AdaLoRA's seeds of the all-data baselines: seed_lines for one method, and one seed after the other, so that a
    session that is cut short still leaves its first seed complete."""
    lines = [f"{TRAIN} --task {task} --method adalora --lr {ADA_LR} --tag adalora_lr{ADA_LR} --train_langs {lang} "
             f"--eval_langs {ALL} --seeds {seed} --out {{ROOT}}/s3_base_{task}"
             for seed in seeds for task in ("ner", "pos") for lang in LONGEST_FIRST]
    first = [l for l in lines if "--task pos " in l and f"--seeds {seeds[0]} " in l][-2:]
    return first + [l for l in lines if l not in first] + first


def low_lines(seed):
    """One seed of the 100-sentence regime. Each command trains its three subsets one after the other, and scores the
    training language's own test set only (transfer is a separate regime). The first two commands are listed again
    at the end, as in seed_lines."""
    order = [("ner", "full"), ("pos", "full"), ("ner", "lora"), ("pos", "lora")]
    lines = [f"{TRAIN} --task {task} --method {method} --lr {CHOSEN[task, method]} --tag {method}_lr{CHOSEN[task, method]} "
             f"--train_langs {lang} --eval_langs {lang} --train_size 100 --dev_size 100 --subsets 1 2 3 "
             f"--epochs 100 --patience 20 --seeds {seed} --out {{ROOT}}/s3_n100_{task}"
             for task, method in order for lang in LONGEST_FIRST]
    first = lines[-2:]
    return first + lines[:-2] + first


# RQ2, placement (Section 11, item 8): every arm has the LoRA budget of rank 8 on query and value in all layers
PLACEMENTS = {"place_uniform": "--lora_r 8", "place_L1-8": "--lora_layers 1-8", "place_L9-16": "--lora_layers 9-16",
              "place_L17-24": "--lora_layers 17-24", "place_attn": "--lora_targets attn", "place_ffn": "--lora_targets ffn"}


def dev_lines():
    """The first two commands are listed again at the end, as in seed_lines: finished models are skipped."""
    lines = [f'python bellah/src/score_dev.py --task {task} --runs_dir "/kaggle/input/**/rq2_adapters/{task}" '
             f"--seeds {seed} --out {{ROOT}}/s4_dev_{task}" for task in ("pos", "ner") for seed in (1, 2, 3)]
    return lines + lines[:2]


def place_lines(task, seed):
    """One command per placement: it trains the 12 languages one after the other and tests each on all 12, so the
    data is prepared once. Seeds 1-3 are then scored on the dev sets, which the choices are made on. One results
    folder per seed. Subword predictions are not saved (about 1 GB); per-sentence counts and adapters are."""
    out = f"{{ROOT}}/s4_place_{task}_seed{seed}"
    lines = [f"{TRAIN} --task {task} --method lora --lr {CHOSEN[task, 'lora']} --tag {tag} {opts}"
             f"{'' if tag == 'place_uniform' else ' --lora_budget_ref qv:all:8'} --train_langs {ALL} --eval_langs {ALL} "
             f"--seeds {seed} --no_preds --out {out}" for tag, opts in PLACEMENTS.items()]
    if seed <= 3:
        lines.append(f"python bellah/src/score_dev.py --task {task} --runs_dir {out} --seeds {seed} "
                     f"--out {{ROOT}}/s4_place_dev_{task}_seed{seed}")
    return lines


# RQ2, second stage of 4b: 517 training and 74 dev sentences per language are the mean sizes divided by 11 (item 8)
POOL_SIZE = {"ner": (517, 74)}


def pool_lines(task, seed):
    """One run per target language, trained on the other 11 together. Seeds 1-3 are then scored on the target's dev
    set, which the choices are made on."""
    out, (train, dev) = f"{{ROOT}}/s4_pool_{task}_seed{seed}", POOL_SIZE[task]
    lr = CHOSEN[task, "lora"]
    lines = [f"{TRAIN} --task {task} --method lora --lr {lr} --tag pool_lr{lr} --pool "
             f"--train_langs {' '.join(l for l in D.SAMPLE if l != target)} --eval_langs {target} "
             f"--train_size {train} --dev_size {dev} --seeds {seed} --no_preds --out {out}" for target in D.SAMPLE]
    if seed <= 3:
        lines.append(f"python bellah/src/score_dev.py --task {task} --runs_dir {out} --seeds {seed} "
                     f"--out {{ROOT}}/s4_pool_dev_{task}_seed{seed}")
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
    b2c = [l.replace("/s3_lr_ner", "/s3_seed1_t4") for l in grid_lines("ner", D.SAMPLE[8:12])]
    t4 = [l for tag in ("full_lr2e-05", "lora_lr3e-04", "adalora_lr1e-03") for l in b2c if f"--tag {tag} " in l]
    write("b2f_seed1_t4", [
        "# Step 3, batch 2f (25 Dec 2026): run on Kaggle's GPU T4 x2, not on Colab or another GPU.",
        "# yor, hau, wol and twi at the chosen rates (full 2e-5, LoRA 3e-4, AdaLoRA 1e-3), repeated on T4s with the",
        "# setting and seed of b2c. b2c ran on an NVIDIA L4 and the 8 Bantu languages on T4s, so a difference between",
        "# Bantu and non-Bantu languages could come from the machine. These go to their own folder, s3_seed1_t4,",
        "# because their run names are the same as in s3_lr_ner (preregistration.md, Section 11, items 5 and 6)."],
        t4, est="# [Estimate] about 8 T4-hours, so about 4 to 5 hours on Kaggle's two T4s")
    for seed in (2, 3, 4, 5):
        write(f"b3_seed{seed}", [
            f"# Step 3, batch 3, seed {seed} (25 Dec 2026): run on Kaggle's GPU T4 x2, not on Colab or another GPU.",
            "# All-data baselines at the chosen rates (preregistration.md, Section 11, item 3): 48 runs, which are",
            "# full fine-tuning and LoRA, NER and POS, 12 languages. The first two commands are repeated at the end in",
            "# case one of them dies at start-up; a finished run is skipped, so the repeat then takes under a minute."],
            seed_lines(seed), est="# [Estimate] about 18 T4-hours, so about 9 to 10 hours on Kaggle's two T4s")
    for seed in (1, 2, 3):
        write(f"b4_n100_seed{seed}", [
            f"# Step 3, batch 4, seed {seed} (26 Dec 2026): run on Kaggle's GPU T4 x2, not on Colab or another GPU.",
            "# 100 training sentences, in-language (preregistration.md, Section 6 and Section 11, item 7): 144 runs, which",
            "# are full fine-tuning and LoRA, NER and POS, 12 languages, 3 subsets of 100 sentences with 100 dev sentences.",
            "# Up to 100 epochs with patience 20, because an epoch is only 7 steps here. Each command does 3 runs. The",
            "# first two commands are repeated at the end in case one dies at start-up; finished runs are skipped."],
            low_lines(seed), est="# [Estimate] 10 to 14 T4-hours, so 5 to 7 hours on Kaggle's two T4s")
    write("b5_rq2_dev", [
        "# RQ2, source language (27 Dec 2026): run on Kaggle's GPU T4 x2, with the private dataset of models attached.",
        "# Scores the 72 all-data LoRA models of seeds 1-3 on all 12 dev sets (preregistration.md, Section 11, item 8).",
        "# No training, and no test set is scored. The first two commands are repeated at the end in case one dies at",
        "# start-up; finished models are skipped."], dev_lines())
    for task, est in (("pos", "about 2.5 hours"), ("ner", "about 16 hours")):
        for seed in (1, 2, 3, 4, 5):
            write(f"b6_place_{task}_seed{seed}", [
                f"# RQ2, LoRA placement, {task.upper()}, seed {seed} (27 Dec 2026): run on a Colab L4, and on no other GPU type.",
                "# Six placements at equal budget x 12 training languages = 72 runs, each tested on all 12 languages",
                "# (preregistration.md, Section 11, item 8)."
                + (" The last command scores the 72 models on the dev sets." if seed <= 3 else "")],
                place_lines(task, seed), est=f"# [Estimate] {est} on one L4")
    write("b7_check_t4", [
        "# RQ2, pooled sources: machine check (28 Dec 2026), before b7_pool_ner_seed1 to 5 on any machine but Kaggle's.",
        "# Repeats one Kaggle run (NER, LoRA, Setswana, seed 4). bellah/src/check_machine.py then compares it with the",
        "# logged run: the scores must agree to within 0.1 points (preregistration.md, Section 11, item 10)."],
        [f"{TRAIN} --task ner --method lora --lr 3e-04 --tag lora_lr3e-04 --train_langs tsn --eval_langs {ALL} "
         "--seeds 4 --no_preds --out {ROOT}/t4_check"], est="# [Estimate] about 15 minutes on one T4")
    for seed in (1, 2, 3, 4, 5):
        write(f"b7_pool_ner_seed{seed}", [
            f"# RQ2, source languages, second stage, NER, seed {seed} (28 Dec 2026): run on a Tesla T4 with PyTorch 2.11.0+cu130,",
            "# as the single-source runs did, and on no other GPU type. LoRA trained on the other 11 languages together, for",
            "# each of the 12 target languages (preregistration.md, Section 11, items 8 and 10)."
            + (" The last command scores the" if seed <= 3 else "")]
            + (["# 12 models on their target's dev set. On two GPUs, run the batch twice: it can start before the last model",
                "# is trained."] if seed <= 3 else []),
            pool_lines("ner", seed), est="# [Estimate] about 5.5 hours on one T4, or 3 hours on Kaggle's two T4s")
    three, four = pool_lines("ner", 3), pool_lines("ner", 4)
    write("b7_pool_ner_seeds3-4", [
        "# RQ2, source languages, second stage, NER, seeds 3 and 4 in one session (1 Jan 2027): run on Kaggle's GPU T4 x2",
        "# with PyTorch 2.11.0+cu130. The commands are those of b7_pool_ner_seed3 and b7_pool_ner_seed4, with seed 3's dev",
        "# scoring moved to the end, after all its models are trained. Run the batch twice, in case a command dies at",
        "# start-up: finished runs are skipped (preregistration.md, Section 11, items 8 and 10)."],
        three[:-1] + four + three[-1:], est="# [Estimate] about 6 hours on Kaggle's two T4s")
    for seeds in ((2, 3), (4, 5)):
        write(f"b8_ada_seeds{seeds[0]}-{seeds[1]}", [
            f"# AdaLoRA, seeds {seeds[0]} and {seeds[1]} of the all-data baselines (1 Jan 2027): run on Kaggle's GPU T4 x2, not on Colab.",
            "# 48 runs at the chosen rate of 1e-3: NER and POS, 12 languages, 2 seeds, each tested on all 12 languages, so",
            "# they give the in-language and the zero-shot scores (preregistration.md, Section 11, item 3). The first two",
            "# commands are listed again at the end in case one dies at start-up; finished runs are skipped."],
            ada_lines(seeds), est="# [Estimate] about 9 hours on Kaggle's two T4s, from the seed 1 times on T4s")
    for seed in (4, 5):
        write(f"b8_ada_seed{seed}", [
            f"# AdaLoRA, seed {seed} of the all-data baselines (2 Jan 2027): run on Kaggle's GPU T4 x2, not on Colab. The commands",
            f"# are the seed {seed} part of b8_ada_seeds4-5, which started late on 2 Jan. One session per seed halves the wait. If a",
            "# seed arrives twice, the copy that is complete first counts, and the other one only checks that runs repeat.",
            "# The first two commands are listed again at the end in case one dies at start-up; finished runs are skipped."],
            ada_lines((seed,)), est="# [Estimate] about 4 hours on Kaggle's two T4s, from seeds 2 and 3")
    write("b7_pool_dev_ner_seed1", [
        "# RQ2, pooled sources, NER, seed 1: dev scores only (29 Dec 2026), on Kaggle's GPU T4 x2. The training session",
        "# (28 Dec) reached its time limit before the last command of b7_pool_ner_seed1, which is this one. Attach the",
        "# output of that session, or a private dataset with its s4_pool_ner_seed1 folder. No training, no test scores.",
        "# Run the batch twice, in case the command dies at start-up: finished models are skipped."],
        [pool_lines("ner", 1)[-1].replace("{ROOT}/s4_pool_ner_seed1 ", '"/kaggle/input/**/s4_pool_ner_seed1" ')],
        est="# [Estimate] about 10 minutes, with the set-up")


if __name__ == "__main__":
    main()
