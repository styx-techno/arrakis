# Carryall, Grafik 2 (docs/plan-grafik-2.md): unbemannter schwerer Lastenflieger der Leitstelle, frisches Design in der
# Stimmung der Wüstenfilme, eigene Formen. Langer gepanzerter Rücken mit Sensorkopf statt Kanzel, vier
# Triebwerksgondeln, zwei Paar große Libellenflügel (flieger.py), Seilwinden und ein breiter Greifrahmen für den Ernter.
# Aufruf wie beim Ornithopter: python carryall-modell.py ROH_DIR MODUS [richtungen] [teil]
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import szene
from szene import mat, box, cyl
from stil2 import nieten, rohr, flansch, gitter, streifen
from flieger import ell, fluegel

LIFT = 0.6
K = 1.25    # Maßstab gegenüber dem Ornithopter (Flügel, Greifrahmen)
# Spannweite gut 5,5 Kacheln, mit der V-Form ragen die Spitzen knapp 4 Kacheln aus der Mitte: Rumpf 9, Schatten 10.
szene.start("carryall", {"vorschau": 9, "shadow": 10, "default": 9}, ("stripe",), stil=2)
R = math.radians

HULL = mat("hull", (0.17, 0.155, 0.13), 0.5, 0.45, wear=1.0, rust=0.45, dirt=1.2, panels=0.7)   # dunkles Metall
HULL2 = mat("hull2", (0.1, 0.095, 0.085), 0.55, 0.5, wear=1.0, rust=0.5)
SANDP = mat("sandpaint", (0.3, 0.24, 0.17), 0.6, 0.2, wear=1.0, rust=0.4)      # Sandlack auf Rücken und Gondeln
IRON = mat("iron", (0.24, 0.235, 0.23), 0.35, 0.85, wear=0.7, rust=0.4, bare=True)
DARK = mat("dark", (0.045, 0.04, 0.035), 0.7, 0.4, wear=0.4)
RUST = mat("rust", (0.34, 0.17, 0.08), 0.5, 0.4, rust=0.7)
VEIN = mat("vein", (0.1, 0.095, 0.085), 0.45, 0.6, wear=0.8, rust=0.3, sand=0.5)
MEMBRANE = mat("membrane", (0.33, 0.29, 0.22), 0.3, 0.0, False)
MEMBRANE.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.45
GLOW = mat("glow", (1.0, 0.7, 0.35), 0.3, 0.0, False, emission=(1.0, 0.6, 0.25, 4.0))
EYE = mat("eye", (1.0, 0.3, 0.1), 0.3, 0.0, False, emission=(1.0, 0.35, 0.1, 5.0))
HAZARD = streifen("hazard", breite=0.07)

# Maße in Kacheln, vorne = -Y. Rumpf ~3,9 lang.
# --- Sensorkopf vorne: gepanzerter Keil mit Sensorschlitz ------------------------------------------------------------------
ell("head", (0.36, 0.5, 0.24), (0, -1.55, 0.05), HULL)
ell("headplate", (0.3, 0.42, 0.14), (0, -1.5, 0.17), SANDP)
box("sensorslit", (0.4, 0.04, 0.05), (0, -1.98, 0.08), EYE, 0.0, rot=(R(-20), 0, 0))
box("sensorhood", (0.46, 0.08, 0.04), (0, -1.96, 0.14), HULL2, 0.01, rot=(R(-20), 0, 0))
for sx in (-1, 1):
    cyl(f"lamp{sx}", 0.04, 0.04, (sx * 0.22, -1.88, -0.05), GLOW, rot=(R(90), 0, 0), verts=10)
# --- Rücken: langer gepanzerter Mittelteil, Seilwinden, Lüftung ---------------------------------------------------------
ell("spine", (0.5, 1.15, 0.32), (0, -0.35, 0.05), HULL)
ell("spinetop", (0.34, 0.95, 0.14), (0, -0.35, 0.3), SANDP)
for sx in (-1, 1):
    ell(f"wingroot{sx}", (0.18, 0.75, 0.13), (sx * 0.44, -0.35, 0.24), HULL2)
    nieten(f"spineriv{sx}", (sx * 0.47, -1.15, 0.08), (sx * 0.47, 0.4, 0.08), 12, IRON, 0.016, "x" if sx > 0 else "-x")
gitter("spinegrill", (0.32, 0.5, 0.02), (0, -0.75, 0.43), 7, DARK, IRON)
for sx in (-1, 1):
    cyl(f"winch{sx}", 0.09, 0.32, (sx * 0.2, 0.05, 0.42), IRON, rot=(0, R(90), 0), verts=16)
    cyl(f"winchdrum{sx}", 0.1, 0.18, (sx * 0.2, 0.05, 0.42), RUST, rot=(0, R(90), 0), verts=16)
flansch("hatch", (0, -0.2, 0.445), 0.1, HULL, "z", 6, IRON)
# --- Vier Triebwerksgondeln -----------------------------------------------------------------------------------------------
for sx in (-1, 1):
    for gy in (-0.85, 0.15):
        ell(f"nacelle{sx}{gy}", (0.15, 0.4, 0.15), (sx * 0.66, gy, -0.12), SANDP)
        cyl(f"intake{sx}{gy}", 0.11, 0.04, (sx * 0.66, gy - 0.38, -0.12), DARK, rot=(R(90), 0, 0), verts=16)
        cyl(f"exh{sx}{gy}", 0.09, 0.04, (sx * 0.66, gy + 0.42, -0.12), GLOW, rot=(R(90), 0, 0), verts=16)
        cyl(f"exhring{sx}{gy}", 0.105, 0.05, (sx * 0.66, gy + 0.4, -0.12), RUST, rot=(R(90), 0, 0), verts=16)
        cyl(f"nacband{sx}{gy}", 0.155, 0.03, (sx * 0.66, gy, -0.12), HULL2, rot=(R(90), 0, 0), verts=16)
        rohr(f"pylon{sx}{gy}", [(sx * 0.38, gy, 0.0), (sx * 0.62, gy, -0.05)], 0.04, HULL2, False)
# --- Heck: gegliederter Ausleger mit Leitwerk -------------------------------------------------------------------------------
for k in range(3):
    y = 0.85 + k * 0.3
    s = 1.0 - k * 0.2
    ell(f"tail{k}", (0.24 * s, 0.2, 0.17 * s), (0, y, 0.0), HULL if k % 2 == 0 else HULL2)
    cyl(f"tailring{k}", 0.24 * s + 0.01, 0.03, (0, y + 0.16, 0.0), IRON, rot=(R(90), 0, 0), verts=20)
for sx in (-1, 1):
    box(f"fin{sx}", (0.03, 0.32, 0.28), (sx * 0.1, 1.5, 0.15), HULL2, 0.008, rot=(0, sx * R(30), 0))
cyl("taillight", 0.035, 0.03, (0, 1.62, 0.05), GLOW, rot=(R(90), 0, 0), verts=10)
# --- Flügel (größer als beim Ornithopter) ----------------------------------------------------------------------------------
ROOT_X = 0.5
for pair, (y, span, chord, sweep) in enumerate(((-0.55, 2.2, 0.52, -0.28), (0.2, 1.95, 0.46, 0.22))):
    for sx in (-1, 1):
        tx, ty = fluegel(pair, sx, y, span, chord, sweep, 0.22, ROOT_X, MEMBRANE, VEIN, HULL2, IRON, k=K, queradern=10)
        if pair == 0:
            box(f"tip{sx}", (0.06, 0.06, 0.04),
                (sx * (ROOT_X * K + tx * math.cos(R(7))), y * K + ty, 0.22 * K + tx * math.sin(R(7))), GLOW, 0.0)
# --- Greifrahmen: zwei Längsträger in Ernterbreite, Querjoch, vier Klauen mit Warnfarbe --------------------------------------
for sx in (-1, 1):
    box(f"rail{sx}", (0.09, 1.9, 0.09), (sx * 0.69, -0.25, -0.42), IRON, 0.012)
    for sy in (-1, 1):
        box(f"talon{sx}{sy}", (0.08, 0.08, 0.32), (sx * 0.69, -0.25 + sy * 0.85, -0.58), IRON, 0.012)
        box(f"talonstripe{sx}{sy}", (0.085, 0.085, 0.1), (sx * 0.69, -0.25 + sy * 0.85, -0.5), HAZARD, 0.01)
        rohr(f"cable{sx}{sy}", [(sx * 0.2, 0.05, 0.35), (sx * 0.5, -0.25 + sy * 0.6, -0.05), (sx * 0.69, -0.25 + sy * 0.85, -0.38)],
             0.01, DARK, False)
for yy in (-0.85, 0.35):
    box(f"crossbar{yy}", (1.5, 0.08, 0.08), (0, yy, -0.38), IRON, 0.012)

szene.render(lift=LIFT, pose=szene.fluegel_vorbereiten())
