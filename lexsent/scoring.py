"""Jednostavan klasifikator temeljen na leksikonu / a simple lexicon-based classifier."""
from .lexicons import norm, vader, senticnet_hr

NEGATORI_HR = {"ne", "nije", "nisu", "nisam", "nisi", "nismo", "niste", "nemoj", "nikad", "nikada", "bez"}
NEGATORS_EN = {"not", "no", "never", "n't", "dont", "don't", "isnt", "isn't", "wasnt", "wasn't", "nothing"}
NEG_FACTOR = -0.74  # isti faktor kao VADER / same factor as VADER


def word_score(w, lang):
    """Ocjena jedne riječi ili None / score of one word, or None."""
    if lang == "hr":
        sn = senticnet_hr()
        if sn is None:
            return None
        k = norm(w)
        return float(sn.loc[k, "intensity"]) if k in sn.index else None
    v = vader().lexicon.get(str(w).lower())
    return None if v is None else float(v)


def ocijeni(lemmas, lang="hr", negacija=False, prosjek=False):
    """Zbroji ocjene leme / add up the scores of the lemmas.

    lemmas   : popis lema ili niz odvojen razmacima / list of lemmas, or a space-separated string
    lang     : 'hr' (SenticNet-hr) ili/or 'en' (VADER lexicon)
    negacija : okreni sljedeću ocjenu nakon negacije / flip the next score after a negator
    prosjek  : prosjek umjesto zbroja / mean instead of sum
    Vraća / returns: (ocjena/score, [(riječ/word, ocjena/score, negirano/negated), ...])
    """
    if isinstance(lemmas, str):
        lemmas = lemmas.split()
    negs = NEGATORI_HR if lang == "hr" else NEGATORS_EN
    total, hits, flip = 0.0, [], False
    for w in lemmas:
        if w.lower() in negs:
            flip = True
            hits.append((w, None, "neg"))
            continue
        v = word_score(w, lang)
        if v is None:
            hits.append((w, None, ""))
            continue
        negated = False
        if negacija and flip:
            v = v * NEG_FACTOR if lang == "en" else -v
            negated, flip = True, False
        total += v
        hits.append((w, v, "flip" if negated else ""))
    n = sum(1 for h in hits if h[1] is not None)
    if prosjek and n:
        total /= n
    return round(total, 3), hits


score = ocijeni


def oznaka(s, prag=0.0):
    """Ocjena -> oznaka / score -> label."""
    return "pos" if s > prag else "neg" if s < -prag else "neu"
