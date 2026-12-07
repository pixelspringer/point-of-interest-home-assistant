# Point of Interest für Home Assistant

**Öffnungszeiten von Geschäften, Ärzten und Einrichtungen als Entitäten in Home Assistant.**

Schon mal zur Apotheke, zum Wertstoffhof oder in den Supermarkt gefahren – und vor verschlossener Tür gestanden, weil vor fünf Minuten Feierabend war? Point of Interest kennt die Öffnungszeiten deiner Orte und sagt Home Assistant, ob sie geöffnet haben, wann sie als Nächstes öffnen oder schließen und wann es so weit ist – auf dem Dashboard, als Benachrichtigung oder in jeder Automation.

![Überblick über drei Orte](assets/screenshots/example-1-light.png#only-light){ width="480" }
![Überblick über drei Orte](assets/screenshots/example-1-dark.png#only-dark){ width="480" }

## Woher kommen die Öffnungszeiten?

Für jeden Ort wählst du eine von drei Quellen:

- **[Automatisch: OpenStreetMap (OSM)](setup.md#automatisch-openstreetmap-osm)** – die Öffnungszeiten werden mit einem Suchbegriff wie „EDEKA Musterstadt“ bei [OpenStreetMap](https://www.openstreetmap.org/) gesucht und wöchentlich aktualisiert.
- **[Manuell: OSM-Format](setup.md#manuell-osm-format)** – du schreibst die Öffnungszeiten selbst im [Öffnungszeiten-Format von OpenStreetMap](opening-hours.md), z. B. `Mo-Fr 08:00-12:00,14:00-18:00; Sa 09:00-13:00; PH off`. Damit gehen auch Mittagspausen, Feiertage und besondere Tage.
- **[Manuell: Wochenplan](setup.md#manuell-wochenplan)** – du stellst pro Wochentag eine Öffnungs- und eine Schließzeit auf der Geräteseite ein, ganz ohne Formel.

Die Quelle lässt sich jederzeit wechseln.

## Funktionen

- **Ein Gerät pro Ort** mit Status, nächster Öffnung oder Schließung als Zeitstempel und als fertige Texte mit Uhrzeit („Schließt heute um 18:00“) oder Dauer („Öffnet in 2 Stunden“).
- **Badge und Karte fürs Dashboard:** ein Badge und eine Übersichtskarte mit Ampelfarben, hinzuzufügen wie jede andere Karte, mit visuellem Editor. Siehe [Beispiele](examples.md#badge-und-karte-der-integration).
- **Schließt bald und Öffnet bald:** Binärsensoren, die eine einstellbare Zahl von Minuten vor der nächsten Änderung einschalten – ideal für Benachrichtigungen.
- **Feiertage:** Regeln mit `PH` verwenden die Feiertage des in Home Assistant eingestellten Landes, auf Wunsch mit denen eines Bundeslands.
- **Öffnungszeiten über Mitternacht**, Mittagspausen, Daten wie `Dec 24`, Monatsbereiche und „erster Sonntag im Monat“ werden unterstützt.
- **Lokal berechnet:** Der Status wird alle 30 Sekunden ohne Internetzugriff aktualisiert. OpenStreetMap wird nur bei Bedarf und einmal pro Woche erneut durchsucht.
- **Texte in sechs Sprachen:** Deutsch, Englisch, Französisch, Spanisch, Italienisch und Niederländisch.

## Voraussetzungen

- Home Assistant **2026.3** oder neuer.
- Für *Automatisch: OpenStreetMap (OSM)*: Internetzugriff auf `nominatim.openstreetmap.org`. Siehe [Datenschutz](privacy.md).

## Nächste Schritte

1. Integration [installieren](installation.md).
2. Den ersten Ort [einrichten](setup.md).
3. Mit den [Beispielen](examples.md) aufs Dashboard oder in eine Automation bringen.

Funktioniert etwas nicht? Siehe [Fehlerbehebung](troubleshooting.md) und [Einschränkungen und Sprachen](limitations.md).

!!! info "Immer aktuell"
    Alle Screenshots auf dieser Seite entstehen automatisch mit der aktuellen Home-Assistant-Version und den Beispielen aus dem Repository. Funktioniert ein Beispiel nicht mehr, schlägt der Build fehl, bevor die Seite veröffentlicht wird.

## Hilfe und Mitarbeit

- Fragen, Fehlerberichte und Wünsche: [Issue-Formulare](https://github.com/pixelspringer/point-of-interest-home-assistant/issues/new/choose), siehe auch [SUPPORT.md](https://github.com/pixelspringer/point-of-interest-home-assistant/blob/main/SUPPORT.md) (englisch). Issues bitte auf Englisch, damit andere die Antwort finden.
- Sicherheitslücken: [SECURITY.md](https://github.com/pixelspringer/point-of-interest-home-assistant/blob/main/SECURITY.md) (englisch).
- Code, Dokumentation oder Übersetzungen beitragen: [CONTRIBUTING.md](https://github.com/pixelspringer/point-of-interest-home-assistant/blob/main/CONTRIBUTING.md) (englisch).
- Versionshinweise: [GitHub Releases](https://github.com/pixelspringer/point-of-interest-home-assistant/releases).
