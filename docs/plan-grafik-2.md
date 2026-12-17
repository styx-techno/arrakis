# Plan Grafik 2: Fahrzeuge auf Vanilla-Niveau

Thread „Fahrzeugdesigns auf Vanilla-Niveau bringen“ (17.12.2026). Max: Fahrzeugdesigns sollen dasselbe Qualitätsniveau
haben wie die originalen Factorio-Grafiken. Nur Bilder und `tools/grafik/`; Prototypen, Maße, Bildgrößen und shifts
bleiben gleich, damit keine Spiellogik und kein Test betroffen ist.

## Vergleich mit Vanilla (Panzer, Auto, Spidertron)

Vergleichsbilder: `/mnt/project-files/grafik/grafik-2/` (Vanilla-Blätter von Max' PC, gleicher Maßstab 64 px je Kachel).
Auflösung und Projektion passen schon (HR, `scale = 0.5`). Die Lücke liegt bei:

1. **Detaildichte**: Vanilla hat Hunderte Kleinteile (Nieten, Rohre, Schläuche, Tanks, Klappen, Bolzen), unsere Modelle
   wenige große glatte Flächen.
2. **Materialien**: Vanilla hat abgeriebene helle Kanten, Schmutz in Fugen, Rost, Farbwechsel zwischen Bauteilen
   (Bronze, Stahl, heller Lack). Bei uns ein gleichmäßiges Grau mit großem Rauschen.
3. **Licht/Kontrast**: Vanilla hart von links oben, dunkle Schattenseiten, Glanzlichter. Bei uns flach.
4. **Schärfe**: Vanilla gestochen scharf, bei uns weich (wenig Samples, Entrauschen).
5. **Farbmaske**: Vanilla-Masken sind schattiert und abgenutzt, unsere flach weiß.

## Umsetzung

- `tools/grafik/stil2.py` (neu): Material mit Kantenabrieb (AO nach innen), Fugenschmutz (AO), Rostflecken und
  -läufern, Flugsand, Plattenfugen, Mikrorelief; Vanilla-Licht (Sonne links oben, kühles Gegenlicht, Kontrast „Medium
  High“); doppelt gerendert, verkleinert, leicht geschärft; abgenutzte, leicht durchscheinende Farbmaske; Kleinteile
  `nieten`, `rohr`, `flansch`, `gitter`, Warnstreifen `streifen`.
- `szene.start(..., stil=2)` schaltet das für ein Modell ein; alte Modelle rendern unverändert.
- `ARRAKIS_NUR=1,3,6` rendert für Proben nur einzelne Richtungen.
- Renderzeit Ernter: ~18 s je Richtung (base), ~8 s (mask) bei 4 Kernen.

## Frisches Design (Max 17.12. 08:50: „die bisherigen Modelle waren nur Platzhalter … näher an den Filmen und Dune Awakening“)

Nur Stimmung, Proportionen und Funktion als Vorbild, eigene Formen, kein Nachbau (Markenrecht). Maße, Bildgrößen,
shifts und Anlenkpunkte (Klauen, Lastbild) bleiben, damit Prototypen und Tests unverändert bleiben.

- **Ernter** (`ernter-modell.py`): brutalistischer Kriecher, keilförmiger Rumpf in sandgescheuertem Ocker, Seitenpanzer
  mit abfallenden Schultern und Stützrippen, zwei lange Raupen, Ansaugschlitz mit Schneidkante und Zähnen,
  Sichtschlitz der Kanzel in der Frontschräge, Verarbeitungsturm hinten mit Lamellen und Staubauslässen, vier
  Andockpunkte für den Lastenflieger. Spielerfarbe: Band an den Flanken und um den Turm (`band*`). Mk2: grauer,
  Wurmzahn-Klingen, Zusatzplatten, dritter Auslass.
- **Ornithopter** (`ornithopter-modell.py`, Bauteile in `flieger.py`): runde Glaskanzel mit Rippen, Thorax mit
  Flügelwurzeln, zwei Triebwerksgondeln, gegliederter Hinterleib, Libellenflügel aus Adern und halbdurchsichtiger
  Membran, Landebeine, Greifklauen. Spielerfarbe an den Flügelspitzen.
- **Carryall** (`carryall-modell.py`): unbemannt, Sensorkopf statt Kanzel, langer Rücken mit Seilwinden, vier Gondeln,
  große Flügel, Greifrahmen mit Warnfarbe.

## Blöcke

1. Probebilder (fertig, `/mnt/project-files/grafik/grafik-2/neu-designs-probe-1.jpg`), Max' Rückmeldung.
2. Ernter Mk1 + Mk2: 64 Richtungen base/mask/shadow, Raupen-Ebene, Symbole; Lastbild am Flieger nutzt dieselben
   Blätter.
3. Ornithopter, Carryall: 64 Richtungen Rumpf, Flügelschlag-Ebene, Schatten, Symbole.
4. Leitstelle, Thumper im gleichen Stil (optional).
5. Prüfskripte (Pfade, Bild gegen Blatt), Prüfstand-Lauf, Sichtprüfung im Spiel durch Max.

## Offene Fragen an Max (ohne Antwort gilt a)

1. Ernter: a) so (Ocker-Kriecher) · b) ändern
2. Ornithopter: a) so · b) ändern
3. Carryall: a) sandfarben wie in der Probe · b) dunkel wie bisher (besser vom Ornithopter zu unterscheiden)
4. Spielerfarbe: a) schmale Bänder und Flügelspitzen wie in der Probe · b) mehr Fläche

## Probe 2 (Max 17.12. 09:05: „haben wenig mit denen aus den Filmen und Dune Awakening gemeinsam“, 09:06 „so nah wie
möglich“)

Alle Merkmale aus der Rückfrage umgesetzt, weiter eigene Modelle: Ernter E1 hoch/kastig, E2 rostbraun/staubig,
E3 zwei Förderbänder vorne bis zum Boden, E4 Hebegerüst mit vier Ösen; Ornithopter O1 kantiger Rumpf, O2 je Seite zwei
lange gerade Flügel hintereinander (`flieger.gerader_fluegel`), O3 Kufen und flache Scheiben, O4 dunkles Grau-Braun;
Carryall C1 flacher Tragrahmen, C2 Gondel mit Flügel an jeder Ecke, C3 dunkel, kein Glas.
Bild: `/mnt/project-files/grafik/grafik-2/probe-2.jpg`.
**Achtung Einbau:** Der höhere Ernter braucht 7 Kacheln Bildbreite (448 px statt 384): `prototypes/harvester.lua`,
`harvester-mk2.lua` und das Lastbild in `prototypes/ornithopter.lua` (cut-Größe) anpassen.

## Stand

- 17.12.: Vergleich mit Vanilla, `stil2.py`, Technik-Probe am alten Ernter, dann frische Designs für Ernter,
  Ornithopter und Carryall (Probe 1, Richtungen 1 und 3). Noch keine Blätter im Spiel ersetzt.
- 17.12. 09:18: Max: Probe 2 „sieht wieder nach Platzhaltern aus“; er lässt die Modelle von einem lokalen Modell
  bauen. Dafür das Übergabepaket `tools/grafik/uebergabe/` (ANLEITUNG.md, AUFGABE-LOKALES-MODELL.md,
  `bau_fahrzeug.py` → `render_modell.py` → `pack.py` → `pruefe_blaetter.py`, Maße in `fahrzeuge.json`). Getestet mit
  Testmodellen (.glb Flieger, .blend Raupe, 8 Richtungen): Blätter, Flügelschlag, Kettenlauf, Maske, Prüfung ok.
  Die Modellskripte der Proben 1/2 bleiben als Beispiele im Zweig; im Spiel ist nichts ersetzt.
