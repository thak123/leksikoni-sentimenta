"""Stvarni skupovi podataka / real datasets used in the exercises.

Cro-FiReDa: Thakkar, G., Mikelić Preradović, N. i/and Tadić, M. (2023). Croatian Film Review
    Dataset (Cro-FiReDa): A Sentiment Annotated Dataset of Film Reviews. SlavicNLP 2023, 25-31.
    https://aclanthology.org/2023.bsnlp-1.4/  (MIT licenca / MIT licence)
Sentence polarity: Pang, B. i/and Lee, L. (2005). Seeing stars: Exploiting class relationships for
    sentiment categorization with respect to rating scales. ACL 2005, 115-124.
    https://aclanthology.org/P05-1015/  (distribuira NLTK / distributed with NLTK)
BBC headlines: Mello, C. i sur./et al., Introduction to Sentiment Analysis workshop (CAIS),
    https://github.com/caiocmello/Introduction-to-SA-Training-CAIS  (CC BY 4.0)
"""
import re
from functools import lru_cache

from .data import CACHE, DATA_DIR, _register_nltk

# Oznake u Cro-FiReDa / Cro-FiReDa labels (0-3).  POTVRDITI / TO CONFIRM with the dataset authors.
FIREDA_LABELS = {0: "neg", 1: "neu", 2: "pos", 3: "mix"}
_TOKEN = re.compile(r"\w+(?:-\w+)*", re.UNICODE)


def tokens(text):
    """Riječi iz teksta, mala slova / words from the text, lowercased."""
    return [t.lower() for t in _TOKEN.findall(str(text))]


@lru_cache(maxsize=4)
def fireda(split="test"):
    """Cro-FiReDa kao DataFrame: text, label (0-3), oznaka, tokens[, lemmas].
    Ako postoji data/fireda_<split>_leme.tsv (vidi scripts/lematiziraj.py), dodaje se stupac lemmas.
    If data/fireda_<split>_leme.tsv exists (see scripts/lematiziraj.py), a lemmas column is added."""
    import pandas as pd
    if split not in ("train", "eval", "test"):
        raise ValueError("L.fireda() učitava dio skupa: 'test', 'train' ili 'eval'. Za vlastitu rečenicu "
                         "koristite L.istakni(\"...\", \"hr\") ili L.unos(\"hr\"). / "
                         "L.fireda() loads a dataset split: 'test', 'train' or 'eval'. For your own sentence "
                         "use L.istakni(\"...\", \"hr\") or L.unos(\"hr\").")
    path = CACHE / ("fireda_%s.tsv" % split)
    if not path.exists():
        return None
    df = pd.read_csv(path, sep="\t", quoting=3, dtype={"text": str}).dropna(subset=["text"])
    df = df.reset_index(drop=True)
    df["oznaka"] = df["label"].map(FIREDA_LABELS)
    df["tokens"] = df["text"].map(lambda t: " ".join(tokens(t)))
    lem = DATA_DIR / ("fireda_%s_leme.tsv" % split)
    if lem.exists():
        l = pd.read_csv(lem, sep="\t", quoting=3)
        if len(l) == len(df):
            df["lemmas"] = l["lemmas"].astype(str).values
    return df


@lru_cache(maxsize=1)
def pang_lee():
    """Pang & Lee (2005) sentence polarity: 5,331 pozitivnih i 5,331 negativnih rečenica
    (brojeve provjerava bilježnica / the notebook checks the counts)."""
    _register_nltk()
    import pandas as pd
    try:
        from nltk.corpus import sentence_polarity as sp
        rows = [(" ".join(s), "pos") for s in sp.sents(categories="pos")]
        rows += [(" ".join(s), "neg") for s in sp.sents(categories="neg")]
    except LookupError:
        return None
    return pd.DataFrame(rows, columns=["text", "oznaka"])


@lru_cache(maxsize=1)
def bbc():
    import pandas as pd
    path = CACHE / "BBCBreaking_news.csv"
    if not path.exists():
        return None
    df = pd.read_csv(path)
    df["year"] = pd.to_datetime(df["created_at"]).dt.year
    return df
