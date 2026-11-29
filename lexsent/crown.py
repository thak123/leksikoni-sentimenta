"""Hrvatski WordNet -> ILI -> SentiWordNet / Croatian WordNet -> ILI -> SentiWordNet.

Put / route:
    hrvatska lema / Croatian lemma
      -> sinskup u Croatian WordNetu (OMW 1.4; identifikator = PWN 3.0 pomak + vrsta riječi)
         synset in the Croatian WordNet (OMW 1.4; identifier = PWN 3.0 offset + part of speech)
      -> ILI (Collaborative Interlingual Index, datoteka ili-map-pwn30.tab / file ili-map-pwn30.tab)
      -> PWN 3.0 sinskup / synset -> SentiWordNet 3.0 (pos, neg, obj)

Izvori / sources:
    Croatian WordNet: Raffaelli, Bekavac, Agić & Tadić (2008), GWC 2008, 349-359;
        Oliver, Šojat & Srebačić (2015), CALS 2015. Via OMW 1.4 (Bond & Paik 2012; Bond & Foster 2013). CC BY 3.0.
    CILI: Bond, Vossen, McCrae & Fellbaum (2016), GWC 2016, 50-57. https://github.com/globalwordnet/cili
    SentiWordNet 3.0: Baccianella, Esuli & Sebastiani (2010), LREC 2010.
"""
import warnings
from functools import lru_cache

from .data import CACHE, _register_nltk


@lru_cache(maxsize=1)
def _wn():
    _register_nltk()
    from nltk.corpus import wordnet as wn
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")      # OMW hrv sadrži nekoliko nevaljanih pomaka / a few invalid offsets
        wn.synsets("pas", lang="hrv")        # učitava hrvatske podatke / loads the Croatian data
    return wn


@lru_cache(maxsize=1)
def ili_maps():
    """(pwn30 -> ili, ili -> pwn30) iz/from ili-map-pwn30.tab, ili None."""
    path = CACHE / "ili-map-pwn30.tab"
    if not path.exists():
        return None
    to_ili, from_ili = {}, {}
    for line in path.read_text(encoding="utf-8").splitlines():
        ili, off = line.split("\t")[:2]
        to_ili[off] = ili
        from_ili[ili] = off
    return to_ili, from_ili


def _offset(synset):
    return "%08d-%s" % (synset.offset(), synset.pos())


def hr_sinskupovi(lema, pos=None):
    """Sva značenja hrvatske leme: Croatian WordNet -> ILI -> SentiWordNet.
    All senses of a Croatian lemma, with ILI id and SentiWordNet scores.
    pos: 'n', 'v', 'a', 'r' ili/or None."""
    import pandas as pd
    wn = _wn()
    from nltk.corpus import sentiwordnet as swn
    maps = ili_maps()
    rows = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        synsets = wn.synsets(str(lema).lower(), lang="hrv", pos=pos)
    for s in synsets:
        off = _offset(s)
        ili = None
        if maps:
            ili = maps[0].get(off) or maps[0].get(off[:-1] + ("a" if off.endswith("s") else "s"))
        # natrag preko ILI-ja do PWN 3.0 / back through the ILI to PWN 3.0
        pwn = maps[1].get(ili) if (maps and ili) else off
        target = wn.synset_from_pos_and_offset(pwn[-1], int(pwn[:8])) if pwn else s
        ss = swn.senti_synset(target.name())
        rows.append({
            "lema / lemma": lema,
            "PWN 3.0 (OMW)": off,
            "ILI": ili,
            "sinskup / synset": target.name(),
            "engleski / English": ", ".join(l.name() for l in target.lemmas()[:3]),
            "hrvatski / Croatian": ", ".join(sorted(set(target.lemma_names("hrv"))))[:60],
            "pos": ss.pos_score(), "neg": ss.neg_score(), "obj": ss.obj_score(),
            "polaritet / polarity": ss.pos_score() - ss.neg_score(),
        })
    return pd.DataFrame(rows)


@lru_cache(maxsize=50000)
def polaritet_rijeci(lema, nacin="prosjek"):
    """Polaritet jedne leme / polarity of one lemma, or None if not in the Croatian WordNet.
    nacin='prosjek' (mean over senses, default) ili/or 'prvo' (first sense)."""
    df = hr_sinskupovi(lema)
    if df.empty:
        return None
    p = df["polaritet / polarity"]
    return float(p.iloc[0] if nacin == "prvo" else p.mean())


def polaritet_recenice(leme, nacin="prosjek", negacija=False):
    """Polaritet rečenice = zbroj polariteta riječi (pos − neg) / sentence polarity = sum of word polarities.
    Vraća / returns (zbroj/sum, [(riječ/word, polaritet/polarity or None), ...])."""
    from .scoring import NEGATORI_HR
    if isinstance(leme, str):
        leme = leme.split()
    total, hits, flip = 0.0, [], False
    for w in leme:
        if w.lower() in NEGATORI_HR:
            flip = True
            hits.append((w, None))
            continue
        v = polaritet_rijeci(w, nacin)
        if v is not None and v != 0 and negacija and flip:
            v, flip = -v, False
        if v is not None:
            total += v
        hits.append((w, v))
    return round(total, 3), hits
