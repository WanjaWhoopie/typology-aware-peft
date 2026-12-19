#!/usr/bin/env python3
"""Step 1 typology features and the Gate 0 check.

Database features come from Grambank and WALS (CLDF tables at fixed commits, checked against
bellah/data_manifest.json like the datasets). Orthography is coded by hand from the sources listed in ORTHOGRAPHY;
where no source was found the value is "pending" and only the corpus measures speak. Corpus measures come from
bellah/results/step1/language_stats.csv (bellah/src/language_stats.py).

Gate 0 (design, Section 7): no feature may be perfectly tied to family (Narrow Bantu vs. not) in the sample.
  categorical feature: tied if no value occurs in both groups (languages without a value are left out and counted)
  continuous feature:  tied if the two groups' ranges do not overlap

    python bellah/src/typology_features.py --build_manifest          # once, to add the database files
    python bellah/src/typology_features.py --sample zul xho sna nya tsn kin lug swa yor hau
"""
import argparse
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import masakhane_data as D  # noqa: E402

GRAMBANK = ("https://raw.githubusercontent.com/grambank/grambank/37f73da55cf8b426c82383f46a972bc59ce6cf76/cldf/"
            "{f}.csv")  # 2026-04-13
WALS = "https://raw.githubusercontent.com/cldf-datasets/wals/81298aa26d01fdc11b769bcc7fa87ad9e43d7ccd/cldf/{f}.csv"
# dataset code -> (Glottocode, WALS language ID)
LANG_IDS = {"bam": ("bamb1269", "bam"), "bbj": (None, None), "ewe": ("ewee1241", "ewe"), "fon": ("fonn1241", "fon"),
            "hau": ("haus1257", "hau"), "ibo": ("nucl1417", "igb"), "kin": ("kiny1244", "kin"),
            "lug": ("gand1255", "lda"), "luo": ("luok1236", "luo"), "mos": ("moss1236", "moo"),
            "nya": ("nyan1308", "cic"), "pcm": ("nige1257", "npi"), "sna": ("shon1251", "shn"),
            "swa": ("swah1253", "swa"), "tsn": ("tswa1253", "tsw"), "twi": ("akan1250", "akn"),
            "wol": ("nucl1347", "wlf"), "xho": ("xhos1239", "xho"), "yor": ("yoru1245", "yor"),
            "zul": ("zulu1248", "zul")}
# Orthographic attachment of verb prefixes (subject, tense, object markers), from written sources only.
SOURCES = {
    "MP26": "Marais & Pretorius (2026), Word segmentation for UD: a comparison of isiZulu and Sepedi, UDW 2026",
    "P09": "Pretorius, Berg, Pretorius & Viljoen (2009), Setswana tokenisation and computational verb morphology: "
           "facing the challenge of a disjunctive orthography, AfLaT 2009",
    "K16": "Keet (2016), An assessment of orthographic similarity measures for several African languages, "
           "arXiv:1608.03065 (UDHR word lengths: isiZulu, isiXhosa, isiNdebele, Shona, Runyankore cluster together)",
}
ORTHOGRAPHY = {"zul": ("attached", "MP26; K16"), "xho": ("attached", "K16"), "sna": ("attached", "K16"),
               "tsn": ("separate", "P09; MP26")}
# Narrow Bantu per WALS genus "Bantu"; Ghomala' (Grassfields) and the others are not Narrow Bantu
PREFIX_MAP = {"Strong prefixing": "prefixing", "Weakly prefixing": "prefixing", "Equal prefixing and suffixing":
              "balanced", "Weakly suffixing": "suffixing", "Strongly suffixing": "suffixing",
              "Little affixation": "little affixation"}
GB_PREFIX = ["GB079", "GB090", "GB092", "GB094", "GB430", "GB431"]
GB_SUFFIX = ["GB080", "GB089", "GB091", "GB093", "GB432", "GB433"]
GB_ASSIGN = ["GB052", "GB053", "GB054", "GB192", "GB321"]  # class assignment by shape, animacy, plant, phonology, arbitrary
GB_AGREE = ["GB170", "GB171", "GB198"]  # adjective, demonstrative, numeral agree in class


def read(fetcher, url, rel):
    return list(csv.DictReader(open(fetcher.get(url, rel), encoding="utf-8")))


def features(fetcher):
    wv = read(fetcher, WALS.format(f="values"), "typology/wals_values.csv")
    wc = {r["ID"]: r["Name"] for r in read(fetcher, WALS.format(f="codes"), "typology/wals_codes.csv")}
    wl = {r["ID"]: r for r in read(fetcher, WALS.format(f="languages"), "typology/wals_languages.csv")}
    gv = read(fetcher, GRAMBANK.format(f="values"), "typology/grambank_values.csv")
    wals = {(r["Language_ID"], r["Parameter_ID"]): wc.get(r["Code_ID"], r["Value"]) for r in wv}
    gb = {(r["Language_ID"], r["Parameter_ID"]): r["Value"] for r in gv}
    gb_langs = {r["Language_ID"] for r in gv}
    out = {}
    for lang, (glotto, wid) in LANG_IDS.items():
        w = lambda f: wals.get((wid, f), "")  # noqa: E731
        g = lambda f: gb.get((glotto, f), "")  # noqa: E731
        pre = [g(f) for f in GB_PREFIX]
        suf = [g(f) for f in GB_SUFFIX]
        npre, nsuf = pre.count("1"), suf.count("1")
        share = npre / (npre + nsuf) if npre + nsuf else None
        # prefixing: WALS 26A, else Grambank prefix share (>0.6 prefixing, <0.4 suffixing, else balanced)
        if w("26A"):
            prefixing, pre_src = PREFIX_MAP[w("26A")], "WALS 26A"
        elif share is not None:
            prefixing = "prefixing" if share > 0.6 else "suffixing" if share < 0.4 else "balanced"
            pre_src = "Grambank"
        else:
            prefixing, pre_src = "", ""
        # gender / noun class: WALS 31A, else Grambank: GB051 sex-based; an assignment feature and an agreement
        # feature both 1 -> noun classes; only one of the two -> partial; all coded 0 -> none
        if w("31A"):
            gender = {"Non-sex-based": "noun classes", "Sex-based": "sex-based", "No gender": "none"}[w("31A")]
            gen_src = "WALS 31A"
        elif glotto in gb_langs and any(g(f) for f in ["GB051"] + GB_ASSIGN + GB_AGREE):
            assign, agree = "1" in [g(f) for f in GB_ASSIGN], "1" in [g(f) for f in GB_AGREE]
            gender = ("sex-based" if g("GB051") == "1" else "noun classes" if assign and agree
                      else "partial" if assign or agree else "none")
            gen_src = "Grambank"
        else:
            gender, gen_src = "", ""
        o = ORTHOGRAPHY.get(lang, ("pending", ""))
        out[lang] = {"lang": lang, "glottocode": glotto or "", "wals_family": wl.get(wid, {}).get("Family", ""),
                     "wals_genus": wl.get(wid, {}).get("Genus", ""), "narrow_bantu": lang in D.BANTU,
                     "orthography": o[0], "orthography_source": o[1],
                     "prefixing": prefixing, "prefixing_source": pre_src, "wals_26A": w("26A"),
                     "grambank_prefix_share": "" if share is None else round(share, 2),
                     "grambank_affix_coded": sum(x != "" for x in pre + suf),
                     "gender": gender, "gender_source": gen_src, "wals_30A": w("30A"), "wals_13A_tone": w("13A"),
                     "in_grambank": glotto in gb_langs}
    return out


def gate0(rows, sample, cats, conts):
    lines, passed = [], True
    for f in cats + conts:
        have = [l for l in sample if rows[l].get(f) not in ("", "pending", None)]
        b = [rows[l][f] for l in have if rows[l]["narrow_bantu"]]
        n = [rows[l][f] for l in have if not rows[l]["narrow_bantu"]]
        if f in cats:
            shared = set(b) & set(n)
            tied = not shared
            detail = f"Bantu {sorted(set(b))}; other {sorted(set(n))}"
        else:
            b, n = [float(x) for x in b], [float(x) for x in n]
            tied = bool(b and n) and (min(b) > max(n) or max(b) < min(n))
            detail = f"Bantu {min(b):.3f}-{max(b):.3f}; other {min(n):.3f}-{max(n):.3f}" if b and n else "too few"
        missing = [l for l in sample if l not in have]
        passed &= not tied
        lines.append(f"{'TIED' if tied else 'ok  '}  {f:<22} {detail}" + (f"  (no value: {' '.join(missing)})" if missing else ""))
    return passed, lines


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", default=str(REPO / "data" / "raw"))
    ap.add_argument("--stats", default=str(REPO / "bellah" / "results" / "step1" / "language_stats.csv"))
    ap.add_argument("--out", default=str(REPO / "bellah" / "results" / "step1"))
    ap.add_argument("--sample", nargs="+", default=D.CORE, choices=D.LANGS)
    ap.add_argument("--build_manifest", action="store_true")
    args = ap.parse_args()
    fetcher = D.Fetcher(args.raw, record=args.build_manifest)
    rows = features(fetcher)
    if args.build_manifest:
        fetcher.save()
    stats = {r["lang"]: r for r in csv.DictReader(open(args.stats, encoding="utf-8"))}
    keep = ["ttr_20k", "verb_chars", "short_word_share", "short_function_share", "chars_per_word",
            "pieces_per_word", "prefixed_name_share"]
    for l in rows:
        rows[l].update({k: stats[l][k] for k in keep})
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "typology_features.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(next(iter(rows.values()))))
        w.writeheader()
        w.writerows(rows[l] for l in D.LANGS)
    (out / "sources.json").write_text(json.dumps({"orthography": SOURCES, "grambank": GRAMBANK.format(f="*"),
                                                  "wals": WALS.format(f="*")}, indent=1) + "\n")
    ok, lines = gate0(rows, args.sample, ["orthography", "prefixing", "gender"],
                      ["verb_chars", "short_function_share", "ttr_20k", "prefixed_name_share"])
    print(f"Gate 0 for sample {' '.join(args.sample)}: {'PASS' if ok else 'FAIL'}")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
