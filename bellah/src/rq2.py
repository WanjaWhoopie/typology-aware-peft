#!/usr/bin/env python3
"""RQ2 / Gate B: choose a source language (4b) or a LoRA placement (4a) per target language on dev, predict the
choice from typology, family or the overall best, then test on seeds 4 and 5. Rules: preregistration.md, Section 7
(Gate B) and Section 11, item 8.

  pack    collect the LoRA models of seeds 1-3 (all data) in one folder, to upload as a private Kaggle dataset
  choose  read dev scores only and write every choice and prediction to s4_rq2/<part>_choices.json
  (part pooled is the second stage of 4b: the single sources plus one option trained on all other languages together)
  test    score the choices on the test sets of seeds 4 and 5. Refuses to run unless the choices file is committed
          to Git, unchanged, and still what the dev scores give

    python bellah/src/rq2.py pack --out ~/Downloads/rq2_adapters
    python bellah/src/rq2.py choose --part source
    python bellah/src/rq2.py test --part source
"""
import argparse
import csv
import json
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import masakhane_data as D  # noqa: E402
from stats import holm, perm_test  # noqa: E402

RESULTS = REPO / "bellah" / "results"
L = D.SAMPLE
TASKS = ("ner", "pos")
DEV_SEEDS, TEST_SEEDS = (1, 2, 3), (4, 5)
UNIFORM = {"ner": "lora_lr3e-04", "pos": "lora_lr1e-03"}   # the all-data LoRA runs of Step 3
PLACEMENTS = ["place_uniform", "place_L1-8", "place_L9-16", "place_L17-24", "place_attn", "place_ffn"]
POOLED, POOL_TAG = "pooled", {"ner": "pool_lr3e-04", "pos": "pool_lr1e-03"}   # 4b, second stage (items 8 and 10)
SOURCE_LIMIT = {"ner": 4.16 / 2 ** 0.5, "pos": 4.85 / 2 ** 0.5}  # N / sqrt(2), zero-shot regime, fixed in item 8

TYPOLOGY = (("prefixing", "gender"), ("ttr_20k", "prefixed_name_share"))
# Values missing from WALS and Grambank, filled from grammars (sources in item 8). Step 1's table is not changed.
FILLED = {("kin", "prefixing"): "prefixing", ("kin", "gender"): "noun classes", ("nya", "prefixing"): "prefixing"}
# Pretraining exposure: pseudo-perplexity from batch b0 (README.md, 19 Dec 2026)
EXPOSURE = {"tsn": 7.06, "kin": 8.21, "hau": 10.16, "zul": 11.07, "sna": 11.24, "twi": 11.89, "yor": 12.04,
            "swa": 12.13, "nya": 12.73, "xho": 18.78, "lug": 40.04, "wol": 51.11}


def read(path):
    return [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]


def family(lang):
    return lang in D.BANTU


# ---------------------------------------------------------------- distances

def gower(values, cats, nums):
    """Gower distance between all pairs: 0/1 for a category, |difference| / range for a number, averaged over the
    features both languages have. values: {lang: {feature: value or None}}."""
    span = {k: max(v[k] for v in values.values()) - min(v[k] for v in values.values()) for k in nums}

    def dist(a, b):
        parts = [float(values[a][k] != values[b][k]) for k in cats if values[a][k] and values[b][k]]
        parts += [abs(values[a][k] - values[b][k]) / span[k] for k in nums]
        return float(np.mean(parts))
    return {a: {b: dist(a, b) for b in values if b != a} for a in values}


def typology_distance():
    with open(RESULTS / "step1" / "typology_features.csv", encoding="utf-8") as f:
        table = {r["lang"]: r for r in csv.DictReader(f)}
    cats, nums = TYPOLOGY
    values = {l: {**{k: table[l][k] or FILLED.get((l, k)) for k in cats}, **{k: float(table[l][k]) for k in nums}}
              for l in L}
    return gower(values, cats, nums)


def covariate_distance(task):
    with open(RESULTS / "step1" / "typology_features.csv", encoding="utf-8") as f:
        pieces = {r["lang"]: float(r["pieces_per_word"]) for r in csv.DictReader(f)}
    with open(RESULTS / "step1" / "language_stats.csv", encoding="utf-8") as f:
        size = {r["lang"]: float(r[f"{task}_train"]) for r in csv.DictReader(f)}
    return gower({l: {"exposure": EXPOSURE[l], "size": size[l], "pieces": pieces[l]} for l in L}, (),
                 ("exposure", "size", "pieces"))


def nearest(dist, lang, k):
    return sorted(dist[lang], key=lambda b: (dist[lang][b], b))[:k]


# ---------------------------------------------------------------- scores

def options(part):
    return {"source": L, "placement": PLACEMENTS, "pooled": [*L, POOLED]}[part]


def score_table(part, rows, seeds):
    """{(option, src, tgt, seed): score x 100}, transfer pairs only. The option is the source, or the placement tag."""
    out = {}
    for r in rows:
        src, mixed = r["src"], set(r["src"].split("+"))
        if part == "pooled" and len(mixed) > 1:
            if r["tgt"] in mixed:
                continue  # one of its training languages: not transfer
            if mixed != set(L) - {r["tgt"]}:
                sys.exit(f"{r['run_id']}: a pooled model must be trained on the 11 languages other than {r['tgt']}")
            src = POOLED
        if r["seed"] in seeds and src != r["tgt"] and src in (*L, POOLED) and r["tgt"] in L:
            opt = r["tag"] if part == "placement" else src
            key = (opt, src, r["tgt"], r["seed"])
            if key in out:
                sys.exit(f"duplicate score for {key}")
            out[key] = 100 * r["score"]
    return out


def matrix(part, table, seeds, drop=None):
    """targets x options, mean over the seeds. Source: NaN where the option is the target. Placement: the mean over
    the models trained on the other languages. drop leaves a held-out language out, as a target and as a source."""
    opts = options(part)
    m = np.full((len(L), len(opts)), np.nan)
    for i, t in enumerate(L):
        for j, o in enumerate(opts):
            srcs = [s for s in (L if part == "placement" else [o]) if s not in (t, drop)]
            if t != drop and srcs:
                m[i, j] = np.mean([table[o, s, t, k] for s in srcs for k in seeds])
    return m


def overall_ranking(part, m):
    """Options from best to worst by their mean over targets, after subtracting each target's own mean: sources are
    scored on different sets of targets, so raw means are not comparable."""
    rows = [i for i in range(len(L)) if not np.all(np.isnan(m[i]))]
    centred = m[rows] - np.nanmean(m[rows], axis=1, keepdims=True)
    keep = [j for j in range(m.shape[1]) if not np.all(np.isnan(centred[:, j]))]
    return [options(part)[j] for j in sorted(keep, key=lambda j: -np.nanmean(centred[:, j]))]


def best(part, m, target):
    row = m[L.index(target)]
    return options(part)[int(np.nanargmax(row))]


def majority(choices):
    """The most frequent choice, and whether several share the first place. choices are in order of preference."""
    count = Counter(choices)
    top = [c for c in dict.fromkeys(choices) if count[c] == max(count.values())]
    return top[0], len(top) > 1


def choose_task(part, task, table):
    """Every choice and prediction for one task, from dev scores alone."""
    full = matrix(part, table, DEV_SEEDS)
    ranking = overall_ranking(part, full)
    typ, cov = typology_distance(), covariate_distance(task)
    out = {"overall_ranking": ranking, "languages": {}}
    if part != "placement" and task == "ner":
        with open(RESULTS / "step1" / "entity_overlap.csv", encoding="utf-8") as f:
            overlap = {r["target \\ source"]: r for r in csv.DictReader(f)}
    for h in L:
        # the held-out language's dev scores play no part in its own predictions
        m = matrix(part, table, DEV_SEEDS, drop=h)
        pick = {u: best(part, m, u) for u in L if u != h}
        fallback = overall_ranking(part, m)[0]
        fam, tied = majority([pick[u] for u in L if u != h and family(u) == family(h)])
        rules = {"typology": majority([pick[u] for u in nearest(typ, h, 3)])[0],
                 "family": fallback if tied else fam,
                 "overall": fallback,
                 "covariates": majority([pick[u] for u in nearest(cov, h, 3)])[0]}
        if part != "placement":
            rules["nearest_language"] = nearest(typ, h, 1)[0]
            if task == "ner":
                rules["entity_overlap"] = max((s for s in L if s != h), key=lambda s: float(overlap[h][s]))
        out["languages"][h] = {
            "own_best": best(part, full, h), "overall_best": next(o for o in ranking if o != h),
            "neighbours": nearest(typ, h, 3), "predicted": rules,
            "dev": {o: round(float(v), 3) for o, v in zip(options(part), full[L.index(h)]) if not np.isnan(v)}}
    return out


# ---------------------------------------------------------------- commands

def read_all(folders, name):
    return [r for f in folders if (f / name).exists() for r in read(f / name)]


def dev_rows(part, task):
    """Dev scores of seeds 1-3, or None if they are not complete. Placement and pooled runs have one folder per seed,
    so two people can run and push different seeds without touching the same file."""
    if part == "pooled" and not first_stage_passed(task):
        return None  # item 8: pooled sources only for a task that passes the first stage
    folder = RESULTS / {"source": f"s4_dev_{task}", "placement": f"s4_place_dev_{task}_seed*",
                        "pooled": f"s4_pool_dev_{task}_seed*"}[part]
    folders = [folder] if part == "source" else sorted(RESULTS.glob(folder.name))
    runs = [r for r in read_all(folders, "runs.jsonl") if r["seed"] in DEV_SEEDS]
    if not runs:
        return None
    if any(r.get("limit") for r in runs):
        sys.exit(f"{folder}: scored with --limit, a pipeline test")
    bad = [r["run_id"] for r in runs if r["own_dev_ok"] is not True]
    if bad:
        sys.exit(f"{folder}: {len(bad)} models do not repeat their logged dev score, so nothing is used: {bad[:5]}")
    rows = read_all(folders, "results.jsonl")
    if any(r.get("split") != "dev" for r in rows):
        sys.exit(f"{folder}: holds rows that are not dev scores")
    tags = {"source": [UNIFORM[task]], "placement": PLACEMENTS, "pooled": [POOL_TAG[task]]}[part]
    rows = [r for r in rows if r["tag"] in tags]
    need = len(tags) * len(L) * (1 if part == "pooled" else len(L)) * len(DEV_SEEDS)
    have = len({(r["tag"], r["src"], r["tgt"], r["seed"]) for r in rows if r["seed"] in DEV_SEEDS})
    if have != need:
        print(f"{task}: {have} of {need} dev scores, so this task is left out")
        return None
    if part == "pooled":  # the twelfth option, next to the 11 single sources of the first stage
        single = dev_rows("source", task)
        return None if single is None else single + rows
    return rows


def first_stage_passed(task):
    path = RESULTS / "s4_rq2" / "source_test.json"
    if not path.exists():
        sys.exit(f"{path} is missing: run the first stage first")
    return json.loads(path.read_text()).get(task, {}).get("passes", False)


def make_choices(part):
    out = {}
    for task in TASKS:
        rows = dev_rows(part, task)
        if rows is not None:
            out[task] = choose_task(part, task, score_table(part, rows, DEV_SEEDS))
    return out


def choices_file(part):
    return RESULTS / "s4_rq2" / f"{part}_choices.json"


def cmd_choose(a):
    tasks = make_choices(a.part)
    if not tasks:
        sys.exit("no complete dev scores yet")
    path = choices_file(a.part)
    if path.exists() and json.loads(path.read_text())["tasks"] != tasks and not a.replace:
        sys.exit(f"{path} exists and differs from what the dev scores give now. Use --replace, and say why in the "
                 "preregistration")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"part": a.part, "dev_seeds": DEV_SEEDS, "test_seeds": TEST_SEEDS,
                                "rules": "preregistration.md, Section 7 (Gate B) and Section 11, item 8",
                                "tasks": tasks}, indent=1) + "\n", encoding="utf-8")
    for task, c in tasks.items():
        print(f"\n{task}: overall ranking on dev: {' > '.join(c['overall_ranking'])}")
        print(f"  {'':4} {'own best':13} {'overall best':13} predicted: typology, family, overall")
        for h, x in c["languages"].items():
            p = x["predicted"]
            print(f"  {h:4} {x['own_best']:13} {x['overall_best']:13} {p['typology']:13} {p['family']:13} {p['overall']}")
    print(f"\nwrote {path}. Commit it before running: rq2.py test --part {a.part}")


def frozen(path):
    """True if the file is committed and identical to the last commit."""
    run = lambda *c: subprocess.run(["git", "-C", str(REPO), *c], capture_output=True).returncode == 0  # noqa: E731
    return run("ls-files", "--error-unmatch", str(path)) and run("diff", "--quiet", "HEAD", "--", str(path))


def test_rows(part, task, seeds):
    folders = [RESULTS / f"s4_place_{task}_seed{k}" for k in seeds]
    tags = PLACEMENTS
    if part != "placement":
        folders, tags = [RESULTS / f"s3_base_{task}"], [UNIFORM[task]]
    if part == "pooled":
        folders += [RESULTS / f"s4_pool_{task}_seed{k}" for k in seeds]
        tags += [POOL_TAG[task]]
    return [r for r in read_all(folders, "results.jsonl") if r["tag"] in tags and r["seed"] in seeds]


def judge(part, task, chosen, table, limit):
    """Gate B for one task. table holds test scores of seeds 4 and 5."""
    m = matrix(part, table, TEST_SEEDS)
    at = lambda lang, opt: float(m[L.index(lang), options(part).index(opt)])  # noqa: E731
    lang = chosen["languages"]
    adv = {h: at(h, x["own_best"]) - at(h, x["overall_best"]) for h, x in lang.items()}
    rules = {}
    for rule in next(iter(lang.values()))["predicted"]:
        rules[rule] = [at(h, lang[h]["predicted"][rule]) for h in L]
    if part == "pooled":
        rules["pooled_always"] = [at(h, POOLED) for h in L]
    if part != "placement":
        group = lambda h, same: [s for s in L if s != h and (not same or family(s) == family(h))]  # noqa: E731
        rules["mean_same_family"] = [np.mean([at(h, s) for s in group(h, True)]) for h in L]
        rules["mean_all_sources"] = [np.mean([at(h, s) for s in group(h, False)]) for h in L]
    rules["own_best_on_dev"] = [at(h, lang[h]["own_best"]) for h in L]
    mean = {k: float(np.mean(v)) for k, v in rules.items()}
    above = [h for h in L if adv[h] > limit]
    versus, p = {}, []
    for other in ("family", "overall"):
        d = np.array(rules["typology"]) - np.array(rules[other])
        p.append(perm_test(d))
        versus[other] = {"difference": float(d.mean()), "p": p[-1], "won": int((d > 1e-9).sum()),
                         "tied": int((abs(d) <= 1e-9).sum()), "lost": int((d < -1e-9).sum())}
    for other, q in zip(versus, holm(p)):
        versus[other]["p_holm"] = float(q)
    one, two = len(above) >= 3, mean["typology"] > mean["family"] and mean["typology"] > mean["overall"]
    return {"noise_limit": limit, "advantage": adv, "above_limit": above, "condition_1": one, "rule_means": mean,
            "condition_2": two, "passes": one and two, "typology_versus": versus,
            "per_language": {k: dict(zip(L, map(float, v))) for k, v in rules.items()}}


def placement_limit(task):
    """N / sqrt(2) from uniform LoRA on the placement machine: seed spread of a target's mean over its 11 sources."""
    seeds = DEV_SEEDS + TEST_SEEDS
    rows = [r for r in test_rows("placement", task, seeds) if r["tag"] == "place_uniform"]
    t = score_table("placement", rows, seeds)
    per_seed = np.array([[np.mean([t["place_uniform", s, g, k] for s in L if s != g]) for k in seeds] for g in L])
    return float(1.96 * np.sqrt(np.mean(per_seed.var(axis=1, ddof=1))))


def cmd_test(a):
    path = choices_file(a.part)
    if not path.exists() or not frozen(path):
        sys.exit(f"{path} must exist, be committed to Git and be unchanged before any test score is opened")
    chosen = json.loads(path.read_text())["tasks"]
    if make_choices(a.part) != chosen:
        sys.exit(f"{path} is not what the dev scores give now")
    out = {}
    for task, c in chosen.items():
        table = score_table(a.part, test_rows(a.part, task, TEST_SEEDS), TEST_SEEDS)
        pairs = len(L) * (len(L) - 1)
        need = {"source": pairs, "placement": pairs * len(PLACEMENTS), "pooled": pairs + len(L)}[a.part] * len(TEST_SEEDS)
        if len(table) != need:
            print(f"{task}: {len(table)} of {need} test scores: not tested")
            continue
        limit = placement_limit(task) if a.part == "placement" else SOURCE_LIMIT[task]
        r = out[task] = judge(a.part, task, c, table, limit)
        print(f"\n{task}, {a.part}: Gate B {'PASSES' if r['passes'] else 'does not pass'}"
              + {"source": " its first stage (single sources)", "pooled": " its second stage (pooled sources added)",
                 "placement": ""}[a.part])
        print(f"  1. own best minus overall best above {limit:.2f} points in {len(r['above_limit'])} languages "
              f"(needs 3): {'yes' if r['condition_1'] else 'no'}")
        print("     " + ", ".join(f"{h} {v:+.2f}" for h, v in r["advantage"].items()))
        print(f"  2. typology scores higher than family and overall best: {'yes' if r['condition_2'] else 'no'}")
        for k, v in r["rule_means"].items():
            print(f"     {k:18} {v:6.2f}")
        for k, v in r["typology_versus"].items():
            print(f"  typology minus {k}: {v['difference']:+.2f}, won {v['won']}, tied {v['tied']}, lost {v['lost']}, "
                  f"p {v['p']:.4f}, Holm {v['p_holm']:.4f}")
    res = RESULTS / "s4_rq2" / f"{a.part}_test.json"
    res.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(f"\nwrote {res}")


def cmd_pack(a):
    out = Path(a.out).expanduser()
    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} is not empty")
    for task in TASKS:
        keep = {}
        for name in (f"s3_lr_{task}", "s3_seed1_t4", f"s3_base_{task}"):
            for r in read(RESULTS / name / "runs.jsonl"):
                if r["task"] != task or r["tag"] != UNIFORM[task] or r["seed"] not in DEV_SEEDS or r["src"] not in L:
                    continue
                keep[r["src"], r["seed"]] = (name, r)  # s3_seed1_t4 replaces the L4 runs of seed 1 (items 5 and 6)
        if len(keep) != len(L) * len(DEV_SEEDS) or {r["gpu"] for _, r in keep.values()} != {"Tesla T4"}:
            sys.exit(f"{task}: expected 36 models trained on T4s, found {len(keep)}")
        for name, r in keep.values():
            src, dst = RESULTS / name / "adapters" / r["run_id"], out / task / "adapters" / r["run_id"]
            dst.mkdir(parents=True)
            for f in ("adapter_config.json", "adapter_model.safetensors"):
                shutil.copy2(src / f, dst / f)
        rows = [{**r, "from_folder": name} for name, r in keep.values()]
        (out / task / "runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
        print(f"{task}: {len(rows)} models, from {dict(Counter(n for n, _ in keep.values()))}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pack")
    p.add_argument("--out", required=True)
    for name in ("choose", "test"):
        p = sub.add_parser(name)
        p.add_argument("--part", required=True, choices=["source", "placement", "pooled"])
        if name == "choose":
            p.add_argument("--replace", action="store_true", help="overwrite a different choices file")
    a = ap.parse_args()
    {"pack": cmd_pack, "choose": cmd_choose, "test": cmd_test}[a.cmd](a)


if __name__ == "__main__":
    main()
