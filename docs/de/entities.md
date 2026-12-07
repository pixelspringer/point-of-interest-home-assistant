# Entitäten

Jeder Ort ist ein Gerät mit den folgenden Entitäten. Die Entitäts-IDs beginnen mit dem Namen des Orts bei der Einrichtung und folgen der Sprache von Home Assistant: Auf Englisch heißt der Öffnungsstatus einer Bäckerei `binary_sensor.bakery_operating_status`, auf Deutsch `binary_sensor.backerei_betriebsstatus`. Die Beispiele verwenden die englischen IDs; die Tabellen nennen den deutschen Namen dazu.

![Geräteseite eines Orts](assets/screenshots/device-light.png#only-light)
![Geräteseite eines Orts](assets/screenshots/device-dark.png#only-dark)

## Sensoren

Die Sensoren bieten dieselbe Information für drei Zwecke an, siehe [Beispiele](examples.md) zu jedem davon.

### Zum Reagieren: Binärsensoren

Für Automationen, Bedingungen und bedingte Karten.

| Entität (englische ID) | Deutscher Name | Zustand | Beschreibung |
| --- | --- | --- | --- |
| `binary_sensor.<ort>_operating_status` | Betriebsstatus | Geöffnet / Geschlossen | `on`, solange geöffnet. Attribute: `opening_hours` (verwendeter Ausdruck), `source`, `next_change` und die vier [Texte](#zum-anzeigen-texte) `text_short_with_time`, `text_short_with_duration`, `text_long_with_time`, `text_long_with_duration`. |
| `binary_sensor.<ort>_closing_soon` | Schließt bald | Ein / Aus | `on` ab der Vorlaufzeit vor dem Schließen bis zum Schließen. |
| `binary_sensor.<ort>_opening_soon` | Öffnet bald | Ein / Aus | `on` ab der Vorlaufzeit vor dem Öffnen bis zum Öffnen. |

### Zum Rechnen: Zeitstempel

| Entität (englische ID) | Deutscher Name | Zustand | Beschreibung |
| --- | --- | --- | --- |
| `sensor.<ort>_next_change` | Nächste Änderung | Zeitstempel, angezeigt als „In 45 Minuten“ | Zeitpunkt der nächsten Öffnung oder Schließung. In Templates für eigene Formate verwenden oder von Home Assistant relativ bzw. mit Datum und Uhrzeit anzeigen lassen. Unbekannt, wenn es in den nächsten 14 Tagen keine Änderung gibt oder rund um die Uhr geöffnet ist. |

### Zum Anzeigen: Texte

Fertige Texte für Karten, Badges, Benachrichtigungen und Sprachausgabe. Kurze Texte nennen nur die nächste Änderung, lange beginnen mit dem aktuellen Betriebsstatus („Geöffnet.“ oder „Geschlossen.“). Texte *mit Uhrzeit* nennen den Zeitpunkt der Änderung, Texte *mit Dauer* die Zeit bis dahin.

| Entität (englische ID) | Deutscher Name | Beispiel |
| --- | --- | --- |
| `sensor.<ort>_text_short_with_time` | Text kurz mit Uhrzeit | Schließt heute um 18:00 |
| `sensor.<ort>_text_short_with_duration` | Text kurz mit Dauer | Schließt in 8 Stunden |
| `sensor.<ort>_text_long_with_time` | Text lang mit Uhrzeit | Geöffnet. Schließt heute um 18:00. |
| `sensor.<ort>_text_long_with_duration` | Text lang mit Dauer | Geöffnet. Schließt in 8 Stunden. |

Texte mit Uhrzeit nennen den Tag: „heute“, „morgen“, bis sechs Tage voraus den Wochentag, danach das Datum. Solange *Öffnet bald* oder *Schließt bald* an ist, sagen die Texte stattdessen „bald“, ohne Tag: „Schließt bald um 18:00“ und „Schließt bald, in 20 Minuten“.

#### Alle Texte auf einen Blick

Was die vier Texte zu verschiedenen Zeitpunkten zeigen. Die Tests der Integration prüfen jede Zeile dieser Tabelle.

<!-- text-examples-start -->
| Öffnungszeiten | Vorlaufzeit | Zeitpunkt | Text kurz mit Uhrzeit | Text kurz mit Dauer | Text lang mit Uhrzeit | Text lang mit Dauer |
| --- | --- | --- | --- | --- | --- | --- |
| `Mo-Fr 08:00-18:00; Sa 09:00-13:00` | 30 Min. | Mo 07:00 | Öffnet heute um 08:00 | Öffnet in 1 Stunde | Geschlossen. Öffnet heute um 08:00. | Geschlossen. Öffnet in 1 Stunde. |
| `Mo-Fr 08:00-18:00; Sa 09:00-13:00` | 30 Min. | Mo 07:45 | Öffnet bald um 08:00 | Öffnet bald, in 15 Minuten | Geschlossen. Öffnet bald um 08:00. | Geschlossen. Öffnet bald, in 15 Minuten. |
| `Mo-Fr 08:00-18:00; Sa 09:00-13:00` | 30 Min. | Mo 10:00 | Schließt heute um 18:00 | Schließt in 8 Stunden | Geöffnet. Schließt heute um 18:00. | Geöffnet. Schließt in 8 Stunden. |
| `Mo-Fr 08:00-18:00; Sa 09:00-13:00` | 30 Min. | Mo 17:40 | Schließt bald um 18:00 | Schließt bald, in 20 Minuten | Geöffnet. Schließt bald um 18:00. | Geöffnet. Schließt bald, in 20 Minuten. |
| `Mo-Fr 08:00-18:00; Sa 09:00-13:00` | 30 Min. | Mo 18:30 | Öffnet morgen um 08:00 | Öffnet in 14 Stunden | Geschlossen. Öffnet morgen um 08:00. | Geschlossen. Öffnet in 14 Stunden. |
| `Mo-Fr 08:00-18:00; Sa 09:00-13:00` | 30 Min. | Sa 14:00 | Öffnet am Montag um 08:00 | Öffnet in 2 Tagen | Geschlossen. Öffnet am Montag um 08:00. | Geschlossen. Öffnet in 2 Tagen. |
| `Mo-Fr 08:00-18:00; Sa 09:00-13:00` | 780 Min. | Mo 19:00 | Öffnet bald um 08:00 | Öffnet bald, in 13 Stunden | Geschlossen. Öffnet bald um 08:00. | Geschlossen. Öffnet bald, in 13 Stunden. |
| `Mo-Fr 08:00-18:00; Sa 09:00-13:00; Dec 24-Jan 01 off` | 30 Min. | Mi 23.12. 19:00 | Öffnet am 02.01. um 09:00 | Öffnet in 10 Tagen | Geschlossen. Öffnet am 02.01. um 09:00. | Geschlossen. Öffnet in 10 Tagen. |
| `Mo-Fr 08:00-18:00; Sa 09:00-13:00; Dec 24-Jan 10 off` | 30 Min. | Mi 23.12. 19:00 | Keine Öffnung in den nächsten 14 Tagen | Keine Öffnung in den nächsten 14 Tagen | Geschlossen. Keine Öffnung in den nächsten 14 Tagen. | Geschlossen. Keine Öffnung in den nächsten 14 Tagen. |
| `Mo-Su 18:00-00:30` | 60 Min. | Mo 23:45 | Schließt bald um 00:30 | Schließt bald, in 45 Minuten | Geöffnet. Schließt bald um 00:30. | Geöffnet. Schließt bald, in 45 Minuten. |
| `24/7` | 30 Min. | beliebig | Rund um die Uhr geöffnet | Rund um die Uhr geöffnet | Geöffnet. Rund um die Uhr. | Geöffnet. Rund um die Uhr. |
| *(leer)* | 30 Min. | beliebig | Keine Öffnungszeiten | Keine Öffnungszeiten | Geschlossen. Keine Öffnungszeiten. | Geschlossen. Keine Öffnungszeiten. |
<!-- text-examples-end -->

Die Texte folgen der Sprache von Home Assistant: Deutsch, Englisch, Französisch, Spanisch, Italienisch oder Niederländisch. Andere Sprachen erhalten englische Texte.

## Konfiguration

| Entität (englische ID) | Deutscher Name | Beschreibung |
| --- | --- | --- |
| `select.<ort>_opening_hours_source` | Quelle der Öffnungszeiten | *Automatisch: OpenStreetMap (OSM)*, *Manuell: Wochenplan* oder *Manuell: OSM-Format*, siehe [Einrichtung](setup.md#quellen-der-offnungszeiten). |
| `number.<ort>_advance_notice_for_soon` | Vorlaufzeit für „bald“ | Minuten vor einer Änderung, in denen *Schließt bald* und *Öffnet bald* an sind, 0 bis 1440 (Standard 30). |
| `text.<ort>_osm_search_search_text` | OSM-Suche: Suchbegriff | Suchbegriff für *Automatisch: OpenStreetMap (OSM)*. Ein geänderter Begriff wird sofort gesucht. |
| `button.<ort>_osm_search_search_now` | OSM-Suche: Jetzt suchen | Sucht sofort bei OpenStreetMap. Zeigt eine Fehlermeldung, wenn die Suche fehlschlägt. |
| `text.<ort>_osm_format_opening_hours` | OSM-Format: Öffnungszeiten | Öffnungszeiten für *Manuell: OSM-Format*, siehe [Format der Öffnungszeiten](opening-hours.md). |
| `select.<ort>_weekday_schedule_first_day` | Wochenplan: Erster Tag | Wochentag, der *Tag 1* des Wochenplans ist. |
| `time.<ort>_weekday_schedule_day_1_from` … `_day_7_until` | Wochenplan: Tag 1 ab … Tag 7 bis | Öffnungs- und Schließzeit jedes Tags für *Manuell: Wochenplan*. |

## Diagnose

| Entität (englische ID) | Deutscher Name | Beschreibung |
| --- | --- | --- |
| `sensor.<ort>_osm_search_result` | OSM-Suche: Ergebnis | Ergebnis der letzten Suche: noch nicht gesucht, kein Suchbegriff, gefunden, nicht gefunden oder Fehler. Attribute: `place`, `queried_at`, `error`. |
| `sensor.<ort>_osm_search_found_opening_hours` | OSM-Suche: Gefundene Öffnungszeiten | Bei OpenStreetMap gefundene Öffnungszeiten. Standardmäßig deaktiviert (lässt sich auf der Geräteseite aktivieren). Längere Texte werden auf 255 Zeichen gekürzt, das Attribut `full_text` enthält sie vollständig. |
| `sensor.<ort>_weekday_schedule_as_osm_format` | Wochenplan: Im OSM-Format | Der Wochenplan im OpenStreetMap-Format, z. B. `Mo-Fr 08:00-18:00`. |

## Aktualisierung

Der Status wird alle 30 Sekunden lokal berechnet und sofort nach jeder Änderung der Konfiguration.
