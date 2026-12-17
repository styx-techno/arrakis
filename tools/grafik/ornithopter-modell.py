# Ornithopter, Grafik 2 (docs/plan-grafik-2.md): frisches Design in der Stimmung der Wüstenfilme, eigene Formen.
# Insektenhafter Schwingenflieger: runde Glaskanzel mit Rippenrahmen vorne, gedrungener Mittelteil mit den
# Flügelwurzeln und zwei Triebwerksgondeln, gegliederter Hinterleib, zwei Paar lange Flügel aus Adern und
# halbdurchsichtiger Membran, Landebeine und Greifklauen für den Ernter.
# Aufruf: python ornithopter-modell.py ROH_DIR MODUS [richtungen] [teil]  (Python mit dem Modul bpy, pip install bpy)
# MODUS wie beim Ernter (szene.py). Der Rumpf sitzt mit seiner Mitte im Ursprung: Das ist der Rumpfpunkt des
# Spider-Fahrzeugs (prototypes/ornithopter.lua). Den Abstand des Schattens zur Flughöhe setzt das Spiel selbst; das
# Schattenbild entsteht deshalb nur knapp über dem Boden (LIFT), damit Beine und Klauen nicht im Boden stecken.
# Namen, an denen etwas hängt: wing/spar/rib/stripe<paar><seite> und hinge<paar><seite> (Flügelschlag, szene.py),
# tip<seite> (Positionslicht am vorderen Paar), stripe* (Farbmaske).
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import szene
from szene import mat, box, cyl, prism
from stil2 import nieten, rohr, flansch, streifen
from flieger import ell, fluegel

LIFT = 0.6
# Spannweite gut 4,4 Kacheln; mit der V-Form ragen die Flügelspitzen gut 3 Kacheln aus der Mitte: Rumpf 7, Schatten 8.
szene.start("ornithopter", {"vorschau": 7, "shadow": 8, "default": 7}, ("stripe",), stil=2)
R = math.radians

HULL = mat("hull", (0.3, 0.26, 0.2), 0.5, 0.35, wear=0.9, rust=0.3, dirt=1.2, panels=0.6)   # sandgraues Metall
HULL2 = mat("hull2", (0.15, 0.14, 0.125), 0.5, 0.5, wear=1.0, rust=0.45)                     # Rahmen, Gelenke
IRON = mat("iron", (0.24, 0.235, 0.23), 0.35, 0.85, wear=0.7, rust=0.35, bare=True)
DARK = mat("dark", (0.05, 0.045, 0.04), 0.7, 0.4, wear=0.4)
RUST = mat("rust", (0.34, 0.17, 0.08), 0.5, 0.4, rust=0.7)
VEIN = mat("vein", (0.13, 0.12, 0.105), 0.45, 0.6, wear=0.8, rust=0.2, sand=0.5)
MEMBRANE = mat("membrane", (0.42, 0.36, 0.26), 0.3, 0.0, False)
_b = MEMBRANE.node_tree.nodes["Principled BSDF"]
_b.inputs["Alpha"].default_value = 0.38
GLASS = mat("glass", (0.04, 0.07, 0.08), 0.04, 0.5, False)
GLOW = mat("glow", (1.0, 0.7, 0.35), 0.3, 0.0, False, emission=(1.0, 0.6, 0.25, 4.0))
LAMP = mat("lamp", (1.0, 0.9, 0.6), 0.3, 0.0, False, emission=(1.0, 0.85, 0.55, 5.0))
HAZARD = streifen("hazard", breite=0.05)


# Maße in Kacheln. Vorne = -Y. Rumpf 3,1 lang.
# --- Kanzel: runde Glasblase mit Rippenrahmen ----------------------------------------------------------------------------
ell("cockpitshell", (0.34, 0.42, 0.26), (0, -1.05, 0.02), HULL)
ell("canopy", (0.29, 0.36, 0.24), (0, -1.12, 0.08), GLASS)
for k in range(5):
    a = R(-60 + k * 30)
    cyl(f"canopyrib{k}", 0.29, 0.018, (0, -1.12, 0.08), HULL2, rot=(R(90), 0, a), verts=32)
cyl("canopyring", 0.31, 0.025, (0, -0.92, 0.04), HULL2, rot=(R(90), 0, 0), verts=32)
ell("chin", (0.22, 0.25, 0.12), (0, -1.15, -0.15), HULL2)
box("chinlamp", (0.12, 0.02, 0.04), (0, -1.39, -0.14), LAMP, 0.0)
# --- Mittelteil (Thorax) mit Flügelwurzeln -------------------------------------------------------------------------------
ell("thorax", (0.42, 0.62, 0.3), (0, -0.25, 0.05), HULL)
ell("thoraxtop", (0.25, 0.5, 0.12), (0, -0.25, 0.3), HULL2)
for sx in (-1, 1):
    ell(f"wingroot{sx}", (0.16, 0.5, 0.12), (sx * 0.36, -0.2, 0.22), HULL2)
nieten("spinerivet", (0, -0.65, 0.41), (0, 0.15, 0.41), 9, IRON, 0.014)
for sx in (-1, 1):
    nieten(f"flankriv{sx}", (sx * 0.4, -0.65, 0.05), (sx * 0.4, 0.2, 0.05), 8, IRON, 0.013, "x" if sx > 0 else "-x")
flansch("hatch", (0, 0.0, 0.405), 0.09, HULL, "z", 6, IRON)
# --- Triebwerksgondeln seitlich unter den Flügelwurzeln ------------------------------------------------------------------
for sx in (-1, 1):
    ell(f"nacelle{sx}", (0.13, 0.42, 0.13), (sx * 0.5, 0.05, -0.12), HULL)
    cyl(f"intake{sx}", 0.1, 0.04, (sx * 0.5, -0.36, -0.12), DARK, rot=(R(90), 0, 0), verts=16)
    cyl(f"intakering{sx}", 0.115, 0.03, (sx * 0.5, -0.34, -0.12), IRON, rot=(R(90), 0, 0), verts=16)
    cyl(f"exhaust{sx}", 0.08, 0.04, (sx * 0.5, 0.46, -0.12), GLOW, rot=(R(90), 0, 0), verts=16)
    cyl(f"exhaustring{sx}", 0.095, 0.05, (sx * 0.5, 0.44, -0.12), RUST, rot=(R(90), 0, 0), verts=16)
    for yy in (-0.15, 0.2):
        cyl(f"nacband{sx}{yy}", 0.135, 0.025, (sx * 0.5, yy, -0.12), HULL2, rot=(R(90), 0, 0), verts=16)
    rohr(f"fuelline{sx}", [(sx * 0.25, 0.15, 0.15), (sx * 0.4, 0.25, 0.02), (sx * 0.5, 0.3, -0.02)], 0.02, RUST)
# --- Hinterleib: gegliedert, verjüngt, mit Leitwerk ------------------------------------------------------------------------
for k in range(4):
    y = 0.42 + k * 0.27
    s = 1.0 - k * 0.17
    ell(f"abdomen{k}", (0.2 * s, 0.17, 0.15 * s), (0, y, 0.0), HULL if k % 2 == 0 else HULL2)
    cyl(f"abdoring{k}", 0.2 * s + 0.01, 0.025, (0, y + 0.14, 0.0), IRON, rot=(R(90), 0, 0), verts=20)
for sx in (-1, 1):
    prism(f"fin{sx}", [(0, 0), (0.3, 0.12), (0.3, 0.25), (0, 0.22)], -0.012, 0.012, HULL2,
          (sx * 0.06, 1.25, 0.05), (0, sx * R(-60), 0), 0.004)
cyl("taillight", 0.03, 0.03, (0, 1.36, 0.06), GLOW, rot=(R(90), 0, 0), verts=10)
cyl("antenna", 0.008, 0.35, (0.08, 0.1, 0.55), IRON, verts=6)

# --- Flügel: zwei Paare, Adern (Holm, Längs- und Queradern) mit halbdurchsichtiger Membran ---------------------------------
ROOT_X = 0.42
for pair, (y, span, chord, sweep) in enumerate(((-0.45, 2.2, 0.48, -0.3), (-0.02, 1.95, 0.42, 0.25))):
    for sx in (-1, 1):
        tx, ty = fluegel(pair, sx, y, span, chord, sweep, 0.24, ROOT_X, MEMBRANE, VEIN, HULL2, IRON)
        if pair == 0:
            box(f"tip{sx}", (0.05, 0.05, 0.035), (sx * (ROOT_X + tx * math.cos(R(7))), y + ty, 0.24 + tx * math.sin(R(7))),
                GLOW, 0.0)

# --- Landebeine (eingeklappt) und Greifklauen für den Ernter ---------------------------------------------------------------
for sx in (-1, 1):
    for sy, yy in ((-1, -0.55), (1, 0.15)):
        rohr(f"leg{sx}{sy}", [(sx * 0.3, yy, -0.12), (sx * 0.55, yy + sy * 0.12, -0.22), (sx * 0.5, yy + sy * 0.2, -0.45)],
             0.022, HULL2)
        cyl(f"foot{sx}{sy}", 0.05, 0.03, (sx * 0.5, yy + sy * 0.2, -0.47), IRON, verts=10)
for sy in (-1, 1):
    box(f"claw{sy}", (0.7, 0.06, 0.06), (0, -0.25 + sy * 0.35, -0.32), IRON, 0.01)
    box(f"clawstripe{sy}", (0.45, 0.065, 0.065), (0, -0.25 + sy * 0.35, -0.32), HAZARD, 0.008)
    for sx in (-1, 1):
        box(f"talon{sy}{sx}", (0.05, 0.05, 0.22), (sx * 0.33, -0.25 + sy * 0.35, -0.42), IRON, 0.01)

szene.render(lift=LIFT, pose=szene.fluegel_vorbereiten())
