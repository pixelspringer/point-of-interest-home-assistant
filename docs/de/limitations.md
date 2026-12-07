# Einschränkungen und Sprachen

## Einschränkungen

- **Format der Öffnungszeiten:** Schulferien, Kalenderwochen, Jahre, Ostern, Sonnenzeiten und offene Enden werden nicht unterstützt, siehe [Format der Öffnungszeiten](opening-hours.md#nicht-unterstutzt).
- **Vorausschau:** Die nächste Öffnung oder Schließung wird innerhalb von 14 Tagen gesucht.
- **OpenStreetMap:** Nur der öffentliche Nominatim-Dienst wird verwendet, mit höchstens einer Anfrage pro Sekunde für alle Orte. Der erste Treffer mit Öffnungszeiten wird übernommen; eine Auswahl unter mehreren Treffern gibt es nicht.
- **Wochenplan:** eine Zeitspanne pro Tag, keine Feiertage. Für Mittagspausen und Feiertage *Manuell: OSM-Format* verwenden.
- **Feiertage:** die des in Home Assistant eingestellten Landes und optional einer Region. Feiertage eines anderen Landes lassen sich nicht pro Ort wählen.
- **Zeitzone:** Alle Orte verwenden die Zeitzone von Home Assistant.
- **Zustände:** von Home Assistant auf 255 Zeichen begrenzt; längere Öffnungszeiten stehen im Attribut `full_text`.
- **Geräteklasse `opening`:** `binary_sensor.<ort>_operating_status` nutzt die Geräteklasse `opening`, damit Home Assistant den Zustand als *Geöffnet* / *Geschlossen* anzeigt. Dadurch können geöffnete Orte in Home-Assistant-Bereichs-Übersichten oder Assist-Abfragen nach offenen Türen bzw. Öffnungen mitgezählt werden, sofern sie einem Bereich zugeordnet sind.

## Sprachen

Die Oberfläche (Einrichtung, Optionen, Entitätsnamen) gibt es auf Deutsch, Englisch, Französisch, Spanisch, Italienisch und Niederländisch. Die Statustexte gibt es in denselben Sprachen; andere Systemsprachen erhalten englische Texte.

Übersetzungen sind willkommen, siehe [CONTRIBUTING.md](https://github.com/pixelspringer/point-of-interest-home-assistant/blob/main/CONTRIBUTING.md#translations) (englisch).
