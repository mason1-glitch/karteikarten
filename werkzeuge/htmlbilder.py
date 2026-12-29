"""Schaubilder für Karten aus HTML/SVG zeichnen: handybreit, Dunkelmodus, mit verdeckten Varianten.

Ein Bildskript (z. B. bwl/quellen/zusammenfassung_schaubilder.py) baut je Schaubild ein `Bild` und ruft
`rendere(bilder, "bwl")` auf. Breite 400 px, Schrift ab 12 px – so bleibt alles auf dem Handy lesbar.

    b = Bild("kap3_zf-marketing-mix", hoehe=300)
    b.kasten(0, 0, 195, 140, "<b>Product</b>", "p", maske="p:A")    # x, y, Breite, Höhe, HTML, Klassen
    b.linie([(10, 50), (90, 50)], "teal", pfeil=True)
    b.html("…")                                                     # fließender Inhalt statt fester Positionen

maske="gruppe:X" (mehrere durch Leerzeichen): In der Variante <name>-ohne-<gruppe>.png ist das Feld
orange verdeckt und trägt die Beschriftung X. In b.html(…) dafür das Attribut data-m="gruppe:X" setzen.
Benötigt playwright mit Chromium/Chrome.
"""
import io
import os
import re
import shutil

from PIL import Image

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FARBEN = {"teal": "#7cc4cf", "rot": "#f58563", "weiss": "#dde3ea", "grau": "#8d979e", "gelb": "#ffd766"}
CSS = """
*{box-sizing:border-box} body{margin:0;background:#000;color:#e9edf0;font:14px/1.3 'Fira Sans',Inter,'DejaVu Sans',sans-serif}
section{width:400px;padding:6px;background:#000;position:relative;overflow:hidden}
.innen{position:relative;width:388px} .abs{position:absolute;display:flex;flex-direction:column;justify-content:center}
.p{background:#1d2a2c;border-radius:6px} .r{background:#33211c;border-radius:6px}
.t{background:#7cc4cf;color:#000;border-radius:6px} .k{background:#f58563;color:#000;border-radius:6px}
.w{background:#dde3ea;color:#000;border-radius:6px} .o{border:1.5px solid #7cc4cf;border-radius:6px;background:#000}
.or{border:1.5px solid #f58563;border-radius:6px;background:#000} .ow{border:1.5px solid #dde3ea;border-radius:6px;background:#000}
.c{text-align:center;align-items:center} .q{padding:7px 9px} .s{font-size:12.5px} .xs{font-size:12px} .g{color:#a9b3ba}
.te{color:#7cc4cf} .ro{color:#f58563} .ge{color:#ffd766} .hoch{writing-mode:vertical-rl;transform:rotate(180deg)}
.f{display:flex;gap:6px} .f>*{flex:1} .zeile{margin-top:6px} b{font-weight:600} .pf{text-align:center;color:#7cc4cf;font-size:19px;line-height:22px}
[data-m]{border-radius:4px} span[data-m]{display:inline-block}
.maske{position:relative;background:#f5a623!important;color:transparent!important;border-color:#f5a623!important;border-radius:4px}
.abs.maske{position:absolute} .maske *{visibility:hidden}
.maske::after{content:attr(data-x);visibility:visible;position:absolute;inset:0;display:flex;align-items:center;justify-content:center;color:#000;font:700 15px 'DejaVu Sans',sans-serif;writing-mode:horizontal-tb}
.hoch.maske::after{transform:rotate(180deg)}
"""


class Bild:
    def __init__(self, name, hoehe=None, linien_vorn=False):
        """linien_vorn: Linien liegen über den Kästen (Kästen mit z-index ab 2 bleiben darüber)."""
        self.name, self.hoehe, self.teile, self.svg, self.ebene = name, hoehe, [], [], int(linien_vorn)
        self.nur_ganz = False   # True: keine verdeckten Varianten erzeugen

    def kasten(self, x, y, b, h, text, klassen="", maske="", stil=""):
        m = f' data-m="{maske}"' if maske else ""
        self.teile.append(f'<div class="abs {klassen}"{m} style="left:{x}px;top:{y}px;width:{b}px;height:{h}px;{stil}">'
                          f'<div>{text}</div></div>')

    def linie(self, punkte, farbe="teal", pfeil=False, dicke=2, strich="", beide=False):
        f = FARBEN[farbe]
        d = "M" + " L".join(f"{x} {y}" for x, y in punkte)
        marker = (f' marker-end="url(#{farbe})"' if pfeil or beide else "") + (f' marker-start="url(#{farbe})"' if beide else "")
        self.svg.append(f'<path d="{d}" fill="none" stroke="{f}" stroke-width="{dicke}" stroke-dasharray="{strich}"{marker}/>')

    def roh(self, svg):
        self.svg.append(svg)

    def html(self, text):
        self.teile.append(text)

    def gruppen(self):
        if self.nur_ganz:
            return []
        return sorted({p.split(":")[0] for m in re.findall(r'data-m="([^"]+)"', "".join(self.teile)) for p in m.split()})

    def dokument(self):
        marker = "".join(f'<marker id="{n}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="9" markerHeight="9" '
                         f'markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{f}"/></marker>'
                         for n, f in FARBEN.items())
        h = f"height:{self.hoehe}px" if self.hoehe else ""
        svg = (f'<svg width="388" height="{self.hoehe or 0}" style="position:absolute;left:0;top:0;z-index:{self.ebene}"><defs>{marker}</defs>'
               f'{"".join(self.svg)}</svg>') if self.svg else ""
        return f'<section id="s"><div class="innen" style="{h}">{svg}{"".join(self.teile)}</div></section>'


def rendere(bilder, fach, nur=None):
    from playwright.sync_api import sync_playwright
    ordner = os.path.join(WURZEL, fach, "bilder")
    fertig = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=shutil.which("google-chrome") or shutil.which("chromium") or None)
        seite = browser.new_page(viewport={"width": 400, "height": 800}, device_scale_factor=3)
        for b in bilder:
            if nur and nur not in b.name:
                continue
            for gruppe in [None] + b.gruppen():
                seite.set_content(f"<meta charset=utf-8><style>{CSS}</style>{b.dokument()}")
                if gruppe:
                    seite.evaluate("""g => document.querySelectorAll('[data-m]').forEach(e => {
                        for (const p of e.dataset.m.split(' ')) { const [a, x] = p.split(':');
                            if (a === g) { e.classList.add('maske'); e.dataset.x = x; } } })""", gruppe)
                roh = seite.locator("#s").screenshot(type="png")
                ziel = os.path.join(ordner, b.name + (f"-ohne-{gruppe}" if gruppe else "") + ".png")
                Image.open(io.BytesIO(roh)).convert("RGB").quantize(128, dither=Image.Dither.NONE).save(ziel, optimize=True)
                fertig.append(ziel)
        browser.close()
    print(f"{len(fertig)} Bilder gezeichnet.")
    return fertig
