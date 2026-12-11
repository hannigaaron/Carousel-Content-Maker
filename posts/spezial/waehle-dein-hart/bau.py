"""„Wähle dein hart" — Doppelbild-Format: oben Training, unten die Alternative.

Nachgebaut nach einem Referenz-Post: zwei Bilder übereinander, je eine Zeile
in heller Serifenschrift mittig darüber.
Aufruf aus dem Repo-Wurzelverzeichnis:
    python3 posts/spezial/waehle-dein-hart/bau.py

Die unteren Haelften der Slides 1 bis 3 liegen in quellen/ (von Aaron
geschickt). Fehlt eine davon, rendert die Haelfte als brauner Platzhalter.
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(os.path.dirname(os.path.dirname(HIER)))
POOL = os.path.join(WURZEL, "assets", "fotos")
Q = os.path.join(HIER, "quellen")
OUT = os.path.join(HIER, "slides")
FONT = os.path.join(WURZEL, "assets", "fonts", "CormorantGaramond-Regular.ttf")
W, H = 1080, 1350
HALB = H // 2
WEISS = (255, 255, 255)
BRAUN = (58, 46, 33)


def quelle(name):
    for ordner in (Q, POOL):
        pfad = os.path.join(ordner, name)
        if os.path.exists(pfad):
            return pfad
    return None


def fehlt(name):
    """Platzhalter, solange ein Motiv fuer die untere Haelfte fehlt."""
    return name is not None and quelle(name) is None


def fuellen(name, groesse, mitte=(0.5, 0.5), sw=False):
    if name is None or quelle(name) is None:
        return Image.new("RGB", groesse, BRAUN)
    im = ImageOps.exif_transpose(Image.open(quelle(name))).convert("RGB")
    im = ImageOps.fit(im, groesse, method=Image.LANCZOS, centering=mitte)
    if sw:
        im = ImageOps.grayscale(im).convert("RGB")
    return im


def zeilen_setzen(blatt, zeilen, mitte_y, groesse=78, zeilenabstand=1.22):
    """Setzt mittig zentrierte Zeilen mit weichem Schatten."""
    f = ImageFont.truetype(FONT, groesse)
    zh = int(groesse * zeilenabstand)
    y = mitte_y - (len(zeilen) * zh) / 2 - groesse * 0.12

    maske = Image.new("L", blatt.size, 0)
    md = ImageDraw.Draw(maske)
    for i, zeile in enumerate(zeilen):
        b = md.textlength(zeile, font=f)
        md.text(((W - b) / 2, y + i * zh), zeile, font=f, fill=255)
    for radius, deckkraft in ((max(8, groesse // 3), 130), (max(3, groesse // 10), 105)):
        ebene = maske.filter(ImageFilter.GaussianBlur(radius))
        blatt.paste(Image.new("RGB", blatt.size, (0, 0, 0)), (0, 0),
                    ebene.point(lambda v: v * deckkraft // 255))

    d = ImageDraw.Draw(blatt)
    for i, zeile in enumerate(zeilen):
        b = d.textlength(zeile, font=f)
        d.text(((W - b) / 2, y + i * zh), zeile, font=f, fill=WEISS)


def paar(oben, unten, ziel, text_oben, text_unten, mitte_oben=(0.5, 0.5),
         mitte_unten=(0.5, 0.5), gr_oben=82, gr_unten=82,
         sw_oben=False, sw_unten=False, y_oben=0.55, y_unten=0.48):
    blatt = Image.new("RGB", (W, H))
    blatt.paste(fuellen(oben, (W, HALB), mitte_oben, sw_oben), (0, 0))
    blatt.paste(fuellen(unten, (W, H - HALB), mitte_unten, sw_unten), (0, HALB))
    zeilen_setzen(blatt, text_oben, HALB * y_oben, gr_oben)
    zeilen_setzen(blatt, text_unten, HALB + (H - HALB) * y_unten, gr_unten)
    blatt.save(ziel, quality=95, subsampling=0)
    print("  ", os.path.basename(ziel))


paar("70BA48D8-41D1-4457-86C2-761A13DD9924_1_105_c.jpeg", "liegen.jpg",
     os.path.join(OUT, "01.jpg"), ["hart"], ["härter"],
     mitte_oben=(0.5, 0.25), mitte_unten=(0.5, 0.5))

paar("C604F6F2-1B4E-460C-A0EB-65A4FCE22D1E_1_105_c.jpeg", "kruecken.jpg",
     os.path.join(OUT, "02.jpg"), ["hart"], ["härter"],
     mitte_oben=(0.5, 0.25), mitte_unten=(0.5, 0.45))

paar("EC5861F7-377D-496B-A3C8-E717D5A5FB4A_1_105_c.jpeg", "op-tisch.jpg",
     os.path.join(OUT, "03.jpg"), ["hart"], ["härter"],
     mitte_oben=(0.5, 0.25), mitte_unten=(0.5, 0.55))

paar("gym-spiegelselfie-hantelscheiben.jpeg", "DSC06621.jpeg",
     os.path.join(OUT, "04.jpg"),
     ["Wähle dein „hart“", "Wähle deine Gesundheit"],
     ["bevor du irgendwann", "dazu gezwungen wirst"],
     mitte_oben=(0.5, 0.25), mitte_unten=(0.5, 0.35),
     gr_oben=62, gr_unten=62, sw_oben=False, sw_unten=True,
     y_oben=0.68, y_unten=0.26)
