"""Prikaz: isticanje riječi i okvir za unos / display: word highlighting and a text box."""
import html

from .scoring import ocijeni


def _colour(v):
    if v is None:
        return "transparent"
    a = min(abs(v) / (1.0 if abs(v) <= 1 else 4.0), 1.0) * 0.6 + 0.15
    return "rgba(27,42,65,%.2f)" % a if v > 0 else "rgba(176,74,60,%.2f)" % a


def istakni(lemmas, lang="hr", negacija=True):
    """Oboji svaku riječ prema ocjeni / colour every word by its score.
    Plavo = pozitivno, crveno = negativno, podcrtano = negacija.
    Blue = positive, red = negative, underlined = negator."""
    from IPython.display import HTML
    total, hits = ocijeni(lemmas, lang, negacija=negacija)
    spans = []
    for w, v, tag in hits:
        style = "padding:2px 6px;margin:2px;border-radius:4px;display:inline-block;"
        style += "background:%s;" % _colour(v)
        if v is not None:
            style += "color:white;"
        if tag == "neg":
            style += "text-decoration:underline;font-weight:bold;"
        title = "" if v is None else "%+.3f%s" % (v, " (okrenuto / flipped)" if tag == "flip" else "")
        spans.append('<span style="%s" title="%s">%s%s</span>' % (
            style, title, html.escape(str(w)),
            "" if v is None else "<sub> %+.2f</sub>" % v))
    lab = "pozitivno / positive" if total > 0 else "negativno / negative" if total < 0 else "neutralno / neutral"
    return HTML('<div style="font-family:sans-serif;font-size:15px;line-height:2">%s'
                '<div style="margin-top:6px"><b>Zbroj / sum: %+.3f</b> → %s</div></div>'
                % (" ".join(spans), total, lab))


highlight = istakni


def unos(lang="hr", negacija=True, primjer=None):
    """Okvir za unos rečenice (radi u Binderu, Jupyteru i Colabu).
    Text box for your own sentence (works in Binder, Jupyter and Colab).
    Za hrvatski upišite leme / for Croatian type lemmas: 'film ne biti dosadan'."""
    import ipywidgets as w
    from IPython.display import display
    box = w.Text(value=primjer or ("film nije dosadan" if lang == "hr" else "the movie is not boring"),
                 description="Rečenica:", layout=w.Layout(width="70%"))
    btn = w.Button(description="Ocijeni / Score", button_style="primary")
    neg = w.Checkbox(value=negacija, description="negacija / negation")
    out = w.Output()

    def go(_=None):
        out.clear_output()
        with out:
            display(istakni(box.value, lang, negacija=neg.value))
    btn.on_click(go)
    display(w.HBox([box, btn, neg]), out)
    go()


text_box = unos
