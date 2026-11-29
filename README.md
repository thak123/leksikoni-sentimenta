# Leksikoni sentimenta / Sentiment Lexicons

Vježbe uz predavanje *Leksikoni sentimenta* (Jezični inženjering, Filozofski fakultet Sveučilišta u Zagrebu).
Exercises for the lecture *Sentiment Lexicons* (Language Engineering, Faculty of Humanities and Social Sciences, University of Zagreb).

Sve bilježnice su dvojezične (hrvatski / engleski) i same preuzimaju podatke pri prvom pokretanju.
All notebooks are bilingual (Croatian / English) and download their own data the first time they run.

## Pokretanje / How to run

| Gdje / Where | Kako / How |
| --- | --- |
| **Srce Binder** | <https://binder.srce.hr/v2/gh/thak123/leksikoni-sentimenta/HEAD?urlpath=lab/tree/notebooks/00_postavljanje_setup.ipynb> (prijava AAI@EduHr / AAI@EduHr login). Ako piše da već imate pokrenut poslužitelj / if it says you already have a running server: <https://binder.srce.hr/jupyter/hub/home> → *Stop My Server*. |
| **mybinder.org** | Rezerva / fallback: [![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/thak123/leksikoni-sentimenta/HEAD?urlpath=lab/tree/notebooks/00_postavljanje_setup.ipynb) |
| **Srce JupyterLab (AAI@EduHr)** | Otvorite bilo koju bilježnicu iz ovog repozitorija i pokrenite prvu ćeliju: ona klonira repozitorij i instalira pakete. / Open any notebook from this repository and run the first cell: it clones the repository and installs the packages. |
| **Google Colab** | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/thak123/leksikoni-sentimenta/blob/main/notebooks/00_postavljanje_setup.ipynb) |
| **Vlastito računalo / Your own computer** | `pip install -r binder/requirements.txt`, zatim/then `jupyter lab` |

Binder ne sprema vaš rad. Preuzmite sve što želite zadržati. / Binder does not save your work. Download anything you want to keep.

## Bilježnice / Notebooks

| Bilježnica / Notebook | Slajdovi / Slides | Sadržaj / Contents |
| --- | --- | --- |
| `00_postavljanje_setup` | 1–3 | Provjera okruženja, preuzimanje podataka / environment check, data download |
| `01_sto_je_leksikon_what_is_a_lexicon` | 3–6 | Jedna riječ u svim leksikonima; od teksta do oznake / one word in every lexicon; text to label |
| `02_mnijenje_i_razine_opinions_and_levels` | 7–8 | Petorka mnijenja, razine, aspekt (izborno) / opinion 5-tuple, levels, aspect (optional) |
| `03_pregled_leksikona_lexicon_tour` | 13–15 | Veličina i pokrivenost / size and coverage |
| `04_sentiwordnet` | 16–17, 21–22 | Širenje sjemena, značenja, Lesk / seed expansion, senses, Lesk |
| `05_senticnet_hrvatski_croatian` | 18, 23–25 | Hrvatski SenticNet; NRC emocije / Croatian SenticNet; NRC emotions |
| `06_pomaci_valencije_valence_shifters` | 20, 25 | Negacija i pojačivači / negation and intensifiers |
| `07_izgradi_klasifikator_build_a_classifier` | 3, 26–28 | Klasifikator za hrvatski; logistička regresija i LIME / Croatian classifier; logistic regression and LIME |
| `08_ti_protiv_leksikona_you_vs_the_lexicon` | 26 | Ocijenite 30 rečenica i usporedite se sa strojem / rate 30 sentences, compare with the machine |
| `09_nastavnik_razred_teacher_class` | – | Samo nastavnik: slaganje razreda / teacher only: class agreement |
| `10_vijesti_studija_slucaja_news_case_study` | – | Izborno: postaju li vijesti negativnije? / optional: is news getting more negative? |
| `11_hrvatski_wordnet_croatian_wordnet` | 16–17, 21–22 | Hrvatski WordNet → ILI → SentiWordNet; polaritet riječi i rečenice / Croatian WordNet → ILI → SentiWordNet; word and sentence polarity |

## Podaci i licence / Data and licences

Podaci se ne nalaze u repozitoriju; preuzimaju se pri pokretanju (`lexsent.preuzmi()`).
The data is not stored in this repository; it is downloaded at runtime (`lexsent.preuzmi()`).

| Resurs / Resource | Izvor / Source | Licenca / Licence |
| --- | --- | --- |
| Cro-FiReDa | Thakkar, G., Mikelić Preradović, N., Tadić, M. (2023). Croatian Film Review Dataset (Cro-FiReDa): A Sentiment Annotated Dataset of Film Reviews. *SlavicNLP 2023*, 25–31. <https://aclanthology.org/2023.bsnlp-1.4/> | MIT |
| Sentence polarity dataset v1.0 | Pang, B., Lee, L. (2005). Seeing stars. *ACL 2005*, 115–124. <https://aclanthology.org/P05-1015/> (via NLTK) | vidi izvor / see source |
| VADER | Hutto, C., Gilbert, E. (2014). VADER. *ICWSM 2014*. <https://github.com/cjhutto/vaderSentiment> | MIT |
| SentiWordNet 3.0 | Baccianella, S., Esuli, A., Sebastiani, F. (2010). *LREC 2010*. (via NLTK) | vidi izvor / see source |
| Opinion lexicon | Hu, M., Liu, B. (2004). Mining and summarizing customer reviews. *KDD 2004*. (via NLTK) | vidi izvor / see source |
| WordNet 3.0 | Princeton University (via NLTK) | WordNet licence |
| Croatian WordNet (OMW 1.4) | Raffaelli, I., Bekavac, B., Agić, Ž., Tadić, M. (2008). Building Croatian WordNet. *GWC 2008*, 349–359; Oliver, A., Šojat, K., Srebačić, M. (2015). Automatic Expansion of Croatian Wordnet. *CALS 2015*. <https://omwn.org/omw1.html> (via NLTK) | CC BY 3.0 |
| CILI, ili-map-pwn30.tab | Bond, F., Vossen, P., McCrae, J., Fellbaum, C. (2016). CILI: the Collaborative Interlingual Index. *GWC 2016*, 50–57. <https://github.com/globalwordnet/cili> | CC BY 4.0 |
| SenticNet (hr) | <https://sentic.net/downloads/>; Cambria, E. et al. (2022). SenticNet 7. *LREC 2022*. | provjerite uvjete / check the terms |
| NRC Emotion Lexicon | Mohammad, S., Turney, P. (2013). *Computational Intelligence* 29(3). Datoteka iz / file from <https://github.com/metalcorebear/NRCLex> | samo istraživanje / research use only |
| BBC headlines | Mello, C., Thakkar, G., Breuer, J. *Introduction to Sentiment Analysis* (CAIS). <https://github.com/caiocmello/Introduction-to-SA-Training-CAIS> | CC BY 4.0 |

Bilježnice 06 i 10 preuzimaju primjere i studiju slučaja iz radionice *Introduction to Sentiment Analysis: Potentials and limitations* (Mello, Thakkar i Breuer, CAIS, CC BY 4.0).
Notebooks 06 and 10 reuse examples and the case study from the *Introduction to Sentiment Analysis: Potentials and limitations* workshop (Mello, Thakkar & Breuer, CAIS, CC BY 4.0).

## Za nastavnika / For the teacher

- **Rečenice za ocjenjivanje / rating sentences:** `data/ocjenjivanje_indeksi.csv` sadrži samo indekse redaka u Cro-FiReDa (test) i Pang & Lee; tekst se učitava pri pokretanju. Odabrane su nasumično (seed 2026), stratificirano po oznaci, duljine 6–22 riječi, bez rečenica o samoubojstvu ili nasilju. / holds only row indices into Cro-FiReDa (test) and Pang & Lee; the text is loaded at runtime. Chosen at random (seed 2026), stratified by label, 6–22 words, excluding sentences about suicide or violence.
- **Oznake Cro-FiReDa / Cro-FiReDa labels:** `lexsent/datasets.py` pretpostavlja 0 = neg, 1 = neu, 2 = pos, 3 = mix. Potvrditi s autorima skupa. / assumes 0 = neg, 1 = neu, 2 = pos, 3 = mix. To be confirmed with the dataset authors.
- **Leme / lemmas:** `python scripts/lematiziraj.py` (CLASSLA) na vlastitom računalu stvara `data/fireda_<split>_leme.tsv`; bilježnica 07 ih tada koristi. / on your own computer creates `data/fireda_<split>_leme.tsv`; notebook 07 then uses them.
- **SenticNet:** zadano se preuzima s `https://sentic.net/senticnet_hr.zip`. Vlastitu adresu postavite varijablom `SENTICNET_HR_URL`, ili lokalnu datoteku stavite u `data/senticnet_hr.csv` (ne objavljuje se, vidi `.gitignore`). / downloaded by default from sentic.net. Set your own URL with `SENTICNET_HR_URL`, or put a local file at `data/senticnet_hr.csv` (not published, see `.gitignore`).
- **Izmjene bilježnica / editing notebooks:** bilježnice generira `scripts/izgradi_biljeznice.py`. / the notebooks are generated by `scripts/izgradi_biljeznice.py`.

Kod / code: MIT licenca / MIT licence (vidi/see `LICENSE`).
