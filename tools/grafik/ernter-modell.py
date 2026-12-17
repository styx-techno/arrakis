# Spice-Ernter, Grafik 2 (docs/plan-grafik-2.md): frisches Design in der Stimmung der Wüstenfilme, eigene Formen.
# Ein wuchtiger, brutalistischer Kriecher: keilförmiger Panzerrumpf in sandgescheuertem Ocker auf zwei langen schweren
# Raupen, Ansaugschlitz tief vorne, Verarbeitungsturm hinten mit Lamellen und Staubauslässen, Sichtschlitz der Kanzel in
# der Front, Andockpunkte für den Lastenflieger oben. Gerendert wie Factorio-Fahrzeuge (Ortho, 45 Grad, Licht von links
# oben, stil2.py).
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
from stil2 import nieten, rohr, flansch, gitter, streifen

szene.start("harvester", {"vorschau": 7, "shadow": 8, "default": 6}, ("band",), stil=2)
R = math.radians

# Farben: sandgescheuerter Ocker-Lack, dunkler Unterbau, rohes Eisen, wenig Rost-Orange als Akzent
SAND = mat("sand", (0.19, 0.18, 0.175) if MK2 else (0.235, 0.185, 0.128), 0.62, 0.2, wear=0.9, rust=0.45, dirt=1.3,
           panels=1.6, boden=0.7)
SAND2 = mat("sand2", (0.14, 0.13, 0.125) if MK2 else (0.18, 0.14, 0.098), 0.6, 0.25, wear=1.0, rust=0.55, dirt=1.3,
            boden=0.6)
DARK = mat("dark", (0.07, 0.06, 0.05), 0.7, 0.4, wear=0.5, rust=0.3)
IRON = mat("iron", (0.22, 0.21, 0.2), 0.4, 0.85, wear=0.7, rust=0.5, bare=True)
TRACK = mat("track", (0.12, 0.11, 0.1), 0.75, 0.6, wear=0.4, rust=0.4, sand=1.6)
LINK = mat("link", (0.24, 0.22, 0.2), 0.45, 0.85, wear=1.0, rust=0.5, bare=True, sand=1.3)
RUST = mat("rust", (0.36, 0.17, 0.07), 0.55, 0.3, wear=0.8, rust=0.8)
BAND = mat("bandpaint", (0.55, 0.5, 0.42), 0.55, 0.1, wear=1.0, rust=0.3)   # unter der Spielerfarbe
HAZARD = streifen("hazard", a=(0.62, 0.45, 0.08), breite=0.09)
GLASS = mat("glass", (0.03, 0.05, 0.06), 0.05, 0.4, False)
LAMP = mat("lamp", (1.0, 0.85, 0.55), 0.3, 0.0, False, emission=(1.0, 0.78, 0.45, 6.0))
RED = mat("red", (0.8, 0.1, 0.05), 0.3, 0.0, False, emission=(1.0, 0.12, 0.05, 3.0))
MAW = mat("maw", (0.012, 0.01, 0.008), 0.95, 0.0, False)
IVORY = mat("ivory", (0.80, 0.76, 0.64), 0.3, 0.0, False)
DUST = mat("dustsand", (0.55, 0.43, 0.29), 0.95, 0.0, wear=0.0, rust=0.0, dirt=0.4, sand=0.0)

L, W = 3.2, 2.4          # Grundfläche in Kacheln, vorne = -Y


def profil(name, pts, x0, x1, material, bevel=0.03):
    """Seitenprofil pts = [(y, z), ...] von x0 bis x1 quer ausgezogen (Rumpf, Raupen, Turm)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    lo = [bm.verts.new((x0, y, z)) for y, z in pts]
    hi = [bm.verts.new((x1, y, z)) for y, z in pts]
    bm.faces.new(lo)
    bm.faces.new(list(reversed(hi)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], hi[i], hi[j], lo[j]))
    # Normalen nach außen (der Kantenabrieb braucht sie)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    szene.scene.collection.objects.link(o)
    return szene.finish(o, material, bevel)


def keil(name, innen, aussen, x0, x1, material, bevel=0.03):
    """Wie profil, aber mit zwei verschiedenen Profilen innen (x0) und außen (x1) gleicher Punktzahl: Schultern und
    Flanken werden schräg (Seitenpanzer, die nach außen abfallen)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    lo = [bm.verts.new((x0, y, z)) for y, z in innen]
    hi = [bm.verts.new((x1, y, z)) for y, z in aussen]
    bm.faces.new(lo)
    bm.faces.new(list(reversed(hi)))
    n = len(innen)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], hi[i], hi[j], lo[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    szene.scene.collection.objects.link(o)
    return szene.finish(o, material, bevel)


def tafel(name, p0, p1, breite, x, material, dicke=0.03, bevel=0.008, seite=1):
    """Platte auf einer Fläche zwischen den Profilpunkten p0 und p1 (y, z), bei x, quer breite, nach außen dicke."""
    (y0, z0), (y1, z1) = p0, p1
    ln = math.hypot(y1 - y0, z1 - z0)
    ang = math.atan2(z1 - z0, y1 - y0)
    ny, nz = -math.sin(ang) * seite, math.cos(ang) * seite
    c = ((y0 + y1) / 2 + ny * dicke / 2, (z0 + z1) / 2 + nz * dicke / 2)
    return box(name, (breite, ln, dicke), (x, c[0], c[1]), material, bevel, rot=(ang, 0, 0))


# --- Raupen: zwei lange schwere Laufwerke, je Seite eins ---------------------------------------------------------------
TX = W / 2 - 0.29           # Mitte der Raupe
TW = 0.56                   # Breite
TL = 1.5                    # halbe Länge
TRACK_PROFILE = [(-TL, 0.18), (-TL + 0.12, 0.0), (TL - 0.12, 0.0), (TL, 0.18), (TL - 0.08, 0.44), (-TL + 0.08, 0.44)]
TRACKS = []
for sx in (-1, 1):
    x = sx * TX
    profil(f"track{sx}", TRACK_PROFILE, x - TW / 2, x + TW / 2, TRACK, 0.05)
    for k in range(7):
        yy = -TL + 0.22 + k * (2 * TL - 0.44) / 6
        r = 0.17 if k in (0, 6) else 0.13
        cyl(f"wheel{sx}{k}", r, 0.05, (x + sx * (TW / 2 + 0.01), yy, 0.2), IRON, rot=(0, R(90), 0), verts=18)
        cyl(f"wheelhub{sx}{k}", r * 0.4, 0.07, (x + sx * (TW / 2 + 0.015), yy, 0.2), DARK, rot=(0, R(90), 0), verts=10)
    TRACKS.append((sx, x))

# --- Rumpf: Keil mit flachem Deck, schwere Seitenpanzer über den Raupen --------------------------------------------------
# Seitenprofil (y, z): Ansauglippe vorne unten, lange Frontschräge, Deck, Heck
HULL = [(-1.48, 0.42), (-1.62, 0.56), (-1.05, 1.12), (0.42, 1.18), (1.55, 1.14), (1.6, 0.5), (1.45, 0.36)]
profil("hull", HULL, -0.72, 0.72, SAND, 0.04)
for sx in (-1, 1):
    # innen hoch, außen tiefer und kürzer: Schulter fällt nach außen ab
    SIDE_IN = [(-1.52, 0.5), (-1.6, 0.64), (-1.05, 1.08), (1.5, 1.08), (1.58, 0.56), (1.5, 0.46)]
    SIDE_OUT = [(-1.46, 0.5), (-1.5, 0.6), (-1.08, 0.84), (1.44, 0.84), (1.52, 0.56), (1.44, 0.46)]
    keil(f"sidearmor{sx}", SIDE_IN, SIDE_OUT, sx * 0.7, sx * (W / 2 + 0.02), SAND, 0.035)
    # senkrechte Stützrippen an den Flanken
    for k, yy in enumerate((-0.9, -0.15, 0.6, 1.3)):
        box(f"buttress{sx}{k}", (0.07, 0.12, 0.36), (sx * (W / 2 + 0.045), yy, 0.66), SAND2, 0.015)
    # Fugen quer über die Seitenpanzer (Plattenteilung) und eine Nietleiste
    nieten(f"siderivet{sx}", (sx * (W / 2 + 0.025), -1.0, 0.8), (sx * (W / 2 + 0.025), 1.35, 0.8), 18, IRON, 0.016,
           "x" if sx > 0 else "-x")
    # Spielerfarbe: breites Band an der Außenwand der Seitenpanzer
    box(f"band{sx}", (0.012, 2.4, 0.12), (sx * (W / 2 + 0.026), 0.2, 0.66), BAND, 0.004)
    # Kantenschutz unten (Eisenleiste) und Staubschürze
    box(f"sideguard{sx}", (0.05, 3.0, 0.06), (sx * (W / 2 + 0.01), 0.0, 0.5), IRON, 0.01)
    box(f"dustskirt{sx}", (0.03, 2.9, 0.18), (sx * (W / 2 + 0.035), 0.0, 0.38), DARK, 0.006)

# --- Front: Ansaugschlitz mit Schneidkante, Frontschräge mit Panzerplatten und Sichtschlitz --------------------------------
box("maw", (1.9, 0.2, 0.22), (0, -1.55, 0.3), MAW, 0.0)
box("mawlip", (2.1, 0.12, 0.05), (0, -1.6, 0.42), IRON, 0.012, rot=(R(-25), 0, 0))
box("mawlipstripe", (1.8, 0.05, 0.03), (0, -1.63, 0.45), HAZARD, 0.004, rot=(R(-25), 0, 0))
box("blade", (2.1, 0.18, 0.04), (0, -1.6, 0.18), IRON, 0.01, rot=(R(18), 0, 0))
for k in range(11):
    box(f"tooth{k}", (0.06, 0.14, 0.05), (-0.9 + k * 0.18, -1.7, 0.17), IRON, 0.008, rot=(R(18), 0, 0))
# Platten auf der Frontschräge (zwischen den HULL-Punkten (-1.62, 0.56) und (-1.05, 1.12))
FA, FB = (-1.6, 0.58), (-1.07, 1.1)
for k, xx in enumerate((-0.48, 0.0, 0.48)):
    tafel(f"glacis{k}", FA, FB, 0.44, xx, SAND2, 0.035)
# Sichtschlitz der Kanzel oben in der Frontschräge, links, mit Lampen darüber
tafel("visorframe", (-1.22, 0.95), (-1.1, 1.07), 0.62, -0.36, DARK, 0.055)
tafel("visor", (-1.205, 0.965), (-1.115, 1.055), 0.56, -0.36, GLASS, 0.06)
for k in range(4):
    tafel(f"visorbar{k}", (-1.21, 0.96), (-1.11, 1.06), 0.015, -0.6 + k * 0.16, IRON, 0.065, 0.0)
for k in range(3):
    cyl(f"headlamp{k}", 0.035, 0.04, (-0.55 + k * 0.1, -1.04, 1.15), LAMP, rot=(R(-60), 0, 0), verts=10)
for sx in (-1, 1):
    box(f"floodhouse{sx}", (0.16, 0.08, 0.1), (sx * 0.92, -1.27, 0.98), DARK, 0.012, rot=(R(-40), 0, 0))
    box(f"flood{sx}", (0.12, 0.02, 0.06), (sx * 0.92, -1.315, 0.97), LAMP, 0.0, rot=(R(-40), 0, 0))
    # Hydraulikzylinder, die die Schneidkante halten
    rohr(f"bladearm{sx}", [(sx * 0.85, -1.5, 0.25), (sx * 0.85, -1.25, 0.62)], 0.035, IRON, False)
    cyl(f"bladearmc{sx}", 0.05, 0.2, (sx * 0.85, -1.3, 0.55), RUST, rot=(R(-35), 0, 0), verts=12)

# --- Deck: Andockpunkte für den Lastenflieger, Lüftungsgitter, Luke, Antennen ----------------------------------------------
for sx in (-1, 1):
    for sy in (-1, 1):
        px, py = sx * 0.5, 0.1 + sy * 0.75
        box(f"dock{sx}{sy}", (0.2, 0.2, 0.08), (px, py, 1.21), IRON, 0.02)
        box(f"dockstripe{sx}{sy}", (0.22, 0.04, 0.085), (px, py - 0.06, 1.215), HAZARD, 0.005)
        cyl(f"dockeye{sx}{sy}", 0.05, 0.06, (px, py + 0.02, 1.27), DARK, verts=12)
gitter("deckgrill", (0.6, 0.55, 0.025), (0, -0.55, 1.15), 8, DARK, IRON)
flansch("hatch", (0.42, -0.1, 1.19), 0.16, SAND2, "z", 8, IRON)
flansch("hatch2", (-0.42, 0.25, 1.19), 0.12, SAND2, "z", 6, IRON)
nieten("deckriv1", (-0.65, -0.95, 1.16), (0.65, -0.95, 1.16), 12, IRON, 0.015)
nieten("deckriv2", (-0.65, 0.55, 1.19), (0.65, 0.55, 1.19), 12, IRON, 0.015)
cyl("mast", 0.015, 0.6, (-0.6, -0.75, 1.45), IRON, verts=6)
cyl("masttip", 0.03, 0.03, (-0.6, -0.75, 1.76), RED, verts=8)
cyl("mast2", 0.01, 0.35, (-0.5, -0.78, 1.32), IRON, verts=6)
box("sensor", (0.14, 0.1, 0.07), (0.62, -0.85, 1.2), DARK, 0.01)
box("sensoreye", (0.08, 0.02, 0.03), (0.62, -0.905, 1.205), LAMP, 0.0)

# --- Verarbeitungsturm hinten: Block mit Lamellen, Staubauslässe, Rohre zum Deck --------------------------------------------
TY0, TY1 = 0.62, 1.5
profil("tower", [(TY0, 1.15), (TY0 + 0.1, 1.62), (TY1 - 0.05, 1.66), (TY1, 1.12)], -0.62, 0.62, SAND, 0.03)
box("towercap", (1.28, TY1 - TY0 - 0.1, 0.05), (0, (TY0 + TY1) / 2 + 0.03, 1.665), SAND2, 0.012)
for sx in (-1, 1):
    for k in range(6):
        box(f"louver{sx}{k}", (0.03, 0.7, 0.03), (sx * 0.63, (TY0 + TY1) / 2 + 0.03, 1.24 + k * 0.065), DARK, 0.0,
            rot=(0, sx * R(35), 0))
OUT = (-0.32, 0.32) if not MK2 else (-0.4, 0.0, 0.4)
for k, ox in enumerate(OUT):
    cyl(f"outlet{k}", 0.13, 0.18, (ox, 1.12, 1.74), IRON, verts=20)
    cyl(f"outletrim{k}", 0.145, 0.04, (ox, 1.12, 1.83), RUST, verts=20)
    cyl(f"outletin{k}", 0.1, 0.02, (ox, 1.12, 1.845), MAW, verts=16)
    cyl(f"outletdust{k}", 0.16, 0.012, (ox, 1.12, 1.68), DUST, verts=20)     # Sandablagerung am Fuß
for sx in (-1, 1):
    rohr(f"towerpipe{sx}", [(sx * 0.3, 0.05, 1.18), (sx * 0.4, 0.35, 1.3), (sx * 0.45, 0.62, 1.45)], 0.045, RUST)
    flansch(f"towerpipeflange{sx}", (sx * 0.45, 0.63, 1.45), 0.07, IRON, "-y", 6, DARK)
# Spielerfarbe: Band oben um den Turm
for sx in (-1, 1):
    box(f"bandtower{sx}", (0.012, 0.78, 0.07), (sx * 0.625, (TY0 + TY1) / 2 + 0.03, 1.57), BAND, 0.003)
box("bandtowerback", (1.2, 0.012, 0.07), (0, TY1 + 0.002, 1.57), BAND, 0.003)
# Heck: Rückleuchten, Leiter, Abdeckklappe mit Gitter
for sx in (-1, 1):
    box(f"taillamp{sx}", (0.12, 0.02, 0.05), (sx * 0.55, 1.56, 0.95), RED, 0.0)
for k in range(5):
    box(f"rearrung{k}", (0.22, 0.03, 0.025), (0.2, 1.565, 0.55 + k * 0.12), IRON, 0.0)
for sy in (-1, 1):
    box(f"rearrail{sy}", (0.025, 0.03, 0.6), (0.2 + sy * 0.11, 1.565, 0.8), IRON, 0.0)
box("rearpanel", (0.6, 0.03, 0.35), (-0.3, 1.575, 0.78), SAND2, 0.008)
gitter("reargrill", (0.5, 0.3, 0.02), (-0.3, 1.59, 0.62), 5, DARK)

if MK2:
    # Wurmzahn-Klingen an der Schneidkante, zusätzliche Panzerplatten auf den Seiten
    for k in range(9):
        box(f"wormblade{k}", (0.08, 0.3, 0.08), (-0.84 + k * 0.21, -1.78, 0.16), IVORY, 0.02, rot=(R(-12), 0, 0))
    for sx in (-1, 1):
        for k in range(3):
            box(f"mk2plate{sx}{k}", (0.04, 0.7, 0.3), (sx * (W / 2 + 0.05), -0.9 + k * 0.85, 0.78), SAND2, 0.015)

# --- Raupenketten: Glieder außen und Stollen oben laufen (Ebene "anim") ------------------------------------------------------
STEP = 0.15
links = []
for sx, x in TRACKS:
    nside = 20                               # 20 · 0,15 = 3,0 = ganze Länge
    for row, (z, sign) in enumerate(((0.36, -1), (0.08, 1))):
        for k in range(nside):
            o = box(f"link{sx}{row}{k}", (0.03, 0.08, 0.1), (x + sx * (TW / 2 + 0.012), 0, z), LINK, 0.006)
            links.append((o, k, sign, nside))
    ntop = 18                                # oben 2,7 lang
    for k in range(ntop):
        o = box(f"cleat{sx}{k}", (TW - 0.02, 0.06, 0.035), (x, 0, 0.455), LINK, 0.006)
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
