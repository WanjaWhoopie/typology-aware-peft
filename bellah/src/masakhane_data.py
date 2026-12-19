"""Data for the start-over design: MasakhaNER 2.0 (NER) and MasakhaPOS (POS), pinned and checksummed.

Both datasets cover the same 20 languages (checked 17 Dec 2026). Every file is fetched from a fixed commit or
revision, never from a moving branch, and its SHA-256 is checked against bellah/data_manifest.json. A file that
changed upstream or on disk stops the run instead of silently changing the data.

Labels use one fixed list per task (all languages), so label ids are the same in every run and an adapter trained
on one language can be continued on another (few-shot transfer).

Only what is new lives here. The CoNLL reader is reused from src/token_baseline.py, and raw files go to the same
data/raw/ layout that script uses.
"""
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))
from token_baseline import read_conll  # noqa: E402  (reused unchanged)

LANGS = ["bam", "bbj", "ewe", "fon", "hau", "ibo", "kin", "lug", "luo", "mos",
         "nya", "pcm", "sna", "swa", "tsn", "twi", "wol", "xho", "yor", "zul"]
# Candidate sample from the design (Step 1 fixes the final list): 8 Bantu languages plus Yoruba and Hausa.
CORE = ["zul", "xho", "sna", "nya", "tsn", "kin", "lug", "swa", "yor", "hau"]
BANTU = {"zul", "xho", "sna", "nya", "tsn", "kin", "lug", "swa"}
SAMPLE = CORE + ["wol", "twi"]  # the agreed 12-language sample (preregistration.md, Section 2)
SPLITS = ("train", "validation", "test")

NER_COMMIT = "ba5843cd08aa491d5f96a5e809e71eb9ec461391"     # masakhane-io/masakhane-ner, main on 2025-10-15
POS_REVISION = "78183f7e6d8d1afb52a193996738df9111ba4789"   # masakhane/masakhapos on Hugging Face, 2026-10-03
NER_URL = ("https://raw.githubusercontent.com/masakhane-io/masakhane-ner/" + NER_COMMIT +
           "/MasakhaNER2.0/data/{lang}/{file}")
POS_URL = ("https://huggingface.co/datasets/masakhane/masakhapos/resolve/" + POS_REVISION +
           "/{lang}/{split}-00000-of-00001.parquet")
NER_FILES = {"train": "train.txt", "validation": "dev.txt", "test": "test.txt"}

NER_LABELS = ["O", "B-PER", "I-PER", "B-ORG", "I-ORG", "B-LOC", "I-LOC", "B-DATE", "I-DATE"]
# MasakhaPOS's own label order (from the parquet metadata), kept so stored ids match the dataset.
POS_LABELS = ["NOUN", "PUNCT", "ADP", "NUM", "SYM", "SCONJ", "ADJ", "PART", "DET", "CCONJ", "PROPN", "PRON",
              "X", "_", "ADV", "INTJ", "VERB", "AUX"]
MANIFEST = Path(__file__).resolve().parent.parent / "data_manifest.json"


def labels_for(task):
    return NER_LABELS if task == "ner" else POS_LABELS


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class Fetcher:
    """Downloads into raw/ once, then checks every file against the manifest (key: path relative to raw/).
    record=True adds missing entries (used once, to build the manifest); otherwise a file with no entry is an error."""

    def __init__(self, raw, manifest=MANIFEST, record=False):
        self.raw, self.manifest_path, self.record = Path(raw), Path(manifest), record
        self.manifest = json.loads(self.manifest_path.read_text()) if self.manifest_path.exists() else {}
        self.used = {}

    def get(self, url, rel):
        path = self.raw / rel
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(path.suffix + ".part")
            tmp.write_bytes(urllib.request.urlopen(url, timeout=120).read())
            tmp.rename(path)
        digest = sha256(path)
        entry = self.manifest.get(rel)
        if entry is None:
            if not self.record:
                raise RuntimeError(f"{rel} is not in {self.manifest_path}. Build the manifest first "
                                   "(python bellah/src/masakhane_data.py --build_manifest).")
            self.manifest[rel] = {"url": url, "sha256": digest, "bytes": path.stat().st_size}
        elif entry["sha256"] != digest:
            raise RuntimeError(f"{rel}: checksum {digest[:12]} does not match the manifest "
                               f"({entry['sha256'][:12]}). Delete the file to re-download, or investigate.")
        self.used[rel] = digest
        return path

    def save(self):
        self.manifest_path.write_text(json.dumps(dict(sorted(self.manifest.items())), indent=1) + "\n")

    def digest(self):
        """One hash over every file this run used, for the run log."""
        return hashlib.sha256(json.dumps(sorted(self.used.items())).encode()).hexdigest()


def load_ner(lang, fetcher):
    out = {}
    for split, f in NER_FILES.items():
        # same layout as src/token_baseline.py, so files it already downloaded are reused (if their checksums match)
        path = fetcher.get(NER_URL.format(lang=lang, file=f), f"masakhaner/{lang}/{f}")
        out[split] = read_conll(path.read_text(encoding="utf-8"))
    return out


def load_pos(lang, fetcher):
    import pyarrow.parquet as pq
    out = {}
    for split in SPLITS:
        path = fetcher.get(POS_URL.format(lang=lang, split=split), f"masakhapos/{lang}/{split}.parquet")
        table = pq.read_table(path)
        names = json.loads(table.schema.metadata[b"huggingface"])["info"]["features"]["upos"]["feature"]["names"]
        if names != POS_LABELS:
            raise RuntimeError(f"MasakhaPOS {lang}/{split}: label list differs from POS_LABELS")
        out[split] = [(r["tokens"], [names[i] for i in r["upos"]]) for r in table.to_pylist()]
    return out


def subsample(sents, n, lang, subset, stream):
    """A fixed random subset of n sentences (original order kept). The subset depends on the language, the subset
    number and the stream (0 = train, 1 = dev), never on the training seed, so every method and seed sees the
    same sentences for a given subset."""
    if n is None or n >= len(sents):
        return sents
    rng = np.random.default_rng([LANGS.index(lang), subset, stream])
    return [sents[i] for i in sorted(rng.permutation(len(sents))[:n])]


def encode(sents, tok, l2i, max_len):
    """Label the first subword of each word; other subwords get -100 (ignored in the loss).
    word_ids are kept so every subword's prediction can be mapped back to its word (Step 7 readouts)."""
    out = []
    for words, tags in sents:
        enc = tok(words, is_split_into_words=True, truncation=True, max_length=max_len)
        wids = enc.word_ids()
        labels, prev = [], None
        for w in wids:
            labels.append(-100 if w is None or w == prev else l2i[tags[w]])
            prev = w
        out.append({"input_ids": enc["input_ids"], "attention_mask": enc["attention_mask"], "labels": labels,
                    "word_ids": [-1 if w is None else w for w in wids], "tags": tags})
    return out


def load_task(task, langs, tok, max_len, fetcher, train_size=None, subset=1, dev_size=None, limit=None):
    """Encoded train/validation/test per language. train_size and dev_size draw fixed subsets (see subsample).
    limit (smoke tests only) caps every split."""
    loader = load_ner if task == "ner" else load_pos
    labels = labels_for(task)
    l2i = {c: i for i, c in enumerate(labels)}
    data = {}
    for lang in langs:
        raw = loader(lang, fetcher)
        unknown = {t for s in SPLITS for _, tags in raw[s] for t in tags} - set(labels)
        if unknown:
            raise RuntimeError(f"{task} {lang}: tags outside the fixed label list: {sorted(unknown)}")
        data[lang] = {}
        for split in SPLITS:
            sents = raw[split]
            if limit:
                sents = sents[:limit]
            elif split == "train":
                sents = subsample(sents, train_size, lang, subset, 0)
            elif split == "validation":
                sents = subsample(sents, dev_size, lang, subset, 1)
            data[lang][split] = encode(sents, tok, l2i, max_len)
    return data, labels


def main():
    import argparse
    ap = argparse.ArgumentParser(description="Download both datasets at the pinned versions and build or check "
                                             "the checksum manifest. Needs no GPU and no model.")
    ap.add_argument("--raw", default=str(REPO / "data" / "raw"))
    ap.add_argument("--langs", nargs="+", default=LANGS, choices=LANGS)
    ap.add_argument("--build_manifest", action="store_true", help="add missing entries to data_manifest.json")
    args = ap.parse_args()
    fetcher = Fetcher(args.raw, record=args.build_manifest)
    for lang in args.langs:
        ner, pos = load_ner(lang, fetcher), load_pos(lang, fetcher)
        bad = {t for s in SPLITS for _, tags in ner[s] for t in tags} - set(NER_LABELS)
        print(f"{lang}: NER " + " ".join(f"{s} {len(ner[s])}" for s in SPLITS) +
              " | POS " + " ".join(f"{s} {len(pos[s])}" for s in SPLITS) + (f" | unknown NER tags {bad}" if bad else ""))
    if args.build_manifest:
        fetcher.save()
        print(f"wrote {fetcher.manifest_path} ({len(fetcher.manifest)} files)")


if __name__ == "__main__":
    main()
