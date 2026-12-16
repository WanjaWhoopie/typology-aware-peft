from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

rows = [
    ("Abstract claim", "Your data says"),
    ('MRLs "perform poorly" on these models',
     "Overstated. AfroXLMR already does 78–92 NER, 90–98 POS in-language. The weakness is transfer (42–80% of in-language) and cost, not raw competence."),
    ('MRLs break "standard architectural assumptions" by packing morphemes into one token',
     'Supported descriptively. Fertility up to 3.0 tokens/word on isiZulu, 88% of words split; but token cuts miss morphemes (boundary F1 ~0.38 ≈ chance). The fragmentation is real; the "break" shows up in transfer, not in-language accuracy.'),
    ('"Cross-lingual transfer treats target languages as uniform vectors" and that\'s the problem',
     "Partly supported, and this is your opening. For POS the source language explains 30–42% of transfer variance and related languages transfer ~16 points better — so treating languages uniformly is leaving signal on the table."),
    ('"Different layers specialize in varying levels of linguistic abstraction" (the IFCLoRA premise)',
     "Untested. This is the load-bearing assumption of your whole framework and you have zero evidence for it yet."),
    ("Integrating morphology (agglutination, prefixation) into modules via morphological discovery",
     "The input route failed. Morpheme-aware input hurt (−3.9 to −7.0 NER); vocabulary swap still trailed even with trained embeddings (−1.5 NER). Morphology must enter through allocation, not through tokenization."),
    ('"State-of-the-art transfer efficiency without high compute"',
     "Efficiency half proven (0.14–0.56% params, single 16 GB GPU). SOTA transfer not yet attempted."),
]

doc = Document()
table = doc.add_table(rows=len(rows), cols=2)
table.style = "Table Grid"

for i, (a, b) in enumerate(rows):
    c0, c1 = table.rows[i].cells
    c0.text, c1.text = a, b
    if i == 0:  # header bold
        for c in (c0, c1):
            for p in c.paragraphs:
                for r in p.runs:
                    r.font.bold = True

doc.save("docs/abstract-claims-vs-evidence.docx")
print("saved docs/abstract-claims-vs-evidence.docx")
