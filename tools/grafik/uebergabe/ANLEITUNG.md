# Fahrzeuggrafiken aus eigenen 3D-Modellen bauen

Dieses Paket macht aus einem fertigen 3D-Modell (zum Beispiel von einem lokalen KI-Modell, aus Blender oder einem
anderen Programm) alle Bilder, die die Mod für ein Fahrzeug braucht: 64 Richtungen, Farbmaske, Schatten,
Flügelschlag, mitlaufende Raupenketten und Symbole. Kamera, Licht, Bildgrößen und Dateinamen stellt das Paket selbst
ein; das Modell muss nur ein paar Namensregeln einhalten (unten, Abschnitt „Regeln für das Modell“).

Die Aufgabe für ein lokales Modell steht in [AUFGABE-LOKALES-MODELL.md](AUFGABE-LOKALES-MODELL.md). Die Maße je
Fahrzeug stehen in [fahrzeuge.json](fahrzeuge.json).

## 1. Einmal einrichten

1. Blender 5.2 oder neuer (auf deinem PC: 5.2.3 unter `C:\Program Files\Blender Foundation\Blender 5.2\`). Liegt es
   woanders, gib später `--blender "C:\...\blender.exe"` an.
2. Python 3 mit Pillow: in PowerShell `py -m pip install pillow`.
3. Das Paket liegt im Repo unter `tools/grafik/uebergabe/` und braucht daneben `tools/grafik/szene.py`, `stil2.py`
   und `pack.py`. Wer nur das Zip aus den Projektdateien nimmt, entpackt es irgendwo hin; die Ordnerstruktur
   `grafik/uebergabe/` muss erhalten bleiben.

Alle Befehle unten laufen in PowerShell im Ordner `uebergabe`:

```
cd C:\Users\maxuc\AppData\Roaming\Factorio\mods\arrakis\tools\grafik\uebergabe
```

(beim Zip: in den entpackten Ordner `grafik\uebergabe`).

Zum Ausprobieren liegen in `beispiel\` zwei Klötzchen-Testmodelle nach den Regeln unten
(`ornithopter-test.glb`, `ernter-test.blend`; der Ernter ist absichtlich etwas zu hoch und braucht `--massstab 0.9`):

```
py bau_fahrzeug.py --fahrzeug ornithopter --modell beispiel\ornithopter-test.glb --probe
```

## 2. Modell ablegen

Ein Modell je Fahrzeug, als `.blend`, `.glb`/`.gltf`, `.fbx` oder `.obj`. `.blend` und `.glb` sind am sichersten,
weil Namen, Materialien und Texturen darin vollständig mitkommen. Beispiel: `C:\modelle\ornithopter.glb`.

## 3. Probe rendern (8 Ansichten, wenige Minuten)

```
py bau_fahrzeug.py --fahrzeug ornithopter --modell C:\modelle\ornithopter.glb --probe
```

Die Bilder liegen danach in `arbeit\ornithopter\probe\` (`vorschau-00.png` = Norden, dann im Uhrzeigersinn). Die
Ausgabe zeigt die Größe des Modells in Kacheln, zum Beispiel
`Modell: 24 Teile, Größe 4.40 x 3.00 x 0.98 Kacheln`. Liegt das daneben:

- falsch herum oder seitlich: `--drehen 90` (oder 180, −90), bis die Nase in Ansicht 00 nach oben zeigt;
- zu groß oder zu klein: `--laenge 3.0` skaliert das Modell auf 3 Kacheln Länge, oder `--massstab 0.5`;
- zu hoch oder zu tief: `--hoehe -0.2` verschiebt es um so viele Kacheln.

Diese Schalter gelten bei allen weiteren Befehlen genauso.

## 4. Alle Blätter bauen und prüfen

```
py bau_fahrzeug.py --fahrzeug ornithopter --modell C:\modelle\ornithopter.glb --nicht-kopieren
```

Das rendert alle Modi (beim Ornithopter Rumpf, Schatten, Symbol und 64 × 4 Flügelbilder samt Farbmaske), setzt die
Blätter zusammen und prüft sie gegen `fahrzeuge.json`: Dateien vorhanden, Blattgröße stimmt, kein Bild leer, nichts am
Bildrand abgeschnitten. Die Blätter liegen in `arbeit\<fahrzeug>\blaetter\`. Dauer je nach Modell und Rechner etwa
20 Minuten bis einige Stunden (Ernter und Flieger haben je 64 Richtungen, die Flügel- und Raupenebenen je 256 Bilder).

Meldet die Prüfung „ABGESCHNITTEN“, ist das Modell für den Bildausschnitt zu groß: kleiner machen (`--laenge`) oder
die Bildbreite in `fahrzeuge.json` **und** im Prototyp der Mod vergrößern (das ist eine Code-Änderung; dafür einen
Claude-Thread fragen).

## 5. In die Mod kopieren

Ohne `--nicht-kopieren` legt das Skript die geprüften Blätter und Symbole direkt in die Mod:

```
py bau_fahrzeug.py --fahrzeug ornithopter --modell C:\modelle\ornithopter.glb
```

Liegt das Paket nicht im Mod-Ordner (Zip), gib ihn an: `--mod C:\Users\maxuc\AppData\Roaming\Factorio\mods\arrakis`.
Kopiert wird nur, wenn die Prüfung bestanden ist. Die alten Bilder sind in Git gesichert; `git checkout -- graphics`
holt sie zurück.

Achtung: Der Mod-Ordner ist auch der Ordner, in dem die Prüfstand-Läufe laufen. Geänderte Bilder dort am besten
gleich an einen Claude-Thread geben („Bilder in graphics/entity/… übernehmen“), der sie committet und den Prüfstand
anstößt; sonst kann ein späteres `git pull` hängen.

## 6. Im Spiel ansehen

Factorio neu starten (Bilder werden nur beim Start geladen), ein Fahrzeug bauen, einmal im Kreis fahren bzw.
fliegen. Achten auf: Richtung passt zur Fahrtrichtung, Spielerfarbe an den richtigen Stellen, Schatten liegt
richtig, beim Ornithopter hängt der Ernter an den Klauen (Klauen 0,6 Kacheln unter der Rumpfmitte), Flügel schlagen.

## Fahrzeuge

| `--fahrzeug` | Mod-Fahrzeug | Grundfläche (B × L, Kacheln) | Bildbreite Rumpf | Besonderes |
|---|---|---|---|---|
| `ernter` | Spice-Ernter | 2,4 × 3,2 | 6 Kacheln | Raupen-Ebene, Farbmaske am Rumpf |
| `ernter-mk2` | Spice-Ernter Mk2 | 2,4 × 3,2 | 6 Kacheln | wie Ernter |
| `ornithopter` | Ornithopter | Rumpf 0,8 × 3,0, Spannweite bis ~4,4 | 7 Kacheln | 2 Flügelpaare, Farbmaske nur an den Flügeln |
| `carryall` | Carryall | Rumpf 1,0 × 3,9, Spannweite bis ~5,6 | 9 Kacheln | 2 Flügelpaare, Farbmaske nur an den Flügeln |

Faustregel gegen Abschneiden: für jeden Punkt des Modells muss sein waagerechter Abstand vom Ursprung plus seine Höhe
über (oder Tiefe unter) dem Ursprung kleiner als die halbe Bildbreite sein. Beispiel Ernter: halbe Länge 1,6 + Höhe
1,3 = 2,9 < 3. Bei den Fliegern zählen auch die Klauen 0,6 unter der Rumpfmitte.

## Regeln für das Modell

**Einheiten und Achsen.** 1 Blender-Einheit = 1 Kachel (Factorio-Feld, im Spiel etwa 1 m). Oben = +Z. Vorne (Fahrt-
bzw. Flugrichtung) = **−Y**. glTF/FBX-Dateien aus anderen Programmen werden beim Import nach Blender-Achsen
umgerechnet; zeigt die Probe die Nase falsch, `--drehen` nutzen.

**Ursprung (Punkt 0,0,0).**
- Ernter: der Bodenpunkt unter der Fahrzeugmitte. Die Raupen stehen auf z = 0.
- Ornithopter und Carryall: die Mitte des Rumpfs. Die Greifklauen, an denen der Ernter hängt, reichen 0,6 Kacheln
  darunter (z ≈ −0,6). Das Spiel setzt die Flughöhe selbst.

**Spielerfarbe.** Teile, die in der Spielerfarbe erscheinen sollen, bekommen ein Material, dessen Name mit
`SPIELERFARBE` beginnt (oder der Objektname beginnt mit `MASKE_`). Ihre eigene Farbe ist egal; ein helles Grau sieht
im Spiel am besten aus. Bei Ornithopter und Carryall wirkt die Farbmaske nur auf Flügelteile.

**Flügel (Ornithopter, Carryall).** Jedes Flügelteil heißt `FLUEGEL_<paar>_<seite>…`, mit Paar `0` (vorne) oder `1`
(hinten) und Seite `L` oder `R`, zum Beispiel `FLUEGEL_0_L`, `FLUEGEL_0_L_rippe`, `FLUEGEL_1_R`. Das Gelenk, um das
der Flügel schlägt, ist ein leeres Objekt (Empty) `GELENK_<paar>_<seite>` an der Flügelwurzel; fehlt es, dreht der
Flügel um den Ursprung seines ersten Teils. Die Flügel liegen in Ruhelage waagerecht ausgebreitet; das Paket schlägt
sie selbst (±22°, vorderes und hinteres Paar gegenläufig, 4 Bilder). Die Flügel kommen in eine eigene Bildebene mit
halber Auflösung, der Rumpf in eine zweite.

**Raupen (Ernter).** Die Raupenketten (alles, was beim Fahren läuft) heißen `RAUPE_…`, zum Beispiel `RAUPE_L`,
`RAUPE_R`. Sie kommen zusätzlich in eine eigene Ebene mit 4 Bildern je Richtung. Damit die Kette läuft, bekommt sie
ein Material, dessen Name mit `KETTE` beginnt, mit einer Bildtextur (Kettenglieder) und UV-Koordinaten entlang der
Kette. Das Paket schiebt die Textur je Bild um ein Viertel von `periode` (eigene Eigenschaft am Material, Vorgabe
0,25 = ein Viertel der Texturhöhe); `periode` = Abstand zweier Kettenglieder in UV-Einheiten.

**Materialien.** Normale PBR-Materialien (Principled BSDF bzw. glTF-Material mit Farb-, Rauheits-, Metall- und
Normal-Textur). Texturen in die Datei packen (`.glb` macht das von selbst, bei `.blend` „Datei → Externe Daten →
Alles packen“). Kein Leuchten außer an Scheinwerfern oder Triebwerken. Kameras und Lichter in der Datei werden
entfernt (`--eigenes-licht` behält die Lichter).

**Umfang.** Ein Fahrzeug ist im Spiel 150 bis 450 Pixel groß. Feine Teile unter etwa 0,03 Kacheln verschwinden;
Kanten, Platten, Nieten, Rohre und Abnutzung in den Texturen lesen sich dagegen gut. 20 000 bis 300 000 Dreiecke
reichen.

## Dateien im Paket

- `bau_fahrzeug.py`: ruft alles nacheinander auf (rendern, verkleinern, packen, prüfen, kopieren).
- `render_modell.py`: lädt das Modell in Blender und rendert einen Modus (wird von `bau_fahrzeug.py` aufgerufen).
- `pruefe_blaetter.py`: prüft fertige Blätter; ohne `--ordner` die Dateien in `graphics/`.
- `fahrzeuge.json`: Maße, Bildgrößen, Zielpfade je Fahrzeug.
- `beispiel/`: zwei Testmodelle und das Skript, das sie baut.
- `../szene.py`, `../stil2.py`, `../pack.py`: Kamera, Licht, Rendermodi, Blätter packen (gemeinsam mit den
  Modellskripten der Mod).

Hilfe zu allen Schaltern: `py bau_fahrzeug.py --help`.
