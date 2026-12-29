"""Schaubilder aus einem Foliensatz (PDF) ausschneiden und maskierte Varianten erzeugen.

Die Bildliste steht in einer YAML-Datei je Kapitel (z. B. bwl/quellen/kap1-2_bilder.yaml):

    fach: bwl
    dpi: 300            # Auflösung beim Rendern (alle Koordinaten beziehen sich darauf)
    max_breite: 1600    # fertige PNGs werden höchstens so breit
    bilder:
      - name: kap1_bezugsrahmen       # Dateiname ohne .png
        folie: 11
        ausschnitt: [290, 515, 3190, 2270]          # x0, y0, x1, y1 – oder eine Liste
                                                    # solcher Rechtecke (werden untereinander gesetzt)
        masken:                                     # optional: je Maske ein weiteres PNG
          beschaffungsmarkt: [372, 1000, 502, 1680] # -> kap1_bezugsrahmen-ohne-beschaffungsmarkt.png
          personal: [[700, 840, 960, 940], [1105, 840, 1490, 940]]  # mehrere Rechtecke = ein Feld
          maerkte: {A: [372, 1000, 502, 1680], B: [2980, 1000, 3110, 1680]}  # mehrere Felder in einem
                                                    # Bild, jedes mit eigener Beschriftung statt „?“

Weitere optionale Schlüssel (für PDFs mit sauberer Vektorgrafik, z. B. eigene Zusammenfassungen):
    dunkel: true            Helligkeit umkehren (Farbtöne bleiben) – passend zum Dunkelmodus der App
    koordinaten_dpi: 100    alle Koordinaten sind bei dieser Auflösung gemessen (Standard: dpi)
    je Bild  dpi: 700       eigene Auflösung, z. B. für kleine Symbole

Aufruf (aus dem Repo-Wurzelordner):

    python3 werkzeuge/folienbilder.py bwl/quellen/kap1-2_bilder.yaml --skript /pfad/zum/skript.pdf

Das Skript-PDF bleibt außerhalb dieses öffentlichen Repos (es liegt im privaten Repo „studium“).
Koordinaten findet man z. B. mit `pdftotext -bbox-layout` (pt × dpi/72) oder per Tesseract-TSV.
"""
import argparse
import os
import subprocess
import sys
import tempfile

import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFont

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASKE_FUELLUNG = "#f5a623"  # Orange aus stil.py
MASKE_RAND = "#000000"
SCHRIFT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def rendere_folie(pdf, folie, dpi, ordner):
    ziel = os.path.join(ordner, f"f{folie:03d}_{dpi}")
    pfad = ziel + ".png"
    if not os.path.exists(pfad):
        subprocess.run(
            ["pdftoppm", "-r", str(dpi), "-png", "-singlefile", "-f", str(folie), "-l", str(folie), pdf, ziel],
            check=True,
        )
    return Image.open(pfad).convert("RGB")


# OKLab: Helligkeit umkehren, ohne den Farbton zu verändern
_M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566],
                [0.0883024619, 0.2817188376, 0.6299787005]])
_M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099],
                [0.0259040371, 0.7827717662, -0.8086757660]])


def dunkelmodus(bild):
    """Weiß wird schwarz, dunkle Schrift hell; helle Flächen bleiben als dunkle Tönung erkennbar."""
    c = np.asarray(bild, dtype=np.float32) / 255
    linear = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    lab = np.cbrt(linear @ _M1.T) @ _M2.T
    x = np.clip(1 - lab[..., 0], 0, 1)
    x[x < 0.004] = 0
    lab[..., 0] = np.clip(1.03 * x ** 0.45, 0, 0.97)
    linear = np.clip(((lab @ np.linalg.inv(_M2).T) ** 3) @ np.linalg.inv(_M1).T, 0, 1)
    c = np.where(linear <= 0.0031308, linear * 12.92, 1.055 * linear ** (1 / 2.4) - 0.055)
    return Image.fromarray((np.clip(c, 0, 1) * 255).round().astype(np.uint8))


def als_rechtecke(wert):
    """[x0,y0,x1,y1] oder [[...], [...]] -> Liste von Rechtecken."""
    if isinstance(wert[0], (int, float)):
        return [list(wert)]
    return [list(r) for r in wert]


def schrift(groesse):
    try:
        return ImageFont.truetype(SCHRIFT, groesse)
    except OSError:
        return ImageFont.load_default()


def als_felder(wert, faktor=1.0):
    """Maske -> Liste (Beschriftung, Rechteck); ein dict gibt jedem Feld seine Beschriftung, sonst „?“."""
    paare = wert.items() if isinstance(wert, dict) else [("?", wert)]
    return [(str(text), [round(v * faktor) for v in r]) for text, w in paare for r in als_rechtecke(w)]


def maskiere(bild, felder):
    bild = bild.copy()
    zeichnen = ImageDraw.Draw(bild)
    for text, (x0, y0, x1, y1) in felder:
        zeichnen.rectangle([x0, y0, x1, y1], fill=MASKE_FUELLUNG, outline=MASKE_RAND, width=5)
        groesse = int(max(28, min(140, (y1 - y0) * 0.75, (x1 - x0) * 0.75)))
        f = schrift(groesse)
        bx0, by0, bx1, by1 = zeichnen.textbbox((0, 0), text, font=f)
        zeichnen.text(
            ((x0 + x1) / 2 - (bx1 - bx0) / 2 - bx0, (y0 + y1) / 2 - (by1 - by0) / 2 - by0),
            text, fill="#000000", font=f,
        )
    return bild


def schneide(seite, ausschnitte, dunkel=False):
    """Ausschnitte der Seite, auf Wunsch gleich im Dunkelmodus."""
    teile = [seite.crop(tuple(r)) for r in ausschnitte]
    return [dunkelmodus(t) for t in teile] if dunkel else teile


def baue(teile, ausschnitte, felder=None, grund="white"):
    """Maskiert die Ausschnitte (Felder in Seitenkoordinaten) und setzt sie untereinander."""
    if felder:
        teile = [maskiere(t, [(text, (x0 - r[0], y0 - r[1], x1 - r[0], y1 - r[1]))
                              for text, (x0, y0, x1, y1) in felder])
                 for t, r in zip(teile, ausschnitte)]
    if len(teile) == 1:
        return teile[0]
    luecke = 24
    breite = max(t.width for t in teile)
    hoehe = sum(t.height for t in teile) + luecke * (len(teile) - 1)
    gesamt = Image.new("RGB", (breite, hoehe), grund)
    y = 0
    for t in teile:
        gesamt.paste(t, (0, y))
        y += t.height + luecke
    return gesamt


def speichere(bild, pfad, max_breite):
    if bild.width > max_breite:
        h = round(bild.height * max_breite / bild.width)
        bild = bild.resize((max_breite, h), Image.LANCZOS)
    bild.save(pfad, optimize=True)
    return pfad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--skript", required=True, help="Pfad zum Skript-PDF (nicht im Repo)")
    ap.add_argument("--nur", help="nur dieses Bild (name) erzeugen")
    args = ap.parse_args()

    spec = yaml.safe_load(open(args.spec, encoding="utf-8"))
    dpi = spec.get("dpi", 300)
    max_breite = spec.get("max_breite", 1600)
    ziel_ordner = os.path.join(WURZEL, spec["fach"], "bilder")
    os.makedirs(ziel_ordner, exist_ok=True)

    erzeugt = []
    with tempfile.TemporaryDirectory() as tmp:
        for b in spec["bilder"]:
            if args.nur and b["name"] != args.nur:
                continue
            bild_dpi = b.get("dpi", dpi)
            faktor = bild_dpi / spec["koordinaten_dpi"] if spec.get("koordinaten_dpi") else 1.0
            seite = rendere_folie(args.skript, b["folie"], bild_dpi, tmp)
            grund = "black" if spec.get("dunkel") else "white"
            ausschnitte = [r for _, r in als_felder(b["ausschnitt"], faktor)]
            teile = schneide(seite, ausschnitte, spec.get("dunkel", False))
            del seite
            erzeugt.append(speichere(baue(teile, ausschnitte, grund=grund),
                                     os.path.join(ziel_ordner, b["name"] + ".png"), max_breite))
            for feld, maske in (b.get("masken") or {}).items():
                pfad = os.path.join(ziel_ordner, f"{b['name']}-ohne-{feld}.png")
                erzeugt.append(speichere(baue(teile, ausschnitte, als_felder(maske, faktor), grund), pfad, max_breite))
    for p in erzeugt:
        print(os.path.relpath(p, WURZEL))
    print(f"{len(erzeugt)} Bilder erzeugt.", file=sys.stderr)


if __name__ == "__main__":
    main()
