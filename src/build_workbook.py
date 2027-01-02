#!/usr/bin/env python3
"""Build results/results.xlsx: every number in the project in one workbook, one tab per topic.

    python src/build_workbook.py

Rebuild after any new run; the workbook is generated, so never edit it by hand. Hand-curated content
(tokenizer availability, literature numbers) lives in the lists below. The .md files stay as interpretation.
Tabs: README, Tokenizer availability, Tokenizer stats, SIB-200, NER, POS, Tokenization variants,
Converged and follow-ups, Luganda diagnostics, Literature, Runs, and the step-3 tabs (S3 ...) from bellah/results.
"""
import csv
import json
from collections import defaultdict
from datetime import date
from pathlib import Path

import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from sib200_report import BANTU, ORDER, read
from token_report import boot

R = Path("results")
FONT, BOLD, TITLE = Font(name="Arial", size=10), Font(name="Arial", size=10, bold=True), Font(name="Arial", size=12, bold=True)
HEAD = PatternFill("solid", start_color="D9E1F2")

# --- hand-curated: which languages each tokenizer was trained for -------------------------------------------
AVAILABILITY = [  # tokenizer, repo, algorithm, vocab, trained for, amh, hau, kin, lug, swa, zul, source, checked
    ["AfroXLMR-76L (our model)", "Davlan/afro-xlmr-large-76L", "SentencePiece Unigram", 250002,
     "XLM-R's 100 languages (CC100). Vocabulary identical to XLM-R: the model was further trained on 76 languages "
     "incl. all six, but the tokenizer was not changed", "yes", "yes", "no", "no", "yes", "no",
     "tokenizer_config + vocabulary compared with FacebookAI/xlm-roberta-large; XLM-R language list from memory",
     "2026-11-09"],
    ["Serengeti", "UBC-NLP/serengeti", "SentencePiece (XLM-R format)", 250004,
     "517 African languages; own vocabulary (59k of 250k pieces shared with XLM-R)",
     "yes", "yes", "yes", "yes", "yes", "yes", "model card (tags am ha lg sw zu; Kinyarwanda in card text)", "2026-11-09"],
    ["AfriBERTa", "castorini/afriberta_large", "SentencePiece Unigram", 70005,
     "11 African languages: Oromo, Amharic, Gahuza (Kinyarwanda + Kirundi), Hausa, Igbo, Pidgin, Somali, Swahili, "
     "Tigrinya, Yoruba", "yes", "yes", "yes (Gahuza)", "no", "yes", "no", "model card", "2026-11-09"],
    ["BantuBERTa", "dsfsi/BantuBERTa", "byte-level BPE", 70000, "15 Bantu languages (+ Oromo)",
     "no", "no", "yes", "yes", "yes", "yes", "model card (tags sw rw zu lg); Parvess 2023", "2026-11-09"],
    ["mBERT", "google-bert/bert-base-multilingual-cased", "WordPiece", 119547, "104 Wikipedia languages",
     "no (95% unknown tokens)", "no", "no", "no", "yes", "no",
     "Wikipedia language list from memory; Amharic confirmed by unknown-token rate", "2026-11-09"],
    ["mT5", "google/mt5-base", "SentencePiece Unigram", 250100, "101 mC4 languages",
     "yes", "yes", "no?", "no", "yes", "yes", "mC4 language list from memory: verify", ""],
    ["InkubaLM", "lelapa/InkubaLM-0.4B", "not loaded (gated)", None,
     "Swahili, isiZulu, Hausa, Yoruba, Igbo + English, French (from memory)",
     "no?", "yes?", "no?", "no?", "yes?", "yes?", "from memory; accept terms on Hugging Face to measure", ""],
    ["Llama-3.1", "meta-llama/Llama-3.1-8B", "byte-level BPE", 128256, "general multilingual",
     "", "", "", "", "", "", "gated: accept terms on Hugging Face to measure", ""],
    ["Gemma-2", "google/gemma-2-2b", "SentencePiece BPE", 256000, "general multilingual",
     "", "", "", "", "", "", "gated: accept terms on Hugging Face to measure", ""],
    ["KinyaBERT", "anzeyimana/kinyabert-acl2022", "morphological analyser + BPE", None,
     "Kinyarwanda only (morpheme-aware)", "no", "no", "yes", "no", "no", "no",
     "Nzeyimana & Rubungo 2022; analyser availability not checked", ""],
]

# --- hand-curated: numbers reported in papers (state of the art) -------------------------------------------
# paper, year, language, tokenizer, algorithm, vocab, model / classifier, task, dataset, metric, score,
# intrinsic metrics reported, comparable to ours, where in paper, checked
P23 = ("Parvess 2023 (BantuBERTa)", 2023)
P24 = ("Ndomba & Jeong 2024", 2024)
P25 = ("Ndomba, Mswahili & Jeong 2025", 2025)
LIT = [
    [*P23, "swa", "BantuBERTa", "BPE", 70000, "BantuBERTa (fine-tuned)", "NER", "MasakhaNER", "F1", 85.0, "none", "partly (same task, older data, single run)", "results table", "AI-drafted"],
    [*P23, "kin", "BantuBERTa", "BPE", 70000, "BantuBERTa (fine-tuned)", "NER", "MasakhaNER", "F1", 69.4, "none", "partly", "results table", "AI-drafted"],
    [*P23, "lug", "BantuBERTa", "BPE", 70000, "BantuBERTa (fine-tuned)", "NER", "MasakhaNER", "F1", 73.0, "none", "partly", "results table", "AI-drafted"],
    [*P23, "swa", "XLM-R", "SentencePiece Unigram", 250002, "XLM-R base (fine-tuned)", "NER", "MasakhaNER", "F1", 87.4, "none", "partly", "results table (copied from other papers)", "AI-drafted"],
    [*P23, "kin", "XLM-R", "SentencePiece Unigram", 250002, "XLM-R base (fine-tuned)", "NER", "MasakhaNER", "F1", 73.9, "none", "partly", "results table (copied from other papers)", "AI-drafted"],
    [*P23, "lug", "XLM-R", "SentencePiece Unigram", 250002, "XLM-R base (fine-tuned)", "NER", "MasakhaNER", "F1", 80.7, "none", "partly", "results table (copied from other papers)", "AI-drafted"],
    [*P23, "swa", "AfriBERTa", "SentencePiece Unigram", 70005, "AfriBERTa (fine-tuned)", "NER", "MasakhaNER", "F1", 88.0, "none", "partly", "results table (copied from other papers)", "AI-drafted"],
    [*P23, "kin", "AfriBERTa", "SentencePiece Unigram", 70005, "AfriBERTa (fine-tuned)", "NER", "MasakhaNER", "F1", 73.2, "none", "partly", "results table (copied from other papers)", "AI-drafted"],
    [*P23, "lug", "AfriBERTa", "SentencePiece Unigram", 70005, "AfriBERTa (fine-tuned)", "NER", "MasakhaNER", "F1", 79.3, "none", "partly", "results table (copied from other papers)", "AI-drafted"],
    [*P23, "zul", "BantuBERTa", "BPE", 70000, "BantuBERTa (fine-tuned)", "news topic", "ANTC", "F1", 79.7, "none", "no (different dataset)", "results table", "AI-drafted"],
    [*P23, "zul", "XLM-R", "SentencePiece Unigram", 250002, "XLM-R + MAFT (fine-tuned)", "news topic", "ANTC", "F1", 79.6, "none", "no", "results table", "AI-drafted"],
    [*P24, "swa", "mBERT", "WordPiece", 119547, "SVM on tokens", "sentiment", "SwahBERT sentiment (7,107 texts)", "accuracy", 83.0, "none", "no (bag of tokens, no neural model)", "results table", "AI-drafted"],
    [*P24, "swa", "English BERT", "WordPiece", 30522, "SVM on tokens", "sentiment", "SwahBERT sentiment", "accuracy", 86.0, "none", "no", "results table", "AI-drafted"],
    [*P24, "swa", "Swahili SentencePiece (theirs)", "SentencePiece", 30000, "SVM on tokens", "sentiment", "SwahBERT sentiment", "accuracy", 67.0, "none", "no", "results table", "AI-drafted"],
    [*P24, "swa", "mBERT", "WordPiece", 119547, "SVM on tokens", "news topic", "Swahili headlines (1,895)", "accuracy", 67.0, "none", "no", "results table", "AI-drafted"],
    [*P24, "swa", "English BERT", "WordPiece", 30522, "SVM on tokens", "news topic", "Swahili headlines", "accuracy", 65.0, "none", "no", "results table", "AI-drafted"],
    [*P24, "swa", "Swahili SentencePiece (theirs)", "SentencePiece", 30000, "SVM on tokens", "news topic", "Swahili headlines", "accuracy", 62.0, "none", "no", "results table", "AI-drafted"],
]
for lang, task, ds, own, best_name, best, eng, xlmr in [
        ("swa", "sentiment", "SwahBERT sentiment", 88.9, "Serengeti", 89.4, 84.5, 88.7),
        ("swa", "news topic", "Mwananchi news", 57.5, "Serengeti", 56.8, 53.4, 54.4),
        ("hau", "sentiment", "NaijaSenti", 72.1, "AfriBERTa", 72.9, 71.9, 71.7),
        ("hau", "news topic", "MasakhaNEWS", 80.9, "Swahili tokenizer", 81.1, 78.9, 80.7),
        ("yor", "sentiment", "NaijaSenti", 65.8, "word-level", 67.3, 63.6, 64.3),
        ("yor", "news topic", "MasakhaNEWS", 82.8, "word-level", 83.9, 76.6, 74.2)]:
    for tok, alg, vocab, score in [(f"{lang} WordPiece (theirs)", "WordPiece", 30000, own), (best_name, "", None, best),
                                   ("English", "WordPiece", None, eng), ("XLM-R", "SentencePiece Unigram", 250002, xlmr)]:
        LIT.append([*P25, lang, tok, alg, vocab, "TF-IDF + SVM/RF/LR (mean of 3)", task, ds, "accuracy", score,
                    "none", "no (bag of tokens, no neural model)", "Tables 3 to 6", "AI-drafted"])
for paper, year, lang, what in [
        ("Goel & Sadat 2025 (IndoNLP)", 2025, "hin", "monolingual Hindi tokenizers for BERT; intrinsic + downstream"),
        ("Dwivedi & Gopalan 2026 (ACL)", 2026, "hin, mar", "fertility, Renyi efficiency, percentile frequency vs QA, POS"),
        ("Pattnayak et al. 2025 (arXiv 2504.16977)", 2025, "Indic (asm, ben, mar, ori, sat, mni, snd)", "BPE vs SentencePiece vs character for zero-shot NER"),
        ("Gren & Kurfali 2026 (EACL SRW)", 2026, "6 languages", "tokenizer transfer (OMP, FVT) on Goldfish models"),
        ("Nzeyimana & Rubungo 2022 (KinyaBERT)", 2022, "kin", "morphology-aware tokenization; NER, GLUE-MT"),
        ("Nakashole 2025 (ACL)", 2025, "10 Bantu", "MoI-MoE, typology-guided adaptation")]:
    LIT.append([paper, year, lang, "", "", None, "", what, "", "", None, "", "", "to extract from the PDF", "not yet"])


def lit_best():
    """Literature cells to bold: the top score (and its tokenizer) within each paper, language and dataset."""
    groups = defaultdict(list)
    for i, x in enumerate(LIT):
        if x[10] is not None:
            groups[(x[0], x[2], x[8])].append(i)
    return {(max(g, key=lambda i: LIT[i][10]), j) for g in groups.values() if len(g) > 1 for j in (3, 10)}


def style_sheet(ws, widths=None):
    for row in ws.iter_rows():
        for c in row:
            if c.font != BOLD and c.font != TITLE:
                c.font = FONT
    for i, col in enumerate(ws.columns, 1):
        w = max((len(str(c.value)) for c in col if c.value is not None), default=8)
        ws.column_dimensions[get_column_letter(i)].width = min(max(w + 2, 8), (widths or {}).get(i, 45))


def best(rows, cols, pick=max):
    """Cells to bold: the best value in each of the given columns, as (row index, column index) pairs."""
    out = set()
    for j in cols:
        vals = [(row[j], i) for i, row in enumerate(rows) if isinstance(row[j], (int, float)) and not np.isnan(row[j])]
        if vals:
            out.add((pick(vals)[1], j))
    return out


def table(ws, r, header, rows, fmts=None, title=None, note=None, bold=()):
    """Write a table at row r; returns the next free row (one blank row after).
    bold: (row index, column index) pairs, both 0-based within the data rows, to show in bold."""
    if title:
        ws.cell(r, 1, title).font = TITLE
        r += 1
    if note:
        ws.cell(r, 1, note).font = Font(name="Arial", size=9, italic=True)
        r += 1
    for j, h in enumerate(header, 1):
        c = ws.cell(r, j, h)
        c.font, c.fill = BOLD, HEAD
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for i, row in enumerate(rows):
        r += 1
        for j, v in enumerate(row, 1):
            if isinstance(v, (np.floating, np.integer)):
                v = v.item()
            if isinstance(v, float) and np.isnan(v):
                v = None
            c = ws.cell(r, j, v)
            if fmts and j - 1 < len(fmts) and fmts[j - 1]:
                c.number_format = fmts[j - 1]
            if (i, j - 1) in bold:
                c.font = BOLD
    return r + 2


def task_sheet(wb, name, task, folder):
    """In-language table, transfer matrices and LoRA vs full for one task. Scores in % (1 decimal)."""
    res, runs = read(folder / "results.jsonl"), read(folder / "runs.jsonl")
    if task == "sib200":  # per-item correct -> [correct, 1] so the same bootstrap works
        for x in res:
            x["score"], x["items"] = x["acc"], [[c, 1] for c in x["correct"]]
        for x in runs:
            x["best_dev"] = x["best_dev_acc"]
    btask = "ner" if task == "ner" else "pos"
    metric = {"sib200": "accuracy", "ner": "entity F1", "pos": "accuracy"}[task]
    ws = wb.create_sheet(name)
    r = table(ws, 1, ["source of these numbers", f"results/{folder.name}/results.jsonl and runs.jsonl"], [
        ["model", res[0]["model"]], ["metric", f"{metric} (%)"], ["seeds", ", ".join(map(str, sorted({x['seed'] for x in res})))],
        ["methods finished", ", ".join(sorted({x["method"] for x in res}))],
        ["runs finished", f"{len(runs)} of 36"]], title=f"{name} baseline")
    langs = [l for l in ORDER if any(x["src"] == l for x in res)]
    methods = sorted({x["method"] for x in res})
    sc, it = {}, {}
    for m in methods:
        sc[m], it[m] = defaultdict(list), defaultdict(list)
        for x in res:
            if x["method"] == m:
                sc[m][(x["src"], x["tgt"])].append(x["score"]); it[m][(x["src"], x["tgt"])].append(x["items"])
    for m in methods:
        rows = []
        for l in langs:
            a = np.array(sc[m][(l, l)]) * 100
            lo, hi = np.percentile(boot(btask, it[m][(l, l)]), [2.5, 97.5]) * 100
            rr = [x for x in runs if x["method"] == m and x["src"] == l]
            rows.append([l, a.mean(), a.std(), lo, hi, np.mean([x["trainable_pct"] for x in rr]),
                         np.mean([x["peak_mem_gb"] for x in rr]), np.mean([x["seconds"] for x in rr]) / 60,
                         np.mean([x["best_epoch"] for x in rr]), len(it[m][(l, l)][0]), len(a)])
        r = table(ws, r, ["lang", f"{metric} % (mean)", "sd over seeds", "95% CI low", "95% CI high", "trainable %",
                          "peak GPU GB", "minutes/run", "best epoch (mean)", "test items", "seeds"], rows,
                  [None, "0.0", "0.0", "0.0", "0.0", "0.00", "0.0", "0.0", "0.0", "0", "0"],
                  title=f"Method: {m}. In-language (train and test on the same language)",
                  note="CI: bootstrap over test items (2,000 resamples, the same for every seed) and over seeds. "
                       "Bold: best and weakest language.",
                  bold={(i, j) for i, _ in best(rows, [1]) | best(rows, [1], min) for j in (0, 1)})
        M = np.array([[np.mean(sc[m][(s, t)]) * 100 if (s, t) in sc[m] else np.nan for t in langs] for s in langs])
        r = table(ws, r, ["source \\ target"] + langs, [[s] + list(M[i]) for i, s in enumerate(langs)],
                  [None] + ["0.0"] * len(langs), title=f"Method: {m}. Zero-shot transfer matrix, {metric} %",
                  note="Rows = training (source) language, columns = test (target) language. Diagonal (bold) = in-language.",
                  bold={(i, i + 1) for i in range(len(langs))})
        Rm = M / np.diag(M)[None, :]
        off = ~np.eye(len(langs), dtype=bool)
        rows = [[s] + list(Rm[i]) + [np.nanmean(Rm[i][off[i]])] for i, s in enumerate(langs)]
        rows.append(["mean as target"] + [np.nanmean(Rm[:, j][off[:, j]]) for j in range(len(langs))] + [None])
        n = len(langs)
        tgt = rows[-1][1:n + 1]
        src = [x[n + 1] for x in rows[:-1]]
        r = table(ws, r, ["source \\ target"] + langs + ["mean as source"], rows, [None] + ["0.00"] * (n + 1),
                  title=f"Method: {m}. Relative transfer (zero-shot / target's in-language score)",
                  note="Bold: best and worst source (last column), easiest and hardest target (last row).",
                  bold={(n, 1 + int(np.nanargmax(tgt))), (n, 1 + int(np.nanargmin(tgt))),
                        (int(np.nanargmax(src)), n + 1), (int(np.nanargmin(src)), n + 1)})
        X = np.where(off, M, np.nan)
        tot = np.nanvar(X)
        col = np.nanvar(np.where(off, np.nanmean(X, 0)[None, :], np.nan))
        row = np.nanvar(np.where(off, np.nanmean(X, 1)[:, None], np.nan))
        bi = [i for i, l in enumerate(langs) if l in BANTU]
        oi = [i for i, l in enumerate(langs) if l not in BANTU]
        r = table(ws, r, ["measure", "value"], [
            ["share of off-diagonal variance explained by the target", col / tot],
            ["share of off-diagonal variance explained by the source", row / tot],
            [f"Bantu -> Bantu, mean {metric} %", np.mean([M[i, j] for i in bi for j in bi if i != j])],
            [f"amh/hau -> Bantu, mean {metric} %", np.mean([M[i, j] for i in oi for j in bi])],
            ["collapsed runs", ", ".join(f"{x['src']} seed {x['seed']}" for x in runs if x["method"] == m and x["collapsed"]) or "none"]],
            [None, None], title=f"Method: {m}. Structure of the transfer matrix",
            bold={(0, 1), (1, 1), (2, 1), (3, 1)})
        for rr in range(r - 6, r - 4):
            ws.cell(rr, 2).number_format = "0%"
        for rr in range(r - 4, r - 2):
            ws.cell(rr, 2).number_format = "0.0"
    if len(methods) == 2:
        a_m, b_m = methods
        rows, diffs = [], []
        for l in langs:
            rows.append([l, (np.mean(sc[b_m][(l, l)]) - np.mean(sc[a_m][(l, l)])) * 100])
            diffs.append(boot(btask, it[b_m][(l, l)], arm=1) - boot(btask, it[a_m][(l, l)]))
        lo, hi = np.percentile(np.mean(diffs, axis=0), [2.5, 97.5]) * 100
        rows.append(["pooled (6 languages, all seeds)", np.mean([x[1] for x in rows])])
        rows.append(["pooled 95% CI low", lo]); rows.append(["pooled 95% CI high", hi])
        r = table(ws, r, ["lang", "difference (points)"], rows, [None, "+0.0;-0.0;0.0"],
                  title=f"{b_m} minus {a_m}, in-language {metric}",
                  note="CI: bootstrap over test items (paired) and seeds. Bold: the pooled answer (a CI that spans 0 = no real difference).",
                  bold={(len(rows) - k, j) for k in (1, 2, 3) for j in (0, 1)})
    else:
        ws.cell(r, 1, "LoRA runs not finished yet: the LoRA tables and LoRA minus full appear here after the rerun.").font = FONT
    style_sheet(ws, {1: 50})
    ws.freeze_panes = "B2"


def variants_sheet(wb):
    """WP1 methods b and c: tokenization variants (Morfessor cuts, Serengeti vocabulary) against plain LoRA."""
    from variants_report import METRIC, VARIANTS, available, compare, token_stats
    ws = wb.create_sheet("Tokenization variants")
    r = table(ws, 1, ["variant", "what changes (model, LoRA settings, seeds and trainable parameters stay the same)"], [
        [VARIANTS["morfessor"], "each Morfessor morpheme is fed as its own word: extra word-start markers"],
        [VARIANTS["morfessor_inner"], "the word stays one word; its subword pieces are forced to stop at Morfessor's cuts"],
        [VARIANTS["serengeti_fvt"], "Serengeti's tokenizer; shared tokens keep AfroXLMR's vectors, new tokens get the mean "
                                    "of their AfroXLMR pieces (Fast Vocabulary Transfer); embeddings frozen"]],
        title="Tokenization variants: does changing how words reach the model help NER and POS?",
        note="Sources: results/<task>_<variant>/ and results/variants_summary.md (src/variants_report.py); "
             "interpretation in results/variants_interpretation.md. Morfessor: corpus weight 0.1, per language, "
             "seen words only (src/morfessor_segment.py).")
    rows = []
    for task in ("ner", "pos"):
        for v in available(task, R):
            point, lo, hi = compare(task, v, R)["pooled"]
            rows.append([task.upper(), VARIANTS[v], point, lo, hi, compare(task, v, R)["zero_shot"][0][3]])
    r = table(ws, r, ["task", "variant", "in-language difference (points)", "95% CI low", "95% CI high",
                      "zero-shot difference (30 cells)"], rows,
              [None, None] + ["+0.0;-0.0;0.0"] * 4,
              title="Pooled answer: variant minus plain LoRA (negative = worse)",
              note="Pooled over 6 languages and 3 seeds; CI: bootstrap over test sentences (paired) and seeds. "
                   "Bold: the best variant per task.",
              bold={(i, j) for i, _ in best(rows[:3], [2]) | {(k + 3, 2) for k, _ in best(rows[3:], [2])}
                    for j in (1, 2)})
    for task in ("ner", "pos"):
        vs = available(task, R)
        cs = {v: compare(task, v, R) for v in vs}
        langs = cs[vs[0]]["langs"]
        rows = [[l, cs[vs[0]]["rows"][i]["lora"]] + [cs[v]["rows"][i]["difference"] for v in vs]
                for i, l in enumerate(langs)]
        hl = {(i, j) for j in range(2, 2 + len(vs)) for i, _ in [max(enumerate(rows), key=lambda x: x[1][j]),
                                                                    min(enumerate(rows), key=lambda x: x[1][j])]}
        r = table(ws, r, ["lang", f"plain LoRA {METRIC[task]} %"] + [VARIANTS[v] for v in vs], rows,
                  [None, "0.0"] + ["+0.0;-0.0;0.0"] * len(vs),
                  title=f"{task.upper()}: each variant minus plain LoRA, in-language, per language (points)",
                  note="Bold: the smallest and largest loss of each variant.", bold=hl)
        for v in vs:
            r = table(ws, r, ["source \\ target"] + langs, [[a] + list(cs[v]["diff"][i]) for i, a in enumerate(langs)],
                      [None] + ["+0.0;-0.0;0.0"] * len(langs),
                      title=f"{task.upper()}, {VARIANTS[v]}: difference per transfer cell (rows = source)",
                      note="Diagonal (bold) = in-language.", bold={(i, i + 1) for i in range(len(langs))})
    tk = token_stats(R)
    rows = [[t["lang"]] + [float(t[k]) for k in ("afroxlmr", "morfessor", "morfessor_inner", "serengeti_fvt",
                                                 "fvt_new_share", "fvt_new_share_entities")] for t in tk]
    r = table(ws, r, ["lang", "AfroXLMR tokens/word", "Morfessor, separate words", "Morfessor, inside words",
                      "Serengeti tokens/word", "Serengeti tokens new to AfroXLMR", "same, NER test entity words"], rows,
              [None, "0.00", "0.00", "0.00", "0.00", "0%", "0%"],
              title="Tokens per word for each variant (NER + POS training words)",
              note="Source: results/variants_tokens.csv. 'New' tokens carry averaged vectors; the NER loss of the "
                   "Serengeti variant follows the entity-word share exactly in rank. Bold: the highest share (amh).",
              bold=best(rows, [5, 6]) | {(int(np.argmax([x[6] for x in rows])), 0)})
    st = list(csv.DictReader(open(R / "morfessor_seg" / "stats.csv", encoding="utf-8")))
    rows = [[s["lang"], int(s["corpus_words"]), int(s["types_split"]), int(s["task_word_types"]),
             float(s["morphs_per_word"])] for s in st]
    table(ws, r, ["lang", "raw corpus words", "task word types split", "task word types", "morphemes/word"], rows,
          [None, "#,##0", "#,##0", "#,##0", "0.00"],
          title="Morfessor segmentation of the NER + POS words",
          note="Source: results/morfessor_seg/stats.csv. Trained on WURA (MADLAD-400 for lug). "
               "Bold: kin, whose corpus is small (1.1M words).",
          bold={(i, j) for i, x in enumerate(rows) if x[0] == "kin" for j in (0, 1)})
    style_sheet(ws, {1: 34, 2: 40})


def gap(folder, skip_collapsed=True):
    """Per-language in-language full and LoRA scores and 12-cell zero-shot means; collapsed runs left out."""
    runs = [json.loads(x) for x in (folder / "runs.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    bad = {(x["method"], x["src"], x["seed"]) for x in runs if x["collapsed"]} if skip_collapsed else set()
    d = defaultdict(list)
    for x in read(folder / "results.jsonl"):
        if (x["method"], x["src"], x["seed"]) not in bad:
            d[(x["method"], x["src"], x["tgt"])].append(x["score"] * 100)
    langs = [l for l in ORDER if ("lora", l, l) in d and ("full", l, l) in d and l in ("kin", "lug", "swa", "zul")]
    full = {l: np.mean(d[("full", l, l)]) for l in langs}
    lora = {l: np.mean(d[("lora", l, l)]) for l in langs}
    zs = {m: np.mean([np.mean(d[(m, a, b)]) for a in langs for b in langs if a != b]) for m in ("full", "lora")}
    return langs, full, lora, zs, bad


def followups_sheet(wb):
    """Converged baselines (kin lug swa zul), low-data runs, isiZulu capital split, masked-LM runs."""
    from variants_report import compare
    ws = wb.create_sheet("Converged and follow-ups")
    chosen = json.loads((R / "sweep" / "chosen.json").read_text())
    r = table(ws, 1, ["setting", "value"], [
        ["languages", "kin, lug, swa, zul (scope from 21 Nov 2026)"],
        ["training", "up to 20 epochs, early stopping after 3 epochs without dev gain (low-data: 40 and 5)"],
        ["LoRA (from the sweep on Swahili dev)", f"NER r={chosen['ner']['lora_r']} {chosen['ner']['lora_targets']}, "
                                                 f"POS r={chosen['pos']['lora_r']} {chosen['pos']['lora_targets']}"],
        ["low-data", "a fixed random subset of the training set (the same for every seed and method)"]],
        title="Converged baselines and follow-up runs",
        note="Sources: results/<task>_conv, _n100, _n1000, _capsplit, _serengeti_mlm, _afroxlmr_mlm and "
             "results/sweep. Interpretation: experiments/2026-11-22-converged-baselines.md, results/mlm_summary.md.")
    for task, metric in (("ner", "entity F1"), ("pos", "accuracy")):
        old = gap(R / task)
        new = gap(R / f"{task}_conv")
        rows = [[l, old[1][l], old[2][l], old[2][l] - old[1][l], new[1][l], new[2][l], new[2][l] - new[1][l]]
                for l in new[0]]
        rows.append(["mean", *(np.mean([x[k] for x in rows]) for k in range(1, 7))])
        r = table(ws, r, ["lang", "first full", "first LoRA r=8", "first gap", "converged full", "converged LoRA",
                          "converged gap"], rows, [None] + ["0.0", "0.0", "+0.0;-0.0;0.0"] * 2,
                  title=f"{task.upper()}: LoRA minus full fine-tuning, first baselines vs converged ({metric} %)",
                  note="First: NER 5 epochs, POS 10 epochs, LoRA r=8 qv (the 4 Bantu languages of the 6 run). "
                       "Converged: see settings above. Bold: the mean gaps.",
                  bold={(len(rows) - 1, 3), (len(rows) - 1, 6)})
    rows = []
    for name, size in (("ner_n100", 100), ("ner_n1000", 1000), ("ner_conv", "all"),
                       ("pos_n100", 100), ("pos_conv", "all")):
        if (R / name / "runs.jsonl").exists():
            langs, full, lora, zs, bad = gap(R / name)
            rows.append([name.split("_")[0].upper(), size, np.mean(list(full.values())), np.mean(list(lora.values())),
                         np.mean([lora[l] - full[l] for l in langs]), zs["lora"] - zs["full"],
                         ", ".join(f"{m} {s} seed {k}" for m, s, k in sorted(bad)) or ""])
    r = table(ws, r, ["task", "training sentences", "full", "LoRA", "LoRA minus full, in-language",
                      "LoRA minus full, zero-shot (12 cells)", "collapsed runs left out"], rows,
              [None, None, "0.0", "0.0", "+0.0;-0.0;0.0", "+0.0;-0.0;0.0"],
              title="Does the LoRA gap follow training-set size? (in-language means over 4 languages)",
              note="Converged settings throughout. Bold: the in-language gap; no clean trend with size.",
              bold={(i, 4) for i in range(len(rows))})
    if (R / "ner_capsplit" / "results.jsonl").exists():
        c = compare("ner", "capsplit", R, base="ner_conv")
        L = c["langs"]
        r = table(ws, r, ["source \\ target"] + L, [[a] + list(c["diff"][i]) for i, a in enumerate(L)],
                  [None] + ["+0.0;-0.0;0.0"] * len(L),
                  title="NER, isiZulu capital split (uKaunda fed as u + Kaunda) minus converged LoRA, per cell",
                  note="Only isiZulu words are split (971 of 3,007 test entity words). The label stays on the first "
                       "piece (the prefix u), so this does not yet test labelling the name. Bold: isiZulu row and column.",
                  bold={(i, j) for i, a in enumerate(L) for j in range(1, len(L) + 1)
                        if a == "zul" or L[j - 1] == "zul"})
    rows = []
    for task in ("ner", "pos"):
        for v, b, label in (("serengeti_mlm", "afroxlmr_mlm", "Serengeti vocabulary + MLM vs AfroXLMR + MLM"),
                            ("afroxlmr_mlm", "conv", "AfroXLMR + MLM vs converged LoRA")):
            if all((R / f"{task}_{x}" / "results.jsonl").exists() for x in (v, b)):
                c = compare(task, v, R, base=f"{task}_{b}")
                rows.append([task.upper(), label, *c["pooled"], c["zero_shot"][0][3]])
    if rows:
        table(ws, r, ["task", "comparison", "in-language difference", "95% CI low", "95% CI high",
                      "zero-shot difference (12 cells)"], rows, [None, None] + ["+0.0;-0.0;0.0"] * 4,
              title="Masked-LM step: vocabulary effect and masked-LM effect (points)",
              note="CI: bootstrap over test sentences (paired) and seeds. Details in results/mlm_summary.md.")
    style_sheet(ws, {1: 34, 2: 40})


# --- step 3 of the start-over design (bellah/): 12 languages, full / LoRA / AdaLoRA ------------------------------
B = Path("bellah/results")
S3_LANGS = ["zul", "xho", "sna", "nya", "kin", "lug", "swa", "tsn", "hau", "twi", "wol", "yor"]
S3_NONBANTU = {"hau", "twi", "wol", "yor"}
S3_TASKS = {"ner": ("NER", "entity F1 %"), "pos": ("POS", "accuracy %")}
S3_CHOSEN = {"ner": {"full": "full_lr2e-05", "lora": "lora_lr3e-04", "adalora": "adalora_lr1e-03"},
             "pos": {"full": "full_lr2e-05", "lora": "lora_lr1e-03", "adalora": "adalora_lr1e-03"}}


def s3_read(folder):
    f = B / folder / "results.jsonl"
    return read(f) if f.exists() else []


def s3_baseline_rows(task):
    """Test rows of the all-data baselines at the chosen rates, seeds 1-5. Seed 1 of NER yor/hau/wol/twi comes from
    the T4 repeats (s3_seed1_t4), not the L4 grid runs (preregistration item 5)."""
    rows = []
    for x in s3_read(f"s3_lr_{task}"):
        if x["tag"] == S3_CHOSEN[task][x["method"]] and not (task == "ner" and x["src"] in S3_NONBANTU):
            rows.append(x)
    rows += s3_read(f"s3_base_{task}")
    if task == "ner":
        rows += s3_read("s3_seed1_t4")
    return rows


def s3_scores(rows, method, src, tgt):
    return {(x["seed"], x["subset"]): x["score"] * 100 for x in rows
            if x["method"] == method and x["src"] == src and x["tgt"] == tgt}


def s3_perm(d, n=20000):
    d = np.asarray(d)
    signs = np.random.default_rng(0).choice([-1, 1], size=(n, len(d)))
    return float((np.abs((signs * d).mean(1)) >= abs(d.mean()) - 1e-12).mean())


def s3_gap_table(rows, langs):
    """Per language: full, LoRA (mean, SD), full minus LoRA over paired runs; plus the pooled line and noise floor."""
    out, gaps, sds = [], [], []
    for L in langs:
        f, lo = s3_scores(rows, "full", L, L), s3_scores(rows, "lora", L, L)
        g = [f[k] - lo[k] for k in f if k in lo]
        gaps += g
        # seed SD per training subset (another 100 sentences is another setting, not a rerun)
        for sub in sorted({k[1] for k in lo}):
            v = [s for k, s in lo.items() if k[1] == sub]
            if len(v) > 1:
                sds.append(np.std(v, ddof=1))
        out.append([L, "non-Bantu" if L in S3_NONBANTU else ("Setswana" if L == "tsn" else "Bantu attached"),
                    np.mean(list(f.values())), np.std(list(f.values()), ddof=1), np.mean(list(lo.values())),
                    np.std(list(lo.values()), ddof=1), np.mean(g), len(g)])
    sigma = float(np.sqrt(np.mean(np.square(sds))))
    return out, gaps, sigma, 1.96 * np.sqrt(2) * sigma


def s3_languages_sheet(wb):
    ws = wb.create_sheet("S3 Languages")
    feats = {x["lang"]: x for x in csv.DictReader(open(B / "step1" / "typology_features.csv", encoding="utf-8"))}
    stats = {x["lang"]: x for x in csv.DictReader(open(B / "step1" / "language_stats.csv", encoding="utf-8"))}
    cols = [("wals_genus", None), ("narrow_bantu", None), ("prefixing", None), ("gender", None), ("orthography", None),
            ("ner_train", "#,##0"), ("ner_test", "#,##0"), ("pos_train", "#,##0"), ("pos_test", "#,##0"),
            ("verb_chars", "0.00"), ("chars_per_word", "0.00"), ("pieces_per_word", "0.00"), ("ttr_20k", "0.000"),
            ("short_function_share", "0.000"), ("prefixed_name_share", "0.000")]

    def val(L, c):
        v = feats.get(L, {}).get(c) or stats.get(L, {}).get(c)
        try:
            return float(v)
        except (TypeError, ValueError):
            return v
    rows = [[L] + [val(L, c) for c, _ in cols] for L in S3_LANGS]
    table(ws, 1, ["lang"] + [c for c, _ in cols], rows, [None] + [f for _, f in cols],
          title="Step 3 sample: the 12 languages, their typology features and data sizes",
          note="Source: bellah/results/step1/typology_features.csv and language_stats.csv (bellah/src/typology_features.py, "
               "language_stats.py). Sentence counts are MasakhaNER 2.0 / MasakhaPOS splits.")
    style_sheet(ws)
    ws.freeze_panes = "B4"


def s3_lr_sheet(wb):
    ws = wb.create_sheet("S3 Learning rates")
    r = 1
    for task, (name, metric) in S3_TASKS.items():
        rows_all = [x for x in s3_read(f"s3_lr_{task}") if x["src"] == x["tgt"]]
        runs = {(x["tag"], x["src"]): x["best_dev"] * 100 for x in read(B / f"s3_lr_{task}" / "runs.jsonl")}
        tags = sorted({x["tag"] for x in rows_all}, key=lambda t: (t.split("_")[0], float(t.split("lr")[1])))
        out = []
        for t in tags:
            dev = [runs.get((t, L)) for L in S3_LANGS]
            test = [x["score"] * 100 for x in rows_all if x["tag"] == t]
            out.append([t.split("_")[0], float(t.split("lr")[1]), "yes" if S3_CHOSEN[task][t.split("_")[0]] == t else "",
                        np.mean([d for d in dev if d is not None])] + dev + [np.mean(test)])
        r = table(ws, r, ["method", "learning rate", "chosen", f"mean dev {metric}"] + S3_LANGS + [f"mean test {metric}"],
                  out, [None, "0.0E+00", None, "0.00"] + ["0.00"] * 13,
                  title=f"{name}: learning-rate grid, seed 1, all training data, in-language",
                  note="Chosen rate = best mean dev score over the 12 languages (rule fixed before the runs). Test is shown "
                       "for reference only; it was not used for choosing. NER yor/hau/wol/twi grid runs are on an L4 (b2c). "
                       "Bold: chosen rates.",
                  bold={(i, j) for i, x in enumerate(out) if x[2] for j in range(len(x))})
    style_sheet(ws)


def s3_baselines_sheet(wb):
    ws = wb.create_sheet("S3 Baselines")
    r = 1
    summary = []
    for task, (name, metric) in S3_TASKS.items():
        rows = s3_baseline_rows(task)
        out, gaps, sigma, N = s3_gap_table(rows, S3_LANGS)
        ada = {x["src"]: x["score"] * 100 for x in rows
               if x["method"] == "adalora" and x["src"] == x["tgt"] and x["seed"] == 1}
        for x in out:
            x.append(ada.get(x[0]))
            l1 = s3_scores(rows, "lora", x[0], x[0]).get((1, 1))
            x.append(ada[x[0]] - l1 if x[0] in ada and l1 is not None else None)
        p = s3_perm(gaps)
        summary.append([name, "all data, in-language", np.mean(gaps), len(gaps), p, sigma, N, "yes" if np.mean(gaps) > N else "no"])
        r = table(ws, r, ["lang", "group", f"full {metric}", "full SD", f"LoRA {metric}", "LoRA SD", "full minus LoRA",
                          "paired runs", "AdaLoRA (seed 1)", "AdaLoRA minus LoRA (seed 1)"], out,
                  [None, None, "0.00", "0.00", "0.00", "0.00", "+0.00;-0.00", "0", "0.00", "+0.00;-0.00"],
                  title=f"{name}: all training data, in-language test, seeds 1-5 at the chosen rates",
                  note=f"Pooled full minus LoRA {np.mean(gaps):+.2f} over {len(gaps)} paired runs (sign-flip p = {p:.4f}); "
                       f"LoRA seed SD {sigma:.2f}, noise floor N = 1.96 x sqrt2 x SD = {N:.2f}. Bold: gaps larger than N. " +
                       ("NER seed 1 of yor/hau/wol/twi = T4 repeats (b2f)." if task == "ner" else ""),
                  bold={(i, 6) for i, x in enumerate(out) if x[6] > N})
        # transfer gap: in-language LoRA minus zero-shot LoRA, per target
        tr = []
        for L in S3_LANGS:
            inl = np.mean(list(s3_scores(rows, "lora", L, L).values()))
            for S in S3_LANGS:
                if S != L:
                    v = s3_scores(rows, "lora", S, L)
                    tr += [inl - s for s in v.values()]
        summary.append([name, "zero-shot transfer (in-language LoRA minus transfer LoRA)", np.mean(tr), len(tr),
                        s3_perm(tr), sigma, N, "yes" if np.mean(tr) > N else "no"])
        n = s3_read(f"s3_n100_{task}")
        if n:
            _, g100, s100, N100 = s3_gap_table(n, S3_LANGS)
            summary.append([name, "100 sentences, in-language", np.mean(g100), len(g100), s3_perm(g100), s100, N100,
                            "yes" if np.mean(g100) > N100 else "no"])
    table(ws, r, ["task", "regime", "room to improve (points)", "paired runs", "sign-flip p (unadjusted)", "LoRA seed SD",
                  "noise floor N", "larger than N"], summary,
          [None, None, "+0.00;-0.00", "0", "0.0000", "0.00", "0.00", None],
          title="Gate A preview: room to improve per task and regime",
          note="Quick check, not the official Gate A: that uses bellah/src/stats.py (hierarchical bootstrap, Holm over the "
               "regimes of one task). Transfer uses the all-data N as a stand-in. Bold: regimes whose gap is larger than N.",
          bold={(i, j) for i, x in enumerate(summary) if x[-1] == "yes" for j in range(len(x))})
    style_sheet(ws, {2: 50})
    ws.freeze_panes = "B4"


def s3_transfer_sheet(wb, task):
    name, metric = S3_TASKS[task]
    ws = wb.create_sheet(f"S3 Transfer {name}")
    rows = s3_baseline_rows(task)
    r = 1
    for method in ("lora", "full"):
        out = []
        for S in S3_LANGS:
            line = [S]
            for L in S3_LANGS:
                v = list(s3_scores(rows, method, S, L).values())
                line.append(np.mean(v) if v else None)
            out.append(line)
        best_src = set()
        for j, L in enumerate(S3_LANGS, 1):
            cand = [(out[i][j], i) for i, S in enumerate(S3_LANGS) if S != L and out[i][j] is not None]
            if cand:
                best_src.add((max(cand)[1], j))
        diag = {(i, i + 1) for i in range(len(S3_LANGS))}
        r = table(ws, r, ["source \\ target"] + S3_LANGS, out, [None] + ["0.0"] * 12,
                  title=f"{name}, {'LoRA' if method == 'lora' else 'full fine-tuning'}: train on the row language "
                        f"(all data), test on the column language, mean of seeds 1-5 ({metric})",
                  note="Diagonal = in-language. Bold: the diagonal and, in each column, the best other source language.",
                  bold=diag | best_src)
    style_sheet(ws)
    ws.freeze_panes = "B4"


def s3_n100_sheet(wb):
    ws = wb.create_sheet("S3 100 sentences")
    r = 1
    for task, (name, metric) in S3_TASKS.items():
        n = s3_read(f"s3_n100_{task}")
        if not n:
            continue
        base = s3_baseline_rows(task)
        out, gaps, sigma, N = s3_gap_table(n, S3_LANGS)
        for x in out:
            al = np.mean(list(s3_scores(base, "lora", x[0], x[0]).values()))
            x += [al, al - x[4]]
        seeds = sorted({x["seed"] for x in n})
        r = table(ws, r, ["lang", "group", f"full {metric}", "full SD", f"LoRA {metric}", "LoRA SD", "full minus LoRA",
                          "paired runs", "LoRA all data", "loss from all data to 100"], out,
                  [None, None, "0.00", "0.00", "0.00", "0.00", "+0.00;-0.00", "0", "0.00", "+0.00;-0.00"],
                  title=f"{name}: 100 training sentences, in-language test, seeds {', '.join(map(str, seeds))} x subsets 1-3",
                  note=f"Up to 100 epochs, patience 20 (preregistration item 7). Pooled full minus LoRA {np.mean(gaps):+.2f} "
                       f"over {len(gaps)} paired runs (p = {s3_perm(gaps):.4f}); LoRA seed SD within a subset {sigma:.2f}, "
                       f"N = {N:.2f}. SDs mix seeds and subsets. Bold: gaps larger than N.",
                  bold={(i, 6) for i, x in enumerate(out) if x[6] > N})
    style_sheet(ws)


def s3_t4_sheet(wb):
    ws = wb.create_sheet("S3 T4 repeats")
    l4 = {(x["method"], x["src"], x["tgt"]): x["score"] * 100 for x in s3_read("s3_lr_ner")
          if x["tag"] == S3_CHOSEN["ner"][x["method"]] and x["src"] in S3_NONBANTU}
    t4 = {(x["method"], x["src"], x["tgt"]): x["score"] * 100 for x in s3_read("s3_seed1_t4")}
    out = [[m, s, l4.get((m, s, s)), t4[(m, s, s)], t4[(m, s, s)] - l4[(m, s, s)] if (m, s, s) in l4 else None]
           for (m, s, t) in sorted(t4) if s == t]
    table(ws, 1, ["method", "lang", "L4 grid run (b2c) F1", "T4 repeat (b2f) F1", "T4 minus L4"], out,
          [None, None, "0.00", "0.00", "+0.00;-0.00"],
          title="NER seed 1, yor/hau/wol/twi: L4 grid runs against their T4 repeats (in-language test)",
          note="Preregistration item 5: the T4 repeats count as seed 1 of the baselines whatever they score; "
               "the L4 runs stay in the learning-rate grid only.")
    style_sheet(ws)


def s3_runs_sheet(wb):
    ws = wb.create_sheet("S3 Runs")
    rows = []
    for folder in ("s3_lr_pos", "s3_lr_ner", "s3_seed1_t4", "s3_base_pos", "s3_base_ner", "s3_n100_pos", "s3_n100_ner"):
        f = B / folder / "runs.jsonl"
        if f.exists():
            for x in read(f):
                rows.append([folder, x["task"], x["method"], x["lr"], x["seed"], x["src"], x.get("train_size") or "all",
                             x.get("subset"), x["best_dev"] * 100, x["best_epoch"], x["epochs_run"], x["epochs"],
                             x["trainable_pct"], x["peak_mem_gb"], x["seconds"] / 60, x["gpu"], x["torch"],
                             x["git_commit"][:7], "yes" if x["collapsed"] else ""])
    table(ws, 1, ["folder", "task", "method", "learning rate", "seed", "source", "training sentences", "subset",
                  "best dev score %", "best epoch", "epochs run", "epoch limit", "trainable %", "peak GPU GB", "minutes",
                  "GPU", "torch", "commit", "collapsed"], rows,
          [None, None, None, "0.0E+00", "0", None, None, "0", "0.00", "0", "0", "0", "0.00", "0.0", "0.0"],
          title="Every step-3 training run",
          note="Source: bellah/results/s3_*/runs.jsonl. Bold: collapsed runs.",
          bold={(i, j) for i, x in enumerate(rows) if x[-1] for j in range(len(x))})
    style_sheet(ws)
    ws.freeze_panes = "A4"


def s4_placement_dir(task):
    """Folder holding s4_place_dev_<task>_seed* (dev scores) and s4_place_<task>_seed*/runs.jsonl: bellah/results once
    pushed; until then the folder named by the PLACEMENT_DIR environment variable (unpacked Colab zips)."""
    import os
    for d in (B, Path(os.environ.get("PLACEMENT_DIR", "-"))):
        if list(d.glob(f"s4_place_dev_{task}_seed*")):
            return d
    return None


def s4_placement_sheet(wb, task):
    """RQ2 Step 4a, LoRA placement: DEV scores of seeds 1-3 only. The test scores of seeds 4-5 are opened by
    rq2.py test after the choices file is committed (preregistration item 8), so they are not read here."""
    import sys as _sys
    d = s4_placement_dir(task)
    if d is None:
        return
    _sys.path.insert(0, str(Path("bellah/src").resolve()))
    import rq2
    name, metric = S3_TASKS[task]
    ws = wb.create_sheet(f"S4 Placement {name} (dev)")
    runs = [x for f in sorted(d.glob(f"s4_place_dev_{task}_seed*")) for x in read(f / "runs.jsonl")]
    bad = [x["run_id"] for x in runs if x["own_dev_ok"] is not True]
    rows = [x for f in sorted(d.glob(f"s4_place_dev_{task}_seed*")) for x in read(f / "results.jsonl")
            if x["split"] == "dev" and x["seed"] in rq2.DEV_SEEDS and x["tag"] in rq2.PLACEMENTS]
    sc = rq2.score_table("placement", rows, rq2.DEV_SEEDS)
    need = len(rq2.PLACEMENTS) * 12 * 11 * len(rq2.DEV_SEEDS)
    m = rq2.matrix("placement", sc, rq2.DEV_SEEDS)
    c = rq2.choose_task("placement", task, sc) if len(sc) == need else None
    short = [p.replace("place_", "") for p in rq2.PLACEMENTS]
    out = []
    for i, t in enumerate(rq2.L):
        row = list(m[i])
        x = c["languages"][t] if c else {}
        pr = x.get("predicted", {})
        out.append([t, "non-Bantu" if t in S3_NONBANTU else ("Setswana" if t == "tsn" else "Bantu attached")] + row
                   + [x.get("own_best", "").replace("place_", ""), max(row) - row[0],
                      pr.get("typology", "").replace("place_", ""), pr.get("family", "").replace("place_", ""),
                      pr.get("overall", "").replace("place_", "")])
    mean = list(np.mean(m, axis=0))
    out.append(["mean", ""] + mean + ["", max(mean) - mean[0], "", "", ""])
    bold = {(i, 2 + int(np.argmax(m[i]))) for i in range(len(rq2.L))}
    r = table(ws, 1, ["target", "group"] + short + ["own best", "best minus uniform", "predicted: typology",
                                                              "family", "overall best"], out,
                        [None, None] + ["0.00"] * 6 + [None, "+0.00;-0.00"],
                        title=f"{name}, RQ2 Step 4a (LoRA placement): zero-shot DEV {metric}, mean of seeds 1-3",
                        note="Each cell: the target's dev score averaged over the 11 models trained on the other languages, "
                             "seeds 1-3, NVIDIA L4 (Colab). All placements have the same LoRA budget (feed-forward 6% fewer). "
                             "Choices and predictions by bellah/src/rq2.py (choose_task) from dev only. Test scores of seeds "
                             "4-5 are deliberately not shown: they are opened by rq2.py test after the choices file is "
                             f"committed. Overall ranking on dev: {' > '.join(s.replace('place_', '') for s in c['overall_ranking']) if c else 'incomplete'}. "
                             f"Models failing the own-dev check: {len(bad)}. Bold: each target's best placement.",
                        bold=bold)
    # per-seed means over targets, to show how stable the ranking is
    seed_rows = [[k] + [np.mean([sc[p, s, t, k] for t in rq2.L for s in rq2.L if s != t]) for p in rq2.PLACEMENTS]
                 for k in rq2.DEV_SEEDS]
    r = table(ws, r, ["seed"] + short, seed_rows, ["0"] + ["0.00"] * 6,
              title="Mean zero-shot dev score per seed (all 132 source-target pairs)",
              bold={(i, 1 + int(np.argmax(x[1:]))) for i, x in enumerate(seed_rows)})
    # training runs of all 5 seeds: settings and in-language dev only
    tr = []
    for f in sorted(d.glob(f"s4_place_{task}_seed*")):
        for x in read(f / "runs.jsonl"):
            tr.append([x["seed"], x["tag"].replace("place_", ""), x["src"], x.get("lora_r"), x.get("lora_targets"),
                       x.get("lora_layers"), x["n_trainable"], x["best_dev"] * 100, x["best_epoch"], x["epochs_run"],
                       x["seconds"] / 60, x["gpu"], x["git_commit"][:7], "yes" if x["collapsed"] else ""])
    table(ws, r, ["seed", "placement", "source", "LoRA rank", "targets", "layers", "trainable params",
                  "own dev score %", "best epoch", "epochs run", "minutes", "GPU", "commit", "collapsed"], tr,
          ["0", None, None, "0", None, None, "#,##0", "0.00", "0", "0", "0.0"],
          title=f"Every placement training run, seeds 1-5 ({len(tr)} runs)",
          note="Source: s4_place_" + task + "_seed*/runs.jsonl. In-language dev only. Bold: collapsed runs.",
          bold={(i, j) for i, x in enumerate(tr) if x[-1] for j in range(len(x))})
    style_sheet(ws, {1: 10})
    ws.freeze_panes = "C4"


def s4_source_sheet(wb, task):
    """RQ2 Step 4b, source language: the committed dev choices (results/s4_rq2/source_choices.json, seeds 1-3) and
    the model checks of s4_dev_<task>. Test scores (seeds 4-5) are not read here."""
    path = B / "s4_rq2" / "source_choices.json"
    if not path.exists() or not (B / f"s4_dev_{task}").exists():
        return
    import json
    c = json.loads(path.read_text())["tasks"][task]
    langs = list(c["languages"])
    name, metric = S3_TASKS[task]
    ws = wb.create_sheet(f"S4 Source {name} (dev)")
    rules = list(next(iter(c["languages"].values()))["predicted"])
    out, bold = [], set()
    for i, t in enumerate(langs):
        x = c["languages"][t]
        dev = [x["dev"].get(s) for s in langs]
        bold.add((i, 2 + langs.index(x["own_best"])))
        out.append([t, "non-Bantu" if t in S3_NONBANTU else ("Setswana" if t == "tsn" else "Bantu attached")] + dev
                   + [x["own_best"], x["overall_best"], ", ".join(x["neighbours"])] + [x["predicted"][r] for r in rules])
    r = table(ws, 1, ["target", "group"] + langs + ["own best", "overall best", "typology neighbours"]
              + [f"predicted: {k.replace('_', ' ')}" for k in rules], out, [None, None] + ["0.00"] * len(langs),
              title=f"{name}, RQ2 Step 4b (source language): zero-shot DEV {metric}, mean of seeds 1-3",
              note="Rows: target language. Columns: the single source language the LoRA model was trained on (all data, "
                   f"{rq2_tag(task)}). Bold: the target's best source on dev. Predictions are leave-one-out: a target's own "
                   "dev scores play no part in its prediction. Source: bellah/results/s4_rq2/source_choices.json, written "
                   "by rq2.py choose --part source and committed before any test score was opened. Overall ranking on dev: "
                   + " > ".join(c["overall_ranking"]) + ".", bold=bold)
    # how good is each rule's pick, on dev
    summ = []
    for k in ["own_best", "overall_best"] + rules:
        picks = [c["languages"][t]["predicted"][k] if k in rules else c["languages"][t][k] for t in langs]
        scores = [c["languages"][t]["dev"][p] for t, p in zip(langs, picks)]
        hits = sum(p == c["languages"][t]["own_best"] for t, p in zip(langs, picks))
        summ.append([k.replace("_", " "), np.mean(scores), np.mean(scores) - np.mean(
            [c["languages"][t]["dev"][c["languages"][t]["own_best"]] for t in langs]), hits])
    r = table(ws, r, ["rule", f"mean dev {metric} of its pick", "minus own best", "targets where it picks the own best"],
              summ, [None, "0.00", "+0.00;-0.00", "0"],
              title="Each rule's pick, scored on dev (mean over the 12 targets)",
              note="Dev only, so this describes the choices; Gate B is judged on the test seeds 4-5 by rq2.py test.")
    runs = read(B / f"s4_dev_{task}" / "runs.jsonl")
    tr = [[x["seed"], x["src"], x["best_dev"] * 100, x["own_dev"] * 100, "yes" if x["own_dev_ok"] else "NO",
           x["gpu"], x["git_commit"][:7]] for x in runs]
    table(ws, r, ["seed", "source", "logged dev %", "rescored dev %", "matches", "GPU", "commit"], tr,
          ["0", None, "0.00", "0.00"], title=f"Model check: every model rescored on its own dev set ({len(tr)} models)",
          note=f"Source: s4_dev_{task}/runs.jsonl (batch b5_rq2_dev, Kaggle 2 x T4). "
               f"Models failing the check: {sum(not x['own_dev_ok'] for x in runs)}.")
    style_sheet(ws, {1: 10})
    ws.freeze_panes = "C4"


def s4_pooled_sheet(wb, task):
    """RQ2 Step 4b, second stage: one LoRA model per target trained on the other 11 languages together. Dev choices
    (results/s4_rq2/pooled_choices.json, seeds 1-3) and, once rq2.py test --part pooled has run after the choices
    were committed, the test result (pooled_test.json, seeds 4-5)."""
    path = B / "s4_rq2" / "pooled_choices.json"
    if not path.exists():
        return
    c = json.loads(path.read_text())["tasks"].get(task)
    if c is None:
        return
    langs = list(c["languages"])
    opts = langs + ["pooled"]
    name, metric = S3_TASKS[task]
    group = lambda t: "non-Bantu" if t in S3_NONBANTU else ("Setswana" if t == "tsn" else "Bantu attached")
    ws = wb.create_sheet(f"S4 Pooled {name}")
    rules = list(next(iter(c["languages"].values()))["predicted"])
    out, bold = [], set()
    for i, t in enumerate(langs):
        x = c["languages"][t]
        out.append([t, group(t)] + [x["dev"].get(s) for s in opts]
                   + [x["own_best"], x["overall_best"], ", ".join(x["neighbours"])] + [x["predicted"][r] for r in rules])
        bold.add((i, 2 + opts.index(x["own_best"])))
    r = table(ws, 1, ["target", "group"] + opts + ["own best", "overall best", "typology neighbours"]
              + [f"predicted: {k.replace('_', ' ')}" for k in rules], out, [None, None] + ["0.00"] * len(opts),
              title=f"{name}, RQ2 Step 4b, pooled sources: zero-shot DEV {metric}, mean of seeds 1-3",
              note="Rows: target language. Columns: the 11 single-source LoRA models (as on the S4 Source tab) and "
                   "'pooled', one LoRA model trained on all 11 other languages together (same settings, "
                   f"{rq2_tag(task)}). Bold: the target's best option on dev. Source: bellah/results/s4_rq2/"
                   "pooled_choices.json, written by rq2.py choose --part pooled and committed (eb4bee3) before any test "
                   "score of the pooled models was opened. Overall ranking on dev: " + " > ".join(c["overall_ranking"]) + ".",
              bold=bold)
    tpath = B / "s4_rq2" / "pooled_test.json"
    t = json.loads(tpath.read_text()).get(task) if tpath.exists() else None
    if t:
        pl = t["per_language"]
        cols = list(pl)
        rows = [[l, group(l), t["advantage"][l], "yes" if l in t["above_limit"] else ""] + [pl[k][l] for k in cols]
                for l in langs]
        rows.append(["mean", "", None, ""] + [t["rule_means"][k] for k in cols])
        ti = cols.index("typology")
        r = table(ws, r, ["target", "group", "own best minus overall best", f"above noise limit ({t['noise_limit']:.2f})"]
                  + [f"test: {k.replace('_', ' ')}" for k in cols], rows,
                  [None, None, "+0.00;-0.00", None] + ["0.00"] * len(cols),
                  title=f"Gate B test: zero-shot TEST {metric} of each rule's choice, mean of seeds 4-5",
                  note="Source: bellah/results/s4_rq2/pooled_test.json (rq2.py test --part pooled). Each 'test: rule' "
                       "column is the test score of the option that rule chose on dev. 'Own best minus overall best': "
                       "test score of the target's own best option on dev minus that of the overall best (pooled). "
                       "Bold: targets above the noise limit, and the typology column where it is below pooled.",
                  bold={(i, 2) for i, x in enumerate(rows) if x[3]}
                       | {(i, 4 + ti) for i, l in enumerate(langs) if pl["typology"][l] < pl["pooled_always"][l] - 1e-9})
        g = [["Condition 1: targets above the noise limit (needs 3)", f"{len(t['above_limit'])}: "
              + ", ".join(t["above_limit"]), "yes" if t["condition_1"] else "no"],
             ["Condition 2: typology above family and overall best", "", "yes" if t["condition_2"] else "no"],
             ["Gate B, second stage", "", "passes" if t["passes"] else "does not pass"]]
        r = table(ws, r, ["check", "detail", "result"], g, title="Gate B, second stage (preregistration Section 7 and "
                                                                  "Section 11, item 8)", bold={(2, 0), (2, 2)})
        v = [[k, x["difference"], x["won"], x["tied"], x["lost"], x["p"], x["p_holm"]]
             for k, x in t["typology_versus"].items()]
        r = table(ws, r, ["typology versus", f"difference ({metric})", "won", "tied", "lost", "p", "Holm p"], v,
                  [None, "+0.00;-0.00", "0", "0", "0", "0.0000", "0.0000"],
                  title="Typology against the other rules, over the 12 targets",
                  note="Ties are targets where both rules chose the same option. With 6 untied targets the smallest "
                       "possible Holm p is 0.0625.")
    tr = []
    for f in sorted(B.glob(f"s4_pool_{task}_seed*")):
        for x in read(f / "runs.jsonl"):
            held = [l for l in langs if l not in x["src"].split("+")]
            tr.append([x["seed"], ", ".join(held), x["train_sentences"], x["best_dev"] * 100, x["best_epoch"],
                       x["epochs_run"], x["seconds"] / 60, x["gpu"], x["git_commit"][:7], "yes" if x["collapsed"] else ""])
    r = table(ws, r, ["seed", "held-out target", "training sentences", "pooled dev score %", "best epoch", "epochs run",
                      "minutes", "GPU", "commit", "collapsed"], tr, ["0", None, "#,##0", "0.00", "0", "0", "0.0"],
              title=f"Every pooled training run, seeds 1-5 ({len(tr)} runs)",
              note=f"Source: s4_pool_{task}_seed*/runs.jsonl. Dev score on the pooled dev set of the 11 training "
                   f"languages. Best epoch = 20 (the limit) in {sum(x[4] == 20 for x in tr)} of {len(tr)} runs. "
                   "Bold: collapsed runs.",
              bold={(i, j) for i, x in enumerate(tr) if x[-1] for j in range(len(x))})
    chk = []
    for f in sorted(B.glob(f"s4_pool_dev_{task}_seed*")):
        for x in read(f / "runs.jsonl"):
            held = [l for l in langs if l not in x["src"].split("+")]
            chk.append([x["seed"], ", ".join(held), x["best_dev"] * 100, x["own_dev"] * 100,
                        "yes" if x["own_dev_ok"] else "NO", x["gpu"], x["git_commit"][:7]])
    table(ws, r, ["seed", "held-out target", "logged dev %", "rescored dev %", "matches", "GPU", "commit"], chk,
          ["0", None, "0.00", "0.00"], title=f"Model check: every dev-seed model rescored on its own dev set ({len(chk)})",
          note=f"Source: s4_pool_dev_{task}_seed*/runs.jsonl. Models failing the check: "
               f"{sum(x[4] != 'yes' for x in chk)}.")
    style_sheet(ws, {1: 10})
    ws.freeze_panes = "C4"


def rq2_tag(task):
    return {"ner": "learning rate 3e-4", "pos": "learning rate 1e-3"}[task]


def step3_sheets(wb):
    s3_languages_sheet(wb)
    s3_lr_sheet(wb)
    s3_baselines_sheet(wb)
    s3_transfer_sheet(wb, "ner")
    s3_transfer_sheet(wb, "pos")
    s3_n100_sheet(wb)
    s3_t4_sheet(wb)
    s3_runs_sheet(wb)
    for task in S3_TASKS:
        s4_placement_sheet(wb, task)
    for task in S3_TASKS:
        s4_source_sheet(wb, task)
    for task in S3_TASKS:
        s4_pooled_sheet(wb, task)


def main():
    wb = Workbook()
    ws = wb.active
    ws.title = "README"
    tabs = [["Tokenizer availability", "Which of our 6 languages each tokenizer was trained for (hand-curated, with source)"],
            ["Tokenizer stats", "Fragmentation study: fertility, continued words, token premium, Renyi efficiency, unknown rate"],
            ["SIB-200", "Topic classification baseline: in-language, 6x6 transfer matrices, LoRA vs full"],
            ["NER", "MasakhaNER baseline, same layout"], ["POS", "MasakhaPOS / UD Amharic baseline, same layout"],
            ["Tokenization variants", "NER and POS LoRA with Morfessor cuts or Serengeti's vocabulary, vs plain LoRA"],
            ["Converged and follow-ups", "Converged baselines, LoRA gap by training size, isiZulu capital split, masked-LM runs"],
            ["Luganda diagnostics", "Masked-LM pseudo-perplexity per language (why is Luganda weak on SIB-200?)"],
            ["Literature", "Numbers reported in papers: state-of-the-art comparison table for the literature review"],
            ["Runs", "Every training run: settings, best dev score, GPU memory, time"],
            ["S3 Languages", "Step 3 (bellah/): the 12-language sample, typology features and data sizes"],
            ["S3 Learning rates", "Step 3: learning-rate grid per method, mean dev score, chosen rates"],
            ["S3 Baselines", "Step 3: full vs LoRA vs AdaLoRA, all data, 5 seeds, noise floor, Gate A preview"],
            ["S3 Transfer NER", "Step 3: 12x12 zero-shot NER matrices, LoRA and full, mean of 5 seeds"],
            ["S3 Transfer POS", "Step 3: 12x12 zero-shot POS matrices, LoRA and full, mean of 5 seeds"],
            ["S3 100 sentences", "Step 3: full vs LoRA with 100 training sentences, 3 seeds x 3 subsets"],
            ["S3 T4 repeats", "Step 3: NER seed 1 of yor/hau/wol/twi, L4 grid runs vs T4 repeats (b2f)"],
            ["S3 Runs", "Step 3: every training run, settings, GPU, commit"],
            ["S4 Placement POS (dev)", "Step 4a: LoRA placement, zero-shot dev scores of seeds 1-3, choices; no test yet"],
            ["S4 Source NER (dev)", "Step 4b: single source languages, 12x12 zero-shot dev scores of seeds 1-3, choices"],
            ["S4 Source POS (dev)", "Step 4b: same for POS"],
            ["S4 Pooled NER", "Step 4b, second stage: pooled-source models, dev choices (seeds 1-3), Gate B test (seeds 4-5)"]]
    r = table(ws, 1, ["tab", "contents"], tabs, title="Typology-aware PEFT: results workbook",
              note=f"Built {date.today().isoformat()} by src/build_workbook.py from the files in results/. "
                   "Generated: rebuild instead of editing. Interpretation lives in the .md files.")
    defs = [["fertility", "subword tokens per whitespace word (lower = less splitting)"],
            ["continued words", "share of words split into 2 or more tokens"],
            ["token premium", "tokens per sentence divided by English tokens per sentence, same tokenizer (parallel text)"],
            ["Renyi efficiency", "Renyi entropy (alpha 2.5) of the token distribution / log(vocabulary size)"],
            ["entity F1", "MasakhaNER span-level F1 (conlleval style)"],
            ["relative transfer", "zero-shot score / the target language's in-language score"],
            ["NLL per sentence", "masked-LM negative log-likelihood of a sentence, whole-word masking; parallel text, so comparable"],
            ["full / lora", "full fine-tuning / LoRA r=8, alpha 16, query and value matrices"],
            ["bold numbers", "the ones to read first; the note above each table says what its bold marks"]]
    table(ws, r, ["term", "definition"], defs, title="Definitions")
    style_sheet(ws, {1: 30, 2: 110})

    ws = wb.create_sheet("Tokenizer availability")
    table(ws, 1, ["tokenizer", "repo", "algorithm", "vocab", "tokenizer trained for", "amh", "hau", "kin", "lug", "swa",
                  "zul", "source", "checked on"], AVAILABILITY, [None, None, None, "#,##0"],
          title="Which languages each tokenizer was trained for",
          note="'?' = from memory, not yet checked. Model coverage can differ from tokenizer coverage (see AfroXLMR).")
    style_sheet(ws, {5: 60, 12: 60})
    ws.freeze_panes = "B4"

    ws = wb.create_sheet("Tokenizer stats")
    stats = list(csv.DictReader(open(R / "tokenizers" / "stats.csv", encoding="utf-8")))
    names = list(dict.fromkeys(s["tokenizer"] for s in stats))
    langs = list(dict.fromkeys(s["lang"] for s in stats))
    get = {(s["tokenizer"], s["lang"]): s for s in stats}
    r = 1
    for key, label, fmt, pick in [("fertility", "Fertility (tokens per word)", "0.00", min),
                                  ("continued_words", "Continued words (share of words split)", "0%", min),
                                  ("premium", "Token premium vs English", "0.00", min),
                                  ("renyi_eff", "Renyi efficiency (alpha 2.5)", "0.000", max),
                                  ("unk_rate", "Unknown-token rate", "0.00%", None)]:
        rows = [[n, int(get[(n, "eng")]["vocab"])] + [float(get[(n, l)][key]) for l in langs] for n in names]
        cols = range(2, 2 + len(langs))
        if pick:  # best tokenizer per language (not English, not where it is mostly unknown tokens), plus our model
            ok = [[x[0], x[1]] + [v if float(get[(x[0], l)]["unk_rate"]) < 0.01 else np.nan for v, l in zip(x[2:], langs)]
                  for x in rows]
            hl = best(ok, [2 + k for k, l in enumerate(langs) if l != "eng"], pick) | \
                {(i, 0) for i, x in enumerate(rows) if x[0].startswith("AfroXLMR")}
            how = ("Bold: best tokenizer for each of our languages (ignoring 1% or more unknown tokens); "
                   "AfroXLMR-76L is our model.")
        else:  # unknown tokens: only problems are worth seeing
            hl = {(i, j) for i, x in enumerate(rows) for j in cols if x[j] >= 0.01}
            how = "Bold: 1% or more unknown tokens (the tokenizer cannot represent that language)."
        r = table(ws, r, ["tokenizer", "vocab"] + langs, rows, [None, "#,##0"] + [fmt] * len(langs), title=label,
                  note=("Source: results/tokenizers/stats.csv (src/tokenizer_stats.py). Text: SIB-200, 1,004 parallel "
                        "sentences per language. " if r == 1 else "") + how, bold=hl)
    bnd = list(csv.DictReader(open(R / "tokenizers" / "boundaries.csv", encoding="utf-8")))
    rows = [[b["tokenizer"], b["lang"], int(b["words_scored"]), int(b["words"])] +
            [float(b[k]) for k in ("chance_p", "boundary_p", "boundary_r", "boundary_f1", "exact_match",
                                   "tokens_per_word", "morphemes_per_word")] for b in bnd]
    r = table(ws, r, ["tokenizer", "lang", "words scored", "words in gold set", "chance precision", "boundary precision",
                      "boundary recall", "boundary F1", "exact match", "tokens/word", "morphemes/word"], rows,
              [None, None, "#,##0", "#,##0", "0.00", "0.00", "0.00", "0.00", "0%", "0.00", "0.00"],
              title="Morpheme boundaries vs gold segmentation (isiZulu only: no gold set found for swa, kin, lug)",
              note="Source: results/tokenizers/boundaries.csv. Gold: NCHLT isiZulu surface segmentations as prepared by "
                   "Moeng et al. 2021 (github.com/TumiMoeng/MORPH_SEGMENT). Chance precision = precision of random cuts. "
                   "Bold: the chance baseline, the best boundary F1, and our model's F1.",
              bold={(0, 4)} | best(rows, [7]) | {(i, j) for i, x in enumerate(rows) if x[0].startswith("AfroXLMR")
                                                 for j in (0, 7)})
    morf = list(csv.DictReader(open(R / "tokenizers" / "morfessor.csv", encoding="utf-8")))
    chosen = max(range(len(morf)), key=lambda i: float(morf[i]["dev_boundary_f1"]))
    rows = [[m["lang"], float(m["corpus_weight"]), "yes" if i == chosen else "", int(m["train_types"])] +
            [float(m[k]) for k in ("dev_boundary_f1", "test_boundary_p", "test_boundary_r", "test_boundary_f1",
                                   "test_exact_match", "test_morphs_per_word", "all_boundary_f1")]
            for i, m in enumerate(morf)]
    r = table(ws, r, ["lang", "corpus weight (Morfessor setting: lower = more cuts)", "chosen (best dev F1)",
                      "training word types", "dev F1", "test precision", "test recall", "test F1", "test exact match",
                      "test pieces/word", "all gold words F1"], rows,
              [None, "0.00", None, "#,##0", "0.000", "0.00", "0.00", "0.000", "0%", "0.00", "0.000"],
              title="Morfessor (unsupervised segmenter) vs isiZulu gold: can it serve as silver for swa, kin, lug?",
              note="Every row is the same method (Morfessor Baseline, same isiZulu text); only the corpus weight differs. "
                   "Source: results/tokenizers/morfessor.csv (src/morfessor_silver.py). Trained on WURA isiZulu "
                   "(3.3M words, top 100k types). Weight chosen on gold dev words, scored on held-out gold test words. "
                   "Gold: 3.51 morphemes per word. Compare 'all gold words F1' with the tokenizer table above. "
                   "Bold: the chosen setting.",
              bold={(chosen, j) for j in (1, 2, 4, 7, 10)})
    cols = ["tokenizer", "repo", "algorithm", "vocab", "lang", "sentences", "words", "tokens", "fertility",
            "continued_words", "chars_per_token", "unk_rate", "premium", "renyi_eff"]
    table(ws, r, cols, [[s[c] if i < 3 or c == "lang" else float(s[c]) for i, c in enumerate(cols)] for s in stats],
          [None, None, None, "#,##0", None, "#,##0", "#,##0", "#,##0", "0.00", "0%", "0.00", "0.00%", "0.00", "0.000"],
          title="All measurements (long format, for filtering)")
    style_sheet(ws, {1: 30, 2: 40})

    for name, task in [("SIB-200", "sib200"), ("NER", "ner"), ("POS", "pos")]:
        if (R / task / "results.jsonl").exists():
            task_sheet(wb, name, task, R / task)

    if (R / "ner_morfessor" / "results.jsonl").exists():
        variants_sheet(wb)
    if (R / "ner_conv" / "results.jsonl").exists():
        followups_sheet(wb)

    ws = wb.create_sheet("Luganda diagnostics")
    sent = read(R / "pppl" / "sentences.jsonl")
    sib = read(R / "sib200" / "results.jsonl")
    rows = []
    for l in ORDER:
        s = [x for x in sent if x["lang"] == l]
        toks, words = sum(x["n_tokens"] for x in s), sum(x["n_words"] for x in s)
        nw, nt = np.array([x["nll_word_l2r"] for x in s]), np.array([x["nll_token"] for x in s])
        acc = np.mean([x["acc"] for x in sib if x["tgt"] == l and x["src"] == l]) * 100
        rows.append([l, len(s), nw.mean(), nt.mean(), np.exp(nw.sum() / toks), np.exp(nt.sum() / toks), toks / words, acc])
    table(ws, 1, ["lang", "sentences", "NLL/sentence (whole-word)", "NLL/sentence (token)", "PPPL whole-word",
                  "PPPL token", "tokens/word", "SIB-200 in-language acc % (both methods)"], rows,
          [None, "0", "0.0", "0.0", "0.00", "0.00", "0.00", "0.0"],
          title="Masked-LM pseudo-perplexity of AfroXLMR-76L on the SIB-200 test sentences",
          note="Source: results/pppl/sentences.jsonl (src/pseudo_perplexity.py). Lower NLL = model predicts the text better. "
               "Same 204 sentences in every language. Bold: Luganda, the outlier.",
          bold={(i, j) for i, x in enumerate(rows) if x[0] == "lug" for j in (0, 2, 4, 7)})
    style_sheet(ws, {1: 12})

    ws = wb.create_sheet("Literature")
    table(ws, 1, ["paper", "year", "language", "tokenizer", "algorithm", "vocab", "model / classifier", "task", "dataset",
                  "metric", "score (%)", "intrinsic metrics reported", "comparable to ours", "where in paper", "checked"],
          LIT, [None, "0", None, None, None, "#,##0", None, None, None, None, "0.0"],
          title="Numbers reported in papers (state of the art)",
          note="One row per reported number. 'AI-drafted' rows come from the reading notes and must be checked against "
               "the PDF. Numbers from different papers are not directly comparable (setups differ): see the comparable column. "
               "Bold: best tokenizer within each paper, language and dataset.",
          bold=lit_best())
    style_sheet(ws, {1: 38, 7: 32, 8: 40, 13: 36})
    ws.freeze_panes = "B4"

    ws = wb.create_sheet("Runs")
    rows = []
    folders = ["sib200", "ner", "pos"] + [f"{t}_{v}" for v in ("morfessor", "morfessor_inner", "serengeti_fvt", "conv",
                                                                "capsplit", "n100", "n1000", "serengeti_mlm", "afroxlmr_mlm")
                                          for t in ("ner", "pos")]
    for task in folders:
        f = R / task / "runs.jsonl"
        if f.exists():
            meta = json.loads((R / task / "meta.json").read_text()) if (R / task / "meta.json").exists() else {}
            gpu = (meta.get("gpu") or "NVIDIA L4").replace("NVIDIA ", "")
            for x in read(f):
                rows.append([task, x["method"], x["seed"], x["src"], x.get("best_dev", x.get("best_dev_acc")) * 100,
                             x["best_epoch"], x.get("epochs_run", x["epochs"]), x["epochs"], x["lr"], x["bs"],
                             x.get("lora_r", 8) if x["method"] == "lora" else None,
                             x.get("lora_targets", "qv") if x["method"] == "lora" else None,
                             x.get("train_sentences"), x["trainable_pct"], x["n_trainable"],
                             x["peak_mem_gb"], x["seconds"] / 60, gpu, "yes" if x["collapsed"] else ""])
    table(ws, 1, ["task", "method", "seed", "source", "best dev score %", "best epoch", "epochs run", "epoch limit",
                  "learning rate", "batch size", "LoRA rank", "LoRA targets", "training sentences", "trainable %",
                  "trainable params", "peak GPU GB", "minutes", "GPU", "collapsed"], rows,
          [None, None, "0", None, "0.0", "0", "0", "0", "0.0E+00", "0", "0", None, "#,##0", "0.00", "#,##0", "0.0", "0.0"],
          title="Every training run", note="Source: results/<task>/runs.jsonl and meta.json (task_<variant>: see the "
                                           "Tokenization variants and Converged and follow-ups tabs). Bold: collapsed runs.",
          bold={(i, j) for i, x in enumerate(rows) if x[-1] for j in range(len(x))})
    style_sheet(ws)
    ws.freeze_panes = "A4"

    # hand edit kept from the workbook of 30 Nov 2026 (first matrix note on SIB-200)
    wb["SIB-200"]["A20"].value = ("Rows = training (source) language, columns = test (target) language. Diagonal (bold) = "
                                  "in-language score, placed in the matrix as a reference point")
    step3_sheets(wb)

    wb.save(R / "results.xlsx")
    print(f"Wrote {R / 'results.xlsx'}: {', '.join(wb.sheetnames)}")


if __name__ == "__main__":
    main()
