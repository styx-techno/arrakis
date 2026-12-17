# Baut die beiden Testmodelle (Klötze nach den Namensregeln): blender -b --python testmodelle_bauen.py -- flieger ornithopter-test.glb  bzw.  -- raupe ernter-test.blend
import bpy, sys, math
art = sys.argv[sys.argv.index("--") + 1]
out = sys.argv[sys.argv.index("--") + 2]
bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(n, c, metal=0.6):
    m = bpy.data.materials.new(n); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c, 1)
    b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = 0.5
    return m
def box(n, loc, size, m):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.name = n
    o.scale = [s / 2 for s in size]; bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m); return o
rumpf, glas, farbe = mat("Rumpf", (0.35, 0.3, 0.25)), mat("Glas", (0.05, 0.07, 0.08), 0.2), mat("SPIELERFARBE", (0.9, 0.9, 0.9), 0.0)
if art == "flieger":
    box("Rumpf", (0, 0, 0), (0.7, 2.8, 0.5), rumpf)
    box("Kanzel", (0, -1.1, 0.25), (0.5, 0.6, 0.25), glas)
    for paar, y in ((0, -0.5), (1, 0.6)):
        for s, sx in (("L", -1), ("R", 1)):
            box(f"FLUEGEL_{paar}_{s}", (sx * 1.2, y, 0.25), (2.0, 0.35, 0.03), rumpf)
            box(f"FLUEGEL_{paar}_{s}_streifen", (sx * 2.0, y, 0.27), (0.4, 0.36, 0.02), farbe)
            e = bpy.data.objects.new(f"GELENK_{paar}_{s}", None); bpy.context.collection.objects.link(e)
            e.location = (sx * 0.3, y, 0.25)
    box("Klauen", (0, 0, -0.45), (0.5, 0.5, 0.3), rumpf)
else:
    box("Rumpf", (0, 0, 0.75), (1.6, 3.0, 0.9), rumpf)
    box("Kanzel", (0, -1.3, 1.3), (0.8, 0.5, 0.4), glas)
    box("Schuerze_L", (-0.85, 0, 0.8), (0.05, 2.6, 0.4), farbe)
    box("Schuerze_R", (0.85, 0, 0.8), (0.05, 2.6, 0.4), farbe)
    km = mat("KETTE", (0.2, 0.18, 0.15)); km["periode"] = 0.25
    img = bpy.data.images.new("glieder", 8, 64); px = []
    for y in range(64):
        v = 0.4 if (y // 8) % 2 else 0.1
        px += [v, v, v, 1] * 8
    img.pixels = px
    nt = km.node_tree; t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; t.interpolation = "Closest"
    nt.links.new(t.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    for sx in (-1, 1):
        o = box(f"RAUPE_{'L' if sx < 0 else 'R'}", (sx * 1.0, 0, 0.3), (0.45, 3.1, 0.6), km)
        bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.uv.cube_project(cube_size=1.0); bpy.ops.object.mode_set(mode="OBJECT")
if out.endswith(".glb"):
    img_pack = [i.pack() for i in bpy.data.images if i.users and not i.packed_file] if art != "flieger" else None
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_extras=True)
else:
    for i in bpy.data.images: i.pack()
    bpy.ops.wm.save_as_mainfile(filepath=out)
print("ok", out)
