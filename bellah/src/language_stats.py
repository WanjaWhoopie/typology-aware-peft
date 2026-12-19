#!/usr/bin/env python3
"""Step 1 data-side measures for every MasakhaNER 2.0 / MasakhaPOS language (CPU only, no model weights).

Per language (from the NER training text unless noted):
  dataset sizes (NER and POS sentences per split, NER entity mentions)
  chars_per_word, short_word_share (words of 1-2 letters; high when prefixes and particles are written apart),
  ttr_20k (types per token in the first 20,000 tokens: a rough measure of how many word forms a language makes),
  pieces_per_word under the AfroXLMR tokenizer (a model-side covariate),
  prefixed_name_share (entity-initial words written lowercase-prefix + capital, as isiZulu uKaunda or eGoli)
  from MasakhaPOS (all splits): verb_chars (mean length of VERB tokens; long when subject, tense and object prefixes
  are written attached) and short_function_share (tokens of 1-3 letters tagged AUX, PRON or PART, among all
  non-punctuation tokens; high when such markers are written as separate words)
Pairwise: entity overlap, the share of a target's NER test mentions (type and lowercased string) that occur in a
source's NER training data.

    python bellah/src/language_stats.py --out bellah/results/step1
"""
import argparse
import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import masakhane_data as D  # noqa: E402

from token_baseline import spans  # noqa: E402  (src/, reused unchanged: IOB2 tags -> entity spans)

PREFIXED = re.compile(r"^[a-z]{1,4}-?[A-Z]")
WORD = re.compile(r"\w", re.UNICODE)


def mentions(sents):
    out = []
    for words, tags in sents:
        for typ, a, b in spans(tags):
            out.append((typ, " ".join(words[a:b]).lower(), words[a]))
    return out


def text_stats(sents, tok):
    words = [w for ws, _ in sents for w in ws if WORD.search(w)]  # skip punctuation-only tokens
    sample = words[:20000]
    pieces = [len(tok.tokenize(w)) for w in words[:20000]]
    return {"words": len(words), "chars_per_word": sum(map(len, words)) / len(words),
            "short_word_share": sum(len(w) <= 2 for w in words) / len(words),
            "ttr_20k": len(set(w.lower() for w in sample)) / len(sample),
            "pieces_per_word": sum(pieces) / len(pieces)}


def pos_stats(pos):
    toks = [(w, t) for s in D.SPLITS for ws, ts in pos[s] for w, t in zip(ws, ts) if t not in ("PUNCT", "SYM", "X", "_")]
    verbs = [w for w, t in toks if t == "VERB"]
    return {"verb_chars": sum(map(len, verbs)) / len(verbs),
            "short_function_share": sum(len(w) <= 3 and t in ("AUX", "PRON", "PART") for w, t in toks) / len(toks)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--langs", nargs="+", default=D.LANGS, choices=D.LANGS)
    ap.add_argument("--raw", default=str(HERE.parents[1] / "data" / "raw"))
    ap.add_argument("--model", default="Davlan/afro-xlmr-large-76L")
    ap.add_argument("--revision", default="14a5ee38911f7f9992cf7a1c5fcd1588d9d14319")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(args.model, revision=args.revision)
    fetcher = D.Fetcher(args.raw)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    rows, train_ents, test_ents = [], {}, {}
    for lang in args.langs:
        ner, pos = D.load_ner(lang, fetcher), D.load_pos(lang, fetcher)
        tr, te = mentions(ner["train"]), mentions(ner["test"])
        train_ents[lang] = {(t, s) for t, s, _ in tr}
        test_ents[lang] = [(t, s) for t, s, _ in te]
        first = [f for _, _, f in tr]
        rows.append({"lang": lang, "bantu_candidate": lang in D.BANTU,
                     **{f"ner_{s}": len(ner[s]) for s in D.SPLITS}, **{f"pos_{s}": len(pos[s]) for s in D.SPLITS},
                     "ner_train_mentions": len(tr),
                     **{k: round(v, 4) if isinstance(v, float) else v for k, v in text_stats(ner["train"], tok).items()},
                     **{k: round(v, 4) for k, v in pos_stats(pos).items()},
                     "prefixed_name_share": round(sum(bool(PREFIXED.match(w)) for w in first) / len(first), 4),
                     "prefixed_name_examples": " ".join(sorted({w for w in first if PREFIXED.match(w)})[:6])})
        print(rows[-1], flush=True)
    with open(out / "language_stats.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(out / "entity_overlap.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["target \\ source"] + args.langs)
        for t in args.langs:
            n = len(test_ents[t])
            w.writerow([t] + [f"{sum(m in train_ents[s] for m in test_ents[t]) / n:.4f}" for s in args.langs])
    print(f"wrote {out / 'language_stats.csv'} and {out / 'entity_overlap.csv'}")


if __name__ == "__main__":
    main()
