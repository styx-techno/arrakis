# Ornithopter, Grafik 2 (docs/plan-grafik-2.md), Probe 2 nach Max' Merkmalen O1–O4: kantiger, nüchterner Rumpf (O1),
# lange gerade Flügel, zwei hintereinander an jeder Seite (O2), Kufen und eine Kanzel mit flachen Scheiben (O3),
# dunkles Militärgrau-Braun (O4). Eigene Formen. Bauteile in flieger.py und stil2.py.
# Aufruf: python ornithopter-modell.py ROH_DIR MODUS [richtungen] [teil]  (Python mit dem Modul bpy, pip install bpy)
# MODUS wie beim Ernter (szene.py). Der Rumpf sitzt mit seiner Mitte im Ursprung: Das ist der Rumpfpunkt des
# Spider-Fahrzeugs (prototypes/ornithopter.lua). Den Abstand des Schattens zur Flughöhe setzt das Spiel selbst; das
# Schattenbild entsteht deshalb nur knapp über dem Boden (LIFT), damit Kufen und Klauen nicht im Boden stecken.
# Namen, an denen etwas hängt: wing/spar/rib/stripe<paar><seite> und hinge<paar><seite> (Flügelschlag, szene.py),
# tip<seite> (Positionslicht am vorderen Paar), stripe* (Farbmaske). Greifklauen 0,6 Kacheln unter der Rumpfmitte
# (scripts/flyer.lua IMAGE_OFFSET).
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import szene
from szene import mat, box, cyl
from stil2 import nieten, rohr, flansch, gitter, streifen, profil, keil, tafel
from flieger import gerader_fluegel

LIFT = 0.6
szene.start("ornithopter", {"vorschau": 7, "shadow": 8, "default": 7}, ("stripe",), stil=2)
R = math.radians

HULL = mat("hull", (0.11, 0.1, 0.088), 0.55, 0.45, wear=1.0, rust=0.4, dirt=1.2, sand=0.35, panels=0.9)
HULL2 = mat("hull2", (0.07, 0.066, 0.06), 0.55, 0.5, wear=1.0, rust=0.5)
IRON = mat("iron", (0.22, 0.215, 0.21), 0.35, 0.85, wear=0.7, rust=0.45, bare=True)
DARK = mat("dark", (0.035, 0.032, 0.03), 0.7, 0.4, wear=0.4)
RUST = mat("rust", (0.3, 0.14, 0.06), 0.5, 0.4, rust=0.8)
FRAME = mat("frame", (0.09, 0.085, 0.078), 0.45, 0.6, wear=0.9, rust=0.4, sand=0.6)
PANEL = mat("panel", (0.3, 0.28, 0.24), 0.4, 0.1, False)
PANEL.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.5
GLASS = mat("glass", (0.03, 0.05, 0.055), 0.04, 0.5, False)
GLOW = mat("glow", (1.0, 0.7, 0.35), 0.3, 0.0, False, emission=(1.0, 0.6, 0.25, 4.0))
LAMP = mat("lamp", (1.0, 0.9, 0.6), 0.3, 0.0, False, emission=(1.0, 0.85, 0.55, 5.0))
HAZARD = streifen("hazard", breite=0.05)

# Maße in Kacheln. Vorne = -Y. Rumpf ~3 lang, 0,64 breit.
# --- Rumpf: Kanzel mit flachen Scheiben, kantiger Mittelteil, Ausleger ---------------------------------------------------
# Seitenprofil (y, z) des ganzen Rumpfs; die Schultern fallen nach außen ab (keil)
PROF_IN = [(-1.45, -0.05), (-1.4, 0.08), (-1.0, 0.36), (0.55, 0.36), (0.75, 0.2), (1.55, 0.12), (1.55, 0.0),
           (0.7, -0.12), (0.45, -0.24), (-0.9, -0.24)]
PROF_OUT = [(-1.35, -0.04), (-1.3, 0.06), (-0.95, 0.26), (0.5, 0.26), (0.7, 0.12), (1.5, 0.07), (1.5, 0.02),
            (0.65, -0.08), (0.42, -0.18), (-0.85, -0.18)]
keil("bodyl", PROF_IN, PROF_OUT, 0.0, -0.32, HULL, 0.02)
keil("bodyr", PROF_IN, PROF_OUT, 0.0, 0.32, HULL, 0.02)
# Kanzel: flache Scheiben in der Schräge vorne und seitlich
tafel("windscreen", (-1.36, 0.1), (-1.03, 0.34), 0.4, 0.0, GLASS, 0.012, 0.0)
for sx in (-1, 1):
    tafel(f"windscreen{sx}", (-1.33, 0.1), (-1.04, 0.32), 0.14, sx * 0.24, GLASS, 0.012, 0.0)
    box(f"sidewin{sx}", (0.012, 0.42, 0.13), (sx * 0.305, -0.75, 0.17), GLASS, 0.0)
    box(f"sidewinbar{sx}", (0.016, 0.02, 0.14), (sx * 0.31, -0.75, 0.17), FRAME, 0.0)
for k in range(2):
    tafel(f"screenbar{k}", (-1.36, 0.1), (-1.03, 0.34), 0.018, -0.17 + k * 0.34, FRAME, 0.02, 0.0)
# Rückenteil: Wartungsklappen, Lüftung, Antennen
gitter("spinegrill", (0.3, 0.4, 0.02), (0, 0.05, 0.37), 6, DARK, IRON)
flansch("hatch", (0, -0.5, 0.37), 0.09, HULL2, "z", 6, IRON)
nieten("spineriv", (-0.25, -0.9, 0.365), (-0.25, 0.5, 0.365), 12, IRON, 0.012)
nieten("spineriv2", (0.25, -0.9, 0.365), (0.25, 0.5, 0.365), 12, IRON, 0.012)
cyl("antenna", 0.008, 0.35, (0.12, 0.4, 0.53), IRON, verts=6)
cyl("antenna2", 0.008, 0.22, (-0.12, 0.45, 0.47), IRON, verts=6)
# Leitwerk am Ausleger
box("tailfin", (0.03, 0.32, 0.3), (0, 1.38, 0.26), HULL2, 0.008)
box("tailplane", (0.75, 0.2, 0.025), (0, 1.42, 0.1), HULL2, 0.006)
cyl("taillight", 0.025, 0.03, (0, 1.56, 0.06), GLOW, rot=(R(90), 0, 0), verts=10)
# Triebwerke: zwei kantige Gondeln unter dem hinteren Rumpf
for sx in (-1, 1):
    profil(f"engine{sx}", [(0.05, -0.32), (0.1, -0.18), (0.75, -0.16), (0.8, -0.3)], sx * 0.18, sx * 0.4, HULL2, 0.015)
    box(f"intake{sx}", (0.18, 0.02, 0.1), (sx * 0.29, 0.06, -0.25), DARK, 0.0)
    box(f"exhaust{sx}", (0.16, 0.02, 0.09), (sx * 0.29, 0.79, -0.24), GLOW, 0.0)
# Flügelwurzeln: zwei kantige Pylone je Seite (vorne, hinten)
for sx in (-1, 1):
    for py in (-0.55, 0.2):
        box(f"pylon{sx}{py}", (0.16, 0.3, 0.12), (sx * 0.38, py, 0.24), HULL2, 0.015)
        nieten(f"pylonriv{sx}{py}", (sx * 0.38, py - 0.12, 0.305), (sx * 0.38, py + 0.12, 0.305), 4, IRON, 0.011)
# Lampen
box("noselamp", (0.16, 0.02, 0.035), (0, -1.43, 0.0), LAMP, 0.0)

# --- Flügel: zwei lange gerade Flügel hintereinander an jeder Seite --------------------------------------------------------
ROOT_X = 0.44
for pair, (y, span, chord) in enumerate(((-0.55, 2.2, 0.34), (0.2, 2.0, 0.3))):
    for sx in (-1, 1):
        tx, _ = gerader_fluegel(pair, sx, y, span, chord, 0.24, ROOT_X, PANEL, FRAME, HULL2, IRON)
        if pair == 0:
            box(f"tip{sx}", (0.05, 0.05, 0.035), (sx * (ROOT_X + tx * math.cos(R(4))), y, 0.24 + tx * math.sin(R(4))),
                GLOW, 0.0)

# --- Kufen (O3) und Greifklauen für den Ernter -------------------------------------------------------------------------------
for sx in (-1, 1):
    rohr(f"skid{sx}", [(sx * 0.42, -1.15, -0.38), (sx * 0.42, -1.05, -0.45), (sx * 0.42, 0.75, -0.45)], 0.025, IRON, False)
    for sy in (-0.85, 0.45):
        rohr(f"skidstrut{sx}{sy}", [(sx * 0.25, sy, -0.2), (sx * 0.42, sy, -0.45)], 0.02, FRAME, False)
for sy in (-1, 1):
    box(f"claw{sy}", (0.7, 0.06, 0.06), (0, -0.25 + sy * 0.35, -0.32), IRON, 0.01)
    box(f"clawstripe{sy}", (0.45, 0.065, 0.065), (0, -0.25 + sy * 0.35, -0.32), HAZARD, 0.008)
    for sx in (-1, 1):
        box(f"talon{sy}{sx}", (0.05, 0.05, 0.22), (sx * 0.33, -0.25 + sy * 0.35, -0.42), IRON, 0.01)

szene.render(lift=LIFT, pose=szene.fluegel_vorbereiten())
