# Datenschutz

Point of Interest berechnet den Status jedes Orts lokal in Home Assistant. Feiertage kommen aus der Bibliothek [holidays](https://pypi.org/project/holidays/), die offline arbeitet.

## OpenStreetMap

Nur Orte mit der Quelle **Automatisch: OpenStreetMap (OSM)** kontaktieren einen externen Dienst: die öffentliche [Nominatim](https://nominatim.org/)-Suche der OpenStreetMap Foundation.

**Was gesendet wird:** der Suchbegriff (z. B. „EDEKA Musterstadt“), die Sprache von Home Assistant und ein User-Agent mit Name und Version der Integration. Wie jede Internetanfrage verrät sie dem Dienst deine öffentliche IP-Adresse. Koordinaten, Entitäten oder andere Daten deines Home Assistant werden nicht gesendet. Es gilt die [Datenschutzerklärung der OpenStreetMap Foundation](https://osmfoundation.org/wiki/Privacy_Policy).

**Wann:** nach der Einrichtung und nach einer Änderung des Suchbegriffs, beim Drücken von *OSM-Suche: Jetzt suchen*, alle 7 Tage und eine Stunde nach einer fehlgeschlagenen Suche. Alle Orte teilen sich ein Limit von einer Anfrage pro Sekunde, wie es die [Nutzungsrichtlinie von Nominatim](https://operations.osmfoundation.org/policies/nominatim/) verlangt. Eine Suche kann mehrere Anfragen brauchen, wenn kürzere Varianten des Suchbegriffs probiert werden.

Orte mit *Manuell: Wochenplan* oder *Manuell: OSM-Format* kontaktieren keinen Dienst.

## Diagnose und Protokolle

- **Diagnosedaten** (*⋮ → Diagnosedaten herunterladen* auf der Geräteseite) schwärzen Name, Suchbegriff und gefundenen Ort, weil sie einen Arzt oder einen anderen persönlichen Ort verraten können. Öffnungszeiten, Quelle, Feiertagsregion und berechneter Status bleiben für die Fehlersuche sichtbar.
- **Debug-Protokolle** enthalten Suchbegriffe und gefundene Öffnungszeiten. Prüfe sie, bevor du sie öffentlich teilst.
