"""„Was kostet Personal Training?" — Reel-Format als Carousel.

Nachgebaut nach Aarons eigenen Slides (weisse Fettschrift mit schwarzer
Kontur, ein Textblock oben, optional ein zweiter unten rechts).
Aufruf aus dem Repo-Wurzelverzeichnis:
    python3 posts/spezial/kostet-training/bau.py
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(os.path.dirname(os.path.dirname(HIER)))
POOL = os.path.join(WURZEL, "assets", "fotos")
OUT = os.path.join(HIER, "slides")
FONT = os.path.join(WURZEL, "assets", "fonts", "Poppins-ExtraBold.ttf")
W, H = 1080, 1350
WEISS = (255, 255, 255)
SCHWARZ = (0, 0, 0)


def fuellen(pfad, mitte=(0.5, 0.5)):
    im = ImageOps.exif_transpose(Image.open(pfad)).convert("RGB")
    return ImageOps.fit(im, (W, H), method=Image.LANCZOS, centering=mitte)


def umbrechen(d, text, font, max_breite):
    zeilen, zeile = [], ""
    for wort in text.split():
        probe = f"{zeile} {wort}".strip()
        if d.textlength(probe, font=font) <= max_breite or not zeile:
            zeile = probe
        else:
            zeilen.append(zeile)
            zeile = wort
    if zeile:
        zeilen.append(zeile)
    return zeilen


def block(blatt, text, oben, groesse=62, breite=0.86, mitte_x=0.5, kontur=0):
    """Zentrierter Textblock, weiss ohne Rahmen.

    Statt einer Kontur liegt ein weicher, breit gestreuter Schatten unter der
    Schrift. Er ist als Rand nicht zu sehen, haelt den Text aber auch auf
    hellen Stellen lesbar.
    """
    d = ImageDraw.Draw(blatt)
    f = ImageFont.truetype(FONT, groesse)
    max_b = int(W * breite)
    zeilen = []
    for absatz in text.split("\n"):
        zeilen += umbrechen(d, absatz, f, max_b) if absatz.strip() else [""]
    zeilenhoehe = int(groesse * 1.22)

    maske = Image.new("L", blatt.size, 0)
    md = ImageDraw.Draw(maske)
    y = int(H * oben)
    for zeile in zeilen:
        if zeile:
            b = md.textlength(zeile, font=f)
            md.text((W * mitte_x - b / 2, y), zeile, font=f, fill=255)
        y += zeilenhoehe
    for radius, deckkraft in ((max(8, groesse // 3), 150), (max(3, groesse // 9), 120)):
        ebene = maske.filter(ImageFilter.GaussianBlur(radius))
        blatt.paste(Image.new("RGB", blatt.size, (0, 0, 0)), (0, 0),
                    ebene.point(lambda v: v * deckkraft // 255))

    y = int(H * oben)
    for zeile in zeilen:
        if zeile:
            b = d.textlength(zeile, font=f)
            d.text((W * mitte_x - b / 2, y), zeile, font=f, fill=WEISS)
        y += zeilenhoehe
    return y


def slide(foto, ziel, oben_text, unten_text="", mitte=(0.5, 0.5),
          gr_oben=62, gr_unten=52, oben_y=0.055, breite_oben=0.86,
          unten_x=0.5, breite_unten=0.70, unten_y=None):
    blatt = fuellen(os.path.join(POOL, foto), mitte)
    verlauf = Image.linear_gradient("L").rotate(180).resize((W, int(H * 0.38)))
    blatt.paste(Image.new("RGB", verlauf.size, (0, 0, 0)), (0, 0), verlauf.point(lambda v: v * 150 // 255))
    block(blatt, oben_text, oben_y, gr_oben, breite_oben)
    if unten_text:
        d = ImageDraw.Draw(blatt)
        f = ImageFont.truetype(FONT, gr_unten)
        zeilen = []
        for absatz in unten_text.split("\n"):
            zeilen += umbrechen(d, absatz, f, int(W * breite_unten)) if absatz.strip() else [""]
        hoehe = len(zeilen) * int(gr_unten * 1.22)
        start = unten_y if unten_y is not None else (H - 80 - hoehe) / H
        block(blatt, unten_text, start, gr_unten, breite_unten, unten_x)
    blatt.save(ziel, quality=95, subsampling=0)
    print("  ", os.path.basename(ziel))


# ---------------------------------------------------------------- Slides

SLIDES = [
    ("46B6A8FC-D835-4CB4-8F79-31F3F906CD3E_1_105_c.jpeg", "Was kostet ein\nPersonal Trainer?", (0.5, 0.6)),
    ("EC5861F7-377D-496B-A3C8-E717D5A5FB4A_1_105_c.jpeg", "Weniger als eine\nOperation", (0.5, 0.5)),
    ("bargeld-euro-scheine.jpeg", "Weniger als eine\nAbnehmspritze", (0.5, 0.5)),
    ("671CCEAB-51F2-49C6-B945-FD7CB465F033_1_105_c.jpeg", "Weniger als ein\nPflegeheim", (0.5, 0.5)),
    ("DSC06621.jpeg", "Weniger als das Gefühl,\ndir selbst nicht mehr\nzu vertrauen", (0.5, 0.3)),
    ("gym-rack-fitseveneleven.jpeg", "Weniger als ein Studio-Abo,\ndas du nie nutzt", (0.5, 0.5)),
]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for i, (foto, text, mitte) in enumerate(SLIDES, 1):
        slide(foto, os.path.join(OUT, f"{i:02d}.png"), text, mitte=mitte,
              gr_oben=74, oben_y=0.07, breite_oben=0.88)
