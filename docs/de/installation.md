# Installation und Entfernen

## HACS

[![Öffne deine Home-Assistant-Instanz und dieses Repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=pixelspringer&repository=point-of-interest-home-assistant&category=integration)

Oder manuell in HACS:

1. `https://github.com/pixelspringer/point-of-interest-home-assistant` als benutzerdefiniertes Repository vom Typ „Integration“ hinzufügen.
2. „Point of Interest“ herunterladen.
3. Home Assistant neu starten.

## Manuell

Den Ordner `custom_components/point_of_interest` aus dem [neuesten Release](https://github.com/pixelspringer/point-of-interest-home-assistant/releases) nach `config/custom_components/point_of_interest` kopieren und Home Assistant neu starten. Home Assistant installiert die benötigte Bibliothek [holidays](https://pypi.org/project/holidays/) beim nächsten Start.

## Ort hinzufügen

[![Öffne deine Home-Assistant-Instanz und richte Point of Interest ein.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=point_of_interest)

Oder *Einstellungen → Geräte & Dienste → Integration hinzufügen → Point of Interest*. Jeder Ort ist ein eigener Eintrag; für jeden weiteren Ort die Integration erneut hinzufügen. Siehe [Einrichtung](setup.md).

![Integrationsseite mit drei Orten](assets/screenshots/integration-light.png#only-light)
![Integrationsseite mit drei Orten](assets/screenshots/integration-dark.png#only-dark)

## Entfernen

**Einen Ort entfernen:** *Einstellungen → Geräte & Dienste → Point of Interest*, im Drei-Punkte-Menü des Orts *Löschen* wählen. Gerät und Entitäten werden entfernt.

**Die Integration entfernen:**

1. Alle Orte wie oben beschrieben löschen.
2. Mit HACS: Point of Interest in HACS öffnen, im Drei-Punkte-Menü *Entfernen* wählen und Home Assistant neu starten. Ohne HACS: `config/custom_components/point_of_interest` löschen und neu starten.

Was zurückbleibt und bei Bedarf von Hand entfernt werden muss:

- Dashboard-Karten, Automationen und Skripte, die die Entitäten verwenden,
- der `logger`-Eintrag für `custom_components.point_of_interest`, falls in `configuration.yaml` angelegt,
- der aufgezeichnete Verlauf der Entitäten, bis der Recorder ihn löscht.
