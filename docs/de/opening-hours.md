# Format der Öffnungszeiten

Die Quelle *Manuell: OSM-Format* und die bei OpenStreetMap gefundenen Öffnungszeiten verwenden das [opening_hours-Format von OpenStreetMap](https://wiki.openstreetmap.org/wiki/DE:Key:opening_hours). Point of Interest versteht die Teile davon, die Geschäfte, Ärzte und Einrichtungen verwenden.

## Regeln

Ein Ausdruck besteht aus Regeln, getrennt durch `;`. Jede Regel wählt Tage aus und legt deren Zeiten fest. **Eine spätere Regel ersetzt die Zeiten einer früheren** für die Tage, die sie auswählt:

```text
Mo-Fr 08:00-18:00; Sa 09:00-13:00; PH off
```

Montag bis Freitag von 8 bis 18 Uhr, Samstag von 9 bis 13 Uhr geöffnet, an Feiertagen geschlossen – auch wenn sie auf einen Werktag fallen.

Eine Regel nach einem `,`, das auf eine Zeitspanne folgt, ist eine **Zusatzregel**: Sie ergänzt Zeiten, statt sie zu ersetzen.

```text
Mo-Fr 08:00-12:00, We 14:00-18:00
```

Jeden Werktag vormittags und zusätzlich mittwochs nachmittags geöffnet.

## Zeiten

| Beispiel | Bedeutung |
| --- | --- |
| `08:00-18:00` | von 8 bis 18 Uhr |
| `08:00-12:00,14:00-18:00` | mit Mittagspause |
| `18:00-24:00` | bis Mitternacht |
| `22:00-02:00` | über Mitternacht, bis 2 Uhr am Folgetag |
| `24/7` | immer geöffnet |
| `off` oder `closed` | geschlossen |
| `open` ohne Zeit | den ganzen Tag geöffnet |

Eine Regel ohne Zeitspanne und ohne `off`, `closed` oder `open` wird ignoriert.

## Tage

| Beispiel | Bedeutung |
| --- | --- |
| `Mo`, `Tu`, `We`, `Th`, `Fr`, `Sa`, `Su` | Wochentage (englische Abkürzungen) |
| `Mo-Fr`, `Fr-Mo` | Bereiche, auch über das Wochenende |
| `Mo,We,Fr` | mehrere Tage |
| `Su[1]`, `Sa[-1]` | erster Sonntag, letzter Samstag im Monat |
| `PH` | Feiertage, siehe [Einrichtung](setup.md#feiertage) |
| `Su,PH` | Sonn- und Feiertage |
| `Dec 24`, `Dec 24-26`, `Dec 24,Dec 31` | Daten (englische Monatsnamen) |
| `Dec 24-Jan 01` | Daten über den Jahreswechsel |
| `Nov-Mar`, `Dec` | Monate |
| `Nov-Mar Sa 10:00-14:00` | samstags von November bis März |

Eine Regel ohne Tage gilt für jeden Tag.

## Beispiele

```text
Mo-Fr 07:30-12:30,14:30-18:30; Sa 08:00-12:00; PH off
```

Bäckerei mit Mittagspause, an Feiertagen geschlossen.

```text
Mo-Sa 08:00-20:00; Su,PH 10:00-12:00; Dec 24,Dec 31 08:00-14:00; Dec 25-26 off
```

Supermarkt mit kurzen Zeiten an Sonn- und Feiertagen, verkürzt an Heiligabend und Silvester und an Weihnachten geschlossen.

```text
Apr-Oct Tu-Sa 09:00-17:00; Nov-Mar We,Sa 10:00-14:00; PH off
```

Wertstoffhof mit Sommer- und Winterzeiten.

```text
Mo-Su 18:00-02:00
```

Restaurant, geöffnet bis 2 Uhr.

## Nicht unterstützt

Schulferien (`SH`), Kalenderwochen (`week 01-10`), Jahre (`2026 Dec 24`), Ostern, Sonnenauf- und -untergang und offene Enden (`18:00+`) werden nicht unterstützt. **Regeln damit greifen nie**, es entscheiden die übrigen Regeln. Kommentare in Anführungszeichen, z. B. `"nach Vereinbarung"`, werden ignoriert.
