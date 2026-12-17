# Spice-Ernter, gerendert wie Factorio-Fahrzeuge (Ortho, 45 Grad, Licht von links oben). Grafik 2 (docs/plan-grafik-2.md):
# Vanilla-Detailgrad mit Nieten, Rohren, Gittern, Tanks, offenem Spice-Bunker und abgenutzten Materialien (stil2.py).
# Aufruf: python ernter-modell.py ROH_DIR MODUS [richtungen] [teil]  (Python mit dem Modul bpy, pip install bpy)
# teil "anim": nur die Raupen (Rumpf als Aussparung), 4 Bilder je Richtung, Kettenglieder laufen.
# Umgebungsvariable ARRAKIS_VARIANTE=mk2: Ernter Mk2 (Wurmzahn-Klingen am Maul, helle Panzerplatten, dritter Schlot).
# MODUS: vorschau (mit Schatten, 7 Kacheln), base (ohne Boden), shadow (nur Schatten, 32 px je Kachel),
#        mask (Farbmaske für die Spielerfarbe), icon (eine Schrägansicht für Symbole).
# Namen, an denen etwas hängt: skirt*/plate* (Farbmaske), track*/fender*/wheel*/link*/cleat* (Raupen-Ebene).
import math, os, sys
VARIANTE = os.environ.get("ARRAKIS_VARIANTE", "mk1")
MK2 = VARIANTE == "mk2"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import szene
from szene import mat, box, cyl, slab
from stil2 import nieten, rohr, flansch, gitter, streifen

szene.start("harvester", {"vorschau": 7, "shadow": 8, "default": 6}, ("skirt", "plate"), stil=2)
R = math.radians

# Materialien: dunkles warmes Metall, Bronze-Rahmen wie die Vanilla-Fahrzeuge, helle Tanks, blanker Stahl
HULL = mat("hull", (0.11, 0.095, 0.08), 0.55, 0.35, wear=0.9, rust=0.6, panels=0.85)
HULL2 = mat("hull2", (0.30, 0.31, 0.32) if MK2 else (0.21, 0.19, 0.16), 0.5, 0.45, wear=1.0, rust=0.35)
FRAME = mat("frame", (0.34, 0.19, 0.10), 0.45, 0.65, wear=1.0, rust=0.6)          # Bronze/Rost-Rahmen
TANKP = mat("tankpaint", (0.62, 0.57, 0.46), 0.5, 0.1, wear=1.0, rust=0.55)        # heller Lack (Tanks, Kanzel)
STEEL = mat("steel", (0.30, 0.30, 0.31), 0.35, 0.85, wear=0.6, rust=0.25, bare=True)
DARK = mat("dark", (0.06, 0.055, 0.05), 0.7, 0.4, wear=0.5, rust=0.2)
TRACK = mat("track", (0.10, 0.095, 0.09), 0.75, 0.5, wear=0.5, rust=0.3, sand=1.4)
LINK = mat("link", (0.20, 0.19, 0.18), 0.5, 0.8, wear=0.9, rust=0.4, bare=True, sand=1.2)
RUBBER = mat("rubber", (0.035, 0.032, 0.03), 0.9, 0.0, wear=0.2, rust=0.0)
HAZARD = streifen("hazard")
IVORY = mat("ivory", (0.80, 0.76, 0.64), 0.3, 0.0, False)
GLASS = mat("glass", (0.05, 0.08, 0.09), 0.05, 0.3, False)
LAMP = mat("lamp", (1.0, 0.85, 0.5), 0.3, 0.0, False, emission=(1.0, 0.75, 0.35, 5.0))
RED = mat("red", (0.8, 0.1, 0.05), 0.3, 0.0, False, emission=(1.0, 0.1, 0.05, 3.0))
MAW = mat("maw", (0.015, 0.012, 0.01), 0.95, 0.0, False)
SPICE = mat("spice", (0.30, 0.14, 0.055), 0.95, 0.0, wear=0.0, rust=0.0, dirt=0.8, sand=0.0, scale=3.0)

# Maße in Kacheln (1 Kachel = 1 m). Vorne = -Y (Factorio-Norden). Breit und flach: 2,4 x 3,2.
L, W = 3.2, 2.4

# --- Raupen: vier Laufwerke an den Ecken ----------------------------------------------------------------------------
TRACKS = []
for sx in (-1, 1):
    for sy in (-1, 1):
        x = sx * (W / 2 - 0.25)
        y = sy * 0.85
        slab(f"track{sx}{sy}", (x - 0.25, x + 0.25, y - 0.64, y + 0.64), (x - 0.25, x + 0.25, y - 0.52, y + 0.52),
             0.0, 0.42, TRACK, 0.07)
        # Lauf- und Leiträder an der Außenseite
        for k, (yy, r) in enumerate(((-0.48, 0.17), (-0.16, 0.12), (0.16, 0.12), (0.48, 0.17))):
            cyl(f"wheel{sx}{sy}{k}", r, 0.06, (x + sx * 0.255, y + yy, 0.21), STEEL, rot=(0, R(90), 0), verts=16)
            cyl(f"wheelhub{sx}{sy}{k}", r * 0.35, 0.08, (x + sx * 0.26, y + yy, 0.21), FRAME, rot=(0, R(90), 0), verts=10)
        # Kotflügel mit Bronze-Kante
        box(f"fender{sx}{sy}", (0.56, 1.32, 0.05), (x, y, 0.47), HULL2, 0.015)
        box(f"fenderlip{sx}{sy}", (0.04, 1.32, 0.09), (x + sx * 0.28, y, 0.44), FRAME, 0.01)
        TRACKS.append((sx, sy, x, y))

# --- Rumpf ---------------------------------------------------------------------------------------------------------
# Fahrgestell unten, darüber der breite flache Keil
box("chassis", (1.55, 2.9, 0.3), (0, 0.05, 0.42), DARK, 0.03)
slab("hull", (-W / 2 + 0.05, W / 2 - 0.05, -L / 2 + 0.35, L / 2 - 0.1), (-W / 2 + 0.33, W / 2 - 0.33, -L / 2 + 0.9, L / 2 - 0.3),
     0.5, 1.12, HULL, 0.035)
# Seitenschürzen (Spielerfarbe), schräg über den Raupen, mit Nietreihen und Teilungsfugen
SLOPE = math.atan2(0.18, 0.4)
for sx in (-1, 1):
    slab(f"skirt{sx}", (sx * (W / 2 - 0.02) - 0.03, sx * (W / 2 - 0.02) + 0.03, -L / 2 + 0.45, L / 2 - 0.15),
         (sx * (W / 2 - 0.2) - 0.03, sx * (W / 2 - 0.2) + 0.03, -L / 2 + 0.6, L / 2 - 0.25), 0.55, 0.95, HULL2, 0.012)
    for z, xo in ((0.6, W / 2 + 0.005), (0.9, W / 2 - 0.15)):
        nieten(f"skirtriv{sx}{z}", (sx * xo, -L / 2 + 0.62, z), (sx * xo, L / 2 - 0.3, z), 16, STEEL, 0.018,
               "x" if sx > 0 else "-x")
    for k in range(1, 4):
        yy = -L / 2 + 0.45 + k * (L - 0.6) / 4
        box(f"skirtseam{sx}{k}", (0.07, 0.018, 0.42), (sx * (W / 2 - 0.1), yy, 0.75), DARK, 0.0, rot=(0, -sx * SLOPE, 0))
    # aufgesetzte Panzerplatten (Spielerfarbe) zwischen den Fugen, mit Querrippe
    for k in range(4):
        yy = -L / 2 + 0.45 + (k + 0.5) * (L - 0.6) / 4
        box(f"skirtpanel{sx}{k}", (0.03, (L - 0.6) / 4 - 0.1, 0.26), (sx * (W / 2 - 0.08), yy, 0.75), HULL2, 0.008,
            rot=(0, -sx * SLOPE, 0))
        box(f"skirtrib{sx}{k}", (0.05, (L - 0.6) / 4 - 0.14, 0.035), (sx * (W / 2 - 0.06), yy, 0.75), FRAME, 0.006,
            rot=(0, -sx * SLOPE, 0))

# Aufgeschraubte Deckplatten vorne und hinten auf dem Rumpf, mit Nieten
for k, (y0, y1) in enumerate(((-L / 2 + 0.95, -0.55), (0.62, L / 2 - 0.35))):
    for sx in (-1, 1):
        box(f"deckplate{k}{sx}", (0.66, y1 - y0 - 0.06, 0.025), (sx * 0.36, (y0 + y1) / 2, 1.13), HULL2, 0.008)
        nieten(f"deckriv{k}{sx}", (sx * 0.36 - 0.3, y0 + 0.06, 1.145), (sx * 0.36 + 0.3, y0 + 0.06, 1.145), 6, STEEL, 0.014)

# --- Ansaugmaul vorne: Schneckenwalze unter einer Haube mit Warnstreifen -----------------------------------------------
slab("lip", (-W / 2 + 0.22, W / 2 - 0.22, -L / 2 + 0.02, -L / 2 + 0.42), (-W / 2 + 0.28, W / 2 - 0.28, -L / 2 + 0.22, -L / 2 + 0.47),
     0.36, 0.52, HULL2, 0.02)
box("lipstripe", (W - 0.5, 0.05, 0.08), (0, -L / 2 + 0.06, 0.4), HAZARD, 0.005, rot=(R(-30), 0, 0))
box("maw", (W - 0.55, 0.16, 0.24), (0, -L / 2 + 0.22, 0.22), MAW, 0.0)
cyl("auger", 0.11, W - 0.65, (0, -L / 2 + 0.17, 0.2), STEEL, rot=(0, R(90), 0), verts=16)
for k in range(14):
    xx = -0.82 + k * 0.126
    a = k * 0.9
    box(f"augerblade{k}", (0.025, 0.05, 0.26), (xx, -L / 2 + 0.17, 0.2), FRAME, 0.004, rot=(a, 0, 0))
for k in range(9):
    box(f"tooth{k}", (0.07, 0.17, 0.07), (-0.8 + k * 0.2, -L / 2 + 0.03, 0.1), STEEL, 0.01, rot=(R(-12), 0, 0))
for sx in (-1, 1):
    box(f"mawcheek{sx}", (0.08, 0.5, 0.36), (sx * (W / 2 - 0.3), -L / 2 + 0.25, 0.3), FRAME, 0.015)
    nieten(f"cheekriv{sx}", (sx * (W / 2 - 0.255), -L / 2 + 0.08, 0.42), (sx * (W / 2 - 0.255), -L / 2 + 0.44, 0.42), 4,
           STEEL, 0.016, "x" if sx > 0 else "-x")

# --- Förderkanal vom Maul die Frontschräge hinauf zum Bunker ------------------------------------------------------------
# Frontschräge des Rumpfs: von (y = -L/2 + 0.35, z = 0.5) bis (y = -L/2 + 0.9, z = 1.12)
CH = math.atan2(0.62, 0.55)
UP = (math.cos(CH), math.sin(CH))           # entlang der Schräge (y, z)
NO = (-math.sin(CH), math.cos(CH))          # Flächennormale (y, z)
def schraege(t, h):
    """Punkt auf der Frontschräge: t = 0 unten bis 1 oben, h Abstand über der Fläche."""
    return (-L / 2 + 0.35 + 0.55 * t + NO[0] * h, 0.5 + 0.62 * t + NO[1] * h)
cy, cz = schraege(0.5, 0.05)
box("chute", (0.38, 0.8, 0.1), (0, cy, cz), FRAME, 0.015, rot=(CH, 0, 0))
for k in range(6):
    cy, cz = schraege(0.12 + k * 0.15, 0.105)
    box(f"chuterib{k}", (0.42, 0.03, 0.025), (0, cy, cz), STEEL, 0.004, rot=(CH, 0, 0))
for sx in (-1, 1):
    cy, cz = schraege(0.5, 0.03)
    box(f"frontplate{sx}", (0.5, 0.7, 0.025), (sx * 0.55, cy, cz), HULL2, 0.008, rot=(CH, 0, 0))
    for t in (0.1, 0.9):
        cy, cz = schraege(t, 0.045)
        nieten(f"frontriv{sx}{t}", (sx * 0.55 - 0.2, cy, cz), (sx * 0.55 + 0.2, cy, cz), 5, STEEL, 0.014)

# --- Kanzel vorne links: helle Kabine mit Fensterband, Lampen, Antenne --------------------------------------------------
CX, CY = -0.48, -L / 2 + 1.12
slab("cab", (CX - 0.34, CX + 0.34, CY - 0.26, CY + 0.3), (CX - 0.29, CX + 0.29, CY - 0.18, CY + 0.26), 1.1, 1.48, TANKP, 0.02)
box("cabroof", (0.62, 0.48, 0.04), (CX, CY + 0.04, 1.5), HULL2, 0.01)
box("window", (0.54, 0.03, 0.12), (CX, CY - 0.235, 1.33), GLASS, 0.0, rot=(R(-20), 0, 0))
for sx in (-1, 1):
    box(f"windowside{sx}", (0.03, 0.34, 0.1), (CX + sx * 0.325, CY + 0.02, 1.33), GLASS, 0.0)
for k in range(3):
    box(f"wiper{k}", (0.012, 0.012, 0.1), (CX - 0.18 + k * 0.18, CY - 0.25, 1.33), DARK, 0.0, rot=(R(-20), 0, 0))
cyl("antenna", 0.012, 0.55, (CX + 0.22, CY + 0.2, 1.75), STEEL, verts=6)
cyl("antennatip", 0.025, 0.03, (CX + 0.22, CY + 0.2, 2.03), RED, verts=8)
box("aircon", (0.22, 0.2, 0.08), (CX - 0.12, CY + 0.12, 1.56), STEEL, 0.01)
gitter("aircongrill", (0.18, 0.16, 0.02), (CX - 0.12, CY + 0.12, 1.6), 5, DARK)
for k in range(3):
    cyl(f"rooflamp{k}", 0.035, 0.05, (CX - 0.18 + k * 0.18, CY - 0.17, 1.53), LAMP, verts=10)
# Scheinwerfer in Gehäusen an der Front
for sx in (-1, 1):
    box(f"lamphouse{sx}", (0.2, 0.1, 0.12), (sx * 0.78, -L / 2 + 0.56, 0.72), DARK, 0.015, rot=(R(-35), 0, 0))
    box(f"lamp{sx}", (0.15, 0.02, 0.07), (sx * 0.78, -L / 2 + 0.505, 0.71), LAMP, 0.0, rot=(R(-35), 0, 0))

# --- Spice-Bunker in der Mitte: offener Trog mit Spice, Rippen außen ---------------------------------------------------
BY, BL, BW = 0.05, 1.05, 0.95
for sx in (-1, 1):
    box(f"binwall{sx}", (0.06, BL, 0.3), (sx * BW / 2, BY, 1.27), HULL2, 0.012)
    for k in range(5):
        box(f"binrib{sx}{k}", (0.05, 0.04, 0.3), (sx * (BW / 2 + 0.04), BY - BL / 2 + 0.1 + k * (BL - 0.2) / 4, 1.27),
            FRAME, 0.006)
for sy in (-1, 1):
    box(f"binend{sy}", (BW + 0.06, 0.06, 0.3), (0.1 if sy < 0 else 0, BY + sy * BL / 2, 1.27), HULL2, 0.012)
box("spicefill", (BW - 0.04, BL - 0.04, 0.05), (0, BY, 1.34), SPICE, 0.0)
for k, (dx, dy, r) in enumerate(((-0.15, -0.1, 0.26), (0.2, 0.22, 0.2), (0.08, -0.3, 0.18))):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(dx, BY + dy, 1.35), segments=24, ring_count=12)
    o = bpy.context.object
    o.name = f"spicepile{k}"
    o.scale = (1, 1, 0.28)
    bpy.ops.object.shade_smooth()
    o.data.materials.append(SPICE)
    o.parent = szene.root
# Platten in Spielerfarbe an den Bunkerwänden
for sx in (-1, 1):
    box(f"plate{sx}", (0.012, BL - 0.25, 0.16), (sx * (BW / 2 + 0.035), BY, 1.27), HULL2, 0.004)

# --- Heck: Motorraum mit Gittern, zwei Auswurfschlote, Rohrleitungen ----------------------------------------------------
EY = L / 2 - 0.62
slab("engine", (-0.75, 0.75, EY - 0.3, EY + 0.38), (-0.68, 0.68, EY - 0.25, EY + 0.3), 1.1, 1.3, HULL2, 0.02)
for sx in (-1, 1):
    gitter(f"enggrill{sx}", (0.42, 0.5, 0.03), (sx * 0.34, EY + 0.03, 1.3), 7, DARK, STEEL)
nieten("engriv", (-0.7, EY - 0.27, 1.3), (0.7, EY - 0.27, 1.3), 12, STEEL, 0.016)
VENTS = (-0.45, 0.45) if not MK2 else (-0.5, 0.0, 0.5)
for k, vx in enumerate(VENTS):
    cyl(f"vent{k}", 0.12, 0.55, (vx, EY + 0.42, 1.5), STEEL, verts=20)
    cyl(f"ventband{k}", 0.135, 0.05, (vx, EY + 0.42, 1.38), FRAME, verts=20)
    cyl(f"ventband2{k}", 0.135, 0.04, (vx, EY + 0.42, 1.65), FRAME, verts=20)
    cyl(f"ventin{k}", 0.09, 0.03, (vx, EY + 0.42, 1.775), MAW, verts=16)
    box(f"ventcap{k}", (0.3, 0.04, 0.02), (vx, EY + 0.42, 1.82), DARK, 0.004, rot=(0, R(15), 0))
    rohr(f"ventpipe{k}", [(vx * 0.6, EY - 0.1, 1.3), (vx * 0.8, EY + 0.15, 1.42), (vx, EY + 0.3, 1.38)], 0.04, FRAME)
# Seitliche Tanks (Treibstoff/Wasser), helle Farbe, Spannbänder
for sx in (-1, 1):
    cyl(f"sidetank{sx}", 0.15, 0.85, (sx * 0.82, EY - 0.15, 1.08), TANKP, rot=(R(90), 0, 0), verts=24)
    for k in (-1, 0, 1):
        cyl(f"strap{sx}{k}", 0.16, 0.04, (sx * 0.82, EY - 0.15 + k * 0.3, 1.08), FRAME, rot=(R(90), 0, 0), verts=24)
    flansch(f"tankcap{sx}", (sx * 0.82, EY - 0.15 - 0.43, 1.08), 0.09, STEEL, "-y", 6, DARK)

# --- Klammerschienen für den Lastenflieger (Warnfarbe), Handläufe, Leitern ----------------------------------------------
for sx in (-1, 1):
    box(f"rail{sx}", (0.07, 1.6, 0.06), (sx * 0.62, 0.05, 1.18), STEEL, 0.01)
    for sy in (-1, 1):
        box(f"clamp{sx}{sy}", (0.15, 0.15, 0.14), (sx * 0.62, 0.05 + sy * 0.72, 1.24), HAZARD, 0.02)
        cyl(f"clampbolt{sx}{sy}", 0.03, 0.03, (sx * 0.62, 0.05 + sy * 0.72, 1.32), STEEL, verts=8)
# Handläufe auf dem Deck
for sx in (-1, 1):
    pts = [(sx * 0.86, -0.45, 1.12), (sx * 0.86, 0.75, 1.12)]
    for k in range(4):
        yy = -0.45 + k * 0.4
        rohr(f"post{sx}{k}", [(sx * 0.86, yy, 1.12), (sx * 0.86, yy, 1.32)], 0.012, FRAME, False)
    rohr(f"handrail{sx}", [(sx * 0.86, -0.45, 1.32), (sx * 0.86, 0.75, 1.32)], 0.014, FRAME, False)
# Leitern an den Flanken
for sx in (-1, 1):
    for k in range(4):
        box(f"rung{sx}{k}", (0.03, 0.22, 0.025), (sx * (W / 2 - 0.1), 0.55, 0.62 + k * 0.13), STEEL, 0.0)
    for sy in (-1, 1):
        box(f"rungrail{sx}{sy}", (0.03, 0.025, 0.55), (sx * (W / 2 - 0.1), 0.55 + sy * 0.11, 0.82), STEEL, 0.0)
    box(f"flap{sx}", (0.5, 0.03, 0.32), (sx * (W / 2 - 0.25), L / 2 + 0.02, 0.2), RUBBER, 0.01)
# Kabelbaum und Schläuche über das Deck
rohr("cable1", [(-0.3, -0.55, 1.13), (-0.05, -0.2, 1.14), (0.55, -0.3, 1.13), (0.6, 0.6, 1.13)], 0.018, DARK)
rohr("cable2", [(-0.5, 0.8, 1.13), (-0.3, 0.6, 1.16), (-0.6, 0.35, 1.14)], 0.022, RUBBER)
# Rückleuchten
for sx in (-1, 1):
    box(f"taillamp{sx}", (0.1, 0.02, 0.05), (sx * 0.95, L / 2 - 0.12, 0.62), RED, 0.0)

if MK2:
    # Wurmzahn-Klingen vor dem Maul, Panzerplatten auf den Schürzen
    for k in range(7):
        box(f"blade{k}", (0.09, 0.3, 0.1), (-0.72 + k * 0.24, -L / 2 - 0.05, 0.14), IVORY, 0.02, rot=(R(-15), 0, 0))
    for sx in (-1, 1):
        for k in range(3):
            box(f"skirtplate{sx}{k}", (0.05, 0.6, 0.22), (sx * (W / 2 - 0.08), -0.8 + k * 0.75, 0.78), HULL2, 0.02,
                rot=(0, sx * R(-25), 0))
            nieten(f"skirtplateriv{sx}{k}", (sx * (W / 2 - 0.04), -1.0 + k * 0.75, 0.86),
                   (sx * (W / 2 - 0.04), -0.6 + k * 0.75, 0.86), 4, STEEL, 0.015, "x" if sx > 0 else "-x")

# --- Raupenketten: Kettenglieder außen und Stollen oben laufen (Ebene "anim") ----------------------------------------------
STEP = 0.16
N_LINKS = 8
links = []
for sx, sy, x, y in TRACKS:
    for row, (z, sign) in enumerate(((0.32, -1), (0.1, 1))):
        for k in range(N_LINKS):
            o = box(f"link{sx}{sy}{row}{k}", (0.03, 0.07, 0.12), (x + sx * 0.262, 0, z), LINK, 0.006)
            links.append((o, y, k, sign, N_LINKS))
    for k in range(6):
        o = box(f"cleat{sx}{sy}{k}", (0.5, 0.05, 0.035), (x, 0, 0.43), LINK, 0.006)
        links.append((o, y, k, -1, 6))
for sx, sy, x, y in TRACKS:
    for name in [f"track{sx}{sy}", f"fender{sx}{sy}", f"fenderlip{sx}{sy}"] + \
            [f"wheel{sx}{sy}{k}" for k in range(4)] + [f"wheelhub{sx}{sy}{k}" for k in range(4)]:
        szene.WING_PARTS.append(next(o for o in szene.scene.objects if o.name == name))
szene.WING_PARTS.extend(o for o, *_ in links)


def raupen(f):
    off = STEP * f / szene.FLAP_FRAMES
    for o, y, k, sign, n in links:
        o.location.y = y - n * STEP / 2 + ((k * STEP - sign * off) % (n * STEP)) + STEP / 2


raupen(0)
szene.render(pose=raupen)
