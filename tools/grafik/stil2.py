# Grafik 2 (docs/plan-grafik-2.md): Materialien, Licht und Bildqualität auf Vanilla-Niveau, dazu Kleinteile (Nieten,
# Rohre, Schläuche, Gitter, Warnstreifen). szene.py nutzt das, wenn ein Modell szene.start(..., stil=2) ruft.
#
# Was die Vanilla-Fahrzeuge (Panzer, Auto, Spidertron) von den ersten Arrakis-Modellen unterscheidet und hier
# nachgebaut wird:
# - Kanten sind abgerieben und heller (blankes Metall), Fugen und Ecken dunkel verschmutzt (Ambient Occlusion im
#   Material), Rostflecken, Farbschwankungen und ein feines Relief statt glatter Einheitsflächen.
# - Kräftiger Kontrast: helles Sonnenlicht von links oben, dunkle Schattenseiten, Glanzlichter auf Metall.
# - Gerendert in doppelter Auflösung und verkleinert (scharfe Kanten, keine Treppen), leicht nachgeschärft.
import math
import bpy
import bmesh
import szene


class _N:
    """Kurzschreibweise für Knotenbäume."""

    def __init__(self, m):
        self.nt = m.node_tree
        self.n = self.nt.nodes
        self.l = self.nt.links

    def new(self, kind, **inputs):
        node = self.n.new(kind)
        for k, v in inputs.items():
            if k.startswith("_"):
                setattr(node, k[1:], v)
            else:
                node.inputs[k].default_value = v
        return node

    def link(self, a, b):
        self.l.new(a, b)

    def math(self, op, a, b=None, clamp=False):
        node = self.n.new("ShaderNodeMath")
        node.operation = op
        node.use_clamp = clamp
        for i, x in enumerate((a, b)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                node.inputs[i].default_value = x
            else:
                self.l.new(x, node.inputs[i])
        return node.outputs[0]

    def maprange(self, x, f0, f1, t0=0.0, t1=1.0):
        node = self.n.new("ShaderNodeMapRange")
        node.inputs["From Min"].default_value = f0
        node.inputs["From Max"].default_value = f1
        node.inputs["To Min"].default_value = t0
        node.inputs["To Max"].default_value = t1
        self.l.new(x, node.inputs["Value"])
        return node.outputs["Result"]

    def mix(self, a, b, fac):
        node = self.n.new("ShaderNodeMix")
        node.data_type = "RGBA"
        ca = szene.col(node.inputs, "A")
        cb = szene.col(node.inputs, "B")
        for sock, v in ((ca, a), (cb, b)):
            if isinstance(v, tuple):
                sock.default_value = (*v[:3], 1)
            else:
                self.l.new(v, sock)
        if isinstance(fac, (int, float)):
            node.inputs["Factor"].default_value = fac
        else:
            self.l.new(fac, node.inputs["Factor"])
        return szene.col(node.outputs, "Result")


def mat(name, color, rough=0.6, metal=0.0, weather=True, wear=1.0, rust=0.5, dirt=1.0, sand=1.0, bare=False,
        scale=1.0, emission=None, panels=0.0, boden=0.0):
    """Abgenutztes Metall/Lack. wear: Kantenabrieb, rust: Rost, dirt: Schmutz in Fugen, sand: Flugsand auf
    Oberseiten, bare: blankes Metall (Abrieb nur heller, kein Lack darunter), scale: Musterweite, panels: Plattengröße
    in Kacheln für Plattenfugen auf großen Flächen (0 = keine), boden: Schmutzrand unten (dunkler bis 0,8 Kacheln Höhe).
    weather=False gibt ein glattes Material (Glas, Lampen, Zähne), emission=(r, g, b, stärke) lässt es leuchten."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N = _N(m)
    bsdf = N.n["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*emission[:3], 1)
        bsdf.inputs["Emission Strength"].default_value = emission[3]
    # Abgerundete Kanten fangen Licht wie bei den Vanilla-Modellen
    bevel = N.new("ShaderNodeBevel", Radius=0.012)
    bevel.samples = 4
    if not weather:
        N.link(bevel.outputs["Normal"], bsdf.inputs["Normal"])
        return m

    tc = N.new("ShaderNodeTexCoord")
    co = tc.outputs["Object"]
    # Großflächige Farbschwankung
    n1 = N.new("ShaderNodeTexNoise", Scale=2.5 * scale, Detail=4.0)
    N.link(co, n1.inputs["Vector"])
    var = N.maprange(n1.outputs["Fac"], 0.35, 0.65, 0.0, 0.55)
    c = N.mix(tuple(color), tuple(x * 0.72 for x in color), var)
    # Feiner Schmutz, Grundlage für viele Masken
    n2 = N.new("ShaderNodeTexNoise", Scale=22.0 * scale, Detail=10.0, Roughness=0.65)
    N.link(co, n2.inputs["Vector"])
    grunge = n2.outputs["Fac"]
    # Fugen und Ecken: Ambient Occlusion im Material
    ao = N.new("ShaderNodeAmbientOcclusion", Distance=0.22)
    ao.only_local = True
    ao.samples = 6
    cav = N.maprange(ao.outputs["AO"], 0.35, 1.0, 1.0, 0.0)
    dirtfac = N.math("MULTIPLY", cav, N.maprange(grunge, 0.3, 0.7, 0.55, 1.0))
    dirtfac = N.math("MULTIPLY", dirtfac, 0.85 * dirt, clamp=True)
    grime = (color[0] * 0.30 + 0.025, color[1] * 0.28 + 0.018, color[2] * 0.26 + 0.01)
    c = N.mix(c, grime, dirtfac)
    # Rost: Flecken und in den Fugen
    n3 = N.new("ShaderNodeTexNoise", Scale=6.0 * scale, Detail=8.0, Roughness=0.7)
    N.link(co, n3.inputs["Vector"])
    spots = N.maprange(n3.outputs["Fac"], 0.6, 0.72)
    rustfac = N.math("MAXIMUM", spots, N.math("MULTIPLY", cav, 0.8))
    rustfac = N.math("MULTIPLY", rustfac, N.maprange(grunge, 0.35, 0.65, 0.2, 1.0))
    rustfac = N.math("MULTIPLY", rustfac, rust, clamp=True)
    # Rostläufer: senkrecht gestrecktes Rauschen
    mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 0.12)
    N.link(co, mp.inputs["Vector"])
    n7 = N.new("ShaderNodeTexNoise", Scale=14.0 * scale, Detail=6.0)
    N.link(mp.outputs["Vector"], n7.inputs["Vector"])
    streaks = N.math("MULTIPLY", N.maprange(n7.outputs["Fac"], 0.55, 0.7), 0.7)
    rustfac = N.math("MAXIMUM", rustfac, N.math("MULTIPLY", streaks, rust, clamp=True))
    rustcol = N.mix((0.30, 0.12, 0.045), (0.16, 0.07, 0.03), N.maprange(grunge, 0.4, 0.6))
    c = N.mix(c, rustcol, rustfac)
    # Kantenabrieb: Ambient Occlusion nach innen ist an konvexen Kanten klein
    aoi = N.new("ShaderNodeAmbientOcclusion", Distance=0.016)
    aoi.inside = True
    aoi.only_local = True
    aoi.samples = 6
    edge = N.maprange(aoi.outputs["AO"], 0.5, 0.92, 1.0, 0.0)
    n4 = N.new("ShaderNodeTexNoise", Scale=55.0 * scale, Detail=6.0)
    N.link(co, n4.inputs["Vector"])
    edge = N.math("MULTIPLY", edge, N.maprange(n4.outputs["Fac"], 0.38, 0.62, 0.0, 1.4))
    edge = N.math("MULTIPLY", edge, wear, clamp=True)
    worn = tuple(min(1.0, x * 1.9 + 0.12) for x in color) if bare else (0.58, 0.56, 0.52)
    c = N.mix(c, worn, edge)
    # Flugsand auf Oberseiten und am Boden
    geo = N.new("ShaderNodeNewGeometry")
    sepn = N.new("ShaderNodeSeparateXYZ")
    N.link(geo.outputs["Normal"], sepn.inputs["Vector"])
    up = N.maprange(sepn.outputs["Z"], 0.55, 1.0)
    n5 = N.new("ShaderNodeTexNoise", Scale=9.0 * scale, Detail=3.0, Roughness=0.5)
    N.link(co, n5.inputs["Vector"])
    sandfac = N.math("MULTIPLY", up, N.maprange(n5.outputs["Fac"], 0.5, 0.72, 0.0, 0.8))
    sepp = N.new("ShaderNodeSeparateXYZ")
    N.link(geo.outputs["Position"], sepp.inputs["Vector"])
    low = N.maprange(sepp.outputs["Z"], 0.05, 0.5, 0.35, 0.0)
    sandfac = N.math("MAXIMUM", sandfac, N.math("MULTIPLY", low, N.maprange(grunge, 0.3, 0.7)))
    sandfac = N.math("MULTIPLY", sandfac, 0.6 * sand, clamp=True)
    sandfac = N.math("MULTIPLY", sandfac, N.math("SUBTRACT", 1.0, edge), clamp=True)
    c = N.mix(c, (0.56, 0.43, 0.28), sandfac)
    seam = None
    if panels:
        br = N.new("ShaderNodeTexBrick", Scale=1.0 / panels, **{"Mortar Size": 0.008, "Bias": 0.0})
        br.offset = 0.5
        br.squash = 1.0
        N.link(co, br.inputs["Vector"])
        br.inputs["Color1"].default_value = (1, 1, 1, 1)
        br.inputs["Color2"].default_value = (1, 1, 1, 1)
        br.inputs["Mortar"].default_value = (0, 0, 0, 1)
        seam = br.outputs["Fac"]           # Fac = 1 in der Fuge
        c = N.mix(c, tuple(x * 0.3 for x in color), N.math("MULTIPLY", seam, 0.8))
    if boden:
        zf = N.maprange(sepp.outputs["Z"], 0.25, 0.85, boden, 0.0)
        zf = N.math("MULTIPLY", zf, N.maprange(grunge, 0.3, 0.7, 0.6, 1.0))
        c = N.mix(c, (0.16, 0.12, 0.08), zf)
    N.link(c, bsdf.inputs["Base Color"])
    # Rauheit und Metall folgen den Masken
    r = N.math("ADD", rough, N.math("MULTIPLY", rustfac, 0.35))
    r = N.math("SUBTRACT", r, N.math("MULTIPLY", edge, 0.3))
    r = N.math("ADD", r, N.math("MULTIPLY", sandfac, 0.3), clamp=True)
    N.link(r, bsdf.inputs["Roughness"])
    mt = N.math("ADD", metal, N.math("MULTIPLY", edge, 0.8 - metal))
    mt = N.math("SUBTRACT", mt, N.math("ADD", N.math("MULTIPLY", rustfac, 0.6), sandfac), clamp=True)
    N.link(mt, bsdf.inputs["Metallic"])
    # Feines Relief (Hammerschlag, Dellen) auf den abgerundeten Kanten
    n6 = N.new("ShaderNodeTexNoise", Scale=90.0 * scale, Detail=4.0)
    N.link(co, n6.inputs["Vector"])
    bump = N.new("ShaderNodeBump", Strength=0.12, Distance=0.01)
    height = N.math("ADD", n6.outputs["Fac"], N.math("MULTIPLY", rustfac, 0.5))
    if seam is not None:
        height = N.math("SUBTRACT", height, N.math("MULTIPLY", seam, 0.7))
    N.link(height, bump.inputs["Height"])
    N.link(bevel.outputs["Normal"], bump.inputs["Normal"])
    N.link(bump.outputs["Normal"], bsdf.inputs["Normal"])
    N.link(bevel.outputs["Normal"], ao.inputs["Normal"])
    return m


def maskenlack():
    """Farbmaske (Spielerfarbe): abgenutzter heller Lack mit denselben Masken wie die Fahrzeugteile, damit Kanten,
    Schmutz und Rost auch in der Spielerfarbe zu sehen sind; leicht durchscheinend wie die Vanilla-Masken."""
    m = mat("maskenlack", (0.78, 0.78, 0.78), 0.5, 0.0, wear=1.1, rust=0.35, dirt=1.0, sand=0.6)
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.82
    return m


def streifen(name, a=(0.75, 0.55, 0.08), b=(0.03, 0.03, 0.03), breite=0.12):
    """Warnstreifen schräg, gelb/schwarz, leicht abgenutzt."""
    m = mat(name, a, 0.55, 0.1, wear=0.8, rust=0.2)
    N = _N(m)
    bsdf = N.n["Principled BSDF"]
    base = bsdf.inputs["Base Color"].links[0].from_socket
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    N.link(tc.outputs["Object"], sep.inputs["Vector"])
    s = N.math("ADD", N.math("ADD", sep.outputs["X"], sep.outputs["Y"]), sep.outputs["Z"])
    band = N.math("FRACT", N.math("DIVIDE", s, 2 * breite))
    band = N.math("GREATER_THAN", band, 0.5)
    dark = N.mix(base, tuple(b), 0.85)
    N.link(N.mix(base, dark, band), bsdf.inputs["Base Color"])
    return m


def licht(scene, sun, world):
    """Vanilla-Licht: harte Sonne von links oben, wenig Umgebungslicht, schwaches kühles Gegenlicht von rechts hinten
    für die Kontur, kräftiger Kontrast."""
    sun.data.energy = 3.4
    sun.data.angle = math.radians(2)
    sun.rotation_euler = (math.radians(38), 0, math.radians(45))
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.80, 0.80, 0.82, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.45
    rim = bpy.data.objects.new("rim", bpy.data.lights.new("rim", "SUN"))
    rim.data.energy = 0.6
    rim.data.color = (0.75, 0.85, 1.0)
    rim.data.angle = math.radians(8)
    rim.rotation_euler = (math.radians(60), 0, math.radians(-150))
    rim.data.use_shadow = False
    scene.collection.objects.link(rim)


def renderqualitaet(scene, mode):
    """Gibt den Faktor der Überabtastung zurück; Schatten bleiben einfach (weich), sonst doppelt."""
    scene.view_settings.look = "Medium High Contrast"
    scene.cycles.filter_width = 1.0
    scene.cycles.max_bounces = 4
    if mode == "shadow":
        scene.cycles.samples = 16
        return 1
    scene.cycles.samples = 16 if mode == "mask" else 32
    scene.cycles.adaptive_threshold = 0.02
    return 2


def verkleinern(path, ss):
    """Doppelt gerendertes Bild mit vormultipliziertem Alpha verkleinern (keine dunklen Säume) und leicht schärfen."""
    try:
        from PIL import Image, ImageFilter
    except ImportError:       # Blenders eigenes Python ohne Pillow: bau_fahrzeug.py verkleinert danach
        return
    im = Image.open(path).convert("RGBA").convert("RGBa")
    im = im.resize((im.width // ss, im.height // ss), Image.LANCZOS)
    rgb = im.convert("RGBA")
    a = rgb.getchannel("A")
    sharp = im.filter(ImageFilter.UnsharpMask(radius=0.8, percent=55, threshold=1)).convert("RGBA")
    sharp.putalpha(a)
    sharp.save(path)


# Kleinteile -------------------------------------------------------------------------------------------------------

_DIR = {"z": (0, 0, 0), "-z": (math.pi, 0, 0), "x": (0, math.pi / 2, 0), "-x": (0, -math.pi / 2, 0),
        "y": (-math.pi / 2, 0, 0), "-y": (math.pi / 2, 0, 0)}


def nieten(name, p0, p1, n, material, r=0.022, normal="z"):
    """n Nieten von p0 bis p1 (Mittelpunkte auf der Oberfläche), Kopf zeigt nach normal."""
    out = []
    for k in range(n):
        t = k / max(1, n - 1)
        p = tuple(a + (b - a) * t for a, b in zip(p0, p1))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=p, segments=8, ring_count=5, rotation=_DIR[normal])
        o = bpy.context.object
        o.name = f"{name}{k}"
        o.scale = (1, 1, 0.55)
        bpy.ops.object.shade_smooth()
        o.data.materials.append(material)
        o.parent = szene.root
        out.append(o)
    return out


def rohr(name, punkte, r, material, glatt=True):
    """Rohr oder Schlauch durch die Punkte (Bezier mit automatischen Henkeln, glatte Bögen)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER" if glatt else "POLY")
    if glatt:
        sp.bezier_points.add(len(punkte) - 1)
        for bp, p in zip(sp.bezier_points, punkte):
            bp.co = p
            bp.handle_left_type = bp.handle_right_type = "AUTO"
    else:
        sp.points.add(len(punkte) - 1)
        for pt, p in zip(sp.points, punkte):
            pt.co = (*p, 1)
    o = bpy.data.objects.new(name, cu)
    szene.scene.collection.objects.link(o)
    o.data.materials.append(material)
    o.parent = szene.root
    return o


def flansch(name, loc, r, material, normal="z", bolts=6, bolt_mat=None):
    """Runder Flansch mit Schraubenkranz (Deckel, Luken, Rohranschlüsse)."""
    rot = _DIR[normal]
    szene.cyl(name, r, 0.03, loc, material, rot=rot, verts=24)
    if bolt_mat:
        import mathutils
        m = mathutils.Euler(rot).to_matrix()
        for k in range(bolts):
            a = 2 * math.pi * k / bolts
            v = m @ mathutils.Vector((math.cos(a) * r * 0.78, math.sin(a) * r * 0.78, 0.018))
            bpy.ops.mesh.primitive_uv_sphere_add(radius=r * 0.09, location=(loc[0] + v.x, loc[1] + v.y, loc[2] + v.z),
                                                 segments=8, ring_count=5)
            o = bpy.context.object
            o.name = f"{name}b{k}"
            o.data.materials.append(bolt_mat)
            o.parent = szene.root


def gitter(name, size, loc, n, material, frame_mat=None, rot=(0, 0, 0)):
    """Lüftungsgitter: Rahmen und n Lamellen quer zur Y-Richtung."""
    sx, sy, sz = size
    if frame_mat:
        szene.box(f"{name}f", (sx + 0.04, sy + 0.04, sz * 0.6), loc, frame_mat, 0.01, rot=rot)
    for k in range(n):
        y = -sy / 2 + (k + 0.5) * sy / n
        szene.box(f"{name}{k}", (sx, sy / n * 0.55, sz), (loc[0], loc[1] + y, loc[2] + sz * 0.3), material, 0.004,
                  rot=(math.radians(30), 0, 0))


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
    return szene.box(name, (breite, ln, dicke), (x, c[0], c[1]), material, bevel, rot=(ang, 0, 0))
