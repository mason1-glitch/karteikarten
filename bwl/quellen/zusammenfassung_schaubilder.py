"""Handybreite Schaubilder zur Zusammenfassung „BWL: Das Wichtigste aus Kapitel 1 bis 6“.

Aufruf aus dem Repo-Wurzelordner: python3 bwl/quellen/zusammenfassung_schaubilder.py [Namensteil]
Kleinere Grafiken (Kurven, Symbole) schneidet werkzeuge/folienbilder.py aus: zusammenfassung_bilder.yaml.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "werkzeuge"))
from htmlbilder import Bild, rendere  # noqa: E402

B = []


def neu(name, hoehe=None, linien_vorn=False):
    B.append(Bild(name, hoehe, linien_vorn))
    return B[-1]


# ================================================================ Kapitel 2
b = neu("kap2_zf-transformation")
zeile = lambda n, name, bsp: (f'<div style="display:flex;margin-top:4px"><span style="width:150px"><b data-m="faktoren:{n}" '
                              f'style="display:inline-block;padding:0 4px">{name}</b></span><span class=g>{bsp}</span></div>')
b.html('<div class="p q"><b class=te>Input: Produktionsfaktoren</b>'
       + zeile(1, "Arbeitsleistungen", "Montage, Planung") + zeile(2, "Potenzialfaktoren", "Maschinen: genutzt")
       + zeile(3, "Repetierfaktoren", "Material: verbraucht") + zeile(4, "Informationen", "Zeichnungen, Daten")
       + '<div style="text-align:right"><b class=ro data-m="geld:A" style="display:inline-block;padding:0 14px">Kosten</b></div></div>'
       '<div class=pf>↓</div><div class="t q c"><b>Transformation</b> (Produktion)</div><div class=pf>↓</div>'
       '<div class="p q"><b class=te>Output: Güter</b><div style="margin-top:4px">Halb- und Fertigfabrikate</div>'
       '<div>Sach- und Dienstleistungen</div>'
       '<div style="text-align:right"><b class=ro data-m="geld:B" style="display:inline-block;padding:0 14px">Leistung</b></div></div>')

b = neu("kap2_zf-umsatzprozess", 430, True)
b.kasten(0, 0, 28, 372, "Beschaffungsmarkt", "w c hoch", "maerkte:A", "font-weight:600")
b.kasten(360, 0, 28, 372, "Absatzmarkt", "w c hoch", "maerkte:B", "font-weight:600")
b.kasten(54, 0, 280, 372, "", "ow")
b.kasten(62, 4, 200, 20, "<b>Unternehmen</b>")
b.kasten(60, 26, 268, 166, "", "p")
b.kasten(66, 30, 220, 20, "<b class=te>Realgüterwirtschaftl. Prozess</b>", "", "prozesse:A")
b.kasten(64, 78, 88, 104, "Arbeits-<br>leistungen<br>Potenzial-/<br>Repetier-<br>faktoren<br>Informationen", "o s c", "inhalt:A", "line-height:1.2")
b.kasten(168, 78, 78, 104, "<b>Transfor-<br>mations-<br>prozess der<br>Produktion</b>", "t s c", "inhalt:B")
b.kasten(262, 78, 62, 104, "Halb- und<br>Fertig-<br>fabrikate", "o s c", "inhalt:C")
b.kasten(60, 200, 268, 164, "", "r")
b.kasten(64, 208, 260, 34, "", "or")
b.kasten(68, 208, 110, 34, "Aufwand/Kosten", "s")
b.kasten(222, 208, 98, 34, "Ertrag/Leistung", "s", stil="text-align:right")
b.linie([(168, 225), (222, 225)], "rot", True)
b.kasten(64, 262, 260, 40, "<b>Finanzielle Mittel</b>", "k c", "inhalt:D")
b.kasten(66, 332, 210, 20, "<b class=ro>Finanzwirtschaftl. Prozess</b>", "", "prozesse:B")
b.kasten(54, 398, 280, 30, "<b>Kredit- und Kapitalmarkt</b>", "w c", "maerkte:C")
b.linie([(28, 130), (62, 130)], "teal", True, 3)
b.linie([(152, 130), (166, 130)], "teal", True, 3)
b.linie([(246, 130), (260, 130)], "teal", True, 3)
b.linie([(324, 130), (358, 130)], "teal", True, 3)
b.linie([(64, 282), (31, 282)], "rot", True, 3)
b.linie([(360, 282), (327, 282)], "rot", True, 3)
b.linie([(272, 398), (272, 305)], "rot", True, 3)
b.linie([(312, 302), (312, 395)], "rot", True, 3)
for n, x, y in ((2, 30, 98), (3, 146, 52), (4, 336, 98), (1, 246, 374), (5, 316, 374)):
    b.kasten(x, y, 22, 22, f"<b>{n}</b>", "c", stil="border:1.5px solid #dde3ea;border-radius:11px;background:#4a3300;font-size:13px;z-index:3")
b.kasten(64, 305, 76, 20, "<b class=ro>Ausgaben</b>", "c", "zahlungen:A", "z-index:2")
b.kasten(176, 305, 86, 20, "<b class=ro>Einnahmen</b>", "c", "zahlungen:B", "z-index:2")

b = neu("kap2_zf-ziele")
sach = lambda t, m, z: f'<div style="margin-top:7px"><b>{t}</b><br><span data-m="sachziele:{m}" style="padding:0 4px">{z}</span></div>'
b.html('<div class="t q"><b style="font-size:16px">Formalziele (Erfolgsziele)</b><br>Übergeordnete Ziele, am unmittelbaren Erfolg '
       'ausgerichtet. Ausgangspunkt ist das ökonomische Prinzip.<br><b>Gewinn · Produktivität · Wirtschaftlichkeit · Rentabilität</b></div>'
       '<div class="c g" style="padding:4px"><span class=te>▼</span> geben die Richtung vor</div>'
       '<div class="p q"><b style="font-size:16px">Sachziele</b><br>Konkrete Handlungsziele der Funktionsbereiche. '
       'Sie richten sich an den Formalzielen aus und steuern das Unternehmen.'
       + sach("Marketing", "A", "Umsatz, Bekanntheit, Kundenzufriedenheit") + sach("Beschaffung", "B", "Kosten senken, Prozesse vereinfachen")
       + sach("Produktion", "C", "Effizienz, Produktivität") + sach("Forschung und Entwicklung", "D", "neue Technologien, neue Produkte")
       + '</div><div class="c g" style="padding:4px"><span class=te>▼</span> steuern</div><div class="o q c"><b>Betriebliche Tätigkeiten</b></div>')

# ================================================================ Kapitel 3
b = neu("kap3_zf-strategisches-dreieck", 330)
b.roh('<polygon points="194,0 388,330 0,330" fill="#1d2a2c"/>')
b.kasten(124, 62, 140, 22, "<b class=ge>Kundenorientierung</b>", "c", "orientierung:A")
b.kasten(112, 88, 164, 44, "Bedürfnisse (Probleme)<br>der <b>Kunden</b>", "o c s", "ecken:A")
b.kasten(4, 218, 148, 66, "Eigenes Problemlösungs-<br>Know-how (Leistung)<br>des <b>Anbieters (Wir)</b>", "t c", "ecken:B", "font-size:12px")
b.kasten(236, 218, 148, 66, "Problemlösungs-<br>Know-how (Leistung)<br>der <b>Wettbewerber</b>", "o c", "ecken:C", "font-size:12px")
b.kasten(14, 290, 146, 22, "<b class=ge>Potenzialorientierung</b>", "c", "orientierung:B", "font-size:13.5px")
b.kasten(222, 290, 164, 22, "<b class=ge>Wettbewerbsorientierung</b>", "c", "orientierung:C", "font-size:13px")
b.linie([(150, 138), (92, 212)], "teal", beide=True, dicke=2.5)
b.linie([(238, 138), (296, 212)], "teal", beide=True, dicke=2.5)
b.linie([(156, 251), (232, 251)], "teal", beide=True, dicke=2.5)
b.kasten(132, 160, 56, 34, "<b>Preis/<br>Leistung</b>", "c", "kanten:A", "font-size:12px")
b.kasten(200, 160, 56, 34, "<b>Preis/<br>Leistung</b>", "c", "kanten:B", "font-size:12px")
b.kasten(154, 212, 80, 32, "<b>Wettbewerbs-<br>strategien</b>", "c", "kanten:C", "font-size:12px")

b = neu("kap3_zf-marktgroessen")
gr = lambda m, n, d, w, f, t, a="": (f'<div style="margin-bottom:12px"><b data-m="namen:{m}" style="display:inline-block;padding:0 4px;font-size:15px">{n}</b>'
                                  f'<div class=ge>{d}</div><div style="display:flex;align-items:center;margin-top:4px"><div style="width:{w}px;height:26px;{f};border-radius:4px"></div>'
                                  f'<div style="{a}">{t}</div></div></div>')
b.html(gr("A", "Marktpotenzial", "maximale Aufnahmefähigkeit des Marktes; <span style='color:#e9edf0'>lässt sich nur schätzen</span>", 388,
          "border:1.5px dashed #7cc4cf;background:#1d2a2c", "78 Mio. hl (gesamter Biermarkt)", "position:absolute;left:10px")
       + gr("B", "Marktvolumen", "tatsächlich realisierter Absatz aller Anbieter", 194, "background:#7cc4cf", "39 Mio. hl Pils", "margin-left:8px")
       + gr("C", "Absatzvolumen", "tatsächlich realisierter Absatz eines Unternehmens", 20, "background:#f58563", "4,1 Mio. hl Krombacher Pils", "margin-left:8px"))

b = neu("kap3_zf-marketingziele")
zi = lambda m, n, t: f'<div style="margin-top:7px"><b data-m="namen:{m}" style="display:inline-block;padding:0 4px">{n}</b><div class=s>{t}</div></div>'
b.html('<div class=f style="align-items:center"><div class="p q" style="flex:0 0 172px"><b style="font-size:15px">Psychografische Ziele</b>'
       + zi("A", "Bekanntheit", "95 % kennen die Marke") + zi("B", "Kundenzufriedenheit", "50 % der Kunden sind sehr zufrieden")
       + zi("C", "Kaufpräferenz", "40 % können sich den Kauf vorstellen")
       + '</div><div class="c te" style="font-size:20px;flex:0 0 14px">▶</div><div class="t q"><b style="font-size:15px">Ökonomische Ziele</b>'
       + zi("D", "Umsatz", "250 Mio. € im Jahr 2027") + zi("E", "Marktanteil", "15 % bis 2029")
       + zi("F", "Deckungsbeitrag", "bis 2028 bei allen Produkten positiv") + '</div></div><div class="c g zeile">Psychografische Ziele sind vorgelagert.</div>')

b = neu("kap3_zf-marketing-mix")
mx = lambda m, p, d, t, e, pad: (f'<div class="p q" style="{pad}"><b class=te data-m="p:{m}" style="display:inline-block;font-size:17px;padding:0 4px">{p}</b><br>'
                            f'<b class=ge data-m="deutsch:{m}" style="display:inline-block;padding:0 4px">{d}</b><div class=s style="margin-top:4px">{t}</div>'
                            f'<div class=s style="margin-top:4px"><span class=g>Beispiele:</span> {e}</div></div>')
b.html('<div class=f>' + mx("A", "Product", "Produktpolitik", "gestaltet das Leistungsprogramm", "neues Produkt entwickeln, Varianten anbieten", "padding-bottom:26px")
       + mx("B", "Place", "Distributionspolitik", "regelt die direkte oder indirekte Versorgung der Kunden", "eigene Filialen, Verkauf über den Einzelhandel", "padding-bottom:26px")
       + '</div><div style="height:6px;position:relative;z-index:2"><div class="t c" style="position:absolute;left:119px;top:-14px;width:150px;height:34px;line-height:34px;border-radius:17px;box-shadow:0 0 0 5px #000"><b>Marketing-Mix</b></div></div><div class=f>'
       + mx("C", "Price", "Preis-/Konditionenpolitik", "bestimmt die Gegenleistung der Kunden", "Preishöhe, Rabatte", "padding-top:24px")
       + mx("D", "Promotion", "Kommunikationspolitik", "umfasst alle Instrumente und Maßnahmen der Kommunikation", "Mediawerbung, Sponsoring", "padding-top:24px") + '</div>')


def lebenszyklus(b):
    """Kurven in einem 388 × 215 großen Feld; sechs Phasen à 64,6 px."""
    w = 388 / 6
    for i in range(1, 6):
        b.roh(f'<path d="M{i*w:.0f} 6V172" stroke="#3b464b"/>')
    b.roh('<path d="M0 118C22 146 92 148 129 118Z" fill="#33211c"/><path d="M129 118C160 92 172 66 196 66L202 66V118Z" fill="#2b4a4f"/>')
    b.linie([(0, 118), (384, 118)], "weiss", True, 1.5)
    b.roh('<path d="M65 118C130 112 190 20 290 20C330 20 360 34 386 58" fill="none" stroke="#a9b3ba" stroke-width="2" stroke-dasharray="5 4"/>')
    b.roh('<path d="M0 118C22 146 92 148 129 118C160 92 172 66 196 66C240 66 320 110 384 117" fill="none" stroke="#7cc4cf" stroke-width="3"/>')
    for x, y in ((65, 150), (129, 170), (202, 150)):
        b.linie([(x, 118), (x, y)], "weiss", dicke=1.2, strich="4 3")
        b.roh(f'<circle cx="{x}" cy="118" r="4.5" fill="#4a3300" stroke="#dde3ea" stroke-width="1.8"/>')
    b.kasten(0, 98, 40, 16, "Idee", "s")
    b.kasten(350, 121, 36, 16, "Zeit", "s")
    b.kasten(66, 118, 16, 18, "<b class=ro>A</b>", "c")
    b.kasten(170, 92, 16, 18, "<b class=te>B</b>", "c")
    b.kasten(268, 0, 54, 17, "<b class=g>Umsatz</b>", "c", "kurven:1")
    b.kasten(254, 58, 122, 17, "<b class=te>Gewinn, Cash-Flow</b>", "c", "kurven:2", "font-size:13px")
    b.kasten(22, 150, 88, 17, "<b>Markteintritt</b>", "c", "punkte:1", "font-size:13px;background:#000")
    b.kasten(74, 170, 110, 17, "<b>Break-Even-Point</b>", "c", "punkte:2", "font-size:13px;background:#000")
    b.kasten(160, 150, 86, 17, "<b>Pay-off-Time</b>", "c", "punkte:3", "font-size:13px;background:#000")
    for i, n in enumerate(("Innovation", "Einführung", "Wachstum", "Reife", "Sättigung", "Rückgang")):
        b.kasten(i * w + 1, 194, w - 2, 19, f"<b class={'ro' if i == 0 else 'ge'}>{n}</b>", "c", f"phasen:{i+1}", "font-size:12.3px")


lebenszyklus(neu("kap3_zf-lebenszyklus-kurve", 215))
b = neu("kap3_zf-lebenszyklus", 424)
b.nur_ganz = True
lebenszyklus(b)
ph = [("Innovation", "Entwicklung, nur Ausgaben"), ("Einführung", "kaum bekannt, teures Marketing, Anlaufverluste"),
      ("Wachstum", "Bekanntheit steigt, erste Gewinne, Konkurrenz kommt"), ("Reife", "Kampf um Marktanteile, Preise und Gewinn sinken"),
      ("Sättigung", "Umsatz am Maximum, Gewinn sinkt weiter"), ("Rückgang", "Umsatz sinkt bis zur Elimination")]
for i, (n, t) in enumerate(ph):
    b.kasten((i % 2) * 197, 222 + (i // 2) * 68, 191, 63, f"<b class={'ro' if i == 0 else 'ge'}>{n}</b><br><span class=s>{t}</span>", "p q", stil="padding:4px 8px")

b = neu("kap3_zf-vertriebswege", 334, True)
b.kasten(0, 0, 388, 160, "", "p")
b.kasten(0, 168, 388, 166, "", "r")
b.kasten(8, 6, 160, 20, "<b class=te>Direkter Vertrieb</b>", "", "arten:A")
b.kasten(8, 174, 160, 20, "<b class=ro>Indirekter Vertrieb</b>", "", "arten:B")
for y, stufen, bsp in ((46, [], "bett1.de"), (106, [("eigene Filiale", "t", "A")], "Apple Store"),
                       (214, [("Einzelhandel", "or", "B")], "<b>einstufig:</b> Miele über MediaMarkt"),
                       (276, [("Großhandel", "or", "C"), ("Einzelhandel", "or", "D")], "<b>mehrstufig:</b> Coca-Cola über Tankstellen")):
    b.kasten(8, y - 16, 300, 16, bsp, "g s")
    b.kasten(8, y + 2, 74, 28, "Hersteller", "t c")
    b.kasten(326, y + 2, 54, 28, "Kunde", "ow c")
    pos = {0: [], 1: [(150, 106)], 2: [(106, 90), (214, 92)]}[len(stufen)]
    x = 82
    for (n, k, m), (px, pw) in zip(stufen, pos):
        b.linie([(x, y + 16), (px - 2, y + 16)], "teal", True)
        b.kasten(px, y + 2, pw, 28, n, k + " c", f"stufen:{m}")
        x = px + pw
    b.linie([(x, y + 16), (324, y + 16)], "teal", True)

# ================================================================ Kapitel 4
b = neu("kap4_zf-gueterstrom")
kette = [("Beschaffungsmarkt", "", "w"), ("Materialwirtschaft", "(Beschaffung)", "t"), ("Produktion", "(Fertigung)", "p"),
         ("Marketing", "(Absatz)", "p"), ("Absatzmarkt", "", "w")]
b.html('<div class=pf>↓</div>'.join(f'<div class="{k} c" style="padding:7px;margin:0 60px" data-m="felder:{m}"><b>{n}</b> {z}</div>'
                                   for (n, z, k), m in zip(kette, "ABCDE")))

b = neu("kap4_zf-ziele")
b.html('<div class="r q"><div data-m="titel:A" style="padding:2px 4px"><b class=ge style="font-size:16px">Kostenziele</b><br>Kosten kontrollieren und reduzieren</div>'
       '<div style="margin-top:5px"><b>Beschaffungskosten · Lagerkosten · Fehlmengenkosten</b></div></div>'
       '<div class="c te" style="padding:3px;font-size:18px">⇕ <span class=g style="font-size:14px">Ausgleich</span></div>'
       '<div class="p q"><div data-m="titel:B" style="padding:2px 4px"><b class=ge style="font-size:16px">Ergebnisziele</b><br>Leistung kontrollieren und gewährleisten</div>'
       '<div style="margin-top:5px"><b>Güterqualität:</b> Eingangskontrolle, Lieferantenaudits, Qualitätsvereinbarungen</div>'
       '<div style="margin-top:4px"><b>Lieferbereitschaft:</b> Lieferanten können vertragsgemäß liefern</div></div>')

b = neu("kap4_zf-kostenanteile")
arten = [("Materialkosten", "te", "A"), ("Personal", "", "B"), ("Sonstige", "g", "C")]


def balken(name, werte, kopf):
    farben = ("background:#7cc4cf;color:#000", "background:#3f6268", "background:#3a4146")
    k = "".join(f'<div style="width:{v}%;padding-right:4px"><b class="{f}" data-m="arten:{m}" style="display:inline-block;padding:0 4px;font-size:13px">{n}</b></div>'
                for v, (n, f, m) in zip(werte, arten)) if kopf else ""
    w = "".join(f'<div class=c style="width:{v}%;{f};padding:6px 0;margin-right:2px"><b>{str(v).replace(".", ",")}</b></div>' for v, f in zip(werte, farben))
    return f'<div style="margin-top:8px"><b>{name}</b></div><div style="display:flex;margin:3px 0">{k}</div><div style="display:flex">{w}</div>'


b.html(balken("Maschinenbau", (55.8, 24.2, 20.0), True) + balken("Fahrzeugbau", (72.1, 14.8, 13.1), False)
       + '<div class="g s" style="text-align:right;margin-top:5px">Anteil am Bruttoproduktionswert in %</div>')

b = neu("kap4_zf-globalsourcing")
wege = [("Importeur", "im Inland"), ("Exporteur", "im Ausland"), ("Einkaufsagentur", "im Ausland"), ("Eigenes Büro", "im Ausland"),
        ("Vertragsfertigung", ""), ("Eigene Fertigung", "im Ausland")]
farb = ("#22383b", "#2f4f54", "#41696f", "#53858c", "#68a4ae", "#7cc4cf")
b.html('<div class="g s">▲ wenig eigenes Engagement</div>' + "".join(
    f'<div style="display:flex;align-items:center;margin:5px 0"><div style="width:{26+i*26}px;height:26px;background:{farb[i]};border-radius:4px;margin-right:9px"></div>'
    f'<div data-m="wege:{i+1}" style="padding:3px 6px"><b>{n}</b> {z}</div></div>' for i, (n, z) in enumerate(wege))
    + '<div class="g s">▼ viel eigenes Engagement</div>')

# ================================================================ Kapitel 5
b = neu("kap5_zf-produktionsbegriff", 196)
for i, (n, k) in enumerate((("Planung", "p"), ("Vorbe-<br>reitung", "p"), ("Herstel-<br>lung", "t"), ("Betreu-<br>ung, Erhalt", "p"), ("Recyc-<br>ling", "p"))):
    b.kasten(i * 78, 0, 75, 40, f"<b>{n}</b>", k + " c s")
b.kasten(156, 48, 75, 26, "<b>Enge Sicht</b>", "o c s", "sichten:A")
b.kasten(236, 48, 152, 26, "nur Fertigung", "g s")
b.kasten(0, 82, 231, 46, "<b class=ge>Sicht der BWL:</b><br>der Auftragsprozess", "c", "sichten:B", "border:1.5px solid #ffd766;border-radius:6px")
b.kasten(238, 82, 150, 46, "so ist Produktion<br>hier gemeint", "g s")
b.kasten(0, 136, 388, 46, "<b>Weite Sicht:</b> der gesamte Produktlebenslauf,<br>auch für immaterielle Produkte", "o c", "sichten:C")

b = neu("kap5_zf-produktionsfaktoren")
b.html('<div class="t q" style="margin:0 24px"><b data-m="titel:A" style="display:inline-block;font-size:16px;padding:0 4px">Dispositive Faktoren</b>'
       '<br>Planung, Organisation und Kontrolle des Faktoreinsatzes</div><div class="c g" style="padding:4px"><span class=te>▼</span> kombinieren</div>'
       '<div class="p q"><b data-m="titel:B" style="display:inline-block;font-size:16px;padding:0 4px">Elementarfaktoren</b>'
       '<div style="margin-top:7px"><b class=ge data-m="elementar:A" style="display:inline-block;padding:0 4px">Betriebsmittel</b><br>'
       '<span class=ge data-m="elementar:B" style="padding:0 4px">Potenzialfaktoren</span> werden genutzt und bleiben im Betrieb, z. B. Gebäude, Maschinen</div>'
       '<div style="margin-top:7px"><b class=ge data-m="elementar:C" style="display:inline-block;padding:0 4px">Material</b><br>'
       '<span class=ge data-m="elementar:D" style="padding:0 4px">Repetierfaktoren</span> gehen ins Produkt ein, werden immer neu beschafft</div>'
       '<div style="margin-top:7px"><b class=ge data-m="elementar:E" style="display:inline-block;padding:0 4px">Arbeitsleistung</b><br>'
       'führt die betrieblichen Vorgänge unmittelbar aus, z. B. am Fließband</div></div>')

b = neu("kap5_zf-input-output", 292)
for x, n, w in ((0, "Input", 88), (112, "Transformation", 164), (300, "Output", 88)):
    b.kasten(x, 0, w, 20, f"<b class=te>{n}</b>", "c")
for x in (100, 288):
    b.linie([(x, 0), (x, 250)], "grau", dicke=1, strich="4 4")
b.kasten(0, 88, 88, 86, "Rohmaterial<br>Halbzeuge<br>Bauteile<br>Baugruppen", "p c", "enden:A", "font-size:13.5px")
b.kasten(300, 88, 88, 86, "<b>Erzeugnisse</b><br>(Produkte,<br>Baugruppen)", "p c", "enden:B", "font-size:13px")
b.kasten(110, 88, 168, 40, "<b>Informationelle Prozesse</b>", "t c", "prozesse:A", "font-size:13px")
b.kasten(110, 134, 168, 40, "<b>Materielle Prozesse</b>", "t c", "prozesse:B", "font-size:13px")
b.linie([(88, 131), (108, 131)], "teal", True, 3)
b.linie([(278, 131), (298, 131)], "teal", True, 3)
b.linie([(194, 34), (194, 85)], "weiss", True)
b.linie([(194, 240), (194, 177)], "weiss", True)
b.kasten(112, 36, 74, 40, "Prognosen,<br>Aufträge", "s", "einfluss:A", "text-align:right")
b.kasten(202, 36, 74, 40, "Ziele,<br>Vorgaben", "s", "einfluss:B")
b.kasten(106, 184, 80, 58, "Maschinen,<br>Werkzeuge,<br>Personal", "s", "einfluss:C", "text-align:right")
b.kasten(200, 182, 86, 66, "Hilfs-/Betriebs-<br>stoffe, Hilfs-<br>mittel, Dienst-<br>leistungen", "", "einfluss:D", "font-size:12px")
b.linie([(388, 274), (3, 274)], "rot", True)
b.kasten(136, 262, 116, 24, "<b class=ro>Planungsprozess</b>", "c", "planung:?", "background:#000;z-index:2")

b = neu("kap5_zf-fertigungsarten")
fa = lambda m, n, t, bsp: (f'<div style="margin-top:6px"><b data-m="arten:{m}" class="o" style="display:inline-block;padding:2px 8px">{n}</b>'
                        f'<div class=s style="padding-left:2px">{t}<br><span class=g>{bsp}</span></div></div>')
b.html('<div class="p q"><div class="t" data-m="gruppen:A" style="padding:4px 8px"><b>Einzelfertigung</b> nur eine Einheit</div>'
       + fa("A", "Einmalfertigung", "entsteht genau ein Mal", "Kreuzfahrtschiff") + fa("B", "Wiederholfertigung", "dasselbe Einzelstück später noch einmal", "nachbestellte Sondermaschine")
       + '</div><div class="p q zeile"><div class="t" data-m="gruppen:B" style="padding:4px 8px"><b>Mehrfachfertigung</b> mehrere Einheiten</div>'
       '<div style="border-left:3px solid #7cc4cf;margin-top:7px;padding-left:9px"><span data-m="gruppen:C" style="padding:0 4px"><b class=te>Serie</b> wiederholt in Losen</span>'
       + fa("C", "Reine Serie", "Klein- oder Großserie eines Produkts", "Flugzeuge (klein), Reifen (groß)") + fa("D", "Sorten", "sehr ähnliche Produkte, gleicher Prozess", "Stahlblech in verschiedenen Dicken")
       + fa("E", "Chargen", "diskontinuierlich, Ansatz für Ansatz", "Stahlerzeugung, Bier, Arznei") + '</div>'
       + fa("F", "Massenfertigung", "große Mengen eines oder weniger Produkte", "Getränkedosen") + '</div>')

b = neu("kap5_zf-montage")
mo = lambda *z: '<div class="p q">' + "".join(f'<div style="margin-bottom:3px"><b class=ge data-m="formen:{m}" style="display:inline-block;padding:0 4px">{n}</b><br><span class=s>{t}</span></div>' for m, n, t in z) + '</div>'
b.html('<div class=f style="gap:6px"><div style="flex:0 0 58px"></div><div class="c g">Arbeitsplatz <b>steht</b></div><div class="c g">Arbeitsplatz <b>wandert</b></div></div>'
       '<div class="f zeile"><div class=g style="flex:0 0 58px;align-self:center">Objekt<br><b>steht</b></div>'
       + mo(("A", "Baustellen-<br>montage", "Objekt wird einmal bereitgestellt und einmal abtransportiert"))
       + mo(("B", "Gruppen-<br>montage", "Mitarbeiter gehen von Objekt zu Objekt")) + '</div>'
       '<div class="f zeile"><div class=g style="flex:0 0 58px;align-self:center">Objekt<br><b>wandert</b></div>'
       + mo(("C", "Reihenmontage", "ohne festen Takt"), ("D", "Taktstraßen-<br>montage", "im festen Takt oder kontinuierlich"))
       + mo(("E", "Kombinierte<br>Fließmontage", "Arbeitsplätze bewegen sich mit dem Objekt mit")) + '</div>')

b = neu("kap5_zf-auftragsabwicklung", 262)
sp = [(0, 76), (79, 60), (142, 66), (234, 58), (324, 64)]
for (x, w), n in zip(sp, ("Konstruktion", "Rohbau", "Lackierung", "Montage", "Lieferung")):
    b.kasten(x, 0, w, 18, n, "c g", stil="font-size:12px")
for y, m, n, k, felder, lager in ((24, "A", "Auf Lager: Build to Stock (BTS)", "te", "PPPPA", 3), (104, "B", "Mischform: Assemble to Order (ATO)", "ge", "PPPAA", 2),
                               (184, "C", "Auf Kundenauftrag: Engineer to Order (ETO)", "ro", "AAAAA", None)):
    b.kasten(0, y, 340, 22, f"<b class={k}>{n}</b>", "", f"formen:{m}")
    for i, ((x, w), f) in enumerate(zip(sp, felder)):
        b.kasten(x, y + 26, w, 34, f"<b>{'Auftrag' if f == 'A' else 'Prognose'}</b>", ("k" if f == "A" else "p te") + " c", stil="font-size:12.3px")
    for i, x0, x1 in ((2, 210, 230), (3, 294, 322)):
        if lager == i:
            mx_ = (x0 + x1) / 2
            b.roh(f'<path d="M{mx_} {y+31}L{mx_+11} {y+54}H{mx_-11}Z" fill="#4a3300" stroke="#ffd766" stroke-width="1.5"/>'
                  f'<text x="{mx_}" y="{y+51}" text-anchor="middle" fill="#ffd766" font-size="12" font-weight="700">L</text>')
        else:
            b.linie([(x0, y + 43), (x1, y + 43)], "weiss", True, 1.8)

b = neu("kap5_zf-fluesse", 470)
b.kasten(0, 0, 388, 28, "<b>Kunden</b>", "w c")
b.kasten(0, 442, 388, 28, "<b>Lieferanten</b>", "w c")
info = (("Verkauf", "A", 74), ("Programm-<br>planung", "B", 162), ("Bedarfs-<br>planung", "C", 250), ("Einkauf", "D", 338))
for n, m, y in info:
    b.kasten(6, y, 104, 40, f"<b>{n}</b>", "ow c", f"information:{m}")
for y0, y1, t in ((28, 72, "Marktinfo, Aufträge"), (114, 160, "Absatzprognose"), (202, 248, "Programm"), (290, 336, "Bestellvorschläge"), (378, 440, "Bestellungen")):
    b.linie([(30, y0), (30, y1)], "weiss", True, 1.8, "5 4")
    b.kasten(38, (y0 + y1) / 2 - 10, 130, 18, t, "g s")
for n, m, y, k in (("Lager<br>Fertigware", "D", 74, "p"), ("Montage", "C", 162, "t"), ("Fertigung", "B", 250, "t"), ("Lager<br>Rohware", "A", 338, "p")):
    b.kasten(284, y, 98, 40, f"<b>{n}</b>", k + " c", f"material:{m}")
for y0, y1 in ((72, 31), (160, 117), (248, 205), (336, 293), (440, 381)):
    b.linie([(333, y0), (333, y1)], "teal", True, 3.5)
b.kasten(152, 250, 92, 40, "<b>Steuerung</b>", "ow c", "information:E")
b.linie([(110, 270), (150, 270)], "weiss", True, 1.8, "5 4")
b.linie([(244, 270), (282, 270)], "weiss", True, 1.8, "5 4")
b.linie([(198, 250), (198, 182), (282, 182)], "weiss", True, 1.8, "5 4")
b.kasten(204, 186, 70, 18, "Aufträge", "g s")
b.linie([(110, 94), (282, 94)], "weiss", True, 1.8, "5 4")
b.kasten(156, 76, 90, 18, "Lieferschein", "g s")

b = neu("kap5_zf-pps", 354)
kern = lambda y, h, x, w, m, n, t: b.kasten(x, y, w, h, f'<b class=ge data-m="kernaufgaben:{m}" style="display:inline-block;padding:0 4px">{n}</b><br><span class=s>{t}</span>', "p", stil="padding:4px 7px")
b.kasten(0, 0, 200, 18, "Kernaufgaben", "g s")
b.kasten(284, 0, 104, 18, "Querschnitt", "g s")
kern(22, 72, 0, 278, "A", "Produktionsprogrammplanung", "Welche Endprodukte wann? Welche Liefertermine kann man zusagen?")
kern(100, 70, 0, 278, "B", "Produktionsbedarfsplanung", "Welche Komponenten braucht man dafür, und wie viele?")
kern(176, 138, 0, 136, "C", "Fremdbezugs-<br>planung und<br>-steuerung", "Welche Komponenten von welchem Lieferanten, wann?")
kern(176, 138, 142, 136, "D", "Eigenfertigungs-<br>planung und<br>-steuerung", "Welche auf welcher Maschine, wann? Reicht die Kapazität?")
for x, n, m in ((284, "Auftragskoordination", "A"), (320, "Bestandsmanagement", "B"), (356, "PPS-Controlling", "C")):
    b.kasten(x, 22, 32, 292, f"<b>{n}</b>", "o c hoch", f"querschnitt:{m}")
b.kasten(0, 322, 388, 30, "<b>Datenverwaltung</b>", "w c", "querschnitt:D")

b = neu("kap5_zf-fertigungsstufen")
b.html('<div class=pf>↓</div>'.join(f'<div class="p q" style="margin:0 40px;display:flex;gap:10px"><b class=te data-m="stufen:{i+1}" style="padding:0 6px">{n}</b><span>{t}</span></div>'
                                   for i, (n, t) in enumerate((("Teilefertigung", "Bleche, Profile"), ("Rohbaumontage", "Gerüst schweißen"), ("Oberfläche", "lackieren"),
                                                               ("Vormontage", "Flachteile"), ("Endmontage", "und verpacken")))))

# ================================================================ Kapitel 6
b = neu("kap6_zf-regelkreis", 372)
rk = {1: (24, 6, "Ziele der Führung", "Formalziel:", "<b class=ro>Umsatzrendite</b>", "p", ""), 2: (230, 6, "Soll-Wert", "Führungsgröße", "<b class=ro>10 %</b>", "p", "A"),
      6: (24, 146, "Entscheidung", "Korrekturvorgabe", "= Stellgröße", "t", "D"), 5: (230, 146, "Vergleich", "Soll-Ist", "<b>5 % statt 10 %</b>", "t", ""),
      3: (24, 286, "Prozesse", "Regelstrecke", "<span class=g>Störungen wirken ein</span>", "p", "B"), 4: (230, 286, "Ist-Wert", "Regelgröße", "<b class=ro>5 %</b>", "p", "C")}
for n, (x, y, t, z1, z2, k, m) in rk.items():
    if m in "ABC" and m:
        z1 = f'<span data-m="groessen:{m}" style="padding:0 6px">{z1}</span>'
    if m == "D":
        z2 = f'<b data-m="groessen:D" style="display:inline-block;padding:0 6px">{z2}</b>'
    b.kasten(x, y, 150, 74, f'<b data-m="schritte:{n}" style="display:inline-block;padding:0 6px">{t}</b><br>{z1}<br>{z2}', k + " c")
    b.kasten(x - 13, y - 6, 24, 24, f"<b>{n}</b>", "c", stil="border:1.5px solid #dde3ea;border-radius:12px;background:#4a3300;z-index:3")
b.linie([(174, 43), (227, 43)], "teal", True, 3)
b.linie([(305, 80), (305, 143)], "teal", True, 3)
b.linie([(230, 183), (177, 183)], "teal", True, 3)
b.linie([(70, 220), (70, 283)], "teal", True, 3)
b.linie([(174, 323), (227, 323)], "teal", True, 3)
b.linie([(305, 286), (305, 223)], "teal", True, 3)
b.linie([(70, 146), (70, 83)], "rot", True, 3)
b.kasten(80, 92, 160, 40, "<b class=ro>große Abweichung:<br>Ziel anpassen</b>", "s")

b = neu("kap6_zf-bilanz")
po = lambda m, k, n, z, st="": f'<div class="{k} q" style="{st}"><b class=ge data-m="posten:{m}" style="display:inline-block;padding:0 4px;font-size:15px">{n}</b><div class=s>{z}</div></div>'
b.html('<div class=f><div class="w q"><b>Aktiva</b><br>Vermögen</div><div class="w q"><b>Passiva</b><br>Kapital</div></div><div class="f zeile"><div style="display:flex;flex-direction:column;gap:6px">'
       + po("A", "p", "Anlagevermögen", "Immaterielle Vermögens-<br>gegenstände (Patente)<br>Sachanlagen (Maschinen, Gebäude)<br>Finanzanlagen (Beteiligungen)")
       + po("B", "p", "Umlaufvermögen", "Vorräte<br>Forderungen<br>Wertpapiere<br>Flüssige Mittel (Kasse, Bank)", "flex:1")
       + '</div><div style="display:flex;flex-direction:column;gap:6px">'
       + po("C", "r", "Eigenkapital (EK)", "Gezeichnetes Kapital<br>Kapital- und Gewinnrücklagen<br>Gewinn- oder Verlustvortrag<br>Jahresüberschuss oder<br>Jahresfehlbetrag")
       + po("D", "r", "Rückstellungen", "Höhe oder Zeitpunkt noch<br>ungewiss (Garantiefälle)") + po("E", "r", "Verbindlichkeiten", "Bankkredite, offene<br>Lieferantenrechnungen")
       + '</div></div><div class="f zeile"><div data-m="mittel:A" style="padding:3px"><b>Mittelverwendung:</b> Wofür wurde das Geld eingesetzt?<br><b class=te>→ Investition</b></div>'
       '<div data-m="mittel:B" style="padding:3px"><b>Mittelherkunft:</b> Woher kommt das Geld?<br><b class=ro>→ Finanzierung</b></div></div>')

b = neu("kap6_zf-bilanz-guv", 262)
u = 196  # Grundlinie; 1.000 T€ = 40 px
for x, t in ((0, "Bilanz 31.12.<br>Vorjahr"), (136, "GuV<br>1.1. bis 31.12."), (272, "Bilanz<br>31.12.")):
    b.kasten(x, 200, 116, 34, f"<b>{t}</b>", "c s")
s = lambda x, h, unten, t, k, m="", st="": b.kasten(x, u - unten - h, 57, h, t, k + " c", m, "font-size:12px;border-radius:3px;line-height:1.15;" + st)
s(0, 120, 0, "<b>Vermö-<br>gen</b><br>3.000", "p")
s(59, 40, 80, "<b>EK</b><br>1.000", "r")
s(59, 78, 0, "<b>FK</b><br>2.000", "or")
s(136, 139, 21, "<b>Auf-<br>wand</b><br>3.500", "p")
s(136, 20, 0, "<b class=ge>+ 500</b>", "", "gewinn:A", "border:1.5px solid #ffd766")
s(195, 160, 0, "<b>Ertrag</b><br>4.000", "r")
s(272, 140, 0, "<b>Vermö-<br>gen</b><br>3.500", "p")
s(331, 20, 121, "<b class=ge>+ 500</b>", "", "gewinn:B", "border:1.5px solid #ffd766")
s(331, 40, 80, "<b>EK</b><br>1.000", "r")
s(331, 78, 0, "<b>FK</b><br>2.000", "or")
b.kasten(0, 0, 130, 36, "<b class=ge>+ 500 = Gewinn</b>", "s", "gewinn:?")
b.linie([(118, 217), (134, 217)], "weiss", True)
b.linie([(254, 217), (270, 217)], "weiss", True)
b.kasten(0, 240, 388, 20, "Der Gewinn erhöht das <b>Eigenkapital</b>. (Werte in T€)", "c s")

b = neu("kap6_zf-klr-stufen", 330, True)
for i, (y, n, f, t) in enumerate(((0, "Kostenarten-<br>rechnung", "Welche Kosten sind angefallen?", "Art und Höhe, z. B. Material, Löhne"), (113, "Kostenstellen-<br>rechnung", "Wo sind sie angefallen?", "Ort der Entstehung, z. B. Fertigung"),
                                  (226, "Kostenträger-<br>rechnung", "Wofür sind sie angefallen?", "Produkt oder Auftrag"))):
    b.kasten(0, y, 158, 104, f'<div data-m="stufen:{i+1}" style="padding:0 4px;line-height:1.15"><b style="font-size:15px">{n}</b></div><div style="font-size:12px;line-height:1.2;padding:2px 4px"><b>{f}</b><br>{t}</div>', "t", stil="padding:3px")
b.kasten(166, 0, 222, 104, "", "p")
for x, n, k, m in ((170, "Einzel-<br>kosten", "o", "A"), (243, "Sonder-<br>einzel-<br>kosten", "o", "B"), (316, "Gemein-<br>kosten", "or", "C")):
    b.kasten(x, 16, 68, 62, f"<b>{n}</b>", k + " c s", f"kostenarten:{m}", "z-index:2")
b.kasten(308, 113, 80, 104, "<b>Kosten-<br>stellen</b><br><span style='font-size:12px'>Material<br>Fertigung<br>Vertrieb</span>", "or c", stil="background:#33211c")
b.kasten(166, 226, 222, 104, "<b style='font-size:16px'>Kostenträger</b>", "p c")
b.linie([(204, 78), (204, 224)], "teal", True, 3)
b.linie([(277, 78), (277, 224)], "teal", True, 3)
b.linie([(350, 78), (350, 111)], "rot", True, 3)
b.linie([(350, 217), (350, 225)], "rot", True, 3)
b.kasten(214, 155, 54, 20, "<b class=te>direkt</b>", "c")

if __name__ == "__main__":
    rendere(B, "bwl", sys.argv[1] if len(sys.argv) > 1 else None)
