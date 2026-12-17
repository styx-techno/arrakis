# Prüfstand-Ergebnisse

Automatische Läufe von tools/pc/pruefstand.py (alle) auf Max' PC, Factorio 2.1.23 (Steam, headless, ohne Spieler).
Ein Ordner je Lauf: ergebnisse/<Datum>_<Mod-Version>_<Commit>/ mit arrakis-test-*.txt und arrakis-t11-karten-*.txt.
Dieser Zweig enthält nur Ergebnisse, keinen Mod-Code.

| Lauf | Mod | Commit | Rückgabewert |
|---|---|---|---|
| 2026-10-25 01:46 | 0.5.2 | 8d76e05 | 1 (FEHLER in T2, T2b, T3, T6) |
| 2026-10-25 02:36 | 0.5.3 | bdd616b | 0 (kein FEHLER) |
| 2026-10-25 17:20 | 0.5.4 | d10cf33 | 0 (kein FEHLER, T14 neu: 9 Seeds bestanden) |
| 2026-10-25 21:15 | 0.5.5 | 7d784f9 | 0 (kein FEHLER, erstmals Zeitraffer 10×: 2 min statt 13) |
| 2026-10-26 02:09 | 0.6.0 | 63a29ea | 1 (FEHLER in T15 Schritt 2 und 15, T16 3 von 5 Kriterien) |
| 2026-10-26 15:44 | 0.6.1 | 0f9d582 | 0 (kein FEHLER, T15 17/17, T16 5/5) |
| 2026-10-26 22:56 | 0.7.0 | 7d881a4 | 0 (kein FEHLER, T18 11/11, T19 10/10) |
| 2026-10-27 15:54 | 0.8.0 | 80e1c6d | 1 (FEHLER in T21 Schritt 6: Ornithopter über dem Wurm 92 % statt ≥ 98 % Tempo) |
| 2026-10-27 20:37 | 0.8.1 | aa0ccf3 | 1 (FEHLER in T21 Schritt 6: Flugzeit 102,2 % statt ≤ 102 %, Weg 12,82 statt ≥ 13,92) |
| 2026-10-27 23:2x | 0.8.2 | d642bdb | 0 (kein FEHLER, T21 15/15) |
| 2026-10-28 04:19 | 0.8.3 | 4db08ed | 0 (kein FEHLER) |
| 2026-10-28 18:00 | 0.8.3 | 4db08ed | T22 im Spiel, mit Max' Antworten (ergebnisse/2026-10-28_0.8.3_spiel_T22) |
| 2026-10-28 18:5x | 0.8.5 | 037b27d | 2 (lädt nicht: Item "spice-harvester" ohne icon) |
| 2026-10-28 20:22 | 0.8.6 | 7bde40a | 1 (FEHLER in T19 Schritt 2: tank-remnants 0 → 0) |
| 2026-10-28 20:35 | 0.8.7 | 151a2c1 | 0 (kein FEHLER) |
| 2026-10-28 19:39 | 0.8.7 | 151a2c1 | Spiel-Feedback: Ernter-Lastbild noch über dem Ornithopter, Wurm-Ton gut (ergebnisse/2026-10-28_0.8.7_spiel) |
| 2026-10-28 20:56 | 0.8.8 | 5a954d8 | 0 (kein FEHLER) |
| 2026-10-28 21:48 | 0.9.0 | 44b75cc | 0 (kein FEHLER) |
| 2026-10-28 22:22 | 0.9.0 | fd8f5a2 | 0 (kein FEHLER) |
| 2026-10-29 00:28 | 0.10.0 | cdc41e7 | 1 (FEHLER in T21) |
| 2026-10-29 00:31 | 0.10.0 | cdc41e7 | 0 (kein FEHLER) |
| 2026-10-29 02:46 | 0.10.1 | 733aa55 | 1 (FEHLER in T21) |
| 2026-10-29 02:55 | 0.10.1 | bf25172 | 0 (kein FEHLER) |
| 2026-10-29 18:26 | 0.11.0 | 0aee38d | 1 (FEHLER in T24) |
| 2026-10-29 18:37 | 0.11.0 | 4a3f734 | 0 (kein FEHLER) |
| 2026-10-29 18:55 | 0.11.0 | 419325e | 0 (kein FEHLER) |
| 2026-10-29 22:35 | 0.12.0 | 6fe82de | 2 (Einrichtung/Infrastruktur) |
| 2026-10-29 22:53 | 0.12.0 | 325d24b | 0 (kein FEHLER) |
| 2026-10-29 23:01 | 0.12.0 | fa36b5f | 1 (FEHLER in T27) |
| 2026-10-29 23:10 | 0.12.0 | 1e4d625 | 1 (FEHLER in T27) |
| 2026-10-29 23:41 | 0.12.0 | daf3cb4 | 1 (FEHLER in T24) |
| 2026-10-30 00:02 | 0.12.0 | a185d10 | 0 (kein FEHLER) |
| 2026-10-30 11:47 | 0.12.0 | 71698a7 | 0 (kein FEHLER) |
| 2026-11-01 01:54 | 0.12.0 | 6bc5982 | 0 (kein FEHLER) |
| 2026-11-01 02:27 | 0.12.1 | d3a4514 | 1 (FEHLER in T21, T29) |
| 2026-11-01 02:31 | 0.12.1 | b8e66ca | 0 (kein FEHLER) |
| 2026-11-01 02:53 | 0.12.0 | fab96db | 0 (kein FEHLER) |
| 2026-11-01 03:11 | 0.12.1 | 9cc4fdf | 0 (kein FEHLER) |
| 2026-11-01 03:33 | 0.13.0 | d6beefc | 1 (FEHLER in T30) |
| 2026-11-01 03:34 | 0.13.0 | 33f14bc | 0 (kein FEHLER) |
| 2026-11-01 04:09 | 0.14.0 | 8b86b7f | 1 (FEHLER in T24, T32) |
| 2026-11-01 04:18 | 0.14.0 | 754a58e | 0 (kein FEHLER) |
| 2026-11-01 05:48 | 0.15.0 | 4a813ef | 0 (kein FEHLER) |
| 2026-11-01 06:02 | 0.15.1 | 1ac98b5 | 0 (kein FEHLER) |
| 2026-11-01 16:11 | 0.16.0 | d9626bd | 1 (FEHLER in T37) |
| 2026-11-01 16:33 | 0.16.0 | 44682ba | 1 (FEHLER in T14, T21) |
| 2026-11-01 16:35 | 0.16.0 | ee2c712 | 1 (FEHLER in T21) |
| 2026-11-01 18:27 | 0.16.1 | a9cb561 | 0 (kein FEHLER) |
| 2026-11-01 20:29 | 0.16.2 | ad310ca | 1 (FEHLER in T14, T39) |
| 2026-11-01 20:31 | 0.16.2 | 79fb227 | 1 (FEHLER in T39) |
| 2026-11-01 20:34 | 0.16.2 | 73d06d4 | 1 (FEHLER in T39) |
| 2026-11-01 20:35 | 0.16.2 | a13f88e | 1 (FEHLER in T39) |
| 2026-11-01 21:02 | 0.16.2 | 373dd00 | 0 (kein FEHLER) |
| 2026-12-17 09:10 | 0.16.2 | 457b1bb | 0 (kein FEHLER) |
| 2026-12-17 10:10 | 0.16.3 | 42e41ce | 0 (kein FEHLER) |
