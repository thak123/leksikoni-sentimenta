"""Generira bilježnice u notebooks/ / generates the notebooks in notebooks/.
    python scripts/izgradi_biljeznice.py
"""
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "notebooks"
OUT.mkdir(exist_ok=True)

SETUP = '''# Postavljanje / Setup: pokrenite prvo (Shift + Enter) / run this first
import os, sys, subprocess
REPO_URL = "https://github.com/thak123/leksikoni-sentimenta"

def _root():
    for p in (os.path.abspath(".."), os.path.abspath(".")):
        if os.path.isdir(os.path.join(p, "lexsent")):
            return p
    p = os.path.expanduser("~/leksikoni-sentimenta")          # Srce Jupyter, Colab
    if not os.path.isdir(p):
        subprocess.run(["git", "clone", "-q", REPO_URL, p], check=True)
    return p

ROOT = _root()
sys.path.insert(0, ROOT)
try:
    import vaderSentiment, ipywidgets, lime  # noqa: F401
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r",
                    os.path.join(ROOT, "binder", "requirements.txt")], check=True)
import lexsent as L
L.preuzmi()'''

SOURCES = '''**Izvori / Sources**

- Cro-FiReDa: Thakkar, Mikelić Preradović & Tadić (2023), *SlavicNLP 2023*, 25–31. <https://aclanthology.org/2023.bsnlp-1.4/> (MIT)
- Sentence polarity dataset v1.0: Pang & Lee (2005), *ACL 2005*, 115–124. <https://aclanthology.org/P05-1015/>
- VADER: Hutto & Gilbert (2014), *ICWSM 2014*. <https://github.com/cjhutto/vaderSentiment> (MIT)
- SentiWordNet 3.0: Baccianella, Esuli & Sebastiani (2010), *LREC 2010*. <http://www.lrec-conf.org/proceedings/lrec2010/pdf/769_Paper.pdf>
- Bing Liu opinion lexicon: Hu & Liu (2004), *KDD 2004*. <https://www.cs.uic.edu/~liub/FBS/sentiment-analysis.html>
- SenticNet (hrvatski / Croatian): <https://sentic.net/downloads/>; Cambria et al. (2022), SenticNet 7, *LREC 2022*.
- Croatian WordNet (OMW 1.4, CC BY 3.0): Raffaelli, Bekavac, Agić & Tadić (2008), *GWC 2008*, 349–359; Oliver, Šojat & Srebačić (2015), *CALS 2015*. <https://omwn.org/omw1.html>
- CILI (CC BY 4.0): Bond, Vossen, McCrae & Fellbaum (2016), *GWC 2016*, 50–57. <https://github.com/globalwordnet/cili>'''


def md(hr, en=None):
    if en is None:
        return nbf.v4.new_markdown_cell(hr)
    return nbf.v4.new_markdown_cell("**HR** " + hr + "\n\n**EN** " + en)


def code(src):
    return nbf.v4.new_code_cell(src)


def notebook(name, title_hr, title_en, cells, sources=True):
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    head = [md("# %s / %s" % (title_hr, title_en)),
            md("Pokrenite ćeliju ispod prije svega ostalog. Ona po potrebi instalira pakete i preuzima podatke.",
               "Run the cell below before anything else. It installs packages and downloads data if needed."),
            code(SETUP)]
    nb.cells = head + cells + ([md(SOURCES)] if sources else [])
    nbf.write(nb, OUT / (name + ".ipynb"))
    print("wrote", name)


# ------------------------------------------------------------------ 00
notebook("00_postavljanje_setup", "Postavljanje", "Setup", [
    md("Ako je svaki redak iznad označen s **OK**, sve je spremno. Redak s **--** znači da se taj resurs nije "
       "preuzeo; dijelovi bilježnica koji ga trebaju bit će preskočeni.",
       "If every line above says **OK**, you are ready. A line with **--** means that resource did not "
       "download; the notebook parts that need it are skipped."),
    code('''import importlib.metadata as m
for pkg in ["nltk", "vaderSentiment", "pandas", "scikit-learn", "ipywidgets", "lime"]:
    print(pkg.ljust(16), m.version(pkg))'''),
    md("Brza provjera: jedna engleska i jedna hrvatska riječ.", "Quick check: one English and one Croatian word."),
    code('L.ispitaj("happy")'),
    code('L.ispitaj("sretan")'),
])

# ------------------------------------------------------------------ 01
notebook("01_sto_je_leksikon_what_is_a_lexicon", "Što je leksikon sentimenta?", "What is a sentiment lexicon?", [
    md("## 1. Jedna riječ u svim leksikonima / One word in every lexicon\n\n"
       "Slajdovi 4–6. `L.ispitaj(riječ)` prikazuje što o riječi kaže svaki leksikon. Crtica znači da riječi nema.",
       "Slides 4–6. `L.ispitaj(word)` shows what each lexicon says about a word. A dash means the word is missing."),
    code('L.ispitaj("happy")'),
    code('L.ispitaj("sretan")'),
    md("**Zadatak B (3 min):** upišite jednu englesku i jednu hrvatsku riječ po svom izboru. Koji leksikon ih ne poznaje?",
       "**Task B (3 min):** type one English and one Croatian word of your choice. Which lexicon does not know them?"),
    code('L.ispitaj("UPIŠITE RIJEČ / TYPE A WORD")'),
    md("## 2. Od teksta do oznake / From text to label\n\n"
       "Isti postupak za oba jezika: tekst → riječi → traženje u leksikonu → zbroj → oznaka. Primjeri su prve "
       "rečenice iz testnog dijela Cro-FiReDa skupa i iz skupa Pang & Lee, zajedno s oznakom koju su im dali ljudski anotatori.",
       "The same procedure for both languages: text → words → lexicon lookup → sum → label. The examples are real "
       "sentences from the Cro-FiReDa test split and the Pang & Lee data, with the label human annotators gave them."),
    code('''hr = L.fireda("test")
primjer = hr[(hr.oznaka == "pos") & (hr.tokens.str.split().str.len().between(6, 15))].iloc[0]
print("Rečenica:", primjer.text)
print("Oznaka anotatora / annotator label:", primjer.oznaka)
L.istakni(primjer.tokens, "hr")'''),
    code('''en = L.pang_lee()
primjer_en = en[(en.oznaka == "pos") & (en.text.str.split().str.len().between(6, 15))].iloc[0]
print("Sentence:", primjer_en.text)
print("Annotator label:", primjer_en.oznaka)
L.istakni(primjer_en.text, "en")'''),
    md("Hrvatske riječi tražimo u obliku u kojem stoje u tekstu. Leksikon sadrži leme (*sretan*, ne *sretna*), pa "
       "mnoge riječi ostaju neprepoznate. To je zamka 5 sa slajda 26.",
       "Croatian words are looked up as they appear in the text. The lexicon stores lemmas (*sretan*, not *sretna*), "
       "so many words go unrecognised. That is pitfall 5 on slide 26."),
    md("## 3. Vaša rečenica / Your own sentence\n\nUpišite rečenicu i pritisnite *Ocijeni*.",
       "Type a sentence and press *Ocijeni / Score*."),
    code('L.unos("hr", primjer="")'),
    code('L.unos("en", primjer="")'),
])

# ------------------------------------------------------------------ 02
notebook("02_mnijenje_i_razine_opinions_and_levels", "Mnijenje i razine analize", "Opinions and levels of analysis", [
    md("*Izborno / optional.* Slajdovi 7–8.", "*Optional.* Slides 7–8."),
    md("## 1. Petorka mnijenja / The opinion 5-tuple\n\nPrimjer s predavanja (prema Liu, 2015): *I thought the heels on "
       "these shoes looked worn out yesterday.* Popunite petorku.",
       "The lecture example (after Liu, 2015). Fill in the five-tuple."),
    code('''petorka = {
    "o  (objekt / object)":        "",
    "f  (obilježje / feature)":    "",
    "so (mnijenje / sentiment)":   "",
    "h  (nositelj / holder)":      "",
    "t  (vrijeme / time)":         "",
}
petorka'''),
    md("## 2. Razina riječi i razina rečenice / Word level and sentence level\n\n"
       "VADER daje ocjenu svakoj riječi i jednu ocjenu (*compound*, −1 … +1) cijeloj rečenici. Primjer iz radionice CAIS "
       "(Mello i sur.), izvorno iz Liu (2012).",
       "VADER scores each word, and gives one score (*compound*, −1 … +1) for the whole sentence. The example is from the "
       "CAIS workshop (Mello et al.), originally from Liu (2012)."),
    code('''recenica = "Chris Craft is better looking than Limestone, but Limestone projects seaworthiness and reliability"
display(L.istakni(recenica, "en"))
L.vader().polarity_scores(recenica)'''),
    md("## 3. Razina aspekta (ABSA) / Aspect level\n\nNajjednostavniji pristup: ocijenite samo riječi blizu imena aspekta.",
       "The simplest approach: score only the words near each aspect term."),
    code('''def aspekt(recenica, cilj, prozor=4):
    t = recenica.replace(",", " ,").split()
    i = [k for k, w in enumerate(t) if w.lower().startswith(cilj.lower())]
    rez = []
    for k in i:
        isj = t[max(0, k - prozor): k + prozor + 1]
        rez.append((" ".join(isj), L.vader().polarity_scores(" ".join(isj))["compound"]))
    return rez

for cilj in ["Chris", "Limestone"]:
    print(cilj, aspekt(recenica, cilj))'''),
    md("Usporedite: što je pozitivno za *Chris Craft*, a što za *Limestone*? Prepoznaje li prozor od 4 riječi to dobro?",
       "Compare: what is positive for *Chris Craft*, and what for *Limestone*? Does a 4-word window capture it?"),
])

# ------------------------------------------------------------------ 03
notebook("03_pregled_leksikona_lexicon_tour", "Pregled leksikona", "Lexicon tour", [
    md("## 1. Veličina / Size\n\nSlajdovi 13–15. Brojimo unose izravno iz datoteka.",
       "Slides 13–15. We count the entries directly from the files."),
    code('''import pandas as pd
bl = L.bing_liu(); sn = L.senticnet_hr()
from nltk.corpus import sentiwordnet as swn
velicine = pd.DataFrame([
    ("VADER", len(L.vader().lexicon)),
    ("Bing Liu, pozitivne / positive", len(bl[0]) if bl else None),
    ("Bing Liu, negativne / negative", len(bl[1]) if bl else None),
    ("SentiWordNet, sinskupovi / synsets", sum(1 for _ in swn.all_senti_synsets())),
    ("SenticNet-hr, koncepti / concepts", len(sn) if sn is not None else None),
], columns=["leksikon / lexicon", "unosa / entries"])
velicine'''),
    md("Usporedite s brojevima na slajdu 15. Ako se razlikuju, zašto bi mogli? (verzije, brojanje sinskupova ili parova riječ-značenje)",
       "Compare with the numbers on slide 15. If they differ, why might they? (versions, counting synsets vs word-sense pairs)"),
    md("## 2. Pokrivenost stvarnog teksta / Coverage of real text\n\n"
       "Koliki udio riječi u stvarnim rečenicama leksikon uopće poznaje?",
       "What share of the words in real sentences does each lexicon know at all?"),
    code('''from collections import Counter
def pokrivenost(tekstovi, lang):
    rijeci = Counter(w for t in tekstovi for w in L.tokens(t))
    znane = sum(c for w, c in rijeci.items() if L.scoring.word_score(w, lang) is not None)
    return round(100 * znane / sum(rijeci.values()), 1)

print("EN, Pang & Lee, VADER:", pokrivenost(L.pang_lee().text, "en"), "% riječi / of words")
print("HR, Cro-FiReDa test, SenticNet-hr:", pokrivenost(L.fireda("test").text, "hr"), "% riječi / of words")'''),
    md("## 3. Najčešće riječi koje nedostaju / Most frequent missing words\n\nKoje česte hrvatske riječi leksikon ne poznaje?",
       "Which frequent Croatian words does the lexicon not know?"),
    code('''hr_rijeci = Counter(w for t in L.fireda("test").text for w in L.tokens(t) if len(w) > 3)
nema = [(w, c) for w, c in hr_rijeci.most_common(400) if L.scoring.word_score(w, "hr") is None]
nema[:30]'''),
    md("**Zadatak C (3 min):** dodajte tri riječi na popis i pokrenite ponovno.",
       "**Task C (3 min):** add three words to the list and run again."),
    code('L.coverage(["good", "bad", "dobar", "loš", "film", "odličan"])'),
])

# ------------------------------------------------------------------ 04
notebook("04_sentiwordnet", "SentiWordNet", "SentiWordNet", [
    md("## 1. Širenje sjemenskih riječi / Seed expansion\n\n"
       "Slajdovi 16–17. SentiWordNet je krenuo od 14 sjemenskih riječi (Turney i Littman, 2003) i proširivao ih "
       "WordNetovim relacijama. Ovdje to ponavljamo pojednostavljeno: sinonimi zadržavaju oznaku, antonimi je okreću.",
       "Slides 16–17. SentiWordNet started from 14 seed words (Turney & Littman, 2003) and expanded them through WordNet "
       "relations. We repeat a simplified version: synonyms keep the label, antonyms flip it."),
    code('''from nltk.corpus import wordnet as wn
POZ = {"good", "nice", "excellent", "positive", "fortunate", "correct", "superior"}
NEG = {"bad", "nasty", "poor", "negative", "unfortunate", "wrong", "inferior"}

def prosiri(poz, neg, krugova=1):
    poz, neg = set(poz), set(neg)
    for _ in range(krugova):
        novi_p, novi_n = set(), set()
        for skup, isti, suprotni in ((poz, novi_p, novi_n), (neg, novi_n, novi_p)):
            for w in skup:
                for s in wn.synsets(w, pos=wn.ADJ):
                    for lem in s.lemmas():
                        isti.add(lem.name().lower())
                        for a in lem.antonyms():
                            suprotni.add(a.name().lower())
        poz |= novi_p; neg |= novi_n
    return poz, neg

for k in (1, 2, 3):
    p, n = prosiri(POZ, NEG, k)
    print(k, "krug / round:", len(p), "pozitivnih / positive,", len(n), "negativnih / negative,",
          len(p & n), "u oba / in both")'''),
    code('''p, n = prosiri(POZ, NEG, 3)
print("U oba skupa / in both sets:", sorted(p & n)[:30])'''),
    md("Riječi u oba skupa pokazuju zašto je SentiWordNet umjesto toga naučio klasifikator nad glosama.",
       "Words in both sets show why SentiWordNet trained a classifier on the glosses instead."),
    md("## 2. Značenja, ne riječi / Senses, not words\n\nSlajdovi 21–22: kod sa slajda 21, sada pokrenut.",
       "Slides 21–22: the code from slide 21, now running."),
    code('''from nltk.corpus import sentiwordnet as swn
happy0 = list(swn.senti_synsets("happy", "a"))[0]
print(happy0.pos_score(), happy0.neg_score(), happy0.obj_score())
L.swn_senses("smart", "a")'''),
    md("**Zadatak D (3 min):** pronađite riječ čija su značenja i pozitivna i negativna. Pokušajte *cool*, *sick*, *wicked*.",
       "**Task D (3 min):** find a word whose senses are both positive and negative. Try *cool*, *sick*, *wicked*."),
    code('L.swn_senses("cool", "a")'),
    md("## 3. Prvo značenje, prosjek ili Lesk / First sense, average or Lesk\n\n"
       "Rečenice su WordNetovi vlastiti primjeri uz značenja riječi *smart*.",
       "The sentences are WordNet's own example sentences for the senses of *smart*."),
    code('''from nltk.wsd import lesk
# smart ima 7 pridjevskih značenja; 6 su "satelitski" pridjevi (pos 's'), pa ih moramo uključiti ručno.
# smart has 7 adjective senses; 6 are adjective satellites (pos 's'), so we pass them in explicitly.
kandidati = [x for x in wn.synsets("smart") if x.pos() in ("a", "s")]
pogodaka = ukupno = 0
for s in kandidati:
    for primjer in s.examples():
        if "smart" not in primjer.lower():      # samo primjeri koji sadrže riječ / only examples containing the word
            continue
        izabrano = lesk(primjer.split(), "smart", synsets=kandidati)
        t, l = swn.senti_synset(s.name()), swn.senti_synset(izabrano.name())
        ukupno += 1; pogodaka += izabrano == s
        print(f"{primjer!r}\\n   točno / correct: {s.name():12} P/N {t.pos_score()}/{t.neg_score()}"
              f"   Lesk: {izabrano.name():12} P/N {l.pos_score()}/{l.neg_score()}  {'OK' if izabrano == s else 'X'}")
print(f"\\nLesk: {pogodaka} / {ukupno} točno / correct")'''),
    md("Kratke rečenice gotovo se ne preklapaju s glosama, pa Lesk često bira isto značenje. "
       "Što to znači za *a smart blow* (bolan udarac), čije je točno značenje negativno?",
       "Short sentences barely overlap with the glosses, so Lesk often picks the same sense. "
       "What does that mean for *a smart blow* (a painful blow), whose correct sense is negative?"),
])

# ------------------------------------------------------------------ 05
notebook("05_senticnet_hrvatski_croatian", "SenticNet na hrvatskom", "SenticNet in Croatian", [
    md("## 1. Datoteka / The file\n\nSlajdovi 18, 23–25.", "Slides 18, 23–25."),
    code('''sn = L.senticnet_hr()
print(len(sn), "koncepata / concepts")
print(sn["polarity"].value_counts().to_dict())
sn.loc[["sretan", "tuzan", "lijep", "mir", "strah"]]'''),
    md("## 2. Je li polaritet prosjek dimenzija? / Is polarity the mean of the dimensions?\n\nProvjerite tvrdnju sa slajda 24 na svim redovima.",
       "Check the claim on slide 24 on every row."),
    code('''import numpy as np
D = sn[["introspection", "temper", "attitude", "sensitivity"]].values
aktivne = (D != 0).sum(1)
prosjek = np.where(aktivne > 0, D.sum(1) / np.maximum(aktivne, 1), 0)
print("Podudara se u / matches in", round(100 * np.mean(np.abs(prosjek - sn["intensity"].values) < 0.002), 2), "% redova / of rows")'''),
    md("## 3. Klepsidra emocija / Hourglass of emotions\n\nČetiri dimenzije jednog koncepta.", "The four dimensions of one concept."),
    code('''import matplotlib.pyplot as plt
def klepsidra(koncept):
    r = sn.loc[L.norm(koncept)]
    dims = ["introspection", "temper", "attitude", "sensitivity"]
    kut = np.linspace(0, 2 * np.pi, 4, endpoint=False).tolist()
    v = [r[d] for d in dims]
    ax = plt.subplot(polar=True)
    ax.plot(kut + kut[:1], v + v[:1]); ax.fill(kut + kut[:1], v + v[:1], alpha=.25)
    ax.set_xticks(kut); ax.set_xticklabels(dims); ax.set_ylim(-1, 1); ax.set_title(koncept)
    plt.show()
klepsidra("lijep")'''),
    md("**Zadatak F (2 min):** pretražite datoteku. Pronađite riječ čija vam se ocjena čini pogrešnom.",
       "**Task F (2 min):** search the file. Find a word whose score looks wrong to you."),
    code('''trazi = "astenopija"          # upišite / type a word
sn[sn.index.str.contains(L.norm(trazi))].head(10)'''),
    md("## 4. Emocije na engleskom: NRC / Emotions in English: NRC\n\n"
       "NRC Emotion Lexicon (Mohammad i Turney, 2013; licenca samo za istraživanje) dodjeljuje riječima osam emocija. Ovdje ga primjenjujemo na "
       "naslove BBC vijesti iz radionice CAIS.",
       "The NRC Emotion Lexicon (Mohammad & Turney, 2013; licensed for research use only) assigns eight emotions to words. We apply it to the BBC "
       "headlines from the CAIS workshop."),
    code('''import json
from collections import Counter
nrc = json.load(open(L.data.CACHE / "nrc_en.json", encoding="utf-8"))
naslovi = L.bbc()["Titles"].fillna("").astype(str)
emocije = Counter(e for t in naslovi for w in L.tokens(t) for e in nrc.get(w, []))
pd_em = __import__("pandas").Series(emocije).sort_values()
pd_em.plot.barh(title="NRC emocije u naslovima BBC-a / NRC emotions in BBC headlines"); plt.show()'''),
])

# ------------------------------------------------------------------ 06
notebook("06_pomaci_valencije_valence_shifters", "Pomaci valencije", "Valence shifters", [
    md("## 1. VADER i negacija / VADER and negation\n\nSlajd 20. Prije pokretanja zapišite što očekujete.",
       "Slide 20. Before running, write down what you expect."),
    code('''a = L.vader()
for t in ["awesome", "very awesome", "slightly awesome", "not awesome"]:
    print(t.ljust(18), a.polarity_scores(t)["compound"])'''),
    md("## 2. Teški primjeri iz radionice CAIS / Hard examples from the CAIS workshop\n\n"
       "Rečenice preuzete iz radionice *Introduction to Sentiment Analysis* (Mello, Thakkar i Breuer, CC BY 4.0).",
       "Sentences taken from the *Introduction to Sentiment Analysis* workshop (Mello, Thakkar & Breuer, CC BY 4.0)."),
    code('''primjeri = {
    "kontrast / contrast": "The weather was terrible, but the hike was amazing!",
    "dvostruka negacija / double negation": "I do not dislike cabin cruisers",
    "sarkazam / sarcasm": "I\\u2019m so happy the plane is delayed",
    "anafora / anaphora": "We went to the theater and went for a dinner. It was awful.",
    "ograničeno pozitivno / qualified positive": "I love my mobile but would not recommend it to any of my colleagues",
}
for vrsta, t in primjeri.items():
    print(f"{a.polarity_scores(t)['compound']:+.3f}  {vrsta:42} {t}")'''),
    md("## 3. Negacija u hrvatskom: koliko pomaže? / Negation in Croatian: how much does it help?\n\n"
       "Uzimamo sve pozitivne i negativne rečenice iz Cro-FiReDa testnog skupa koje sadrže *ne*, *nije* ili *nisu* "
       "i mjerimo točnost s pravilom negacije i bez njega.",
       "We take every positive and negative Cro-FiReDa test sentence containing *ne*, *nije* or *nisu* and measure "
       "accuracy with and without the negation rule."),
    code('''hr = L.fireda("test")
hr = hr[hr.oznaka.isin(["pos", "neg"])]
s_neg = hr[hr.tokens.str.split().apply(lambda t: bool(set(t) & {"ne", "nije", "nisu"}))]
def tocnost(df, negacija):
    pred = df.tokens.apply(lambda t: L.scoring.oznaka(L.ocijeni(t, "hr", negacija=negacija)[0]))
    return round(100 * (pred == df.oznaka).mean(), 1)
print(len(s_neg), "rečenica / sentences")
print("bez negacije / without negation:", tocnost(s_neg, False), "%")
print("s negacijom / with negation:   ", tocnost(s_neg, True), "%")'''),
    code('''r = s_neg.iloc[0]
print(r.text, "| oznaka / label:", r.oznaka)
L.istakni(r.tokens, "hr")'''),
    md("**Zadatak E (3 min):** napišite jednu negiranu rečenicu na engleskom i jednu na hrvatskom. Koju stroj pogriješi?",
       "**Task E (3 min):** write one negated sentence in English and one in Croatian. Which one does the machine get wrong?"),
    code('L.unos("en", primjer="")'),
    code('L.unos("hr", primjer="")'),
])

# ------------------------------------------------------------------ 07
notebook("07_izgradi_klasifikator_build_a_classifier", "Izgradite klasifikator", "Build a classifier", [
    md("Rad u paru. Slajdovi 27–28. Podaci: pozitivne i negativne rečenice iz Cro-FiReDa (Thakkar i sur., 2023).",
       "Work in pairs. Slides 27–28. Data: the positive and negative sentences of Cro-FiReDa (Thakkar et al., 2023)."),
    code('''test = L.fireda("test"); test = test[test.oznaka.isin(["pos", "neg"])].copy()
train = L.fireda("train"); train = train[train.oznaka.isin(["pos", "neg"])].copy()
print("test:", test.oznaka.value_counts().to_dict(), " train:", train.oznaka.value_counts().to_dict())'''),
    md("## Korak 1: normalizacija / Step 1: normalise", "Provjera / check: `norm('Sreća')` treba dati / should give `sreca`."),
    code('L.norm("Sreća"), L.norm("Đak")'),
    md("## Korak 2: leme / Step 2: lemmas\n\nAko je nastavnik pokrenuo `scripts/lematiziraj.py`, imamo stupac `lemmas`; "
       "inače koristimo oblike iz teksta.",
       "If the teacher ran `scripts/lematiziraj.py` there is a `lemmas` column; otherwise we use the word forms in the text."),
    code('''STUPAC = "lemmas" if "lemmas" in test.columns else "tokens"
print("koristimo / using:", STUPAC)'''),
    md("## Korak 3: ocjena / Step 3: score", "Zbroj ocjena; prag 0. / Sum of scores; threshold 0."),
    code('''from sklearn.metrics import accuracy_score, f1_score
def evaluiraj(negacija=False, prosjek=False):
    s = test[STUPAC].apply(lambda t: L.ocijeni(t, "hr", negacija=negacija, prosjek=prosjek)[0])
    pred = s.apply(lambda x: "pos" if x > 0 else "neg")
    return round(accuracy_score(test.oznaka, pred), 3), round(f1_score(test.oznaka, pred, average="macro"), 3)

vecinska = test.oznaka.value_counts().idxmax()
print("većinska klasa / majority class:", vecinska,
      round(accuracy_score(test.oznaka, [vecinska] * len(test)), 3))
print("zbroj / sum      (točnost, macro-F1):", evaluiraj())
print("prosjek / mean   (točnost, macro-F1):", evaluiraj(prosjek=True))'''),
    md("## Korak 4: negacija / Step 4: negation\n\nOkrenite ocjenu riječi nakon *ne*, *nije*, *nisu*.", "Flip the score of the word after *ne*, *nije*, *nisu*."),
    code('print("zbroj + negacija / sum + negation:", evaluiraj(negacija=True))'),
    md("## Korak 5: pogreške / Step 5: errors\n\nZa svaku pogrešku odaberite zamku sa slajda 26.",
       "For each error choose the pitfall from slide 26."),
    code('''test["ocjena"] = test[STUPAC].apply(lambda t: L.ocijeni(t, "hr", negacija=True)[0])
pogreske = test[(test.ocjena > 0) != (test.oznaka == "pos")]
pogreske[["text", "oznaka", "ocjena"]].head(10)'''),
    md("---\n## Dio 2 (doma) / Part 2 (homework): logistička regresija i LIME",
       "Isti testni skup, ali model uči iz označenih rečenica za treniranje."),
    code('''from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
model = make_pipeline(CountVectorizer(min_df=2), LogisticRegression(max_iter=1000))
model.fit(train[STUPAC], train.oznaka)
pred = model.predict(test[STUPAC])
print("logistička regresija / logistic regression (točnost, macro-F1):",
      round(accuracy_score(test.oznaka, pred), 3), round(f1_score(test.oznaka, pred, average="macro"), 3))'''),
    code('''from lime.lime_text import LimeTextExplainer
objasni = LimeTextExplainer(class_names=list(model.classes_))
r = test.iloc[0]
print(r.text, "| oznaka / label:", r.oznaka)
objasni.explain_instance(r[STUPAC], model.predict_proba, num_features=6).as_list()'''),
    md("Usporedite: leksikon objašnjava sam sebe; model treba LIME. Koje objašnjenje ima više smisla?",
       "Compare: the lexicon explains itself; the model needs LIME. Which explanation makes more sense?"),
])

# ------------------------------------------------------------------ 08
notebook("08_ti_protiv_leksikona_you_vs_the_lexicon", "Ti protiv leksikona", "You vs the lexicon", [
    md("Radite **samostalno i u tišini**. 30 stvarnih rečenica: 15 iz Cro-FiReDa (hrvatski) i 15 iz skupa Pang & Lee (engleski). "
       "Odgovori stroja ostaju skriveni dok ne ocijenite sve.",
       "Work **alone and in silence**. 30 real sentences: 15 from Cro-FiReDa (Croatian) and 15 from Pang & Lee (English). "
       "The machine's answers stay hidden until you have rated them all."),
    md("## 1. Ocjenjivanje / Rating\n\nUpišite ime, zatim za svaku rečenicu odaberite oznaku i jačinu.", "Type your name, then choose a label and a strength for each sentence."),
    code('''import pandas as pd, ipywidgets as w
from IPython.display import display, HTML
idx = pd.read_csv(os.path.join(ROOT, "data", "ocjenjivanje_indeksi.csv"))
def _tekst(r):
    src = L.fireda(r.split) if r.source == "cro_fireda" else L.pang_lee()
    return src.loc[r.row, "text"]
idx["text"] = idx.apply(_tekst, axis=1)
OCJENE = {}

ime = w.Text(description="Ime i prezime:", placeholder="Ana Anić", style={"description_width": "initial"})
oznaka = w.ToggleButtons(options=[("negativno / negative", "neg"), ("neutralno / neutral", "neu"),
                                  ("pozitivno / positive", "pos")], value=None)
jacina = w.IntSlider(value=0, min=-2, max=2, description="jačina / strength")
dalje = w.Button(description="Spremi i dalje / Save & next", button_style="primary")
tekst, stanje = w.HTML(), w.HTML()
i = {"k": 0}

def prikazi():
    if i["k"] >= len(idx):
        tekst.value = "<h3>Gotovo! Pokrenite ćeliju ispod. / Done! Run the cell below.</h3>"
        dalje.disabled = True
        return
    r = idx.iloc[i["k"]]
    tekst.value = f"<p style='font-size:18px'><b>{r.id}.</b> [{r.lang.upper()}] {r.text}</p>"
    stanje.value = f"{len(OCJENE)} / {len(idx)}"
    oznaka.value, jacina.value = None, 0

def spremi(_):
    if oznaka.value is None:
        stanje.value = "Odaberite oznaku / choose a label"
        return
    OCJENE[int(idx.iloc[i["k"]].id)] = (oznaka.value, jacina.value)
    i["k"] += 1
    prikazi()

dalje.on_click(spremi)
display(ime, tekst, oznaka, jacina, w.HBox([dalje, stanje]))
prikazi()'''),
    md("## 2. Otkrij / Reveal\n\nEngleski: VADER *compound* (pozitivno ≥ 0,05, negativno ≤ −0,05, prag autora VADER-a). "
       "Hrvatski: zbroj ocjena SenticNet-hr s pravilom negacije.",
       "English: VADER *compound* (positive ≥ 0.05, negative ≤ −0.05, the VADER authors' threshold). "
       "Croatian: sum of SenticNet-hr scores with the negation rule."),
    code('''from sklearn.metrics import cohen_kappa_score
def stroj(r):
    if r.lang == "en":
        c = L.vader().polarity_scores(r.text)["compound"]
        return c, "pos" if c >= 0.05 else "neg" if c <= -0.05 else "neu"
    s = L.ocijeni(" ".join(L.tokens(r.text)), "hr", negacija=True)[0]
    return s, L.scoring.oznaka(s)

if len(OCJENE) < len(idx):
    print(f"Ocijenili ste {len(OCJENE)} od {len(idx)}. Prvo završite ocjenjivanje. / "
          f"You rated {len(OCJENE)} of {len(idx)}. Finish rating first.")
else:
    idx["vi / you"] = idx.id.map(lambda k: OCJENE[k][0])
    idx["jacina"] = idx.id.map(lambda k: OCJENE[k][1])
    idx[["ocjena stroja / machine score", "stroj / machine"]] = idx.apply(lambda r: pd.Series(stroj(r)), axis=1)
    slaganje = (idx["vi / you"] == idx["stroj / machine"]).mean()
    kappa = cohen_kappa_score(idx["vi / you"], idx["stroj / machine"])
    print(f"Slaganje / agreement: {100 * slaganje:.0f} %   Cohenova kappa / Cohen's kappa: {kappa:.2f}")
    display(pd.crosstab(idx["vi / you"], idx["stroj / machine"]))'''),
    md("## 3. Zašto se ne slažete? / Why do you disagree?\n\nZa svaku rečenicu odaberite uzrok.",
       "Choose a cause for each sentence."),
    code('''UZROCI = ["", "značenje riječi / word sense", "riječ nedostaje / word missing", "pogreška prijevoda / translation error",
          "negacija / negation", "morfologija / morphology", "prisiljeni polaritet / forced polarity",
          "sarkazam / sarcasm", "implicitni sentiment / implicit sentiment", "drugo / other"]
izbor = {}
if "stroj / machine" in idx:
    for _, r in idx[idx["vi / you"] != idx["stroj / machine"]].iterrows():
        d = w.Dropdown(options=UZROCI, layout=w.Layout(width="320px"))
        izbor[int(r.id)] = d
        display(w.HTML(f"<b>{r.id}.</b> {r.text}<br>vi / you: <b>{r['vi / you']}</b> · "
                       f"stroj / machine: <b>{r['stroj / machine']}</b> ({r['ocjena stroja / machine score']:+.3f})"), d)'''),
    md("## 4. Preuzmite i predajte / Download and submit\n\nKliknite poveznicu i predajte datoteku na Omegu.",
       "Click the link and upload the file to Omega."),
    code('''import base64
if "stroj / machine" in idx:
    idx["uzrok / cause"] = idx.id.map(lambda k: izbor[k].value if k in izbor else "")
    ime_dat = "ocjene_" + (L.norm(ime.value).replace(" ", "_") or "anonimno") + ".csv"
    stupci = ["id", "lang", "source", "split", "row", "vi / you", "jacina",
              "ocjena stroja / machine score", "stroj / machine", "uzrok / cause"]
    podaci = idx[stupci].assign(student=ime.value).to_csv(index=False)
    open(ime_dat, "w", encoding="utf-8").write(podaci)
    b64 = base64.b64encode(podaci.encode("utf-8")).decode()
    display(HTML(f'<a download="{ime_dat}" href="data:text/csv;base64,{b64}" '
                 f'style="font-size:18px">Preuzmi / Download {ime_dat}</a>'))
else:
    print("Prvo završite korake 1 i 2. / Finish steps 1 and 2 first.")'''),
])

# ------------------------------------------------------------------ 09
notebook("09_nastavnik_razred_teacher_class", "Nastavnik: rezultati razreda", "Teacher: class results", [
    md("Samo za nastavnika. Stavite sve datoteke `ocjene_*.csv` s Omege u mapu `ocjene/` pokraj ove bilježnice.",
       "Teacher only. Put all `ocjene_*.csv` files from Omega into an `ocjene/` folder next to this notebook."),
    code('''import glob, pandas as pd, numpy as np
datoteke = glob.glob("ocjene/ocjene_*.csv")
print(len(datoteke), "datoteka / files")
sve = pd.concat([pd.read_csv(f) for f in datoteke], ignore_index=True) if datoteke else None'''),
    md("## Slaganje studenata / Agreement between students\n\nFleissova kappa (Fleiss, 1971) za tri oznake.",
       "Fleiss' kappa (Fleiss, 1971) for three labels."),
    code('''def fleiss_kappa(tablica):
    n = tablica.sum(1)[0]
    p = tablica.sum(0) / tablica.sum()
    P = ((tablica ** 2).sum(1) - n) / (n * (n - 1))
    return (P.mean() - (p ** 2).sum()) / (1 - (p ** 2).sum())

if sve is not None:
    t = pd.crosstab(sve["id"], sve["vi / you"]).reindex(columns=["neg", "neu", "pos"], fill_value=0)
    t = t[t.sum(1) == t.sum(1).max()]
    print("Fleiss kappa:", round(fleiss_kappa(t.values.astype(float)), 3))'''),
    md("## Razred, anotatori skupa i stroj / Class, dataset annotators and machine\n\nVećinska oznaka razreda uspoređena s oznakom anotatora i sa strojem.", "The class majority label compared with the dataset annotators and with the machine."),
    code('''if sve is not None:
    vecina = sve.groupby("id")["vi / you"].agg(lambda s: s.value_counts().idxmax())
    idx = pd.read_csv(os.path.join(ROOT, "data", "ocjenjivanje_indeksi.csv")).set_index("id")
    def zlatna(r):
        src = L.fireda(r.split) if r.source == "cro_fireda" else L.pang_lee()
        return src.loc[r.row, "oznaka"]
    idx["anotatori / annotators"] = idx.apply(zlatna, axis=1)
    idx["razred / class"] = vecina
    idx["stroj / machine"] = sve.groupby("id")["stroj / machine"].first()
    print("razred = anotatori:", (idx["razred / class"] == idx["anotatori / annotators"]).mean().round(2))
    print("stroj  = anotatori:", (idx["stroj / machine"] == idx["anotatori / annotators"]).mean().round(2))
    neslaganje = sve.groupby("id")["vi / you"].agg(lambda s: 1 - s.value_counts().iloc[0] / len(s))
    idx["neslaganje / disagreement"] = neslaganje
    display(idx.sort_values("neslaganje / disagreement", ascending=False).head(5))'''),
    md("Napomena: Cro-FiReDa ima i oznaku *mix*, koju studenti ne mogu odabrati; te rečenice nikad se ne podudaraju.",
       "Note: Cro-FiReDa also has a *mix* label, which students cannot choose; those sentences never match."),
])

# ------------------------------------------------------------------ 11
notebook("11_hrvatski_wordnet_croatian_wordnet", "Hrvatski WordNet, ILI i SentiWordNet", "Croatian WordNet, ILI and SentiWordNet", [
    md("Put od hrvatske riječi do polariteta:\n\n"
       "1. **Croatian WordNet** u OMW 1.4 (Raffaelli i sur., 2008; Oliver i sur., 2015; CC BY 3.0): lema → sinskup, "
       "zapisan kao pomak u Princeton WordNetu 3.0.\n"
       "2. **ILI**, Collaborative Interlingual Index (Bond i sur., 2016; CC BY 4.0): pomak → jezično neovisan ID koncepta.\n"
       "3. **SentiWordNet 3.0** (Baccianella i sur., 2010): ILI → PWN 3.0 sinskup → pos, neg, obj.",
       "The route from a Croatian word to a polarity: (1) the Croatian WordNet in OMW 1.4 maps a lemma to synsets, written as "
       "Princeton WordNet 3.0 offsets; (2) the Collaborative Interlingual Index (ILI) maps each offset to a language-independent "
       "concept ID; (3) SentiWordNet 3.0 scores the PWN 3.0 synset. Slides 16–17, 21–22."),
    md("## 1. Jedna lema, svi koraci / One lemma, every step", "Every row is one sense of the lemma."),
    code('L.hr_sinskupovi("sretan")'),
    md("## 2. Što se nalazi u datotekama / What is in the files\n\nIsti put, redak po redak iz izvornih datoteka.",
       "The same route, line by line from the source files."),
    code("import os\n"
         "omw = os.path.join(L.data.CACHE, 'nltk_data', 'corpora', 'omw-1.4', 'hrv', 'wn-data-hrv.tab')\n"
         "redovi = [r for r in open(omw, encoding='utf-8') if r.rstrip().endswith('\\tsretan')]\n"
         "print('OMW (Croatian WordNet):'); print(''.join(redovi))\n"
         "to_ili, from_ili = L.ili_maps()\n"
         "pomak = redovi[0].split('\\t')[0]\n"
         "print('CILI ili-map-pwn30.tab:', to_ili[pomak], '<->', pomak)\n"
         "from nltk.corpus import wordnet as wn, sentiwordnet as swn\n"
         "s = wn.synset_from_pos_and_offset(pomak[-1], int(pomak[:8]))\n"
         "print('PWN 3.0:', s.name(), '-', s.definition())\n"
         "print('SentiWordNet:', swn.senti_synset(s.name()))"),
    md("**Zadatak:** upišite hrvatsku lemu po izboru. Ima li više značenja s različitim polaritetom?",
       "**Task:** type a Croatian lemma of your choice. Does it have senses with different polarity?"),
    code('L.hr_sinskupovi("UPIŠITE LEMU / TYPE A LEMMA")'),
    md("## 3. Polaritet riječi: prvo značenje ili prosjek / Word polarity: first sense or mean\n\n"
       "Polaritet značenja = pos − neg. Riječ može imati značenja vrlo različitog polariteta.",
       "Sense polarity = pos − neg. A word can have senses of very different polarity."),
    code("import pandas as pd\n"
         "rijeci = ['sretan', 'tužan', 'lijep', 'ružan', 'dobar', 'loš', 'strah', 'mir']\n"
         "sn = L.senticnet_hr()\n"
         "def _r(v):\n"
         "    return None if v is None else round(v, 3)\n"
         "pd.DataFrame([{\n"
         "    'lema / lemma': w,\n"
         "    'značenja / senses': len(L.hr_sinskupovi(w)),\n"
         "    'CroWN+SWN, prvo / first': _r(L.polaritet_rijeci(w, 'prvo')),\n"
         "    'CroWN+SWN, prosjek / mean': _r(L.polaritet_rijeci(w)),\n"
         "    'SenticNet-hr': (sn.loc[L.norm(w), 'intensity'] if sn is not None and L.norm(w) in sn.index else None),\n"
         "} for w in rijeci])"),
    md("Pogledajte *dobar*: koje je njegovo prvo značenje i koliki mu je polaritet?",
       "Look at *dobar*: what is its first sense, and what is its polarity?"),
    code('L.hr_sinskupovi("dobar")'),
    md("## 4. Polaritet rečenice / Sentence polarity\n\n"
       "Polaritet rečenice = zbroj polariteta riječi (prosjek značenja). Rečenice su iz testnog skupa Cro-FiReDa, s "
       "oznakom anotatora. Riječi tražimo u obliku iz teksta, pa se pronalaze samo one koje su već u osnovnom obliku.",
       "Sentence polarity = the sum of word polarities (mean over senses). The sentences are from the Cro-FiReDa test set, "
       "with the annotators' label. Words are looked up as they appear in the text, so only those already in their base "
       "form are found."),
    code("test = L.fireda('test')\n"
         "for i in [53, 46]:\n"
         "    r = test.loc[i]\n"
         "    zbroj, pogodci = L.polaritet_recenice(r.tokens)\n"
         "    print(r.text)\n"
         "    print('   oznaka anotatora / annotator label:', r.oznaka, '| polaritet / polarity:', zbroj)\n"
         "    print('   riječi / words:', [(w, round(v, 3)) for w, v in pogodci if v is not None])\n"
         "    print()"),
    md("## 5. Koliko dobro radi? / How well does it work?\n\n"
       "Sve pozitivne i negativne rečenice testnog skupa; usporedba s hrvatskim SenticNetom i većinskom klasom.",
       "All positive and negative test sentences, compared with the Croatian SenticNet and the majority class."),
    code("from sklearn.metrics import accuracy_score\n"
         "t = test[test.oznaka.isin(['pos', 'neg'])].copy()\n"
         "STUPAC = 'lemmas' if 'lemmas' in t.columns else 'tokens'\n"
         "t['crown'] = t[STUPAC].apply(lambda x: L.polaritet_recenice(x)[0])\n"
         "t['senticnet'] = t[STUPAC].apply(lambda x: L.ocijeni(x, 'hr')[0])\n"
         "oznaka = lambda v: 'pos' if v > 0 else 'neg'\n"
         "print('koristimo / using:', STUPAC, '|', len(t), 'rečenica / sentences')\n"
         "print('većinska klasa / majority class:', round(accuracy_score(t.oznaka, ['pos'] * len(t)), 3))\n"
         "print('CroWN + SentiWordNet:          ', round(accuracy_score(t.oznaka, t.crown.apply(oznaka)), 3))\n"
         "print('SenticNet-hr:                  ', round(accuracy_score(t.oznaka, t.senticnet.apply(oznaka)), 3))\n"
         "print('bez ijednog pogotka / no hit at all (CroWN):', round((t.crown == 0).mean(), 3))"),
    md("Rečenice bez ijednog pogotka dobivaju 0 i postaju *neg*. Što bi lematizacija (`scripts/lematiziraj.py`) promijenila?",
       "Sentences with no hit at all get 0 and become *neg*. What would lemmatisation (`scripts/lematiziraj.py`) change?"),
])

# ------------------------------------------------------------------ 10
notebook("10_vijesti_studija_slucaja_news_case_study", "Postaju li vijesti negativnije?", "Is news getting more negative?", [
    md("*Izborno, doma.* Prema radionici CAIS (Mello, Thakkar i Breuer). Podaci: naslovi koje je objavio @BBCBreaking u "
       "godinama 2012, 2015, 2017, 2019 i 2022 (skup iz radionice, CC BY 4.0).",
       "*Optional, homework.* After the CAIS workshop (Mello, Thakkar & Breuer). Data: headlines posted by @BBCBreaking in "
       "2012, 2015, 2017, 2019 and 2022 (the workshop dataset, CC BY 4.0)."),
    code('''import pandas as pd, matplotlib.pyplot as plt
df = L.bbc()
df["compound"] = df["Titles"].fillna("").astype(str).apply(lambda t: L.vader().polarity_scores(t)["compound"])
df["oznaka"] = pd.cut(df["compound"], [-1.01, -0.05, 0.05, 1.01], labels=["neg", "neu", "pos"], right=False)
udjeli = pd.crosstab(df["year"], df["oznaka"], normalize="index").mul(100).round(1)
udjeli'''),
    code('''udjeli.plot.bar(rot=0, title="Udio naslova po oznaci VADER-a (%) / Share of headlines by VADER label (%)")
plt.show()
print(df.groupby("year").size().rename("broj naslova / headlines"))'''),
    md("Za razmišljanje: naslovi poput *Russian plane crashes into road outside Moscow* opisuju događaj, a ne mišljenje. "
       "Što onda VADER zapravo mjeri? (slajd 2: implicitni sentiment). Napomena: radionica koristi prag 0, a ovdje "
       "prag ±0,05 koji preporučuju autori VADER-a, pa se postoci mogu razlikovati.",
       "To think about: headlines like *Russian plane crashes into road outside Moscow* describe an event, not an opinion. "
       "So what does VADER measure here? (slide 2: implicit sentiment). Note: the workshop uses a threshold of 0; this "
       "notebook uses the ±0.05 threshold recommended by the VADER authors, so the percentages can differ."),
])
