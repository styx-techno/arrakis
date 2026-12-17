# Rendert ein fertiges 3D-Modell (.blend, .glb/.gltf, .fbx, .obj) wie die Mod-Fahrzeuge: Kamera, Licht, Auflösung und
# Modi aus szene.py/stil2.py (Ortho 45 Grad, Sonne links oben, doppelt gerendert). Ein Aufruf = ein Modus.
#
# Mit Blender (auf Max' PC):
#   blender -b --python render_modell.py -- --fahrzeug ornithopter --modell C:\pfad\orni.glb --aus roh --modus base --teil rumpf
# Oder mit Python + Modul bpy:
#   python render_modell.py --fahrzeug ornithopter --modell orni.glb --aus roh --modus base --teil rumpf
# Normalerweise ruft bau_fahrzeug.py dieses Skript für alle Modi auf. Konventionen für das Modell: ANLEITUNG.md.
import argparse, json, math, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HIER))          # tools/grafik: szene.py, stil2.py

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
ap = argparse.ArgumentParser()
ap.add_argument("--fahrzeug", required=True, help="ernter, ernter-mk2, ornithopter, carryall (fahrzeuge.json)")
ap.add_argument("--modell", required=True, help="Pfad zur Modelldatei")
ap.add_argument("--aus", required=True, help="Ordner für die Rohbilder")
ap.add_argument("--modus", required=True, choices=["vorschau", "base", "mask", "shadow", "icon"])
ap.add_argument("--teil", default="alles", choices=["alles", "rumpf", "fluegel", "anim", "schlag"])
ap.add_argument("--richtungen", type=int, default=64)
ap.add_argument("--massstab", type=float, default=1.0, help="Faktor auf das ganze Modell")
ap.add_argument("--laenge", type=float, default=0.0, help="Modell so skalieren, dass es so lang ist (Kacheln, Y)")
ap.add_argument("--drehen", type=float, default=0.0, help="Drehung um die Hochachse in Grad, bis vorne = -Y")
ap.add_argument("--hoehe", type=float, default=0.0, help="Modell um so viele Kacheln anheben/absenken")
ap.add_argument("--eigenes-licht", action="store_true", help="Lichter aus der Modelldatei behalten")
A = ap.parse_args(argv)

SPEC = json.load(open(os.path.join(HIER, "fahrzeuge.json"), encoding="utf-8"))[A.fahrzeug]
sys.argv = ["render_modell", A.aus, A.modus, str(A.richtungen), A.teil]

import bpy
import mathutils
import szene

kach = SPEC["kacheln"]
szene.start(SPEC["name"], {"vorschau": kach["base"] + 1, "shadow": kach["shadow"], "default": kach["base"]},
            ("MASKE_",), stil=2)

# --- Modell laden ---------------------------------------------------------------------------------------------------
pfad = A.modell
endung = os.path.splitext(pfad)[1].lower()
vorher = set(bpy.data.objects)
if endung == ".blend":
    with bpy.data.libraries.load(pfad, link=False) as (src, dst):
        dst.objects = list(src.objects)
    for o in dst.objects:
        if o is not None:
            szene.scene.collection.objects.link(o)
elif endung in (".glb", ".gltf"):
    bpy.ops.import_scene.gltf(filepath=pfad)
elif endung == ".fbx":
    if hasattr(bpy.ops.wm, "fbx_import"):
        bpy.ops.wm.fbx_import(filepath=pfad)
    else:
        bpy.ops.import_scene.fbx(filepath=pfad)
elif endung == ".obj":
    bpy.ops.wm.obj_import(filepath=pfad, forward_axis="NEGATIVE_Y", up_axis="Z")
else:
    sys.exit(f"Unbekanntes Format: {endung}")
neu = [o for o in bpy.data.objects if o not in vorher]
for o in neu:
    if o.type in ("CAMERA",) or (o.type == "LIGHT" and not A.eigenes_licht):
        bpy.data.objects.remove(o, do_unlink=True)
neu = [o for o in bpy.data.objects if o not in vorher]
bpy.context.view_layer.update()

# Alles flach an die Wurzel hängen (Weltlage bleibt), Modifikatoren bleiben aktiv
mw = {o: o.matrix_world.copy() for o in neu}
for o in neu:
    o.parent = None
for o in neu:
    o.parent = szene.root
    o.matrix_parent_inverse = mathutils.Matrix.Identity(4)
    o.matrix_world = mw[o]
bpy.context.view_layer.update()

# Ausrichtung und Maßstab: Drehung, Faktor, optional Ziellänge in Y
meshes = [o for o in neu if o.type in ("MESH", "CURVE")]


def ausdehnung():
    pts = [o.matrix_world @ mathutils.Vector(c) for o in meshes for c in o.bound_box]
    lo = mathutils.Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = mathutils.Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


faktor = A.massstab
if A.laenge:
    lo, hi = ausdehnung()
    faktor *= A.laenge / max(1e-6, (hi.y - lo.y))
T = (mathutils.Matrix.Translation((0, 0, A.hoehe)) @ mathutils.Matrix.Rotation(math.radians(A.drehen), 4, "Z")
     @ mathutils.Matrix.Scale(faktor, 4))
for o in neu:
    o.matrix_world = T @ o.matrix_world
bpy.context.view_layer.update()
lo, hi = ausdehnung()
print(f"Modell: {len(meshes)} Teile, Größe {hi.x - lo.x:.2f} x {hi.y - lo.y:.2f} x {hi.z - lo.z:.2f} Kacheln, "
      f"x {lo.x:.2f}..{hi.x:.2f}, y {lo.y:.2f}..{hi.y:.2f}, z {lo.z:.2f}..{hi.z:.2f}")

# --- Spielerfarbe: Objektname MASKE_… oder Material SPIELERFARBE… ----------------------------------------------------------
for o in meshes:
    if not o.name.startswith("MASKE_") and any(s.material and s.material.name.upper().startswith("SPIELERFARBE")
                                               for s in o.material_slots):
        o.name = "MASKE_" + o.name

# --- Flügel: FLUEGEL_<paar>_<L|R>…, Gelenk GELENK_<paar>_<L|R> (sonst Ursprung des ersten Flügelteils) ---------------------
gruppen = {}
for o in neu:
    m = re.match(r"^(?:MASKE_)?FLUEGEL_(\d)_([LR])", o.name)
    if m and o.type in ("MESH", "CURVE"):
        gruppen.setdefault((int(m.group(1)), -1 if m.group(2) == "L" else 1), []).append(o)
gelenke = {}
for o in neu:
    m = re.match(r"^GELENK_(\d)_([LR])", o.name)
    if m:
        gelenke[(int(m.group(1)), -1 if m.group(2) == "L" else 1)] = o.matrix_world.translation.copy()
PIV = []
for key, teile in sorted(gruppen.items()):
    pivot = bpy.data.objects.new(f"gelenk{key[0]}{key[1]}", None)
    szene.scene.collection.objects.link(pivot)
    pivot.parent = szene.root
    pivot.location = gelenke.get(key, teile[0].matrix_world.translation.copy())
    bpy.context.view_layer.update()
    for o in teile:
        w = o.matrix_world.copy()
        o.parent = pivot
        o.matrix_parent_inverse = pivot.matrix_world.inverted()
        o.matrix_world = w
        szene.WING_PARTS.append(o)
    PIV.append((pivot, key[0], key[1]))

# --- Raupen: Objekte RAUPE_… bilden die Raupen-Ebene; Materialien KETTE… laufen per UV-Verschiebung -------------------------
KETTEN = []
for o in meshes:
    if o.name.startswith("RAUPE_") or o.name.startswith("MASKE_RAUPE_"):
        szene.WING_PARTS.append(o)
for mat in bpy.data.materials:
    if not mat.name.upper().startswith("KETTE") or not mat.node_tree:
        continue
    nt = mat.node_tree
    periode = float(mat.get("periode", 0.25))
    for tex in [n for n in nt.nodes if n.type == "TEX_IMAGE"]:
        mp = nt.nodes.new("ShaderNodeMapping")
        if tex.inputs["Vector"].is_linked:
            nt.links.new(tex.inputs["Vector"].links[0].from_socket, mp.inputs["Vector"])
        else:
            uv = nt.nodes.new("ShaderNodeTexCoord")
            nt.links.new(uv.outputs["UV"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
        KETTEN.append((mp, periode))

AMP = math.radians(22.0)


def pose(f):
    phase = math.sin(2 * math.pi * f / szene.FLAP_FRAMES)
    for pivot, paar, sx in PIV:
        flap = AMP * phase * (1 if paar == 0 else -1)
        pivot.rotation_euler = (0, -sx * flap, 0)
    for mp, periode in KETTEN:
        mp.inputs["Location"].default_value[1] = periode * f / szene.FLAP_FRAMES


pose(0)
if A.teil in ("rumpf", "fluegel", "schlag") and not PIV:
    print("Warnung: keine Flügel (FLUEGEL_<paar>_<L|R>) gefunden")
if A.teil == "anim" and not any(o.name.startswith(("RAUPE_", "MASKE_RAUPE_")) for o in meshes):
    print("Warnung: keine Raupen (RAUPE_…) gefunden")
szene.render(lift=SPEC["lift"], pose=pose)
