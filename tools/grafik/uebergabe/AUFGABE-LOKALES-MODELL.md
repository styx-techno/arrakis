# Aufgabe: 3D-Modelle für die Fahrzeuge der Factorio-Mod „Arrakis“

Diese Datei ist als Auftrag für ein lokales Modell gedacht. Sie enthält alle technischen Vorgaben. Den Abschnitt
„Design“ füllst du (Max) vor dem Start mit deinen eigenen Beschreibungen und Referenzbildern.

---

## Auftrag

Baue je Fahrzeug ein 3D-Modell, aus dem das Werkzeug `tools/grafik/uebergabe/bau_fahrzeug.py` die Spielgrafik
rendert. Das Werkzeug stellt Kamera, Licht, Auflösung, Schatten, Flügelschlag und Dateinamen selbst ein. Du lieferst
nur das Modell mit Materialien und Texturen, nach den Regeln unten.

Lieferung je Fahrzeug: **eine** Datei, bevorzugt `.blend` (Blender 5.2) oder `.glb`, Texturen eingebettet.
Dateinamen: `ernter.blend`, `ernter-mk2.blend`, `ornithopter.blend`, `carryall.blend` (oder `.glb`).

Zwei Wege sind möglich:

1. **Blender-Python-Skript** (für ein Sprachmodell): Schreibe ein Skript, das mit `blender -b --python modell.py`
   das Modell aus Netzen, Modifikatoren (Bevel, Solidify, Array, Mirror) und Materialien aufbaut und am Ende mit
   `bpy.ops.wm.save_as_mainfile(filepath=...)` als `.blend` speichert. Ein Gerüst steht unten.
2. **Bild-zu-3D-Generator** (z. B. ein lokales Modell, das aus Konzeptbildern ein `.glb` erzeugt): danach in Blender
   die Teile trennen und benennen (Flügel, Gelenke, Raupen, Spielerfarbe), ausrichten und skalieren, als `.blend`
   speichern.

Prüfen: `py bau_fahrzeug.py --fahrzeug <name> --modell <datei> --probe` rendert 8 Ansichten in wenigen Minuten. Erst
wenn die Probe passt, das ganze Fahrzeug bauen (siehe ANLEITUNG.md).

## Was die Kamera sieht

- Orthografische Kamera, 45° über dem Boden, von Süden. Licht von links oben (Sonne), leichtes Gegenlicht. Das Spiel
  zeigt das Fahrzeug von schräg oben: **Oberseiten und Vorderkanten sind am wichtigsten**, Unterseiten sieht man nie
  (außer beim Flieger etwas Bauch).
- Größe im Spiel: 64 Pixel je Kachel. Ein Ernter ist etwa 160 × 210 Pixel groß, ein Ornithopter mit Flügeln etwa
  280 × 190, ein Carryall etwa 360 × 250. Details unter 2 Pixeln (0,03 Kacheln) verschwinden.
- Maßstab der Vanilla-Fahrzeuge zum Vergleich: Panzer etwa 2,6 × 3,8 Kacheln, Auto 1,4 × 2,4.
- Gute Wirkung in dieser Größe: klare große Formen, kräftige Kanten mit Fase (Bevel 0,01–0,03), Plattenfugen,
  Nieten- und Schraubenreihen, Rohre, Gitter, Leitern, Luken, Abnutzung an Kanten, Staub und Sand in Mulden, Rost-
  und Ölspuren, matte Oberflächen. Schlecht: glatte einfarbige Flächen, Hochglanz, sehr dünne Einzelteile.

## Regeln (Pflicht)

**Einheiten und Achsen.** 1 Einheit = 1 Kachel. Oben = +Z. **Vorne = −Y** (Fahrt- bzw. Flugrichtung).

**Ursprung (0,0,0).**
- Ernter, Ernter Mk2: Bodenpunkt unter der Fahrzeugmitte, Raupen stehen auf z = 0.
- Ornithopter, Carryall: Mitte des Rumpfs. Greifklauen unter dem Rumpf reichen bis z ≈ −0,6 (dort hängt im Spiel
  der Ernter).

**Größe (Grenzen, sonst wird das Bild abgeschnitten).** Für jeden Punkt des Modells: waagerechter Abstand vom
Ursprung plus Höhe über (bzw. Tiefe unter) dem Ursprung muss kleiner sein als:

| Fahrzeug | Grundfläche | Grenze | Hinweis |
|---|---|---|---|
| `ernter`, `ernter-mk2` | etwa 2,4 breit × 3,2 lang | 3,0 | z. B. halbe Länge 1,6 + Höhe 1,3 |
| `ornithopter` | Rumpf etwa 0,8 × 3,0, Spannweite bis 4,4 | 3,5 | Flügelspitze 2,2 + 0,3 hoch passt |
| `carryall` | Rumpf etwa 1,0 × 3,9, Spannweite bis 5,6 | 4,5 | |

Größere Modelle gehen nur, wenn zugleich die Bildbreite in `fahrzeuge.json` und im Lua-Prototyp der Mod erhöht wird.

**Namen.**
- Spielerfarbe: Material-Name beginnt mit `SPIELERFARBE` (hellgrau). Beim Ernter z. B. Seitenschürzen oder
  Rückenplatten; bei Ornithopter und Carryall nur an Flügelteilen (z. B. Streifen an den Flügelspitzen).
- Flügel: jedes Flügelteil `FLUEGEL_<paar>_<seite>…` mit Paar 0 = vorne, 1 = hinten, Seite `L`/`R`. Je Flügel ein
  Empty `GELENK_<paar>_<seite>` an der Flügelwurzel. Flügel in Ruhelage waagerecht; schlagen tut das Werkzeug.
  Flügel dürfen nicht mit dem Rumpf verschmolzen sein (eigene Objekte).
- Raupen: Objekte `RAUPE_…` (laufende Kette). Material der Kette beginnt mit `KETTE`, hat eine Bildtextur mit
  Kettengliedern und UVs entlang der Laufrichtung; eigene Eigenschaft `periode` = Abstand zweier Glieder in UV
  (Vorgabe 0,25). Laufräder und Rahmen gehören nicht zu `RAUPE_`.
- Alles andere frei benennen. Keine Kameras, keine Lichter nötig.

**Materialien.** Principled BSDF (PBR): Basisfarbe, Rauheit, Metall, Normal/Bump; Texturen in die Datei packen.
Prozedurale Blender-Knoten (Noise, Musgrave, Voronoi, Ambient Occlusion, Geometry/Pointiness) sind erlaubt und in
`.blend` gut geeignet (für Abnutzung an Kanten, Schmutz in Fugen). Kein Leuchten außer Scheinwerfern, Triebwerken.
Farbraum normal (sRGB); das Werkzeug rendert mit „Standard“-Ansicht und mittlerem Kontrast.

**Umfang.** 20 000–300 000 Dreiecke je Fahrzeug. Modifikatoren dürfen aktiv bleiben (werden beim Rendern angewandt).

## Die Fahrzeuge (Spielrolle)

- **Ernter** (`ernter`): großes, schweres Raupenfahrzeug, das Spice-Sand vom Wüstenboden aufsaugt und verarbeitet.
  Wird bei Gefahr von einem Carryall angehoben und weggeflogen; braucht deshalb sichtbare Ösen oder Haltepunkte oben
  bzw. an den Seiten. Langsam, robust.
- **Ernter Mk2** (`ernter-mk2`): verbesserte Variante, gleiche Grundform, erkennbar anders (z. B. zusätzliche
  Panzerplatten, Klingen aus Wurmzähnen, dritter Auslass, hellere Platten).
- **Ornithopter** (`ornithopter`): kleines Fluggerät des Spielers mit zwei Flügelpaaren, die schlagen. Kann einen
  Ernter an Greifklauen tragen.
- **Carryall** (`carryall`): großer automatischer Lastenflieger mit zwei Flügelpaaren, trägt Ernter an einem
  Greifrahmen unter dem Rumpf.

## Design

> **Von Max auszufüllen:** eigene Beschreibung je Fahrzeug, Stichpunkte zu Form, Proportionen, Farben, Material,
> und eigene Referenzbilder (Pfad oder angehängt). Ohne Angaben: eigenes Design passend zur Spielrolle oben, Stil
> „schwere Wüstenmaschinen“, Farben Sandocker, Rostbraun, Dunkelgrau.

- Ernter:
- Ernter Mk2:
- Ornithopter:
- Carryall:

## Gerüst für den Skript-Weg

```python
# blender -b --python ornithopter_bauen.py   (speichert ornithopter.blend)
import bpy, math

bpy.ops.wm.read_factory_settings(use_empty=True)


def material(name, farbe, metall=0.6, rauheit=0.55):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*farbe, 1)
    b.inputs["Metallic"].default_value = metall
    b.inputs["Roughness"].default_value = rauheit
    return m


def kasten(name, mitte, groesse, mat, fase=0.02):
    bpy.ops.mesh.primitive_cube_add(location=mitte)
    o = bpy.context.object
    o.name = name
    o.scale = [g / 2 for g in groesse]
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat)
    if fase:
        bv = o.modifiers.new("fase", "BEVEL")
        bv.width, bv.segments = fase, 2
    return o


RUMPF = material("Rumpf", (0.30, 0.26, 0.21))
FARBE = material("SPIELERFARBE", (0.85, 0.85, 0.85), metall=0.0)

kasten("Rumpf", (0, 0, 0), (0.7, 3.0, 0.5), RUMPF)              # Ursprung = Rumpfmitte, vorne = -Y
for paar, y in ((0, -0.5), (1, 0.6)):
    for seite, sx in (("L", -1), ("R", 1)):
        kasten(f"FLUEGEL_{paar}_{seite}", (sx * 1.2, y, 0.25), (2.0, 0.35, 0.03), RUMPF, fase=0.005)
        kasten(f"FLUEGEL_{paar}_{seite}_spitze", (sx * 2.0, y, 0.27), (0.4, 0.36, 0.02), FARBE, fase=0)
        g = bpy.data.objects.new(f"GELENK_{paar}_{seite}", None)
        bpy.context.collection.objects.link(g)
        g.location = (sx * 0.35, y, 0.25)                       # Flügelwurzel
kasten("Klauen", (0, 0, -0.45), (0.5, 0.5, 0.3), RUMPF)         # reichen bis z = -0.6

for img in bpy.data.images:
    img.pack()
bpy.ops.wm.save_as_mainfile(filepath="ornithopter.blend")
```

Danach: `py bau_fahrzeug.py --fahrzeug ornithopter --modell ornithopter.blend --probe` und die Bilder in
`arbeit\ornithopter\probe\` ansehen.
