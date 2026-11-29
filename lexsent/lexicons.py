"""Učitavanje leksikona i pretraživanje / loading lexicons and lookup."""
import unicodedata
from functools import lru_cache

from .data import CACHE, _register_nltk


def norm(w):
    """Mala slova, đ -> dj, bez dijakritika: 'Sreća' -> 'sreca'.
    Lowercase, đ -> dj, strip diacritics (the Croatian SenticNet stores words this way)."""
    w = str(w).lower().replace("đ", "dj")
    w = unicodedata.normalize("NFD", w)
    return "".join(c for c in w if unicodedata.category(c) != "Mn")


@lru_cache(maxsize=1)
def vader():
    """VADER analizator (paket vaderSentiment ima ugrađen leksikon).
    VADER analyser (the vaderSentiment package ships its own lexicon)."""
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    return SentimentIntensityAnalyzer()


@lru_cache(maxsize=1)
def bing_liu():
    """(pozitivne, negativne) riječi / (positive, negative) word sets, or None."""
    _register_nltk()
    try:
        from nltk.corpus import opinion_lexicon
        return set(opinion_lexicon.positive()), set(opinion_lexicon.negative())
    except LookupError:
        return None


@lru_cache(maxsize=1)
def senticnet_hr():
    """Hrvatski SenticNet kao DataFrame (indeks = koncept) ili None.
    Croatian SenticNet as a DataFrame indexed by concept, or None."""
    import pandas as pd
    path = CACHE / "senticnet_hr.csv"
    if not path.exists():
        return None
    df = pd.read_csv(path, encoding="utf-8-sig").iloc[:, :9]
    df.columns = ["concept", "introspection", "temper", "attitude", "sensitivity",
                  "primary", "secondary", "polarity", "intensity"]
    df["concept"] = df["concept"].astype(str)
    return df.drop_duplicates("concept").set_index("concept")


def swn_senses(word, pos=None):
    """Sva značenja riječi u SentiWordNetu / all SentiWordNet senses of a word.
    pos: 'a' pridjev/adjective, 'n' imenica/noun, 'v' glagol/verb, 'r' prilog/adverb."""
    _register_nltk()
    import pandas as pd
    try:
        from nltk.corpus import sentiwordnet as swn
        senses = list(swn.senti_synsets(word, pos))
    except LookupError:
        return None
    return pd.DataFrame([{
        "sense": s.synset.name(),
        "gloss": s.synset.definition(),
        "pos": s.pos_score(), "neg": s.neg_score(), "obj": s.obj_score(),
    } for s in senses])


def lookup(word):
    """Jedna riječ u svim leksikonima / one word looked up in every lexicon."""
    rows = []
    w = str(word).strip()
    v = vader().lexicon.get(w.lower())
    rows.append(("VADER (EN)", "−4 … +4", "—" if v is None else "%+.2f" % v))
    bl = bing_liu()
    if bl is None:
        rows.append(("Bing Liu (EN)", "pos / neg", "nije preuzet / not downloaded"))
    else:
        lab = "positive" if w.lower() in bl[0] else "negative" if w.lower() in bl[1] else "—"
        rows.append(("Bing Liu (EN)", "pos / neg", lab))
    s = swn_senses(w.lower())
    if s is None:
        rows.append(("SentiWordNet (EN)", "P / N / Obj", "nije preuzet / not downloaded"))
    elif len(s) == 0:
        rows.append(("SentiWordNet (EN)", "P / N / Obj", "—"))
    else:
        f = s.iloc[0]
        rows.append(("SentiWordNet (EN)", "P / N / Obj",
                     "%s: %.3f / %.3f / %.3f  (%d značenja / senses)"
                     % (f["sense"], f["pos"], f["neg"], f["obj"], len(s))))
    sn = senticnet_hr()
    if sn is None:
        rows.append(("SenticNet (HR)", "−1 … +1", "nije preuzet / not downloaded"))
    else:
        k = norm(w)
        if k in sn.index:
            r = sn.loc[k]
            emo = r["primary"] + ("" if not isinstance(r["secondary"], str) else ", " + r["secondary"])
            rows.append(("SenticNet (HR)", "−1 … +1", "%+.3f  %s" % (r["intensity"], emo)))
        else:
            rows.append(("SenticNet (HR)", "−1 … +1", "—"))
    import pandas as pd
    return pd.DataFrame(rows, columns=["Leksikon / Lexicon", "Skala / Scale", w])


ispitaj = lookup


def coverage(words):
    """Koje riječi koji leksikon poznaje / which lexicon knows which word."""
    import pandas as pd
    bl = bing_liu()
    sn = senticnet_hr()
    rows = []
    for w in words:
        s = swn_senses(w.lower())
        rows.append({
            "word": w,
            "VADER": w.lower() in vader().lexicon,
            "Bing Liu": None if bl is None else (w.lower() in bl[0] or w.lower() in bl[1]),
            "SentiWordNet": None if s is None else len(s) > 0,
            "SenticNet-hr": None if sn is None else norm(w) in sn.index,
        })
    return pd.DataFrame(rows).set_index("word")
