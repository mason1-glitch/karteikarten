"""Karteikarten aus einer YAML-Quelle bauen und prüfen (StudyCards-CSV).

Quelle je Kapitel, z. B. bwl/quellen/kap1-2_karten.yaml:

    fach: bwl
    csv: bwl/karten/kap1-2_einleitung-grundlagen.csv
    matrix: bwl/quellen/kap1-2_abdeckung.md
    titel: BWL Kapitel 1–2
    ausgelassen:   [{folien: "1–5", grund: "Organisatorisches"}]
    inhalte:       [{id: f27.wirtschaften, folie: 27, text: "Definition Wirtschaften"}]
    wiederholungsfragen: [{id: W01, folie: 22, frage: "Was ist wirtschaften?", braucht: [f27.wirtschaften]}]
    karten:
      - typ: definition            # siehe TYPEN
        folien: [27]
        deckt: [f27.wirtschaften]  # Inhalte aus der Liste oben
        w: W01                     # nur bei Musterantworten zu Wiederholungsfragen
        frage: |-
          Definiere **Wirtschaften**.
        antwort: |-
          „Wirtschaften ist …“      # „…“ = Wortlaut des Skripts (wird geprüft)
        rechnung: [...]            # optional, wird nachgerechnet (siehe RECHNER)

Bilder: {{bild:<datei ohne .png>|Beschreibung}} wird zum Raw-Link auf <fach>/bilder/.
Code: ```sprache … ```-Blöcke werden zu farbigen Bildern (werkzeuge/codebilder.py).
Die Folienangabe (*F. …*) hängt das Werkzeug an jede Antwort an.

Aufrufe (aus dem Repo-Wurzelordner):
    python3 werkzeuge/karten.py bauen   bwl/quellen/kap1-2_karten.yaml
    python3 werkzeuge/karten.py pruefen bwl/quellen/kap1-2_karten.yaml --skript skript.pdf [--urls] [--bericht datei.md]
    python3 werkzeuge/karten.py liste   bwl/quellen/kap1-2_karten.yaml > karten.md   (Übersicht zum Gegenlesen)

`bauen` prüft Aufbau, Abdeckung, LaTeX-Reste und Rechnungen und schreibt CSV + Abdeckungsmatrix.
`pruefen` vergleicht zusätzlich jedes „Zitat“ per difflib mit dem Folientext (pdftotext, bei
Bildfolien Tesseract-OCR) und testet mit --urls, ob alle Bild-Links erreichbar sind.

Karten aus einer Zusammenfassung (z. B. bwl/quellen/kap3_zusammenfassung_karten.yaml): zusätzliche Schlüssel
    folien_praefix: "Zsf. S."   Fußzeile nennt Seiten statt Folien (folien = Seitenzahl im PDF aus --skript)
    fragen_titel: "Selbsttest"  Überschrift der Wiederholungsfragen in der Abdeckungsmatrix
  je Karte:
    stern: true                 „★“ vor der Frage: Inhalt ist gelb markiert, muss auswendig sitzen
    rechnung: [{art: formel, formel: "4.1/39*100", ergebnis: "10,5 %"}]   beliebige Grundrechnung

Programmier-Karten (z. B. ingenieurinformatik1/quellen/): zusätzliche Schlüssel
    id_praefix: "K01."          Karten-IDs K01.001, K01.002 … (eindeutig über mehrere Kapitel)
    min_typen: 2                jedes Inhalt/Konzept braucht Karten von mind. 2 verschiedenen Typen
    max_codezeilen: 8           kein Python-Block auf einer Karte länger als 8 Zeilen
    keine_janein: true          Fragen, die mit „Ist/Gibt es/Kann …“ beginnen, sind Fehler
    inhalte: [{id: …, text: …, gewicht: 1–3, folie: "74–75", aufgaben: "1.2, 2.4"}]
  je Karte:
    folien: [74]  und/oder  aufgaben: ["1.2"]   (Fußzeile: *F. 74 · Aufg. 1.2*; F. = PDF-Seite)
    quelle: "Laborskript Dictionaries F. 6"   freie Quellenangabe für Material außerhalb des Skripts
                                (Laborfolien, Laboraufgabe, Level-Konzept); ersetzt oder ergänzt folien
    inhalte: … konstrukte: [kw:try, call:time.time]   Sprachelemente für werkzeuge/inventar.py
    tests:                      jeder ```python-Block wird ausgeführt (Blöcke über Frage+Antwort
      - {p: 1, t: 1}            durchgezählt): Python-Block 1 → Bildschirm == Text-Block 1
      - {p: 2}                  (Bildschirm = stdout, bei Absturz + letzte Zeile der Fehlermeldung;
                                Leerzeichen am Zeilenende zählen nicht – im Bild unsichtbar);
                                ohne t: muss fehlerfrei laufen. Optional je Test: eingabe (stdin),
                                dateien {name: inhalt | "t2" = Text-Block 2}, jupyter: true (display()),
                                abbruch: "SyntaxError" (muss mit dieser Fehlerart abbrechen; für Meldungen,
                                deren Wortlaut je nach Python-Version abweicht – die Karte nennt dann nur die Art),
                                nicht_ausfuehren: "Grund" (nur für Endlosschleifen u. Ä.; erscheint im Protokoll).
    Python-Blöcke mit ___ (Lücke) werden nicht ausgeführt; alle anderen brauchen einen Test.
    python3 werkzeuge/karten.py code <yaml> [--python /pfad/python3.9 --python /pfad/python3.13]
"""
import argparse
import ast
import collections
import csv
import difflib
import io
import operator
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from codebilder import code_einsetzen  # Code-Blöcke → farbige Bilder (werkzeuge/codebilder.py)

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_RAW = "https://raw.githubusercontent.com/mason1-glitch/karteikarten/main"

TYPEN = {
    "definition": "Definition (Begriff → Wortlaut)",
    "rueckwaerts": "Definition rückwärts (Wortlaut → Begriff)",
    "formel": "Formel/Kennzahl",
    "aufzaehlung": "Aufzählung vollständig",
    "luecke": "Aufzählung zerlegt (Lückenkarte)",
    "fakt": "Einzelfakt",
    "verwechslung": "Verwechslungskarte",
    "falle": "Klausurfalle",
    "anwendung": "Anwendung (Fall → Einordnung)",
    "rechnen": "Rechenkarte",
    "skizze": "Skizze zeichnen",
    "maske": "Schaubild mit verdecktem Feld",
    "unstimmigkeit": "Unstimmigkeit im Skript",
    "klausurfrage": "Musterantwort Wiederholungsfrage",
    # Programmier-Karten
    "begriff": "Begriff ↔ Erklärung",
    "code_luecke": "Lückentext im Code",
    "code_ausgabe": "Was gibt der Code aus?",
    "code_fehler": "Finde den Fehler",
    "code_schreiben": "Schreib Code, der …",
    "unterschied": "Was ist der Unterschied …?",
    "begruenden": "Warum so? (Entscheidung begründen)",
    "trace": "Trace-Tabelle (Werte Schritt für Schritt)",
}

JANEIN = re.compile(r"^\W*(Ist|Sind|Gibt es|Kann|Können|Darf|Dürfen|Muss|Müssen|Hat|Haben|Wird|Werden|Stimmt|"
                    r"Funktioniert|Läuft|Führt|Liefert|Bleibt|Ändert|Erzeugt|Gehört|Braucht|Lässt)\b")

LATEX_MUSTER = [r"\$", r"\\frac", r"\\cdot", r"\\times", r"\\text", r"\\\(", r"\\\[", r"\^\{", r"_\{",
                r"\\le\b", r"\\ge\b", r"\\approx", r"\\sum", r"\\varnothing", r"\\emptyset"]


# ---------------------------------------------------------------- Laden und Aufbereiten

def lade(pfad):
    with open(pfad, encoding="utf-8") as f:
        q = yaml.safe_load(f)
    q.setdefault("wiederholungsfragen", [])
    praefix = q.get("id_praefix", "K")
    for i, k in enumerate(q["karten"], 1):
        k["id"] = f"{praefix}{i:03d}"
        k["_folien_praefix"] = q.get("folien_praefix", "F.")
    return q


def fusszeile(k):
    teile = []
    if k.get("folien"):
        teile.append(folien_text(k["folien"], k.get("_folien_praefix", "F.")))
    if k.get("aufgaben"):
        teile.append("Aufg. " + ", ".join(str(a) for a in k["aufgaben"]))
    if k.get("quelle"):
        teile.append(k["quelle"])
    return " · ".join(teile)


def folien_text(folien, praefix="F."):
    f = sorted(set(folien))
    if len(f) == 1:
        return f"{praefix} {f[0]}"
    if f == list(range(f[0], f[-1] + 1)) and len(f) > 2:
        return f"{praefix} {f[0]}–{f[-1]}"
    return f"{praefix} " + ", ".join(str(x) for x in f)


def bilder_einsetzen(text, fach):
    def ersetze(m):
        name, _, alt = m.group(1).partition("|")
        return f"![{alt or name}]({REPO_RAW}/{fach}/bilder/{name}.png)"
    return re.sub(r"\{\{bild:([^}]+)\}\}", ersetze, text)


def felder(q, k):
    frage = code_einsetzen(bilder_einsetzen(k["frage"].strip(), q["fach"]), q["fach"])
    antwort = code_einsetzen(bilder_einsetzen(k["antwort"].strip(), q["fach"]), q["fach"])
    if k.get("stern"):
        frage = "★ " + frage
    antwort += f"\n\n*{fusszeile(k)}*"
    return frage, antwort


def bildnamen(text):
    return re.findall(r"\{\{bild:([^}|]+)", text)


# ---------------------------------------------------------------- Code-Blöcke ausführen

BLOCK_RE = re.compile(r"^```[ \t]*(?P<sprache>[\w+#.-]*)[ \t]*\n(?P<code>.*?)\n?^```[ \t]*$", re.M | re.S)
PYTHON = ("", "python", "py", "python3")


def code_bloecke(k):
    """Python- und Text-Blöcke einer Karte (Frage, dann Antwort) in Reihenfolge."""
    pb, tb = [], []
    for feld in ("frage", "antwort"):
        for m in BLOCK_RE.finditer(k.get(feld) or ""):
            code = m["code"].rstrip("\n")
            if m["sprache"].lower() in PYTHON:
                pb.append(code)
            elif m["sprache"].lower() == "text":
                tb.append(code)
    return pb, tb


def fuehre_aus(code, python, eingabe="", dateien=None, jupyter=False):
    """Code wie ein Skript ausführen. Rückgabe: Bildschirmtext (stdout, bei Absturz + letzte Fehlerzeile), ok."""
    with tempfile.TemporaryDirectory() as tmp:
        for name, inhalt in (dateien or {}).items():
            with open(os.path.join(tmp, name), "w", encoding="utf-8", newline="") as f:
                f.write(inhalt)
        with open(os.path.join(tmp, "karte.py"), "w", encoding="utf-8") as f:
            f.write(code + "\n")
        if jupyter:
            befehl = [python, "-c", "import builtins, runpy; builtins.display = lambda *a, **k: None; "
                                    "runpy.run_path('karte.py', run_name='__main__')"]
        else:
            befehl = [python, "karte.py"]
        umg = dict(os.environ, MPLBACKEND="Agg", PYTHONIOENCODING="utf-8", PLOTLY_RENDERER="json")
        r = subprocess.run(befehl, cwd=tmp, input=eingabe, capture_output=True, text=True, timeout=120, env=umg,
                           encoding="utf-8")
    if r.returncode == 0:
        return r.stdout, True
    letzte = [z for z in r.stderr.splitlines() if z.strip()]
    return r.stdout + (letzte[-1] if letzte else ""), False


def zeilen_ohne_endleerzeichen(text):
    """Vergleichsform: Leerzeichen am Zeilenende sind im Bild unsichtbar und zählen nicht."""
    return [z.rstrip() for z in text.rstrip("\n").split("\n")]


def pruefe_code(q, pythons):
    """Alle Tests ausführen. Rückgabe: Fehlerliste, Protokollzeilen."""
    fehler, protokoll = [], []
    for k in q["karten"]:
        pb, tb = code_bloecke(k)
        for t in k.get("tests", []) or []:
            code = pb[t["p"] - 1]
            if t.get("nicht_ausfuehren"):
                protokoll.append(f"{k['id']} P{t['p']} nicht ausgeführt: {t['nicht_ausfuehren']}")
                continue
            dateien = {}
            for name, inhalt in {**k.get("dateien", {}), **t.get("dateien", {})}.items():
                m = re.fullmatch(r"t(\d+)", str(inhalt))
                dateien[name] = tb[int(m.group(1)) - 1] + "\n" if m else inhalt
            for py in pythons:
                ist, ok = fuehre_aus(code, py, t.get("eingabe", ""), dateien, t.get("jupyter", False))
                version = subprocess.run([py, "-c", "import sys; print(sys.version.split()[0])"],
                                         capture_output=True, text=True).stdout.strip()
                if "abbruch" in t:
                    letzte = ist.splitlines()[-1] if ist.strip() else ""
                    gleich = not ok and letzte.startswith(t["abbruch"] + ":")
                    protokoll.append(f"{k['id']} P{t['p']} bricht mit {t['abbruch']} ab (Python {version}): "
                                     f"{'OK' if gleich else 'FEHLER'}")
                    if not gleich:
                        fehler.append(f"{k['id']} P{t['p']} (Python {version}): erwartet {t['abbruch']}, "
                                      f"tatsächlich: {letzte or 'kein Fehler'}")
                elif "t" in t:
                    soll = tb[t["t"] - 1]
                    gleich = zeilen_ohne_endleerzeichen(ist) == zeilen_ohne_endleerzeichen(soll)
                    protokoll.append(f"{k['id']} P{t['p']}→T{t['t']} (Python {version}): "
                                     f"{'OK' if gleich else 'FEHLER'}")
                    if not gleich:
                        fehler.append(f"{k['id']} P{t['p']} (Python {version}): Karte sagt\n{soll}\n--- tatsächlich:\n"
                                      f"{ist.rstrip()}")
                else:
                    protokoll.append(f"{k['id']} P{t['p']} läuft (Python {version}): {'OK' if ok else 'FEHLER'}")
                    if not ok:
                        fehler.append(f"{k['id']} P{t['p']} (Python {version}) bricht ab: {ist.splitlines()[-1]}")
    return fehler, protokoll


# ---------------------------------------------------------------- Rechner (unabhängige Nachrechnung)

def zahl(s):
    """Erste Zahl im deutschen Format aus einem Text (1.234,5 → 1234.5; −0,3 → -0.3)."""
    m = re.search(r"[−-]?\d[\d.]*(?:,\d+)?", s)
    if not m:
        raise ValueError(f"keine Zahl in {s!r}")
    t = m.group(0).replace("−", "-").replace(".", "").replace(",", ".")
    return float(t)


def nachkommastellen(s):
    m = re.search(r"\d[\d.]*(?:,(\d+))?", s)
    return len(m.group(1)) if m and m.group(1) else 0


def kmu_klasse(b, u, bs):
    """EU-Abgrenzung F. 41: Beschäftigte UND (Umsatz ODER Bilanzsumme); Rest = groß."""
    if b < 10 and (u <= 2 or bs <= 2):
        return "Kleinstunternehmen"
    if b <= 49 and (u <= 10 or bs <= 10):
        return "kleines Unternehmen"
    if b <= 249 and (u <= 50 or bs <= 43):
        return "mittleres Unternehmen"
    return "Großunternehmen"


def mitbestimmung(b, montan=False, rechtsform="AG"):
    """F. 46 (Kapitalgesellschaften/eG)."""
    if montan and b >= 1000 and rechtsform != "eG":
        return "volle Parität"
    if b > 2000:
        return "Unterparität"
    if 500 < b < 2000:
        return "Drittelparität"
    return "keine"


_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.USub: operator.neg}


def rechne(ausdruck):
    """Grundrechnung mit Zahlen und + − * / ( ) auswerten, z. B. "2500/150 + 9.7"."""
    def wert(k):
        if isinstance(k, ast.Expression):
            return wert(k.body)
        if isinstance(k, ast.Constant) and isinstance(k.value, (int, float)):
            return k.value
        if isinstance(k, ast.BinOp) and type(k.op) in _OPS:
            return _OPS[type(k.op)](wert(k.left), wert(k.right))
        if isinstance(k, ast.UnaryOp) and type(k.op) in _OPS:
            return _OPS[type(k.op)](wert(k.operand))
        raise ValueError(f"nicht erlaubt in Formel: {ausdruck}")
    return wert(ast.parse(ausdruck, mode="eval"))


RECHNER = {
    "formel": lambda r: rechne(str(r["formel"])),
    "effizienz": lambda r: r["erfolg"] / r["aufwand"],
    "produktivitaet": lambda r: r["output"] / r["input"],
    "wirtschaftlichkeit": lambda r: r["ertrag"] / r["aufwand"],
    "gewinn": lambda r: r["erloese"] - r["kosten"],
    "rentabilitaet": lambda r: 100 * r["gewinn"] / (
        r["kapital"] if "kapital" in r else (r["kapital_anfang"] + r["kapital_ende"]) / 2),
    "prozentpunkte": lambda r: r["neu"] - r["alt"],
    "aenderung_prozent": lambda r: 100 * (r["neu"] - r["alt"]) / r["alt"],
    "kmu": lambda r: kmu_klasse(r["beschaeftigte"], r["umsatz"], r["bilanzsumme"]),
    "mitbestimmung": lambda r: mitbestimmung(r["beschaeftigte"], r.get("montan", False), r.get("rechtsform", "AG")),
}


def pruefe_rechnung(k):
    fehler, protokoll = [], []
    eintraege = k.get("rechnung") or []
    if isinstance(eintraege, dict):
        eintraege = [eintraege]
    _, antwort = k["frage"], k["antwort"]
    for r in eintraege:
        art = r["art"]
        soll = str(r["ergebnis"])
        ist = RECHNER[art](r)
        if isinstance(ist, str):
            ok = ist.lower() == soll.lower()
            protokoll.append(f"{k['id']} {art}: Code = {ist} | Karte = {soll} → {'OK' if ok else 'FEHLER'}")
        else:
            stellen = nachkommastellen(soll)
            ok = abs(round(ist, stellen) - zahl(soll)) < 1e-9
            protokoll.append(f"{k['id']} {r.get('formel', art)}: Code = {ist:.10g} | Karte = {soll} → {'OK' if ok else 'FEHLER'}")
        if not ok:
            fehler.append(f"{k['id']}: Rechnung {art} ergibt {ist}, Karte sagt {soll}")
        if soll not in antwort:
            fehler.append(f"{k['id']}: Ergebnis „{soll}“ steht nicht wörtlich in der Antwort")
    return fehler, protokoll


# ---------------------------------------------------------------- Strukturprüfung

def pruefe_aufbau(q):
    fehler, warnungen = [], []
    inhalte = {i["id"]: i for i in q["inhalte"]}
    if len(inhalte) != len(q["inhalte"]):
        fehler.append("doppelte Inhalts-IDs")
    wfragen = {w["id"]: w for w in q["wiederholungsfragen"]}
    gedeckt = collections.defaultdict(list)
    fragen_gesehen = {}
    for k in q["karten"]:
        for feld in ("typ", "deckt", "frage", "antwort"):
            if not k.get(feld):
                fehler.append(f"{k['id']}: Feld „{feld}“ fehlt")
        if not k.get("folien") and not k.get("aufgaben") and not k.get("quelle"):
            fehler.append(f"{k['id']}: Feld „folien“ (oder „aufgaben“/„quelle“) fehlt")
        pb, tb = code_bloecke(k)
        if q.get("max_codezeilen"):
            for n, code in enumerate(pb, 1):
                if len(code.splitlines()) > q["max_codezeilen"]:
                    fehler.append(f"{k['id']}: Python-Block {n} hat {len(code.splitlines())} Zeilen "
                                  f"(max. {q['max_codezeilen']})")
                for zeile in code.splitlines():
                    if len(zeile) > 52:
                        warnungen.append(f"{k['id']}: Codezeile mit {len(zeile)} Zeichen (Bild wird breit)")
        if q.get("keine_janein") and JANEIN.search(k.get("frage", "")):
            fehler.append(f"{k['id']}: Ja/Nein-Frage? „{k['frage'].splitlines()[0][:60]}“")
        getestet = set()
        for t in k.get("tests", []) or []:
            if not 1 <= t.get("p", 0) <= len(pb):
                fehler.append(f"{k['id']}: Test verweist auf Python-Block {t.get('p')} (vorhanden: {len(pb)})")
                continue
            if "t" in t and not 1 <= t["t"] <= len(tb):
                fehler.append(f"{k['id']}: Test verweist auf Text-Block {t['t']} (vorhanden: {len(tb)})")
            if "___" in pb[t["p"] - 1]:
                fehler.append(f"{k['id']}: Python-Block {t['p']} enthält eine Lücke und kann nicht laufen")
            getestet.add(t["p"])
        for n, code in enumerate(pb, 1):
            if "___" not in code and n not in getestet:
                fehler.append(f"{k['id']}: Python-Block {n} hat keinen Test")
        if k.get("typ") not in TYPEN:
            fehler.append(f"{k['id']}: unbekannter Typ {k.get('typ')}")
        for d in k.get("deckt", []):
            if d not in inhalte:
                fehler.append(f"{k['id']}: unbekannter Inhalt {d}")
            gedeckt[d].append(k["id"])
        if k.get("w") and k["w"] not in wfragen:
            fehler.append(f"{k['id']}: unbekannte Wiederholungsfrage {k['w']}")
        if k.get("typ") == "klausurfrage" and not k.get("w"):
            fehler.append(f"{k['id']}: Klausurfrage ohne w:")
        schluessel = re.sub(r"\W+", " ", k["frage"]).strip().lower()
        if schluessel in fragen_gesehen:
            fehler.append(f"{k['id']}: gleiche Frage wie {fragen_gesehen[schluessel]}")
        fragen_gesehen[schluessel] = k["id"]
        for feld in ("frage", "antwort"):
            for muster in LATEX_MUSTER:
                if re.search(muster, k[feld]):
                    fehler.append(f"{k['id']}: LaTeX-Rest {muster} in {feld}")
            for name in bildnamen(k[feld]):
                if not os.path.exists(os.path.join(WURZEL, q["fach"], "bilder", name + ".png")):
                    fehler.append(f"{k['id']}: Bild {name}.png fehlt")
            if re.search(r"[^\x00-\uffff]", k[feld]):
                warnungen.append(f"{k['id']}: Zeichen außerhalb BMP (Emoji?) in {feld}")
        woerter = len(re.sub(r"\{\{bild:[^}]+\}\}", "", k["antwort"]).split())
        if woerter > 90 and k["typ"] not in ("klausurfrage", "skizze", "unstimmigkeit"):
            warnungen.append(f"{k['id']}: Antwort mit {woerter} Wörtern – noch atomar?")
        rf, _ = pruefe_rechnung(k)
        fehler += rf
        if k["typ"] == "rechnen" and not k.get("rechnung"):
            fehler.append(f"{k['id']}: Rechenkarte ohne rechnung:")
    for iid in inhalte:
        if not gedeckt[iid]:
            fehler.append(f"Inhalt {iid} ({inhalte[iid]['text']}) ist durch keine Karte abgedeckt")
    if q.get("min_typen"):
        karten = {k["id"]: k for k in q["karten"]}
        for iid in inhalte:
            typen = {karten[kid]["typ"] for kid in gedeckt[iid]}
            if gedeckt[iid] and len(typen) < q["min_typen"]:
                fehler.append(f"Inhalt {iid}: nur {len(typen)} Kartentyp(en) ({', '.join(sorted(typen))}), "
                              f"verlangt {q['min_typen']}")
    for wid, w in wfragen.items():
        karten = [k["id"] for k in q["karten"] if k.get("w") == wid]
        if not karten:
            fehler.append(f"{wid}: keine Musterantwort-Karte")
        for b in w.get("braucht", []):
            if b not in inhalte:
                fehler.append(f"{wid}: braucht unbekannten Inhalt {b}")
            elif not gedeckt[b]:
                fehler.append(f"{wid}: benötigter Inhalt {b} nicht abgedeckt")
    return fehler, warnungen, gedeckt


# ---------------------------------------------------------------- CSV und Matrix

def csv_text(q):
    puffer = io.StringIO()
    w = csv.writer(puffer, quoting=csv.QUOTE_ALL, lineterminator="\n")
    for k in q["karten"]:
        w.writerow(felder(q, k))
    return puffer.getvalue()


def pruefe_csv(pfad):
    fehler = []
    with open(pfad, encoding="utf-8", newline="") as f:
        roh = f.read()
    if roh.startswith("\ufeff"):
        fehler.append("CSV beginnt mit BOM")
    zeilen = list(csv.reader(io.StringIO(roh)))
    laengen = collections.Counter(len(z) for z in zeilen)
    if set(laengen) != {2}:
        fehler.append(f"Spaltenzahlen nicht konstant 2: {dict(laengen)}")
    for n, z in enumerate(zeilen, 1):
        if any(not feld.strip() for feld in z):
            fehler.append(f"Zeile {n}: leeres Feld")
    if zeilen and zeilen[0][0].strip().lower() in ("frage", "question", "vorderseite"):
        fehler.append("erste Zeile sieht wie eine Kopfzeile aus")
    for n, z in enumerate(zeilen, 1):
        for feld in z:
            for muster in LATEX_MUSTER:
                if re.search(muster, feld):
                    fehler.append(f"Zeile {n}: LaTeX-Rest {muster}")
    return fehler, len(zeilen)


def matrix_text(q, gedeckt):
    inhalte = q["inhalte"]
    karten = {k["id"]: k for k in q["karten"]}
    z = [f"# Abdeckungsmatrix – {q['titel']}", "",
         f"Erzeugt mit `werkzeuge/karten.py` aus `{os.path.relpath(q['_pfad'], WURZEL)}`. "
         f"{len(q['karten'])} Karten, {len(inhalte)} prüfbare Inhalte, "
         f"{len(q['wiederholungsfragen'])} Wiederholungsfragen.", ""]
    z += ["## Karten je Typ", "", "| Typ | Anzahl |", "|---|---:|"]
    zaehler = collections.Counter(k["typ"] for k in q["karten"])
    for t in TYPEN:
        if zaehler[t]:
            z.append(f"| {TYPEN[t]} | {zaehler[t]} |")
    z.append(f"| **Summe** | **{len(q['karten'])}** |")
    mit_bild = sum(1 for k in q["karten"] if bildnamen(k["frage"] + k["antwort"]))
    z += ["", f"Karten mit Bild: {mit_bild}.", ""]

    if q["wiederholungsfragen"]:
        z += [f"## {q.get('fragen_titel', 'Wiederholungsfragen (F. 22, F. 51)')}", "",
              "| Nr. | Folie | Frage | Musterantwort | benötigte Inhalte | abgedeckt durch |", "|---|---|---|---|---|---|"]
    for w in q["wiederholungsfragen"]:
        muster = ", ".join(k["id"] for k in q["karten"] if k.get("w") == w["id"])
        durch = sorted({kid for b in w["braucht"] for kid in gedeckt[b]})
        ok = all(gedeckt[b] for b in w["braucht"])
        z.append(f"| {w['id']} | {w['folie']} | {w['frage']} | {muster} | {len(w['braucht'])} {'✓' if ok else '✗'} | "
                 f"{', '.join(durch)} |")

    if any("gewicht" in i for i in inhalte):
        z += ["", "## Konzepte → Karten", "", "Gewicht: 3 = in vielen Aufgaben gebraucht, 2 = mehrfach, 1 = selten. "
              "F. = Seite im Skript-PDF, Aufg. = Aufgabe im Ordner Informatik-1---Aufgaben-und-Beispiele.", "",
              "| Konzept | Gewicht | Quelle | Karten | Typen |", "|---|---:|---|---|---|"]
        for i in inhalte:
            quelle = " · ".join(x for x in (f"F. {i['folie']}" if i.get("folie") else "",
                                            f"Aufg. {i['aufgaben']}" if i.get("aufgaben") else "",
                                            i.get("quelle", "")) if x)
            typen = sorted({karten[kid]["typ"] for kid in gedeckt[i["id"]]})
            z.append(f"| {i['text']} | {i['gewicht']} | {quelle} | {', '.join(gedeckt[i['id']]) or '**fehlt**'} | "
                     f"{len(typen)} |")
    else:
        wo = "Folie" if q.get("folien_praefix", "F.") == "F." else "Seite"
        z += ["", f"## Inhalte je {wo}", "", f"| {wo} | Inhalt | Karten |", "|---|---|---|"]
        for i in inhalte:
            z.append(f"| {i['folie']} | {i['text']} | {', '.join(gedeckt[i['id']]) or '**fehlt**'} |")

    if q.get("ausgelassen"):
        z += ["", "## Bewusst ausgelassene Folien", "", "| Folien | Grund |", "|---|---|"]
    for a in q.get("ausgelassen", []):
        z.append(f"| {a['folien']} | {a['grund']} |")

    unst = [k for k in q["karten"] if k["typ"] == "unstimmigkeit"]
    if unst:
        z += ["", "## Unstimmigkeiten im Skript (je eine Karte)", ""]
        for k in unst:
            z.append(f"- {k['id']} ({fusszeile(k)}): {k['frage'].splitlines()[0]}")

    if q.get("annahmen"):
        z += ["", "## Annahmen", ""] + [f"- {a}" for a in q["annahmen"]]

    z += ["", "## Karten-Index", "", "| ID | Typ | Folien | Frage |", "|---|---|---|---|"]
    for k in q["karten"]:
        frage = re.sub(r"\{\{bild:[^}]+\}\}", "[Bild]", k["frage"]).replace("\n", " ").replace("|", "/")
        z.append(f"| {k['id']} | {k['typ']} | {fusszeile(k)} | {frage[:110]} |")
    return "\n".join(z) + "\n"


def liste_text(q):
    z = []
    for k in q["karten"]:
        frage, antwort = felder(q, k)
        z += [f"## {k['id']} · {TYPEN[k['typ']]} · {fusszeile(k)}", "", "**Frage**", "", frage, "",
              "**Antwort**", "", antwort, "", "---", ""]
    return "\n".join(z)


# ---------------------------------------------------------------- Wortlaut-Prüfung

def normiere(t):
    t = re.sub(r"(\w)-\n\s*(\w)", r"\1\2", t)          # Silbentrennung am Zeilenende
    t = t.replace("\u00ad", "")
    t = re.sub(r"[•§▪è➔■◆=]|\uf0a7|\uf0d8|\uf0e0", " ", t)
    t = re.sub(r"[„“”\"‚‘’']", "", t)
    t = t.replace("–", "-").replace("—", "-").replace("−", "-")
    t = re.sub(r"\*\*|\*", "", t)
    t = re.sub(r"\s+", " ", t)
    return t.strip().lower()


def folien_quellen(pdf, folien, ocr_folien, tessdata):
    texte = {}
    for f in folien:
        teile = []
        for layout in ([], ["-layout"]):
            r = subprocess.run(["pdftotext", *layout, "-f", str(f), "-l", str(f), pdf, "-"],
                               capture_output=True, text=True, check=True)
            teile.append(r.stdout)
        if f in ocr_folien and shutil.which("tesseract"):
            with tempfile.TemporaryDirectory() as tmp:
                png = os.path.join(tmp, "s")
                subprocess.run(["pdftoppm", "-r", "300", "-png", "-singlefile", "-f", str(f), "-l", str(f), pdf, png],
                               check=True)
                umg = dict(os.environ)
                if tessdata:
                    umg["TESSDATA_PREFIX"] = tessdata
                for psm in ("3", "6", "4"):
                    r = subprocess.run(["tesseract", png + ".png", "-", "-l", "deu", "--psm", psm],
                                       capture_output=True, text=True, env=umg)
                    teile.append(r.stdout)
        texte[f] = [normiere(t) for t in teile]
    return texte


def bester_treffer(zitat, quellen):
    best = (0.0, "")
    for src in quellen:
        if zitat in src:
            return 1.0, zitat
        sm = difflib.SequenceMatcher(None, src, zitat, autojunk=False)
        for a, b, n in sorted(sm.get_matching_blocks(), key=lambda m: -m.size)[:6]:
            if n < 4:
                continue
            start0 = a - b
            for d in range(-12, 13, 2):
                for dl in range(-10, 11, 2):
                    s = max(0, start0 + d)
                    kand = src[s:s + len(zitat) + dl]
                    r = difflib.SequenceMatcher(None, kand, zitat, autojunk=False).ratio()
                    if r > best[0]:
                        best = (r, kand)
    return best


def pruefe_wortlaut(q, pdf, tessdata):
    alle_folien = sorted({f for k in q["karten"] for f in k.get("folien", [])})
    quellen = folien_quellen(pdf, alle_folien, set(q.get("ocr_folien", [])), tessdata)
    ergebnisse = []
    for k in q["karten"]:
        for zitat in re.findall(r"„(.+?)“", k["antwort"], flags=re.S):
            for teil in re.split(r"…|\.\.\.", zitat):
                teil_n = normiere(teil)
                if len(teil_n) < 12:
                    continue
                pool = [t for f in k.get("folien", []) for t in quellen[f]]
                ratio, treffer = bester_treffer(teil_n, pool)
                ergebnisse.append((k["id"], ratio, teil.strip(), treffer))
    return ergebnisse


def pruefe_urls(q):
    fehler = []
    namen = sorted({n for k in q["karten"] for n in bildnamen(k["frage"] + k["antwort"])})
    for n in namen:
        url = f"{REPO_RAW}/{q['fach']}/bilder/{n}.png"
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method="GET"), timeout=20) as r:
                typ = r.headers.get("Content-Type", "")
                if r.status != 200 or not typ.startswith("image/png"):
                    fehler.append(f"{url}: Status {r.status}, Typ {typ}")
        except Exception as e:  # noqa: BLE001
            fehler.append(f"{url}: {e}")
    return fehler, len(namen)


# ---------------------------------------------------------------- Gesamtabdeckung über mehrere Kapitel

def gesamt(pfade, ausgabe):
    """Abdeckungstabelle Konzept → Karten-IDs über alle Kapitel (für Programmier-Karten)."""
    zeilen, fehler, alle_typen = [], [], collections.Counter()
    karten_n, konzepte_n = 0, 0
    kopf = ["# Abdeckung Konzept → Karten (alle Kapitel)", ""]
    for pfad in pfade:
        q = lade(pfad)
        _, _, gedeckt = pruefe_aufbau(q)
        karten = {k["id"]: k for k in q["karten"]}
        karten_n += len(karten)
        alle_typen.update(k["typ"] for k in q["karten"])
        zeilen += ["", f"## {q['titel']} – `{os.path.basename(q['csv'])}` ({len(karten)} Karten)", "",
                   "| Konzept | Gewicht | Karten | Typen |", "|---|---:|---|---|"]
        for i in q["inhalte"]:
            konzepte_n += 1
            ids = gedeckt[i["id"]]
            typen = sorted({karten[kid]["typ"] for kid in ids})
            if len(typen) < q.get("min_typen", 1):
                fehler.append(f"{i['id']}: {len(typen)} Typ(en)")
            zeilen.append(f"| {i['text']} | {i.get('gewicht', '')} | {', '.join(ids) or '**fehlt**'} | "
                          f"{', '.join(TYPEN[t] for t in typen)} |")
    kopf += [f"{konzepte_n} Konzepte, {karten_n} Karten. Lücken (Konzept ohne Karte oder mit weniger als "
             f"zwei Kartentypen): **{len(fehler)}**.", "", "| Kartentyp | Anzahl |", "|---|---:|"]
    kopf += [f"| {TYPEN[t]} | {n} |" for t, n in alle_typen.most_common()]
    text = "\n".join(kopf + zeilen + ([""] + [f"- Lücke: {f}" for f in fehler] if fehler else [])) + "\n"
    if ausgabe:
        with open(ausgabe, "w", encoding="utf-8") as f:
            f.write(text)
    print(text if not ausgabe else f"{konzepte_n} Konzepte, {karten_n} Karten, {len(fehler)} Lücken → {ausgabe}")
    if fehler:
        sys.exit(1)


# ---------------------------------------------------------------- Hauptprogramm

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("befehl", choices=["bauen", "pruefen", "liste", "code", "gesamt"])
    ap.add_argument("quelle", nargs="+")
    ap.add_argument("--python", action="append", help="Python-Interpreter für `code` (mehrfach möglich)")
    ap.add_argument("--ausgabe", help="`gesamt`: Abdeckungstabelle über alle Kapitel hierhin schreiben")
    ap.add_argument("--skript", help="Skript-PDF für den Wortlaut-Abgleich")
    ap.add_argument("--tessdata", help="Ordner mit deu.traineddata (falls nicht systemweit)")
    ap.add_argument("--urls", action="store_true", help="Bild-Links im Netz prüfen")
    ap.add_argument("--bericht", help="Prüfbericht als Markdown hierhin schreiben")
    ap.add_argument("--schwelle", type=float, default=1.0, help="Zitate unter dieser Ähnlichkeit melden")
    args = ap.parse_args()

    if args.befehl == "gesamt":
        gesamt(args.quelle, args.ausgabe)
        return
    if len(args.quelle) > 1:
        ap.error("bitte nur eine Quelle (mehrere nur bei `gesamt`)")
    args.quelle = args.quelle[0]
    q = lade(args.quelle)
    q["_pfad"] = os.path.abspath(args.quelle)

    if args.befehl == "code":
        cf, protokoll = pruefe_code(q, args.python or [sys.executable])
        print("\n".join(protokoll))
        print(f"\n{len(protokoll)} Ausführungen, {len(cf)} Fehler")
        for f in cf:
            print("FEHLER:", f, file=sys.stderr)
        sys.exit(1 if cf else 0)

    if args.befehl == "liste":
        print(liste_text(q))
        return

    fehler, warnungen, gedeckt = pruefe_aufbau(q)
    bericht = []
    if args.befehl == "bauen":
        if fehler:
            print("\n".join(["FEHLER:"] + fehler), file=sys.stderr)
            sys.exit(1)
        ziel = os.path.join(WURZEL, q["csv"])
        os.makedirs(os.path.dirname(ziel), exist_ok=True)
        with open(ziel, "w", encoding="utf-8", newline="") as f:
            f.write(csv_text(q))
        with open(os.path.join(WURZEL, q["matrix"]), "w", encoding="utf-8") as f:
            f.write(matrix_text(q, gedeckt))
        zaehler = collections.Counter(k["typ"] for k in q["karten"])
        print(f"{len(q['karten'])} Karten → {q['csv']}")
        for t in TYPEN:
            if zaehler[t]:
                print(f"  {zaehler[t]:4d}  {TYPEN[t]}")
        for w in warnungen:
            print("Warnung:", w)
        return

    # pruefen
    bericht.append("# Prüfbericht\n")
    cf, n = pruefe_csv(os.path.join(WURZEL, q["csv"]))
    bericht.append(f"## CSV\n\n{n} Zeilen, je 2 Felder: {'OK' if not cf else 'FEHLER'}\n")
    bericht += [f"- {x}" for x in cf + fehler]
    if warnungen:
        bericht.append("\nWarnungen:\n")
        bericht += [f"- {w}" for w in warnungen]
    protokoll = []
    for k in q["karten"]:
        protokoll += pruefe_rechnung(k)[1]
    bericht.append(f"\n## Rechnungen ({len(protokoll)} nachgerechnet)\n")
    bericht += [f"- {p}" for p in protokoll]
    if args.skript:
        erg = pruefe_wortlaut(q, args.skript, args.tessdata)
        abw = [e for e in erg if e[1] < args.schwelle]
        bericht.append(f"\n## Wortlaut (difflib)\n\n{len(erg)} Zitatteile geprüft, {len(erg) - len(abw)} wörtlich gefunden, "
                       f"{len(abw)} mit Abweichung:\n")
        bericht.append("| Karte | Ähnlichkeit | Karte sagt | Folientext (beste Stelle) |\n|---|---:|---|---|")
        for kid, r, teil, treffer in sorted(abw, key=lambda e: e[1]):
            bericht.append(f"| {kid} | {r:.3f} | {teil} | {treffer} |")
    if args.urls:
        uf, nu = pruefe_urls(q)
        bericht.append(f"\n## Bild-Links\n\n{nu} Links geprüft: {'alle erreichbar (200, image/png)' if not uf else 'FEHLER'}\n")
        bericht += [f"- {x}" for x in uf]
    text = "\n".join(bericht) + "\n"
    if args.bericht:
        with open(args.bericht, "w", encoding="utf-8") as f:
            f.write(text)
    print(text)
    if cf or fehler:
        sys.exit(1)


if __name__ == "__main__":
    main()
