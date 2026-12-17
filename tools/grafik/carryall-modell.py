# Carryall, Grafik 2 (docs/plan-grafik-2.md), Probe 2 nach Max' Merkmalen C1–C3: großer flacher Tragrahmen, unter dem
# der Ernter hängt (C1), Triebwerksgondeln mit je einem langen Flügel an den vier Ecken (C2), dunkel und schwer, kaum
# Glas (C3). Unbemannt, kleiner Steuerkopf vorne. Eigene Formen. Bauteile in flieger.py und stil2.py.
# Aufruf wie beim Ornithopter: python carryall-modell.py ROH_DIR MODUS [richtungen] [teil]
# Greifrahmen wie bisher (prototypes/carryall.lua, scripts/flyer.lua): Klauen bei x ±0,69, y −0,25 ± 0,85.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import szene
from szene import mat, box, cyl
from stil2 import nieten, rohr, flansch, gitter, streifen, profil, keil, tafel
from flieger import gerader_fluegel

LIFT = 0.6
# Spannweite gut 6,5 Kacheln: Rumpf 9, Schatten 10 Kacheln (wie bisher).
szene.start("carryall", {"vorschau": 9, "shadow": 10, "default": 9}, ("stripe",), stil=2)
R = math.radians

HULL = mat("hull", (0.085, 0.08, 0.072), 0.55, 0.5, wear=1.0, rust=0.5, dirt=1.3, sand=0.4, panels=0.9)
HULL2 = mat("hull2", (0.055, 0.052, 0.048), 0.55, 0.5, wear=1.0, rust=0.55)
IRON = mat("iron", (0.2, 0.195, 0.19), 0.35, 0.85, wear=0.8, rust=0.5, bare=True)
DARK = mat("dark", (0.03, 0.028, 0.025), 0.7, 0.4, wear=0.4)
RUST = mat("rust", (0.28, 0.13, 0.055), 0.5, 0.4, rust=0.8)
FRAME = mat("frame", (0.075, 0.07, 0.065), 0.45, 0.6, wear=0.9, rust=0.45, sand=0.5)
PANEL = mat("panel", (0.25, 0.23, 0.2), 0.4, 0.1, False)
PANEL.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.55
GLOW = mat("glow", (1.0, 0.7, 0.35), 0.3, 0.0, False, emission=(1.0, 0.6, 0.25, 4.0))
EYE = mat("eye", (1.0, 0.3, 0.1), 0.3, 0.0, False, emission=(1.0, 0.35, 0.1, 5.0))
HAZARD = streifen("hazard", breite=0.07)

FX, FY0, FY1, FZ = 0.95, -1.75, 1.45, 0.05     # Tragrahmen: halbe Breite, vorne, hinten, Höhe der Unterkante

# --- Tragrahmen: zwei Längsträger, Querträger, Diagonalen, Deckplatten (C1) ----------------------------------------------
for sx in (-1, 1):
    box(f"longeron{sx}", (0.16, FY1 - FY0, 0.18), (sx * FX, (FY0 + FY1) / 2, FZ + 0.09), HULL, 0.02)
    nieten(f"longriv{sx}", (sx * (FX + 0.085), FY0 + 0.1, FZ + 0.09), (sx * (FX + 0.085), FY1 - 0.1, FZ + 0.09), 22, IRON,
           0.014, "x" if sx > 0 else "-x")
for k, yy in enumerate((FY0 + 0.08, -0.85, 0.35, FY1 - 0.08)):
    box(f"crossbeam{k}", (2 * FX, 0.14, 0.14), (0, yy, FZ + 0.08), HULL, 0.018)
for k, (y0, y1) in enumerate(((FY0 + 0.1, -0.85), (-0.85, 0.35), (0.35, FY1 - 0.1))):
    for sx in (-1, 1):
        rohr(f"brace{k}{sx}", [(sx * (FX - 0.05), y0, FZ + 0.1), (-sx * (FX - 0.05), y1, FZ + 0.1)], 0.025, FRAME, False)
# Mittelteil auf dem Rahmen: Steuerkopf vorne, Tanks und Winden in der Mitte
profil("pod", [(-2.05, 0.12), (-1.95, 0.3), (-1.55, 0.42), (-1.0, 0.42), (-0.95, 0.12)], -0.4, 0.4, HULL, 0.02)
tafel("sensor", (-2.02, 0.18), (-1.97, 0.28), 0.36, 0.0, EYE, 0.012, 0.0)
tafel("sensorhood", (-1.96, 0.3), (-1.6, 0.43), 0.5, 0.0, HULL2, 0.03)
gitter("podgrill", (0.4, 0.3, 0.02), (0, -1.25, 0.43), 6, DARK, IRON)
for sx in (-1, 1):
    cyl(f"tank{sx}", 0.16, 1.1, (sx * 0.42, -0.25, 0.32), HULL2, rot=(R(90), 0, 0), verts=20)
    for k in (-1, 0, 1):
        cyl(f"tankband{sx}{k}", 0.17, 0.04, (sx * 0.42, -0.25 + k * 0.4, 0.32), IRON, rot=(R(90), 0, 0), verts=20)
    flansch(f"tankcap{sx}", (sx * 0.42, -0.25 - 0.56, 0.32), 0.08, IRON, "-y", 6, DARK)
    cyl(f"winch{sx}", 0.1, 0.3, (sx * 0.4, 0.75, 0.28), IRON, rot=(0, R(90), 0), verts=16)
    cyl(f"winchdrum{sx}", 0.11, 0.18, (sx * 0.4, 0.75, 0.28), RUST, rot=(0, R(90), 0), verts=16)
box("spine", (0.3, 2.2, 0.12), (0, -0.25, 0.22), HULL2, 0.015)
box("tailblock", (0.6, 0.4, 0.22), (0, 1.25, 0.25), HULL, 0.02)
cyl("taillight", 0.03, 0.03, (0, 1.46, 0.28), GLOW, rot=(R(90), 0, 0), verts=10)
cyl("antenna", 0.01, 0.4, (0.15, 1.2, 0.55), IRON, verts=6)

# --- Vier Ecken: Triebwerksgondel mit langem Flügel (C2) ----------------------------------------------------------------------
CORNERS = ((0, -1.35), (1, 1.05))     # (Flügelpaar, y)
for pair, cy in CORNERS:
    for sx in (-1, 1):
        cx = sx * (FX + 0.2)
        profil(f"nacelle{sx}{pair}", [(cy - 0.42, 0.02), (cy - 0.36, 0.3), (cy + 0.38, 0.3), (cy + 0.44, 0.04),
                                       (cy + 0.3, -0.12), (cy - 0.3, -0.12)], cx - 0.2, cx + 0.2, HULL, 0.02)
        box(f"intake{sx}{pair}", (0.3, 0.02, 0.18), (cx, cy - 0.43, 0.14), DARK, 0.0)
        box(f"exhaust{sx}{pair}", (0.26, 0.02, 0.14), (cx, cy + 0.45, 0.12), GLOW, 0.0)
        gitter(f"nacgrill{sx}{pair}", (0.28, 0.4, 0.02), (cx, cy, 0.31), 5, DARK)
        box(f"nacstripe{sx}{pair}", (0.41, 0.06, 0.1), (cx, cy - 0.3, 0.2), HAZARD, 0.006)
ROOT_X = FX + 0.42
for pair, (cy, span, chord) in enumerate(((-1.35, 2.3, 0.36), (1.05, 2.1, 0.34))):
    for sx in (-1, 1):
        tx, _ = gerader_fluegel(pair, sx, cy, span, chord, 0.22, ROOT_X, PANEL, FRAME, HULL2, IRON, felder=9)
        if pair == 0:
            box(f"tip{sx}", (0.06, 0.06, 0.04), (sx * (ROOT_X + tx * math.cos(R(4))), cy, 0.22 + tx * math.sin(R(4))),
                GLOW, 0.0)

# --- Greifrahmen unter dem Tragrahmen: Längsträger in Ernterbreite, vier Klauen, Seile -----------------------------------------
for sx in (-1, 1):
    box(f"rail{sx}", (0.09, 1.9, 0.09), (sx * 0.69, -0.25, -0.42), IRON, 0.012)
    for sy in (-1, 1):
        box(f"talon{sx}{sy}", (0.08, 0.08, 0.32), (sx * 0.69, -0.25 + sy * 0.85, -0.58), IRON, 0.012)
        box(f"talonstripe{sx}{sy}", (0.085, 0.085, 0.1), (sx * 0.69, -0.25 + sy * 0.85, -0.5), HAZARD, 0.01)
        rohr(f"hanger{sx}{sy}", [(sx * 0.8, -0.25 + sy * 0.7, FZ), (sx * 0.69, -0.25 + sy * 0.7, -0.38)], 0.02, FRAME, False)
for yy in (-0.85, 0.35):
    box(f"crossbar{yy}", (1.5, 0.08, 0.08), (0, yy, -0.38), IRON, 0.012)

szene.render(lift=LIFT, pose=szene.fluegel_vorbereiten())
