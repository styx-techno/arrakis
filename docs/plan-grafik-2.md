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

## Blöcke

1. **Ernter Mk1 + Mk2** (Probe fertig): neues Modell mit offenem Spice-Bunker, Förderkanal, Kanzel mit Fensterband,
   Motorraum mit Gittern, Schloten mit Bändern, hellen Seitentanks, Handläufen, Warnstreifen an Maul und Klammern,
   Panzerplatten in Spielerfarbe. Danach 64 Richtungen base/mask/shadow, Raupen-Ebene, Symbole, Lastbild am Flieger
   (gleiche Blätter). Mk2: Wurmzahn-Klingen, helle Platten, dritter Schlot.
2. **Ornithopter**: neu modellieren statt nur Material (organischer Rumpf, Libellenflügel mit Adern und Membran,
   Kanzelrahmen, Triebwerke mit Leitungen). Flügelschlag-Ebene wie bisher.
3. **Carryall**: wie Ornithopter, schwerer, mit Greifrahmen und Seilwinden.
4. **Leitstelle, Thumper** (optional, gleiche Materialien).
5. Prüfskripte (`tools/check/bilder.py`, Pfade), Prüfstand-Lauf, Sichtprüfung im Spiel durch Max.

## Offene Fragen an Max (ohne Antwort gilt a)

1. Ernter-Probe: a) Richtung passt, so fertig machen; b) Änderungen (was?).
2. Spielerfarbe: a) Seitenschürzen wie in der Probe; b) weniger Fläche (nur Streifen/Platten).
3. Ornithopter/Carryall: a) neu modellieren; b) nur neue Materialien.
4. Raupen-Ebene: a) halbe Auflösung wie bisher; b) volle Auflösung (schärfer, Blatt 4× größer).

## Stand

- 17.12.: Vergleich, `stil2.py`, Ernter-Probe (Richtungen 1, 3, 6), Ornithopter nur Material. Noch keine Blätter
  ersetzt.
