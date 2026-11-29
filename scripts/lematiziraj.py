"""Jednokratna lematizacija Cro-FiReDa skupa s alatom CLASSLA (pokrenuti na vlastitom računalu).
One-time lemmatisation of Cro-FiReDa with CLASSLA (run on your own computer, not on Binder).

    pip install classla
    python scripts/lematiziraj.py            # stvara/creates data/fireda_<split>_leme.tsv

CLASSLA: Ljubešić, N. i/and Dobrovoljc, K. (2019). What does neural bring? Analysing improvements in
morphosyntactic annotation and lemmatisation of Slovenian, Croatian and Serbian. BSNLP 2019, 29-34.
https://aclanthology.org/W19-3704/
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import classla  # noqa: E402
import lexsent as L  # noqa: E402

L.preuzmi(samo=["cro_fireda"])
classla.download("hr", type="standard")
nlp = classla.Pipeline("hr", processors="tokenize,pos,lemma", type="standard",
                       tokenize_pretokenized=False)
for split in ("test", "train", "eval"):
    df = L.fireda(split)
    out = ROOT / "data" / ("fireda_%s_leme.tsv" % split)
    lemmas = []
    for i, text in enumerate(df["text"]):
        doc = nlp(text)
        lemmas.append(" ".join(w.lemma.lower() for s in doc.sentences for w in s.words if any(c.isalnum() for c in w.text)))
        if i % 500 == 0:
            print(split, i, "/", len(df))
    df.assign(lemmas=lemmas)[["lemmas"]].to_csv(out, sep="\t", index=False)
    print("spremljeno / saved:", out)
