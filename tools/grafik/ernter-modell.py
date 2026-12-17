# Spice-Ernter, Grafik 2 (docs/plan-grafik-2.md), Probe 2 nach Max' Merkmalen E1–E4: hoch und kastig wie eine
# fahrende Fabrik (E1), dunkel rostbraun und staubig (E2), zwei breite Förderbänder vorne bis zum Boden (E3), Hebegerüst
# mit vier Ösen oben, an dem der Carryall ihn hebt (E4). Eigene Formen. Gerendert wie Factorio-Fahrzeuge (Ortho,
# 45 Grad, Licht von links oben, stil2.py).
# Aufruf: python ernter-modell.py ROH_DIR MODUS [richtungen] [teil]  (Python mit dem Modul bpy, pip install bpy)
# teil "anim": nur die Raupen (Rumpf als Aussparung), 4 Bilder je Richtung, Kettenglieder laufen.
# Umgebungsvariable ARRAKIS_VARIANTE=mk2: Ernter Mk2 (Wurmzahn-Klingen am Maul, dunkle Panzerung, dritter Auslass).
# MODUS: vorschau (mit Schatten, 7 Kacheln), base (ohne Boden), shadow (nur Schatten, 32 px je Kachel),
#        mask (Farbmaske für die Spielerfarbe), icon (eine Schrägansicht für Symbole).
# Namen, an denen etwas hängt: band* (Farbmaske), track*/link*/cleat*/wheel* (Raupen-Ebene).
import math, os, sys
VARIANTE = os.environ.get("ARRAKIS_VARIANTE", "mk1")
MK2 = VARIANTE == "mk2"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import bmesh
import szene
from szene import mat, box, cyl
from stil2 import nieten, rohr, flansch, gitter, streifen, profil, keil, tafel

szene.start("harvester", {"vorschau": 8, "shadow": 8, "default": 7}, ("band",), stil=2)
R = math.radians

# Farben: dunkles Rostbraun, stark verstaubt; Eisen; wenig Warnfarbe
BODY = mat("body", (0.11, 0.105, 0.1) if MK2 else (0.15, 0.1, 0.068), 0.65, 0.4, wear=0.9, rust=0.8, dirt=1.4,
           sand=1.0, panels=1.2, boden=0.5)
BODY2 = mat("body2", (0.07, 0.068, 0.065) if MK2 else (0.095, 0.068, 0.048), 0.6, 0.45, wear=1.0, rust=0.8, dirt=1.4,
            sand=1.3, boden=0.5)
DARK = mat("dark", (0.045, 0.038, 0.03), 0.7, 0.4, wear=0.5, rust=0.5)
IRON = mat("iron", (0.2, 0.19, 0.18), 0.4, 0.85, wear=0.7, rust=0.7, bare=True, sand=1.2)
TRACK = mat("track", (0.1, 0.085, 0.07), 0.75, 0.6, wear=0.4, rust=0.6, sand=1.8)
LINK = mat("link", (0.22, 0.2, 0.18), 0.45, 0.85, wear=1.0, rust=0.6, bare=True, sand=1.5)
BELT = mat("belt", (0.06, 0.05, 0.04), 0.85, 0.1, wear=0.3, rust=0.1, sand=2.0)
RUST = mat("rust", (0.3, 0.13, 0.05), 0.55, 0.3, wear=0.8, rust=0.9)
BAND = mat("bandpaint", (0.5, 0.45, 0.38), 0.55, 0.1, wear=1.0, rust=0.5, sand=1.2)   # unter der Spielerfarbe
HAZARD = streifen("hazard", a=(0.55, 0.4, 0.07), breite=0.09)
GLASS = mat("glass", (0.03, 0.045, 0.05), 0.05, 0.4, False)
LAMP = mat("lamp", (1.0, 0.85, 0.55), 0.3, 0.0, False, emission=(1.0, 0.78, 0.45, 6.0))
RED = mat("red", (0.8, 0.1, 0.05), 0.3, 0.0, False, emission=(1.0, 0.12, 0.05, 3.0))
MAW = mat("maw", (0.012, 0.01, 0.008), 0.95, 0.0, False)
IVORY = mat("ivory", (0.80, 0.76, 0.64), 0.3, 0.0, False)
DUST = mat("dustsand", (0.5, 0.39, 0.26), 0.95, 0.0, wear=0.0, rust=0.0, dirt=0.4, sand=0.0)

L, W = 3.2, 2.4          # Grundfläche in Kacheln, vorne = -Y


# --- Raupen: zwei lange, hohe Laufwerke -------------------------------------------------------------------------------
TX = W / 2 - 0.29           # Mitte der Raupe
TW = 0.56                   # Breite
TL = 1.5                    # halbe Länge
TRACK_PROFILE = [(-TL, 0.2), (-TL + 0.14, 0.0), (TL - 0.14, 0.0), (TL, 0.2), (TL - 0.1, 0.5), (-TL + 0.1, 0.5)]
TRACKS = []
for sx in (-1, 1):
    x = sx * TX
    profil(f"track{sx}", TRACK_PROFILE, x - TW / 2, x + TW / 2, TRACK, 0.05)
    for k in range(7):
        yy = -TL + 0.22 + k * (2 * TL - 0.44) / 6
        r = 0.19 if k in (0, 6) else 0.14
        cyl(f"wheel{sx}{k}", r, 0.05, (x + sx * (TW / 2 + 0.01), yy, 0.22), IRON, rot=(0, R(90), 0), verts=18)
        cyl(f"wheelhub{sx}{k}", r * 0.4, 0.07, (x + sx * (TW / 2 + 0.015), yy, 0.22), DARK, rot=(0, R(90), 0), verts=10)
    TRACKS.append((sx, x))

# --- Rumpf: hoher Kasten, leicht geböschte Wände, Rippen, darüber ein Aufbau (E1) -------------------------------------------
HX = W / 2 - 0.08
HULL_IN = [(-1.22, 0.5), (-1.3, 0.62), (-1.28, 1.42), (1.5, 1.42), (1.56, 0.6), (1.5, 0.5)]
profil("hull", HULL_IN, -HX, HX, BODY, 0.04)
# Aufbau: Maschinenhaus, etwas schmaler
profil("house", [(-0.75, 1.4), (-0.7, 1.68), (1.3, 1.68), (1.35, 1.4)], -0.78, 0.78, BODY2, 0.03)
for sx in (-1, 1):
    # senkrechte Rippen an den Flanken, waagerechter Gurt
    for k in range(9):
        yy = -1.1 + k * 0.32
        box(f"rib{sx}{k}", (0.06, 0.07, 0.86), (sx * (HX + 0.03), yy, 0.98), BODY2, 0.012)
    box(f"belt{sx}", (0.05, 2.85, 0.07), (sx * (HX + 0.045), 0.15, 1.12), IRON, 0.012)
    box(f"band{sx}", (0.012, 2.6, 0.11), (sx * (HX + 0.072), 0.15, 1.27), BAND, 0.004)        # Spielerfarbe
    nieten(f"beltriv{sx}", (sx * (HX + 0.072), -1.15, 1.12), (sx * (HX + 0.072), 1.45, 1.12), 22, IRON, 0.014,
           "x" if sx > 0 else "-x")
    box(f"dustskirt{sx}", (0.03, 2.9, 0.16), (sx * (HX + 0.02), 0.15, 0.42), DARK, 0.006)
    # Lüftungsgitter am Maschinenhaus
    gitter(f"housegrill{sx}", (0.03, 0.9, 0.18), (sx * 0.8, 0.6, 1.45), 9, DARK)
    for k in range(6):
        box(f"houselouver{sx}{k}", (0.025, 0.12, 0.2), (sx * 0.79, 0.25 + k * 0.15, 1.54), DARK, 0.0)

# --- Front: zwei breite Förderbänder bis zum Boden, dazwischen der Ansaugschacht (E3) -------------------------------------
BELT_ANG = math.atan2(0.85, 0.55)
for sx in (-1, 1):
    bx = sx * 0.55
    # Band als schräge Platte von (y -1.25, z 0.95) bis (y -1.8, z 0.08)
    cy, cz = (-1.25 - 1.8) / 2, (0.95 + 0.08) / 2
    ln = math.hypot(0.55, 0.87)
    box(f"conveyor{sx}", (0.78, ln, 0.06), (bx, cy, cz), BELT, 0.01, rot=(BELT_ANG, 0, 0))
    for side in (-1, 1):
        box(f"convrail{sx}{side}", (0.05, ln + 0.05, 0.14), (bx + side * 0.41, cy, cz + 0.03), IRON, 0.01,
            rot=(BELT_ANG, 0, 0))
    for k in range(7):
        t = (k + 0.5) / 7
        yy, zz = -1.25 - 0.55 * t, 0.95 - 0.87 * t
        box(f"cleatbelt{sx}{k}", (0.74, 0.025, 0.03), (bx, yy - 0.02, zz + 0.03), IRON, 0.003, rot=(BELT_ANG, 0, 0))
    cyl(f"roller{sx}", 0.07, 0.86, (bx, -1.8, 0.09), IRON, rot=(0, R(90), 0), verts=14)
    cyl(f"rollertop{sx}", 0.08, 0.86, (bx, -1.25, 0.95), RUST, rot=(0, R(90), 0), verts=14)
box("intake", (0.3, 0.5, 0.5), (0, -1.45, 0.4), MAW, 0.0)
box("intakehood", (2.3, 0.4, 0.08), (0, -1.38, 1.0), BODY2, 0.015, rot=(R(-20), 0, 0))
box("hoodstripe", (2.2, 0.06, 0.02), (0, -1.56, 1.06), HAZARD, 0.004, rot=(R(-20), 0, 0))
for k in range(4):
    box(f"hoodstrut{k}", (0.05, 0.05, 0.4), (-0.95 + k * 0.63, -1.42, 0.78), IRON, 0.008)
for sx in (-1, 1):
    box(f"floodhouse{sx}", (0.16, 0.08, 0.1), (sx * 1.0, -1.32, 1.25), DARK, 0.012, rot=(R(-25), 0, 0))
    box(f"flood{sx}", (0.12, 0.02, 0.06), (sx * 1.0, -1.365, 1.24), LAMP, 0.0, rot=(R(-25), 0, 0))

# --- Kanzel: kleiner Kasten vorne links oben mit flachen Scheiben -----------------------------------------------------------
box("cab", (0.5, 0.42, 0.3), (-0.6, -1.05, 1.57), BODY2, 0.02)
box("cabwin", (0.44, 0.02, 0.12), (-0.6, -1.265, 1.6), GLASS, 0.0)
box("cabwinside", (0.02, 0.3, 0.12), (-0.855, -1.05, 1.6), GLASS, 0.0)
for k in range(3):
    box(f"cabbar{k}", (0.015, 0.025, 0.13), (-0.8 + k * 0.2, -1.27, 1.6), IRON, 0.0)
box("cabroof", (0.54, 0.46, 0.03), (-0.6, -1.05, 1.735), IRON, 0.008)
cyl("mast", 0.012, 0.35, (-0.45, -0.9, 1.9), IRON, verts=6)
cyl("masttip", 0.025, 0.03, (-0.45, -0.9, 2.08), RED, verts=8)

# --- Hebegerüst mit vier Ösen oben (E4) ----------------------------------------------------------------------------------------
GZ = 1.84
for sx in (-1, 1):
    box(f"gantrybeam{sx}", (0.08, 2.0, 0.08), (sx * 0.62, 0.25, GZ), IRON, 0.012)
    for sy in (-1, 1):
        gy = 0.25 + sy * 0.9
        box(f"gantrypost{sx}{sy}", (0.07, 0.07, GZ - 1.68), (sx * 0.62, gy, (GZ + 1.68) / 2), IRON, 0.01)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.022, location=(sx * 0.62, gy, GZ + 0.09),
                                         rotation=(0, R(90), 0), major_segments=16, minor_segments=8)
        o = bpy.context.object
        o.name = f"lug{sx}{sy}"
        o.data.materials.append(RUST)
        o.parent = szene.root
        box(f"lugstripe{sx}{sy}", (0.1, 0.1, 0.03), (sx * 0.62, gy, GZ + 0.04), HAZARD, 0.005)
    # Diagonalstreben
    for sy in (-1, 1):
        rohr(f"brace{sx}{sy}", [(sx * 0.62, 0.25 + sy * 0.9, 1.7), (sx * 0.62, 0.25 + sy * 0.3, GZ - 0.04)], 0.018, IRON,
             False)
for gy in (-0.65, 1.15):
    box(f"gantrycross{gy}", (1.3, 0.07, 0.07), (0, gy, GZ), IRON, 0.01)

# --- Heck: Auslässe, Rückleuchten, Leiter ---------------------------------------------------------------------------------------
OUT = (-0.45, 0.45) if not MK2 else (-0.5, 0.0, 0.5)
for k, ox in enumerate(OUT):
    cyl(f"outlet{k}", 0.1, 0.22, (ox, 1.38, 1.62), IRON, verts=18)
    cyl(f"outletrim{k}", 0.115, 0.04, (ox, 1.38, 1.73), RUST, verts=18)
    cyl(f"outletin{k}", 0.08, 0.02, (ox, 1.38, 1.745), MAW, verts=14)
for sx in (-1, 1):
    box(f"taillamp{sx}", (0.12, 0.02, 0.05), (sx * 0.85, 1.56, 1.2), RED, 0.0)
for k in range(7):
    box(f"rearrung{k}", (0.22, 0.03, 0.025), (0.3, 1.565, 0.6 + k * 0.12), IRON, 0.0)
for sy in (-1, 1):
    box(f"rearrail{sy}", (0.025, 0.03, 0.85), (0.3 + sy * 0.11, 1.565, 0.95), IRON, 0.0)
gitter("reargrill", (0.6, 0.35, 0.02), (-0.4, 1.58, 0.9), 6, DARK)

if MK2:
    # Wurmzahn-Klingen an den Bandenden, Zusatzplatten
    for k in range(9):
        box(f"wormblade{k}", (0.08, 0.3, 0.08), (-0.84 + k * 0.21, -1.92, 0.08), IVORY, 0.02, rot=(R(-12), 0, 0))
    for sx in (-1, 1):
        for k in range(3):
            box(f"mk2plate{sx}{k}", (0.04, 0.75, 0.35), (sx * (HX + 0.09), -0.8 + k * 0.85, 0.8), BODY2, 0.015)

# --- Raupenketten: Glieder außen und Stollen oben laufen (Ebene "anim") ------------------------------------------------------
STEP = 0.15
links = []
for sx, x in TRACKS:
    nside = 20                               # 20 · 0,15 = 3,0 = ganze Länge
    for row, (z, sign) in enumerate(((0.41, -1), (0.09, 1))):
        for k in range(nside):
            o = box(f"link{sx}{row}{k}", (0.03, 0.08, 0.1), (x + sx * (TW / 2 + 0.012), 0, z), LINK, 0.006)
            links.append((o, k, sign, nside))
    ntop = 18                                # oben 2,7 lang
    for k in range(ntop):
        o = box(f"cleat{sx}{k}", (TW - 0.02, 0.06, 0.035), (x, 0, 0.515), LINK, 0.006)
        links.append((o, k, -1, ntop))
for sx, x in TRACKS:
    for name in [f"track{sx}"] + [f"wheel{sx}{k}" for k in range(7)] + [f"wheelhub{sx}{k}" for k in range(7)]:
        szene.WING_PARTS.append(next(o for o in szene.scene.objects if o.name == name))
szene.WING_PARTS.extend(o for o, *_ in links)


def raupen(f):
    off = STEP * f / szene.FLAP_FRAMES
    for o, k, sign, n in links:
        o.location.y = -n * STEP / 2 + ((k * STEP - sign * off) % (n * STEP)) + STEP / 2


raupen(0)
szene.render(pose=raupen)
