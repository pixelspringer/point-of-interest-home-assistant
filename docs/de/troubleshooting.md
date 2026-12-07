# Fehlerbehebung

## Erste Schritte

1. **Verwendete Öffnungszeiten prüfen:** Das Attribut `opening_hours` von *Betriebsstatus* zeigt den Ausdruck, aus dem der Status berechnet wird, `source` seine Quelle.
2. **Bei OpenStreetMap:** den Sensor *OSM-Suche: Ergebnis* und seine Attribute `place` (der gefundene Ort), `queried_at` und `error` prüfen.
3. **Debug-Protokoll einschalten**, entweder mit *Debug-Protokollierung aktivieren* auf der Integrationsseite (beim Ausschalten wird das Protokoll heruntergeladen) oder in `configuration.yaml`:

    ```yaml
    logger:
      logs:
        custom_components.point_of_interest: debug
    ```

4. **Diagnosedaten herunterladen** über das Drei-Punkte-Menü des Geräts und an einen [Fehlerbericht](https://github.com/pixelspringer/point-of-interest-home-assistant/issues/new?template=bug_report.yml) anhängen.

## Häufige Probleme

**Der Status ist an einem Feiertag falsch.**
Prüfe, ob das Land unter *Einstellungen → System → Allgemein* eingestellt ist, und wähle die Region für Feiertage mit *Konfigurieren* auf der Integrationsseite, wenn dein Bundesland zusätzliche Feiertage hat. Nur Regeln mit `PH` berücksichtigen Feiertage; der Wochenplan ignoriert sie.

**„Nicht gefunden“ bei OpenStreetMap.**
Der Ort hat bei OpenStreetMap keine Öffnungszeiten, oder der Suchbegriff passt nicht zu seinem Namen. Versuche den Namen, wie er auf [openstreetmap.org](https://www.openstreetmap.org/) steht, zusammen mit dem Ort, z. B. „Stadtapotheke Musterstadt“. Fehlende Öffnungszeiten kann jeder bei OpenStreetMap ergänzen.

**Es wurde der falsche Ort gefunden.**
Das Attribut `place` von *OSM-Suche: Ergebnis* zeigt, welcher Ort verwendet wurde. Mach den Suchbegriff genauer, z. B. mit der Straße, oder wechsle zu *Manuell: OSM-Format*.

**„Fehler“ bei OpenStreetMap oder „Die Suche bei OpenStreetMap ist fehlgeschlagen“.**
Nominatim war nicht erreichbar oder hat die Anfrage abgelehnt, z. B. ohne Internetzugang oder bei zu vielen Anfragen. Die zuletzt gefundenen Öffnungszeiten bleiben erhalten, nach einer Stunde wird erneut gesucht. Das Attribut `error` nennt den Grund.

**„Die Öffnungszeiten können nicht gelesen werden.“**
Der Text enthält keine Regel mit Zeitspanne, `24/7`, `off`, `closed` oder `open`. Siehe [Format der Öffnungszeiten](opening-hours.md).

**Eine Regel wird ignoriert.**
Regeln mit Schulferien, Kalenderwochen, Jahren oder Sonnenauf- und -untergang greifen nie, siehe [nicht unterstützt](opening-hours.md#nicht-unterstutzt). Prüfe auch die Reihenfolge: Eine spätere Regel ersetzt die Zeiten einer früheren.

**Der Wochenplan zeigt die falschen Tage.**
Prüfe *Wochenplan: Erster Tag*: Tag 1 ist der dort gewählte Wochentag.

**Ein Tag im Wochenplan lässt sich nicht mehr schließen.**
Setze Öffnungs- und Schließzeit auf denselben Wert, z. B. 00:00.

**„Keine Öffnung in den nächsten 14 Tagen“.**
Der Ort hat Öffnungszeiten, aber keine in den nächsten 14 Tagen, z. B. eine Saisoneinrichtung im Winter.
