# Baut aus einem fertigen 3D-Modell alle Sprite-Blätter eines Fahrzeugs und legt sie dorthin, wo die Mod sie erwartet.
# Läuft mit normalem Python (Pillow nötig: pip install pillow) und ruft Blender für jedes Bild auf.
#
#   python bau_fahrzeug.py --fahrzeug ornithopter --modell C:\modelle\orni.glb
#   python bau_fahrzeug.py --fahrzeug ernter --modell ernter.blend --probe          (nur 8 Richtungen, Vorschau)
#
# Schritte: rendern (render_modell.py) → bei Bedarf verkleinern → Blätter packen (../pack.py) → nach graphics/ kopieren
# → prüfen (pruefe_blaetter.py). Anleitung: ANLEITUNG.md.
import argparse, glob, json, os, shutil, subprocess, sys

HIER = os.path.dirname(os.path.abspath(__file__))
GRAFIK = os.path.dirname(HIER)
REPO = os.path.dirname(os.path.dirname(GRAFIK))
BLENDER_STANDARD = [r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe",
                    r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe",
                    "/usr/bin/blender", "/Applications/Blender.app/Contents/MacOS/Blender"]

ap = argparse.ArgumentParser()
ap.add_argument("--fahrzeug", required=True, choices=["ernter", "ernter-mk2", "ornithopter", "carryall"])
ap.add_argument("--modell", required=True)
ap.add_argument("--blender", default="", help="Pfad zu blender.exe (Vorgabe: übliche Orte)")
ap.add_argument("--bpy", action="store_true", help="statt Blender dieses Python mit dem Modul bpy nutzen")
ap.add_argument("--arbeit", default="", help="Arbeitsordner für Rohbilder (Vorgabe: tools/grafik/uebergabe/arbeit/<fahrzeug>)")
ap.add_argument("--probe", action="store_true", help="nur Vorschau in 8 Richtungen, nichts kopieren")
ap.add_argument("--nicht-kopieren", action="store_true", help="Blätter nur bauen, nicht nach graphics/ kopieren")
ap.add_argument("--massstab", default="1.0")
ap.add_argument("--laenge", default="0")
ap.add_argument("--drehen", default="0")
ap.add_argument("--hoehe", default="0")
ap.add_argument("--mod", default="", help="Mod-Ordner (Vorgabe: das Repo, in dem dieses Skript liegt)")
ap.add_argument("--richtungen", type=int, default=64, help="nur zum Testen: weniger Richtungen (8), Blätter dann kleiner")
A = ap.parse_args()

if A.mod:
    REPO = os.path.abspath(A.mod)
if not os.path.exists(os.path.join(REPO, "info.json")) and not (A.probe or A.nicht_kopieren):
    sys.exit(f"Kein Mod-Ordner unter {REPO} (info.json fehlt). Bitte --mod <Ordner der Mod> angeben.")
SPEC = json.load(open(os.path.join(HIER, "fahrzeuge.json"), encoding="utf-8"))[A.fahrzeug]
arbeit = A.arbeit or os.path.join(HIER, "arbeit", A.fahrzeug)
os.makedirs(arbeit, exist_ok=True)
modell = os.path.abspath(A.modell)

if A.bpy:
    start = [sys.executable, os.path.join(HIER, "render_modell.py")]
else:
    blender = A.blender or next((p for p in BLENDER_STANDARD if os.path.exists(p)), "")
    if not blender:
        sys.exit("Blender nicht gefunden. Bitte --blender \"C:\\...\\blender.exe\" angeben.")
    start = [blender, "-b", "--factory-startup", "--python", os.path.join(HIER, "render_modell.py"), "--"]


def render(roh, modus, teil="alles", richtungen=0):
    richtungen = richtungen or A.richtungen
    cmd = start + ["--fahrzeug", A.fahrzeug, "--modell", modell, "--aus", roh, "--modus", modus, "--teil", teil,
                   "--richtungen", str(richtungen), "--massstab", A.massstab, "--laenge", A.laenge,
                   "--drehen", A.drehen, "--hoehe", A.hoehe]
    print(">", modus, teil, richtungen, "Richtungen")
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    for zeile in (r.stdout + r.stderr).splitlines():
        if zeile.startswith(("Modell:", "Warnung", "fertig", "Traceback", "Error", "  File")) or "Error" in zeile:
            print("  ", zeile)
    if r.returncode != 0:
        sys.exit(f"Rendern fehlgeschlagen ({modus} {teil}), Rückgabe {r.returncode}")


def verkleinern(roh, px_soll):
    """Blender ohne Pillow lässt die Bilder doppelt groß; hier wie stil2.verkleinern halbieren und schärfen."""
    from PIL import Image, ImageFilter
    for f in glob.glob(os.path.join(roh, "*.png")):
        im = Image.open(f).convert("RGBA")
        if im.width != 2 * px_soll:
            continue
        pm = im.convert("RGBa").resize((im.width // 2, im.height // 2), Image.LANCZOS)
        a = pm.convert("RGBA").getchannel("A")
        sharp = pm.filter(ImageFilter.UnsharpMask(radius=0.8, percent=55, threshold=1)).convert("RGBA")
        sharp.putalpha(a)
        sharp.save(f)


def pack(roh, ziel, name, spalten=8):
    subprocess.run([sys.executable, os.path.join(GRAFIK, "pack.py"), roh, ziel, name, str(spalten)], check=True)


k = SPEC["kacheln"]
name = SPEC["name"]
blaetter = os.path.join(arbeit, "blaetter")
os.makedirs(blaetter, exist_ok=True)

if A.probe:
    roh = os.path.join(arbeit, "probe")
    render(roh, "vorschau", "alles", 8)
    verkleinern(roh, (k["base"] + 1) * 64)
    print("Probe fertig:", roh)
    sys.exit(0)

if SPEC["art"] == "raupe":
    roh, roh_k = os.path.join(arbeit, "roh"), os.path.join(arbeit, "roh-raupen")
    for d in (roh, roh_k):
        shutil.rmtree(d, ignore_errors=True)
    for modus in ("base", "mask", "shadow", "icon"):
        render(roh, modus)
    render(roh_k, "base", "anim")
    verkleinern(roh, k["base"] * 64)
    verkleinern(roh_k, k["base"] * 32)
    pack(roh, blaetter, name)
    pack(roh_k, blaetter, name + "-tracks", 16)
    dateien = {f"{name}-{t}.png": t for t in ("base", "mask", "shadow")}
    dateien[f"{name}-tracks-base.png"] = "tracks-base"
else:
    roh_r, roh_f, roh_s = (os.path.join(arbeit, x) for x in ("roh-rumpf", "roh-fluegel", "roh-schatten"))
    for d in (roh_r, roh_f, roh_s):
        shutil.rmtree(d, ignore_errors=True)
    render(roh_r, "base", "rumpf")
    render(roh_r, "icon")
    render(roh_s, "shadow")
    render(roh_f, "base", "fluegel")
    render(roh_f, "mask", "fluegel")
    verkleinern(roh_r, k["base"] * 64)
    verkleinern(roh_f, k["base"] * 32)
    pack(roh_r, blaetter, name)
    pack(roh_s, blaetter, name)
    pack(roh_f, blaetter, name + "-wings", 16)
    dateien = {f"{name}-base.png": "base", f"{name}-shadow.png": "shadow",
               f"{name}-wings-base.png": "wings-base", f"{name}-wings-mask.png": "wings-mask"}

# Prüfen, dann kopieren
pr = subprocess.run([sys.executable, os.path.join(HIER, "pruefe_blaetter.py"), "--fahrzeug", A.fahrzeug,
                     "--ordner", blaetter, "--richtungen", str(A.richtungen)])
if pr.returncode != 0:
    sys.exit("Prüfung fehlgeschlagen, nichts kopiert.")
if A.nicht_kopieren or A.richtungen != 64:
    print("Blätter liegen in", blaetter)
    sys.exit(0)
ziel = os.path.join(REPO, SPEC["ziel"])
for datei in dateien:
    shutil.copy(os.path.join(blaetter, datei), os.path.join(ziel, datei))
    print("kopiert", datei, "->", SPEC["ziel"])
symbole = SPEC["symbol"]
shutil.copy(os.path.join(blaetter, f"{name}-icon-64.png"), os.path.join(REPO, symbole[0]))
if len(symbole) > 1:
    shutil.copy(os.path.join(blaetter, f"{name}-icon-256.png"), os.path.join(REPO, symbole[1]))
print("Symbole kopiert:", ", ".join(symbole))
print("Fertig. Mod in Factorio neu laden und im Spiel ansehen (ANLEITUNG.md, Schritt 6).")
