# Einrichtung

## Ort hinzufügen

*Einstellungen → Geräte & Dienste → Integration hinzufügen → Point of Interest* fragt:

| Feld | Beschreibung |
| --- | --- |
| **Name** | Name des Orts, z. B. „Bäckerei“ oder „Wertstoffhof“. Er wird zum Gerätenamen und zum Anfang der Entitäts-IDs, z. B. `binary_sensor.backerei_betriebsstatus`. Jeder Name kann nur einmal verwendet werden. |
| **Symbol** | Optional, z. B. `mdi:food-croissant` für eine Bäckerei oder `mdi:pill` für eine Apotheke. Wird beim Betriebsstatus und bei den Texten in allen Dashboards angezeigt, auch im Badge und in der Karte der Integration. Leer: Ladensymbole, die den Status zeigen (geöffnet, schließt bald, öffnet bald, geschlossen). Mit eigenem Symbol zeigt nur die Farbe den Status. |
| **Quelle der Öffnungszeiten** | Woher die Öffnungszeiten kommen, siehe unten. |

Je nach gewählter Quelle und eingestelltem Land fragt ein zweiter Schritt:

| Feld | Beschreibung |
| --- | --- |
| **OSM-Suche: Suchbegriff** | Name und Ort, z. B. „EDEKA Musterstadt“. Wird für *Automatisch: OpenStreetMap (OSM)* angezeigt. |
| **OSM-Format: Öffnungszeiten** | Öffnungszeiten im OpenStreetMap-Format, z. B. `Mo-Fr 08:00-12:00,14:00-18:00; Sa 09:00-13:00; PH off`. Wird für *Manuell: OSM-Format* angezeigt. |
| **Region für Feiertage** | Optionales Bundesland bzw. Region mit zusätzlichen Feiertagen, z. B. `BY` oder `NW`. Wird angezeigt, wenn das in Home Assistant eingestellte Land regionale Feiertage kennt. |

![Dialog zum Hinzufügen eines Orts](assets/screenshots/config-flow-light.png#only-light)
![Dialog zum Hinzufügen eines Orts](assets/screenshots/config-flow-dark.png#only-dark)

Alles lässt sich später ändern – auf der Geräteseite des Orts oder mit *Konfigurieren* auf der Integrationsseite.

## Quellen der Öffnungszeiten

| Quelle | Öffnungszeiten kommen aus |
| --- | --- |
| **Automatisch: OpenStreetMap (OSM)** | OpenStreetMap, gesucht mit dem Suchbegriff und wöchentlich aktualisiert |
| **Manuell: Wochenplan** | den Zeiten, die du pro Tag im Bereich *Konfiguration* der Geräteseite einstellst |
| **Manuell: OSM-Format** | dem Textfeld *OSM-Format: Öffnungszeiten*, auch für Pausen, Feiertage und Sondertage |

### Automatisch: OpenStreetMap (OSM)

Die Öffnungszeiten werden mit dem Suchbegriff bei OpenStreetMap gesucht. Findet sich nichts, werden kürzere Varianten probiert, z. B. „EDEKA Musterstadt“ für „EDEKA Schneider Hauptstraße Musterstadt“. Der erste Treffer mit Öffnungszeiten wird verwendet.

- Gesucht wird direkt nach der Einrichtung, bei jeder Änderung des Suchbegriffs und erneut alle 7 Tage, damit geänderte Öffnungszeiten ankommen. Nach einer fehlgeschlagenen Suche (z. B. ohne Internet) wird es nach einer Stunde erneut versucht.
- **OSM-Suche: Jetzt suchen** auf der Geräteseite sucht sofort.
- Der Sensor *OSM-Suche: Ergebnis* zeigt das Ergebnis (*Gefunden*, *Nicht gefunden*, *Fehler*) und als Attribute den gefundenen Ort, den Zeitpunkt der Suche und den letzten Fehler. Prüfe das Attribut `place`, um sicherzugehen, dass das richtige Geschäft gefunden wurde.
- Der Sensor *OSM-Suche: Gefundene Öffnungszeiten* zeigt die gefundenen Öffnungszeiten (standardmäßig deaktiviert; bei Bedarf auf der Geräteseite aktivieren).

!!! tip "Falsche oder fehlende Öffnungszeiten?"
    OpenStreetMap wird von Freiwilligen gepflegt. Fehlen die Öffnungszeiten eines Orts oder sind sie veraltet, kannst du sie [bei OpenStreetMap korrigieren](https://www.openstreetmap.org/fixthemap) oder die Öffnungszeiten stattdessen manuell eintragen.

### Manuell: Wochenplan

Eine Öffnungs- und eine Schließzeit pro Tag, eingestellt mit den 14 Zeit-Entitäten *Wochenplan: Tag 1 ab* bis *Wochenplan: Tag 7 bis* im Bereich *Konfiguration* der Geräteseite.

- **Wochenplan: Erster Tag** legt fest, welcher Wochentag *Tag 1* ist. Mit *Montag* ist Tag 1 der Montag und Tag 7 der Sonntag; mit *Sonntag* ist Tag 1 der Sonntag.
- Ein Tag ist geöffnet, sobald sich seine beiden Zeiten unterscheiden. Um einen Tag wieder zu schließen, beide Zeiten auf denselben Wert setzen, z. B. 00:00.
- Eine Schließzeit von 00:00 bedeutet Mitternacht; eine Schließzeit vor der Öffnungszeit bedeutet geöffnet über Mitternacht, z. B. 22:00 bis 02:00.
- Der Sensor *Wochenplan: Im OSM-Format* zeigt den Plan im OpenStreetMap-Format, z. B. `Mo-Fr 08:00-18:00; Sa 09:00-13:00`. Kopiere ihn in *OSM-Format: Öffnungszeiten* und wechsle zu *Manuell: OSM-Format*, wenn du später eine Mittagspause oder Feiertage ergänzen möchtest.

Feiertage berücksichtigt der Wochenplan nicht. Verwende dafür *Manuell: OSM-Format* mit `PH off`.

### Manuell: OSM-Format

Die Öffnungszeiten im Textfeld *OSM-Format: Öffnungszeiten*, im Format von OpenStreetMap. Das Feld findest du im Einrichtungsdialog, unter *Konfigurieren* und im Bereich *Konfiguration* der Geräteseite. Es deckt Mittagspausen, Feiertage, besondere Tage und Saisons ab; siehe [Format der Öffnungszeiten](opening-hours.md). Ungültige Eingaben werden mit einer Fehlermeldung abgelehnt.

## Vorlaufzeit

Die Zahl **Vorlaufzeit für „bald“** (Standard 30 Minuten) legt fest, wann *Schließt bald* und *Öffnet bald* einschalten. Mit 30 Minuten ist *Schließt bald* ab 17:30 an, wenn der Ort um 18:00 schließt.

## Feiertage

`PH` in den Öffnungszeiten steht für die Feiertage des in Home Assistant eingestellten Landes (*Einstellungen → System → Allgemein*). Viele Länder haben zusätzliche Feiertage in einzelnen Bundesländern oder Regionen, z. B. Heilige Drei Könige in Bayern. Wähle die **Region für Feiertage** direkt bei der Einrichtung oder später mit *Konfigurieren* auf der Integrationsseite; die Liste zeigt die Regionen deines Landes, z. B. `BY` für Bayern oder `NW` für Nordrhein-Westfalen.

## Ort umbenennen

Den Namen mit *Konfigurieren* auf der Integrationsseite ändern. Das Gerät wird umbenannt, die Entitäts-IDs bleiben gleich. Bei Bedarf unter *Einstellungen → Geräte & Dienste → Entitäten* umbenennen.
