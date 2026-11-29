"""Preuzimanje podataka / Downloading the data.

preuzmi() provjerava lokalnu mapu data/cache i preuzima samo ono što nedostaje.
preuzmi() checks the local data/cache folder and downloads only what is missing.
Pogreška pri preuzimanju nikad ne zaustavlja bilježnicu: resurs se preskače.
A failed download never stops the notebook: that resource is skipped.
"""
import io
import os
import zipfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CACHE = DATA_DIR / "cache"
NLTK_DIR = CACHE / "nltk_data"

NLTK_BASE = "https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/"
NLTK_PACKAGES = ["sentiwordnet", "wordnet", "omw-1.4", "opinion_lexicon", "sentence_polarity"]

# SenticNet (hrvatski). Licenca: provjerite uvjete na sentic.net.
# SenticNet (Croatian). Licence: check the terms on sentic.net.
# Nastavnik može postaviti vlastitu adresu / the teacher can set their own URL:
#   os.environ["SENTICNET_HR_URL"] = "https://.../senticnet_hr.csv"
SENTICNET_HR_URL = os.environ.get("SENTICNET_HR_URL",
                                  "https://sentic.net/senticnet_hr.zip")

# Cro-FiReDa (Thakkar, Mikelić Preradović i Tadić, 2023; MIT licenca / MIT licence),
# zaključano na određeni commit radi ponovljivosti / pinned to one commit for reproducibility.
FIREDA_COMMIT = "7d455e7ade4280ae77c7d51212f4cd13ad3c2f29"
FIREDA_URL = ("https://raw.githubusercontent.com/cleopatra-itn/"
              "Cro-FiReDa-A-Sentiment-Annotated-Dataset-of-Film-Reviews/"
              + FIREDA_COMMIT + "/data/{split}.tsv")

# CILI: Bond, Vossen, McCrae & Fellbaum (2016); CC BY 4.0. Zaključano na commit / pinned to a commit.
ILI_COMMIT = "a895d7ecb18019dda3443f98901e59d81ce8722b"
ILI_URL = "https://raw.githubusercontent.com/globalwordnet/cili/{commit}/ili-map-pwn30.tab"

# NRC Emotion Lexicon (Mohammad & Turney, 2013), datoteka iz paketa NRCLex / file from the NRCLex repository.
# Licenca leksikona: samo za istraživanje / lexicon licence: research use only.
NRC_URL = ("https://raw.githubusercontent.com/metalcorebear/NRCLex/"
           "e1ad79138bee01e682babec6ddd3240f53922ff8/nrclex/data/nrc_en.json")

BBC_URL = ("https://raw.githubusercontent.com/caiocmello/"
           "Introduction-to-SA-Training-CAIS/main/session_2/BBCBreaking_news.csv")


def _get(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": "lexsent/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def _nltk_package(name):
    target = NLTK_DIR / "corpora" / name
    if target.exists():
        return "već postoji / already there"
    raw = _get(NLTK_BASE + name + ".zip", timeout=180)
    (NLTK_DIR / "corpora").mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        z.extractall(NLTK_DIR / "corpora")
    return "preuzeto / downloaded"


def _senticnet_hr():
    out = CACHE / "senticnet_hr.csv"
    local = DATA_DIR / "senticnet_hr.csv"          # ručno dodana datoteka / manually added file
    if out.exists():
        return "već postoji / already there"
    if local.exists():
        out.write_bytes(local.read_bytes())
        return "kopirano iz data/ / copied from data/"
    raw = _get(SENTICNET_HR_URL, timeout=180)
    if SENTICNET_HR_URL.endswith(".csv"):
        out.write_bytes(raw)
        return "preuzeto / downloaded"
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names = [n for n in z.namelist() if not n.endswith("/") and "__MACOSX" not in n]
        by_ext = lambda *ext: [n for n in names if n.lower().endswith(ext)]
        if by_ext(".csv"):
            out.write_bytes(z.read(by_ext(".csv")[0]))
        elif by_ext(".py"):
            out.write_text(_senticnet_py_to_csv(z.read(by_ext(".py")[0]).decode("utf-8")), encoding="utf-8")
        elif by_ext(".xlsx", ".xls"):
            import pandas as pd
            pd.read_excel(io.BytesIO(z.read(by_ext(".xlsx", ".xls")[0]))).to_csv(out, index=False)
        elif by_ext(".tsv", ".txt"):
            import pandas as pd
            pd.read_csv(io.BytesIO(z.read(by_ext(".tsv", ".txt")[0])), sep="\t").to_csv(out, index=False)
        else:
            raise ValueError("u arhivi / in archive: %s" % names)
    return "preuzeto / downloaded"


def _senticnet_py_to_csv(src):
    """Pretvara senticnet.py (rječnik) u CSV, redak po redak, bez izvršavanja koda.
    Converts the senticnet.py dict to CSV line by line, without executing it; unreadable lines are skipped."""
    import csv
    import re
    line_re = re.compile(r"""^\s*senticnet\[\s*(['"])(.*)\1\s*\]\s*=\s*\[(.*)\]\s*$""")
    tok_re = re.compile(r"""\s*('(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*"|[^,]*?)\s*(?:,|$)""")
    header = ["CONCEPT", "INTROSPECTION", "TEMPER", "ATTITUDE", "SENSITIVITY",
              "PRIMARY EMOTION", "SECONDAY EMOTION", "POLARITY VALUE",
              "POLARITY INTENSITY"]
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(header)
    ok = skipped = 0
    for line in src.splitlines():
        if "senticnet[" not in line:
            continue
        m = line_re.match(line)
        if not m:
            skipped += 1
            continue
        vals = []
        for t in tok_re.findall(m.group(3)):
            if t[:1] in ("'", '"') and t[-1:] == t[:1] and len(t) >= 2:
                t = t[1:-1].replace("\\'", "'").replace('\\"', '"')
            vals.append(t)
        if len(vals) < 8:
            skipped += 1
            continue
        concept = m.group(2).replace("\\'", "'").replace('\\"', '"')
        w.writerow([concept] + vals[:8])
        ok += 1
    if ok == 0:
        raise ValueError("nijedan redak nije pročitan / no line could be read")
    print("   senticnet_hr: %d redaka pročitano, %d preskočeno / %d lines read, %d skipped" % (ok, skipped, ok, skipped))
    return buf.getvalue()


def _bbc():
    out = CACHE / "BBCBreaking_news.csv"
    if out.exists():
        return "već postoji / already there"
    out.write_bytes(_get(BBC_URL))
    return "preuzeto / downloaded"


def _fireda():
    got = []
    for split in ("train", "eval", "test"):
        out = CACHE / ("fireda_%s.tsv" % split)
        if not out.exists():
            out.write_bytes(_get(FIREDA_URL.format(split=split)))
            got.append(split)
    return "preuzeto / downloaded" if got else "već postoji / already there"


def _ili():
    out = CACHE / "ili-map-pwn30.tab"
    if out.exists():
        return "već postoji / already there"
    out.write_bytes(_get(ILI_URL.format(commit=ILI_COMMIT)))
    return "preuzeto / downloaded"


def _nrc():
    out = CACHE / "nrc_en.json"
    if out.exists():
        return "već postoji / already there"
    out.write_bytes(_get(NRC_URL))
    return "preuzeto / downloaded"


RESOURCES = {
    **{"nltk:" + p: (lambda p=p: _nltk_package(p)) for p in NLTK_PACKAGES},
    "senticnet_hr": _senticnet_hr,
    "cro_fireda": _fireda,
    "cili_ili_map": _ili,
    "nrc_emotion_en": _nrc,
    "bbc_headlines": _bbc,
}


def _register_nltk():
    try:
        import nltk
        if str(NLTK_DIR) not in nltk.data.path:
            nltk.data.path.insert(0, str(NLTK_DIR))
    except ImportError:
        pass


def preuzmi(samo=None, tiho=False):
    """Preuzmi sve resurse (ili samo navedene) / download all (or only the listed) resources.

    Vraća rječnik {resurs: True/False} / returns {resource: True/False}.
    """
    CACHE.mkdir(parents=True, exist_ok=True)
    status = {}
    for name, fn in RESOURCES.items():
        if samo and name not in samo:
            continue
        try:
            msg = fn()
            status[name] = True
        except Exception as e:  # nikad ne ruši bilježnicu / never crash the notebook
            msg = "NIJE uspjelo / FAILED: %s: %s" % (e.__class__.__name__, str(e)[:200])
            status[name] = False
        if not tiho:
            print(("OK   " if status[name] else "--   ") + name.ljust(24) + msg)
    _register_nltk()
    if not tiho and not all(status.values()):
        print("\nNeki resursi nedostaju; dijelovi bilježnice koji ih trebaju bit će preskočeni.\n"
              "Some resources are missing; the notebook skips the parts that need them.")
    return status


download = preuzmi
_register_nltk()
