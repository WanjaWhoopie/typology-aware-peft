from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()

# base style
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)


def h(text, level):
    doc.add_heading(text, level=level)


def para(text):
    p = doc.add_paragraph(text)
    p.paragraph_format.space_after = Pt(8)
    return p


def table(headers, rows, bold_last_row=False):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    for i, htxt in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = str(htxt)
        for p in c.paragraphs:
            for r in p.runs:
                r.font.bold = True
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = "" if val is None else str(val)
            if bold_last_row and ri == len(rows) - 1:
                for p in cells[i].paragraphs:
                    for r in p.runs:
                        r.font.bold = True
    doc.add_paragraph()
    return t


doc.add_heading("Results", 0)

# ---------------- POS ----------------
h("Part-of-Speech Tagging", 1)

h("Table 1. In-language accuracy and the cost of parameter efficiency", 3)
table(
    ["Lang", "Full FT (%)", "LoRA (%)", "Δ (LoRA−Full)"],
    [
        ["kin", "98.36", "98.07", "−0.28"],
        ["swa", "93.04", "92.50", "−0.54"],
        ["hau", "93.11", "91.99", "−1.13"],
        ["amh", "93.68", "91.91", "−1.76"],
        ["lug", "92.26", "91.73", "−0.54"],
        ["zul", "89.85", "89.15", "−0.71"],
        ["Pooled", "", "", "−0.83 [−1.00, −0.66]"],
    ],
    bold_last_row=True,
)
para("We fine-tune AfroXLMR-large on MasakhaPOS (UD-ATT for Amharic) with full fine-tuning "
     "and with LoRA (query/value, rank 8; 0.14% of parameters), three seeds each, reporting token "
     "accuracy with bootstrap CIs over items and seeds. LoRA trails full fine-tuning by only 0.83 "
     "points pooled while using 3.4–4.8 GB against 11.3 GB and running about three times faster. The "
     "gap does not track morphological richness: it is smallest for the richest-morphology Bantu "
     "languages (Kinyarwanda −0.28, isiZulu −0.71) and largest for the Afroasiatic ones (Hausa −1.13, "
     "Amharic −1.76), with the Amharic gap co-occurring with its ~1k-sentence set and underrepresented "
     "script. Parameter-efficient adaptation is therefore a sound in-language substrate with no "
     "morphology penalty; the open problem is transfer, not capacity.")

h("Table 2. Relative zero-shot transfer (zero-shot ÷ target in-language), LoRA", 3)
table(
    ["src＼tgt", "kin", "lug", "swa", "zul", "hau", "amh", "src mean"],
    [
        ["kin", "—", ".75", ".67", ".79", ".65", ".53", ".68"],
        ["lug", ".71", "—", ".68", ".75", ".64", ".54", ".66"],
        ["swa", ".75", ".66", "—", ".73", ".55", ".46", ".63"],
        ["zul", ".71", ".61", ".63", "—", ".61", ".45", ".60"],
        ["hau", ".57", ".47", ".55", ".48", "—", ".46", ".51"],
        ["amh", ".48", ".54", ".50", ".47", ".44", "—", ".49"],
        ["tgt mean", ".65", ".61", ".60", ".64", ".58", ".49", ""],
    ],
)
para("Training on each source and evaluating zero-shot on the rest, we normalise by the target's "
     "in-language score to remove target difficulty. Transfer recovers only 42–80% of in-language "
     "accuracy, and the structure is systematic: Bantu languages are the strongest sources (row means "
     ".60–.68) and Afroasiatic the weakest (.49–.51), with Amharic both the weakest source and hardest "
     "target. Swahili, the highest-resource language, is only a middling source (.63), outranked by "
     "Kinyarwanda and Luganda. Transfer is thus strongly source-dependent rather than uniform, and "
     "since the best source is not the highest-resource one, source choice carries exploitable signal.")

h("Table 3. Structure of the transfer matrix: full fine-tuning vs LoRA", 3)
table(
    ["Measure", "Full FT", "LoRA"],
    [
        ["Variance explained by target", "0.44", "0.30"],
        ["Variance explained by source", "0.30", "0.42"],
        ["Bantu→Bantu mean (%)", "66.1", "65.2"],
        ["Afroasiatic→Bantu mean (%)", "50.0", "47.2"],
    ],
)
para("We decompose the off-diagonal cells into variance attributable to the source and the target "
     "language. Both methods show a ~16-point relatedness advantage (Bantu→Bantu 65–66% vs "
     "Afroasiatic→Bantu 47–50%), confirming that morphological relatedness measurably governs POS "
     "transfer. The source/target balance inverts between methods: full fine-tuning is target-dominated "
     "(44% vs 30%), whereas LoRA is source-dominated (42% vs 30%). Low-rank adaptation therefore "
     "amplifies the source's role rather than averaging it out, the regime a typology-guided allocation "
     "method is designed to exploit. The family contrast rests on Hausa, since Amharic also differs in "
     "script, size and annotation, so we report transfer with Amharic excluded as a robustness check.")

# ---------------- Tokenization variants ----------------
h("Tokenization Variants", 1)
para("We test whether changing how words reach the model improves tagging, holding the base model, "
     "LoRA configuration, seeds and trainable-parameter budget fixed and freezing embeddings in all "
     "variants. Three inputs are compared against plain LoRA: Morfessor-words (each Morfessor morpheme "
     "fed as a separate word), Morfessor-inside (the word stays whole but subword pieces stop at "
     "Morfessor cuts), and Serengeti-FVT (Serengeti's tokenizer via Fast Vocabulary Transfer, with new "
     "tokens initialised as the mean of their AfroXLMR pieces). Differences are pooled over six "
     "languages and three seeds with bootstrap CIs over paired sentences and seeds.")

h("Table 4. Pooled difference vs plain LoRA (negative = worse)", 3)
table(
    ["Task", "Variant", "In-language Δ [95% CI]", "Zero-shot Δ (30 cells)"],
    [
        ["NER", "Morfessor-words", "−6.96 [−7.80, −6.14]", "−12.38"],
        ["NER", "Morfessor-inside", "−3.85 [−4.88, −2.80]", "−3.86"],
        ["NER", "Serengeti-FVT", "−5.85 [−6.55, −5.14]", "−4.53"],
        ["POS", "Morfessor-words", "−3.41 [−3.62, −3.19]", "−9.80"],
        ["POS", "Morfessor-inside", "−0.47 [−0.63, −0.31]", "−2.29"],
        ["POS", "Serengeti-FVT", "−2.28 [−2.50, −2.07]", "−5.28"],
    ],
)
para("Every variant lowers accuracy, reliably and on both tasks, with losses larger for NER than POS "
     "and larger zero-shot than in-language. The two Morfessor variants apply identical cuts; their "
     "only difference is that Morfessor-words inserts a word-start marker at each cut, and that marker "
     "alone accounts for most of the damage (NER −6.96 vs −3.85; POS −3.41 vs −0.47). The gentlest "
     "variant, Morfessor-inside, is near-neutral for POS. With embeddings frozen, morpheme-aware input "
     "therefore costs accuracy, least when the input stays closest to pretraining; the morpheme cuts "
     "themselves are not the main harm, the added word boundaries are.")

h("Table 5. Serengeti-FVT: NER in-language loss and the share of unadapted tokens", 3)
table(
    ["Lang", "NER Δ (points)", "New-token share in entity words"],
    [
        ["swa", "−0.93", "0.24"],
        ["hau", "−2.60", "0.27"],
        ["lug", "−3.11", "0.32"],
        ["kin", "−4.04", "0.33"],
        ["zul", "−5.88", "0.37"],
        ["amh", "−18.53", "0.44"],
    ],
)
para("Serengeti shortens words by roughly a third, but introduces tokens absent from AfroXLMR whose "
     "averaged vectors frozen LoRA cannot correct. The per-language NER loss ranks exactly with the "
     "share of those new tokens falling in entity words (Spearman ρ = 1): Swahili, with the lowest "
     "share, loses least, and Amharic, with the highest, loses most. The vocabulary swap fails because "
     "of unadapted token vectors, not because of fewer tokens, which identifies trainable embeddings "
     "(not frozen ones) as the necessary condition for any vocabulary-side method.")

h("Table 6. Serengeti-FVT: NER zero-shot transfer into isiZulu (Δ vs plain LoRA)", 3)
table(
    ["Source", "Δ into zul (points)"],
    [
        ["lug→zul", "+7.94"],
        ["swa→zul", "+7.46"],
        ["hau→zul", "+3.42"],
        ["kin→zul", "+0.79"],
        ["amh→zul", "−5.45"],
    ],
)
para("Against the uniform in-language losses, one setting improves: NER transfer into isiZulu rises "
     "from several sources, and the same isiZulu cells turn positive under Morfessor-inside (swa→zul "
     "+4.9, amh→zul +2.8). The effect is specific to isiZulu as a target and to NER, pointing to how "
     "isiZulu writes proper names (conjunctive prefix+capital forms such as uKaunda) rather than to a "
     "general transfer gain. This is the single positive signal in the variant experiments and "
     "motivates the targeted isiZulu follow-ups.")

para("Summary. Under frozen embeddings, altering the input does not help tagging and usually hurts, "
     "and the loss is attributable to inserted word boundaries and to unadapted token vectors rather "
     "than to morphology per se. Morphological information does not transfer into these models through "
     "tokenization; the one exception is a narrow, name-driven gain in isiZulu NER transfer, which "
     "holds for NER against a matched masked-LM control but not for POS. This result is the empirical "
     "basis for routing morphological signal through adaptation capacity rather than through the input.")

# ---------------- Converged + follow-ups ----------------
h("Converged Baselines and Follow-ups", 1)
para("All runs use the four Bantu languages (kin, lug, swa, zul), the LoRA configuration selected by a "
     "Swahili-dev sweep (NER r=32, POS r=8, query/value), and training to convergence (up to 20 epochs, "
     "early stopping), three seeds.")

h("Table 7. LoRA − full fine-tuning: first short-schedule baselines vs converged", 3)
table(
    ["Task", "First gap (mean)", "Converged gap (mean)"],
    [
        ["NER", "−3.03", "−0.52"],
        ["POS", "−0.52", "−0.27"],
    ],
)
para("Our initial NER baseline showed a −3.0 F1 LoRA penalty, which would suggest low-rank adaptation "
     "lacks capacity for morphologically rich languages. Trained to convergence, the pooled gap "
     "collapses to −0.52 (NER) and −0.27 (POS). The gain comes almost entirely from LoRA, not full "
     "fine-tuning: converged full fine-tuning barely moves (NER 89.69→89.79) while LoRA rises sharply "
     "(Luganda 84.1→89.3, Kinyarwanda 84.6→86.9), and at convergence LoRA even exceeds full fine-tuning "
     "on two cells (kin NER +0.49, kin POS +0.19). The original gap was an undertraining artifact of a "
     "fixed short schedule, not a structural limit of PEFT. Final budgets are 0.56% (NER) and 0.14% "
     "(POS) of parameters.")

h("Table 8. Does the gap scale with training-set size? (in-language, 4-language mean)", 3)
table(
    ["Task", "100", "1,000", "all"],
    [
        ["NER", "−0.04", "−1.25", "−0.52"],
        ["POS", "−0.77", "—", "−0.27"],
    ],
)
para("To test whether PEFT lags specifically at the medium data sizes reported in prior work, we rerun "
     "at 100, 1,000 and all training sentences with fixed random subsets. No monotone trend appears; "
     "the low-data regime (100 sentences) shows essentially no gap on NER. The one visibly negative "
     "cell (NER at 1,000, −1.25) is a single size on four languages and is not corroborated by its "
     "neighbours. The converged LoRA−full gap is therefore stable and small across data regimes, with "
     "no size-dependent penalty. (One collapsed LoRA run, isiZulu seed 3 at 100 sentences, is "
     "excluded.)")

h("Table 9. Masked-LM step: vocabulary effect vs adaptation effect", 3)
table(
    ["Task", "Comparison", "In-language Δ [95% CI]"],
    [
        ["NER", "Serengeti+MLM vs AfroXLMR+MLM", "−1.45 [−2.25, −0.65]"],
        ["NER", "AfroXLMR+MLM vs converged LoRA", "−0.06 [−0.72, +0.57]"],
        ["POS", "Serengeti+MLM vs AfroXLMR+MLM", "−0.86 [−1.10, −0.65]"],
        ["POS", "AfroXLMR+MLM vs converged LoRA", "+0.10 [−0.09, +0.29]"],
    ],
)
para("Giving both vocabularies the same embedding-only masked-LM pass before LoRA isolates the effect "
     "of the vocabulary from the effect of the adaptation step. The masked-LM pass itself is neutral "
     "for AfroXLMR (NER −0.06, POS +0.10, both CIs spanning zero), so it neither helps nor harms a "
     "vocabulary the model already knows. With embeddings now trained, Serengeti still trails AfroXLMR "
     "(NER −1.45, POS −0.86) — far smaller than the frozen-embedding loss but still negative, "
     "indicating the new embeddings remain undertrained. The one gain is in NER transfer (+1.37 over 12 "
     "cells), consistent with the isiZulu-specific signal. The vocabulary-side input route therefore "
     "does not improve tagging even once embeddings can adapt.")

para("isiZulu capital split. We additionally split isiZulu prefix+capital entity words "
     "(uKaunda→u+Kaunda; 971 of 3,007 test entity words) to probe the isiZulu transfer signal. Transfer "
     "did not improve (into isiZulu −0.3 to −4.5; out of isiZulu −7 to −12), but the intervention is "
     "confounded: the entity label remained on the prefix u, so the labelled token was unchanged and "
     "the split only fragmented the surrounding context. This is a null design rather than evidence "
     "against the hypothesis; the correct test relabels the name itself. Single off-diagonal transfer "
     "cells move by up to ~5 points on a plain rerun, so individual cells should not be over-read.")

para("Summary. Once trained to convergence, parameter-efficient adaptation is within ~0.5 F1 of full "
     "fine-tuning regardless of data size, so the challenge for these languages is not PEFT capacity. "
     "Neither a swapped vocabulary with trained embeddings nor a surface capital split improves "
     "accuracy as implemented. The persistent signal is narrow and task-specific (isiZulu NER "
     "transfer). Together these results redirect the problem from whether to use PEFT to how to "
     "allocate it, the thesis the typology-aware framework tests.")

doc.save("docs/results-draft.docx")
print("saved docs/results-draft.docx")
