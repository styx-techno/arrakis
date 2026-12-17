# Gemeinsame Bauteile der Schwingenflieger (Ornithopter, Carryall), Grafik 2 (docs/plan-grafik-2.md): Ellipsoide für
# Rumpfsegmente und Libellenflügel aus Adern und halbdurchsichtiger Membran. Namen der Flügelteile folgen
# szene.fluegel_vorbereiten(): wing/spar/rib/stripe<paar><seite>, Gelenk hinge<paar><seite>.
import math
import bpy
import szene
from szene import cyl, prism

R = math.radians


def ell(name, r, loc, material, rot=(0, 0, 0), seg=24):
    """Ellipsoid (Rumpfsegmente, Kanzel, Gondeln)."""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=loc, rotation=rot, segments=seg, ring_count=seg // 2)
    o = bpy.context.object
    o.name = name
    o.scale = r
    bpy.ops.object.transform_apply(scale=True, rotation=True)
    bpy.ops.object.shade_smooth()
    o.data.materials.append(material)
    o.parent = szene.root
    return o


def fluegel(pair, sx, y, span, chord, sweep, z, root_x, membrane, vein, mask, hinge_mat, k=1.0, queradern=9):
    """Ein Libellenflügel an (sx · root_x, y, z), leicht nach oben angestellt. span/chord/sweep in Kacheln (vor k).
    Gibt die Lage der Spitze (x, y) relativ zur Wurzel zurück (für das Positionslicht)."""
    rot = (0, sx * R(-7), 0)
    loc = (sx * root_x * k, y * k, z * k)

    def chord_at(t):
        return chord * (0.75 + 0.35 * math.sin(math.pi * min(1, t * 1.25))) * math.sqrt(max(0.0, 1 - t ** 4))

    def poly(pts):
        pts = [(sx * x * k, yy * k) for x, yy in pts]
        return list(reversed(pts)) if sx < 0 else pts

    def lead_y(t):
        return -chord_at(t) * 0.4 + sweep * t

    def trail_y(t):
        return chord_at(t) * 0.6 + sweep * t

    n = 16
    ts = [i / n for i in range(n + 1)]
    lead = [(span * t, lead_y(t)) for t in ts]
    trail = [(span * t, trail_y(t)) for t in ts]
    prism(f"wing{pair}{sx}", poly(lead + list(reversed(trail))[1:-1]), -0.004 * k, 0.004 * k, membrane, loc, rot, 0.0)
    prism(f"spar{pair}{sx}", poly(lead + [(x, yy + 0.04) for x, yy in reversed(lead)]), -0.022 * k, 0.022 * k, vein,
          loc, rot, 0.004)
    for v, f in enumerate((0.35, 0.65)):
        pts = [(span * t, lead_y(t) + chord_at(t) * f) for t in (i / 12 for i in range(12))]
        prism(f"rib{pair}{sx}l{v}", poly(pts + [(x, yy + 0.012) for x, yy in reversed(pts)]), -0.01 * k, 0.01 * k,
              vein, loc, rot, 0.0)
    for q in range(1, queradern):
        t = q / queradern
        x = span * t
        pts = [(x - 0.008, lead_y(t)), (x + 0.008, lead_y(t)), (x + 0.048, trail_y(t)), (x + 0.032, trail_y(t))]
        prism(f"rib{pair}{sx}q{q}", poly(pts), -0.008 * k, 0.008 * k, vein, loc, rot, 0.0)
    t0, t1 = 0.8, 0.93
    s0 = [(span * t0, lead_y(t0)), (span * t1, lead_y(t1)), (span * t1, trail_y(t1)), (span * t0, trail_y(t0))]
    prism(f"stripe{pair}{sx}", poly(s0), -0.007 * k, 0.007 * k, mask, loc, rot, 0.0)
    cyl(f"hinge{pair}{sx}", 0.085 * k, 0.2 * k, loc, hinge_mat, rot=(R(90), 0, 0), verts=14)
    return span * 0.97 * k, sweep * 0.97 * k


def gerader_fluegel(pair, sx, y, span, chord, z, root_x, panel, frame, mask, hinge_mat, k=1.0, felder=8, taper=0.8,
                    anstellung=4):
    """Langer gerader Flügel (Probe 2, Merkmal O2): Rahmen aus Vorder- und Hinterholm, Querrippen, Felder aus
    halbdurchsichtigem Bespann, leicht verjüngt. Gibt die Lage der Spitze (x, y) relativ zur Wurzel zurück."""
    rot = (0, sx * R(-anstellung), 0)
    loc = (sx * root_x * k, y * k, z * k)

    def c(t):
        return chord * (1 - (1 - taper) * t)

    def poly(pts):
        pts = [(sx * x * k, yy * k) for x, yy in pts]
        return list(reversed(pts)) if sx < 0 else pts

    outline = [(0, -c(0) / 2), (span, -c(1) / 2), (span + 0.06, 0), (span, c(1) / 2), (0, c(0) / 2)]
    prism(f"wing{pair}{sx}", poly(outline), -0.004 * k, 0.004 * k, panel, loc, rot, 0.0)
    for side, nm in ((-1, "spar"), (1, "rib")):
        pts = [(0, side * c(0) / 2), (span, side * c(1) / 2), (span, side * (c(1) / 2 - 0.035)), (0, side * (c(0) / 2 - 0.035))]
        prism(f"{nm}{pair}{sx}h", poly(pts), -0.02 * k, 0.02 * k, frame, loc, rot, 0.003)
    for q in range(1, felder):
        t = q / felder
        x = span * t
        pts = [(x - 0.012, -c(t) / 2), (x + 0.012, -c(t) / 2), (x + 0.012, c(t) / 2), (x - 0.012, c(t) / 2)]
        prism(f"rib{pair}{sx}q{q}", poly(pts), -0.012 * k, 0.012 * k, frame, loc, rot, 0.0)
    t0, t1 = 0.82, 0.96
    s0 = [(span * t0, -c(t0) / 2), (span * t1, -c(t1) / 2), (span * t1, c(t1) / 2), (span * t0, c(t0) / 2)]
    prism(f"stripe{pair}{sx}", poly(s0), -0.008 * k, 0.008 * k, mask, loc, rot, 0.0)
    cyl(f"hinge{pair}{sx}", 0.07 * k, 0.24 * k, loc, hinge_mat, rot=(R(90), 0, 0), verts=14)
    return span * k, 0.0
