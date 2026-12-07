# Beispiele

Point of Interest bietet seine Informationen für drei Zwecke an: **zum Anzeigen** mit fertigen Texten, **zum Reagieren** mit Binärsensoren und **zum Rechnen** mit einem Zeitstempel. Diese Seite zeigt Beispiele für jeden Zweck, alle Entitäten stehen unter [Entitäten](entities.md).

Alle Beispiele liegen in [`examples/`](https://github.com/pixelspringer/point-of-interest-home-assistant/tree/main/examples) im Repository und werden für jedes Release in einem echten Home Assistant geprüft; die Screenshots stammen von dort. Sie verwenden drei Orte mit den englischen Entitäts-IDs `bakery`, `pharmacy` und `recycling_center`; ersetze sie durch deine (siehe [Entitäten](entities.md)).

## Badge und Karte der Integration

Point of Interest bringt ein eigenes Badge und eine eigene Karte für Dashboards mit. Beide sind aus den Bausteinen von Home Assistant gebaut und sehen deshalb im hellen und dunklen Modus aus wie der Rest deines Dashboards. Du fügst sie hinzu wie jedes andere Badge oder jede Karte: im Bearbeitungsmodus *Badge hinzufügen* oder *Karte hinzufügen* wählen und nach „Point of Interest“ suchen. Beide haben einen visuellen Editor, YAML ist nicht nötig.

Beide färben die Orte wie eine Ampel:

| Farbe | Bedeutung |
| --- | --- |
| Grün | geöffnet |
| Orange | geöffnet, schließt bald |
| Gelb | geschlossen, öffnet bald |
| Rot | geschlossen |

Das Symbol ist das bei der [Einrichtung](setup.md#ort-hinzufugen) für den Ort gewählte, z. B. ein Croissant für die Bäckerei. Ohne eigenes Symbol zeigen Ladensymbole zusätzlich den Status.

### Badge

Das Badge zeigt den Ort mit seinem Betriebsstatus über der nächsten Änderung, z. B. „Bäckerei geöffnet“ über „Schließt heute um 18:00“. Ein Tippen öffnet den Betriebsstatus mit den Öffnungszeiten.

```yaml
--8<-- "examples/badges.yaml:badge"
```

![Badges der Integration](assets/screenshots/badges-light.png#only-light){ width="480" }
![Badges der Integration](assets/screenshots/badges-dark.png#only-dark){ width="480" }

| Option | Beschreibung |
| --- | --- |
| `entity` | Betriebsstatus des Orts, z. B. `binary_sensor.bakery_operating_status`. Erforderlich. |
| `variant` (Feld *Text kurz*) | `time` (Standard): „Schließt heute um 18:00“; `duration`: „Schließt in 8 Stunden“. |
| `tap_action` | Optional, wie bei jedem Badge. Standard: Details des Betriebsstatus. |

![Visueller Editor des Badges](assets/screenshots/badge-editor-light.png#only-light)
![Visueller Editor des Badges](assets/screenshots/badge-editor-dark.png#only-dark)

### Übersichtskarte

Die Karte listet Orte mit Ampel, Betriebsstatus und nächster Änderung. Ohne Auswahl zeigt sie alle Orte, neue erscheinen automatisch. Ein Tippen auf einen Ort öffnet seinen Betriebsstatus.

```yaml
--8<-- "examples/dashboard.yaml:card"
```

![Übersichtskarte der Integration](assets/screenshots/example-8-light.png#only-light){ width="480" }
![Übersichtskarte der Integration](assets/screenshots/example-8-dark.png#only-dark){ width="480" }

Nur einige Orte, mit der Uhrzeit der nächsten Änderung:

```yaml
--8<-- "examples/dashboard.yaml:card-filtered"
```

![Übersichtskarte mit zwei Orten](assets/screenshots/example-9-light.png#only-light){ width="480" }
![Übersichtskarte mit zwei Orten](assets/screenshots/example-9-dark.png#only-dark){ width="480" }

| Option | Beschreibung |
| --- | --- |
| `title` | Optionaler Titel der Karte. |
| `entities` | Betriebsstatus-Entitäten der anzuzeigenden Orte, in dieser Reihenfolge. Leer oder fehlend: alle Orte, nach Namen sortiert. |
| `variant` (Feld *Text kurz*) | `duration` (Standard): „Schließt in 8 Stunden“; `time`: „Schließt heute um 18:00“. |

## Zum Anzeigen

Die vier Text-Sensoren enthalten fertige Sätze in der Sprache von Home Assistant, Karten brauchen also keine Templates. Alle Varianten zu verschiedenen Zeitpunkten zeigt die [Übersicht der Texte](entities.md#alle-texte-auf-einen-blick).

| Sensor | Beispiel |
| --- | --- |
| `sensor.<ort>_text_short_with_time` | Schließt heute um 18:00 |
| `sensor.<ort>_text_short_with_duration` | Schließt in 8 Stunden |
| `sensor.<ort>_text_long_with_time` | Geöffnet. Schließt heute um 18:00. |
| `sensor.<ort>_text_long_with_duration` | Geöffnet. Schließt in 8 Stunden. |

### Überblick über mehrere Orte

Eine Markdown-Karte listet beliebig viele Orte mit der nächsten Änderung und einem farbigen Punkt: 🟢 geöffnet, 🟠 schließt bald, 🟡 öffnet bald, 🔴 geschlossen. Die Namen kommen von den Geräten, daher funktioniert sie in jeder Sprache.

```yaml
--8<-- "examples/dashboard.yaml:overview"
```

![Überblick über drei Orte](assets/screenshots/example-1-light.png#only-light){ width="480" }
![Überblick über drei Orte](assets/screenshots/example-1-dark.png#only-dark){ width="480" }

### Ein Ort im Detail

Den Zeitstempel `sensor.<ort>_next_change` zeigt Home Assistant selbst relativ an; die Text-Sensoren ergänzen die Formulierung mit Uhrzeit und mit Dauer.

```yaml
--8<-- "examples/dashboard.yaml:entities"
```

![Entitätenkarte eines Orts](assets/screenshots/example-2-light.png#only-light){ width="480" }
![Entitätenkarte eines Orts](assets/screenshots/example-2-dark.png#only-dark){ width="480" }

### Überschrift mit Badges

Eine Überschrift-Karte zeigt Betriebsstatus und nächste Änderung als kleine Badges, z. B. über weiteren Karten desselben Orts.

```yaml
--8<-- "examples/dashboard.yaml:heading"
```

![Überschrift mit Badges](assets/screenshots/example-3-light.png#only-light){ width="480" }
![Überschrift mit Badges](assets/screenshots/example-3-dark.png#only-dark){ width="480" }

### Ganzer Satz

```yaml
--8<-- "examples/dashboard.yaml:status-text"
```

![Status als ganzer Satz](assets/screenshots/example-4-light.png#only-light){ width="480" }
![Status als ganzer Satz](assets/screenshots/example-4-dark.png#only-dark){ width="480" }

### Standard-Badge mit den Text-Attributen

Der Betriebsstatus enthält die vier Texte auch als Attribute. Das normale Entitäts-Badge von Home Assistant kann sie neben dem Zustand zeigen: unter *Zustandsinhalt* „Zustand“ und z. B. „Text kurz mit Uhrzeit“ wählen. Das vierte Badge im [Screenshot oben](#badge) ist genau dieses.

```yaml
--8<-- "examples/badges.yaml:entity-badge"
```

Home Assistant färbt dieses Badge nur, solange der Ort geöffnet ist. Für die Ampelfarben das [Badge der Integration](#badge) verwenden.

## Zum Reagieren

Die Binärsensoren schalten genau im Moment einer Änderung und sind damit die richtige Wahl für Auslöser, Bedingungen und bedingte Karten:

| Sensor | An, solange |
| --- | --- |
| `binary_sensor.<ort>_operating_status` | geöffnet |
| `binary_sensor.<ort>_closing_soon` | der Ort innerhalb der Vorlaufzeit schließt |
| `binary_sensor.<ort>_opening_soon` | der Ort innerhalb der Vorlaufzeit öffnet |

Die Vorlaufzeit stellst du pro Ort mit *Vorlaufzeit für „bald“* ein (Standard 30 Minuten).

### Hinweis, solange ein Ort bald schließt

Eine bedingte Karte, die nur in der Vorlaufzeit vor dem Schließen erscheint.

```yaml
--8<-- "examples/dashboard.yaml:closing-soon"
```

![Hinweis, dass die Apotheke bald schließt](assets/screenshots/example-5-light.png#only-light){ width="480" }
![Hinweis, dass die Apotheke bald schließt](assets/screenshots/example-5-dark.png#only-dark){ width="480" }

### Nur geöffnete Orte

Eine Entitätsfilter-Karte listet die Orte, die gerade geöffnet haben.

```yaml
--8<-- "examples/dashboard.yaml:open-now"
```

![Orte, die gerade geöffnet haben](assets/screenshots/example-6-light.png#only-light){ width="480" }
![Orte, die gerade geöffnet haben](assets/screenshots/example-6-dark.png#only-dark){ width="480" }

### Benachrichtigung vor dem Schließen

Ersetze `notify.notify` durch die Benachrichtigungsaktion deines Handys, z. B. `notify.mobile_app_<handy>`.

```yaml
--8<-- "examples/automations.yaml:closing-soon"
```

### Benachrichtigung, wenn ein Ort öffnet

```yaml
--8<-- "examples/automations.yaml:opened"
```

### Warnung beim Verlassen des Hauses

Eine Bedingung auf den Betriebsstatus: nur warnen, wenn die Apotheke geschlossen ist, während du gehst.

```yaml
--8<-- "examples/automations.yaml:leaving"
```

## Zum Rechnen

`sensor.<ort>_next_change` ist ein Zeitstempel. Templates können damit rechnen und ihn beliebig formatieren.

### Eigenes Format

```yaml
--8<-- "examples/dashboard.yaml:compute"
```

![Eigenes Format, berechnet aus dem Zeitstempel](assets/screenshots/example-7-light.png#only-light){ width="480" }
![Eigenes Format, berechnet aus dem Zeitstempel](assets/screenshots/example-7-dark.png#only-dark){ width="480" }

### Erinnerung an Tagen, an denen ein Ort öffnet

Die Template-Bedingung prüft, ob die nächste Änderung eine Öffnung im Laufe des heutigen Tages ist.

```yaml
--8<-- "examples/automations.yaml:opens-today"
```

### Templates

```jinja
{# Minuten bis zur nächsten Änderung #}
{{ ((as_datetime(states('sensor.bakery_next_change')) - now()).total_seconds() / 60) | int }}

{# Uhrzeit der nächsten Änderung, z. B. 18:00 #}
{{ as_local(as_datetime(states('sensor.bakery_next_change'))).strftime('%H:%M') }}

{# Öffnet oder schließt die Bäckerei in den nächsten zwei Stunden? #}
{{ as_datetime(states('sensor.bakery_next_change')) < now() + timedelta(hours=2) }}

{# Verwendete Öffnungszeiten #}
{{ state_attr('binary_sensor.bakery_operating_status', 'opening_hours') }}
```

## Sprachausgabe

Die Text-Sensoren sind ganze Sätze und lassen sich direkt vorlesen, z. B. mit einer Text-to-Speech-Aktion. Ersetze die TTS- und Media-Player-Entitäten durch deine.

```yaml
--8<-- "examples/automations.yaml:speak"
```
