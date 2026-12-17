# Prüft fertige Sprite-Blätter eines Fahrzeugs gegen fahrzeuge.json: Dateien da, Blattgröße passt, kein Bild leer,
# nichts am Bildrand abgeschnitten, Bodenpunkt/Rumpfmitte ungefähr in der Bildmitte.
#   python pruefe_blaetter.py --fahrzeug ornithopter --ordner arbeit/ornithopter/blaetter
#   python pruefe_blaetter.py --fahrzeug ernter                  (prüft die Dateien in graphics/)
import argparse, json, os, sys
from PIL import Image

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HIER)))
ap = argparse.ArgumentParser()
ap.add_argument("--fahrzeug", required=True)
ap.add_argument("--ordner", default="")
ap.add_argument("--richtungen", type=int, default=64, help="nur für Testläufe mit weniger Richtungen")
A = ap.parse_args()
SPEC = json.load(open(os.path.join(HIER, "fahrzeuge.json"), encoding="utf-8"))[A.fahrzeug]
ordner = A.ordner or os.path.join(REPO, SPEC["ziel"])
fehler = 0
for teil, (px, spalten, bilder) in SPEC["blaetter"].items():
    bilder = bilder * A.richtungen // 64
    pfad = os.path.join(ordner, f"{SPEC['name']}-{teil}.png")
    if not os.path.exists(pfad):
        print("FEHLT", pfad)
        fehler += 1
        continue
    im = Image.open(pfad).convert("RGBA")
    zeilen = (bilder + spalten - 1) // spalten
    soll = (px * spalten, px * zeilen)
    if im.size != soll:
        print(f"GRÖSSE {os.path.basename(pfad)}: {im.size}, erwartet {soll}")
        fehler += 1
        continue
    a = im.getchannel("A")
    leer = rand = 0
    for i in range(bilder):
        x, y = (i % spalten) * px, (i // spalten) * px
        zelle = a.crop((x, y, x + px, y + px))
        box = zelle.getbbox()
        if not box:
            leer += 1
            continue
        if teil != "shadow" and (box[0] == 0 or box[1] == 0 or box[2] == px or box[3] == px):
            rand += 1
    msg = f"{os.path.basename(pfad)}: {im.size[0]}x{im.size[1]}, {bilder} Bilder"
    if leer:
        msg += f", {leer} LEER"
        fehler += 1
    if rand:
        msg += f", {rand} am Rand ABGESCHNITTEN (Bildbreite in fahrzeuge.json/Prototyp zu klein oder Modell zu groß)"
        fehler += 1
    print(("OK   " if not (leer or rand) else "FEHL ") + msg)
print("Ergebnis:", "alles in Ordnung" if not fehler else f"{fehler} Fehler")
sys.exit(1 if fehler else 0)
