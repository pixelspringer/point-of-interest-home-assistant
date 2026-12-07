# Examples

Point of Interest offers its information for three purposes: **to display** with ready-made texts, **to react** with binary sensors and **to compute** with a timestamp. This page shows examples for each of them, see [Entities](entities.md) for all entities.

All examples are in [`examples/`](https://github.com/pixelspringer/point-of-interest-home-assistant/tree/main/examples) of the repository and are checked in a real Home Assistant for every release; the screenshots come from there. They use three places with the English entity IDs `bakery`, `pharmacy` and `recycling_center`; replace them with yours.

## Badge and card of the integration

Point of Interest brings its own badge and card for dashboards. Both are built from the elements of Home Assistant, so they look like the rest of your dashboard in light and dark mode. Add them like any other badge or card: in edit mode choose *Add badge* or *Add card* and search for "Point of Interest". Both have a visual editor, no YAML needed.

Both color the places like a traffic light:

| Color | Meaning |
| --- | --- |
| Green | open |
| Orange | open, closes soon |
| Yellow | closed, opens soon |
| Red | closed |

The symbol is the one chosen for the place in the [setup](setup.md#add-a-place), e.g. a croissant for the bakery. Without one, shop symbols show the status as well.

### Badge

The badge shows the place and its operating status above the next change, e.g. "Bakery open" above "Closes today at 18:00". A tap opens the operating status with the opening hours.

```yaml
--8<-- "examples/badges.yaml:badge"
```

![Badges of the integration](assets/screenshots/badges-light.png#only-light){ width="480" }
![Badges of the integration](assets/screenshots/badges-dark.png#only-dark){ width="480" }

| Option | Description |
| --- | --- |
| `entity` | Operating status of the place, e.g. `binary_sensor.bakery_operating_status`. Required. |
| `variant` (field *Text short*) | `time` (default): "Closes today at 18:00"; `duration`: "Closes in 8 hours". |
| `tap_action` | Optional, as for every badge. Default: details of the operating status. |

![Visual editor of the badge](assets/screenshots/badge-editor-light.png#only-light)
![Visual editor of the badge](assets/screenshots/badge-editor-dark.png#only-dark)

### Overview card

The card lists places with traffic light, operating status and next change. Without a selection it shows all places, new ones appear automatically. A tap on a place opens its operating status.

```yaml
--8<-- "examples/dashboard.yaml:card"
```

![Overview card of the integration](assets/screenshots/example-8-light.png#only-light){ width="480" }
![Overview card of the integration](assets/screenshots/example-8-dark.png#only-dark){ width="480" }

Only some places, with the time of the next change:

```yaml
--8<-- "examples/dashboard.yaml:card-filtered"
```

![Overview card with two places](assets/screenshots/example-9-light.png#only-light){ width="480" }
![Overview card with two places](assets/screenshots/example-9-dark.png#only-dark){ width="480" }

| Option | Description |
| --- | --- |
| `title` | Optional title of the card. |
| `entities` | Operating status entities of the places to show, in this order. Empty or missing: all places, sorted by name. |
| `variant` (field *Text short*) | `duration` (default): "Closes in 8 hours"; `time`: "Closes today at 18:00". |

## To display

The four text sensors contain finished sentences in the language of Home Assistant, so cards need no templates. All variants at different times are in the [overview of the texts](entities.md#all-texts-at-a-glance).

| Sensor | Example |
| --- | --- |
| `sensor.<place>_text_short_with_time` | Closes today at 18:00 |
| `sensor.<place>_text_short_with_duration` | Closes in 8 hours |
| `sensor.<place>_text_long_with_time` | Open. Closes today at 18:00. |
| `sensor.<place>_text_long_with_duration` | Open. Closes in 8 hours. |

### Overview of several places

A Markdown card lists any number of places with the next change and a colored dot: 🟢 open, 🟠 closes soon, 🟡 opens soon, 🔴 closed. It takes the names from the devices, so it works in every language.

```yaml
--8<-- "examples/dashboard.yaml:overview"
```

![Overview of three places](assets/screenshots/example-1-light.png#only-light){ width="480" }
![Overview of three places](assets/screenshots/example-1-dark.png#only-dark){ width="480" }

### One place in detail

The timestamp `sensor.<place>_next_change` is shown relative by Home Assistant itself; the text sensors add the wording with time and with duration.

```yaml
--8<-- "examples/dashboard.yaml:entities"
```

![Entities card of a place](assets/screenshots/example-2-light.png#only-light){ width="480" }
![Entities card of a place](assets/screenshots/example-2-dark.png#only-dark){ width="480" }

### Heading with badges

A heading card shows the status and the next change as small badges, e.g. above other cards of the same place.

```yaml
--8<-- "examples/dashboard.yaml:heading"
```

![Heading with badges](assets/screenshots/example-3-light.png#only-light){ width="480" }
![Heading with badges](assets/screenshots/example-3-dark.png#only-dark){ width="480" }

### Full sentence

```yaml
--8<-- "examples/dashboard.yaml:status-text"
```

![Status as a full sentence](assets/screenshots/example-4-light.png#only-light){ width="480" }
![Status as a full sentence](assets/screenshots/example-4-dark.png#only-dark){ width="480" }

### Standard badge with the text attributes

The operating status also carries the four texts as attributes. The standard entity badge of Home Assistant can show them next to the state: choose *State* and e.g. *Text short with time* under *State content*. The fourth badge in the [screenshot above](#badge) is this one.

```yaml
--8<-- "examples/badges.yaml:entity-badge"
```

Home Assistant only colors this badge while the place is open. For the traffic light colors use the [badge of the integration](#badge).

## To react

The binary sensors switch at the exact moment of a change, which makes them the right choice for triggers, conditions and conditional cards:

| Sensor | On while |
| --- | --- |
| `binary_sensor.<place>_operating_status` | open |
| `binary_sensor.<place>_closing_soon` | the place closes within the advance notice |
| `binary_sensor.<place>_opening_soon` | the place opens within the advance notice |

The advance notice is set per place with *Advance notice for "soon"* (default 30 minutes).

### Hint while a place closes soon

A conditional card that only appears during the advance notice before closing.

```yaml
--8<-- "examples/dashboard.yaml:closing-soon"
```

![Hint that the pharmacy closes soon](assets/screenshots/example-5-light.png#only-light){ width="480" }
![Hint that the pharmacy closes soon](assets/screenshots/example-5-dark.png#only-dark){ width="480" }

### Only the places that are open

An entity filter card lists the places that are open right now.

```yaml
--8<-- "examples/dashboard.yaml:open-now"
```

![Places that are open now](assets/screenshots/example-6-light.png#only-light){ width="480" }
![Places that are open now](assets/screenshots/example-6-dark.png#only-dark){ width="480" }

### Notification before closing

Replace `notify.notify` with the notification action of your phone, e.g. `notify.mobile_app_<phone>`.

```yaml
--8<-- "examples/automations.yaml:closing-soon"
```

### Notification when a place opens

```yaml
--8<-- "examples/automations.yaml:opened"
```

### Warning when leaving home

A condition on the operating status: only warn if the pharmacy is closed when you leave.

```yaml
--8<-- "examples/automations.yaml:leaving"
```

## To compute

`sensor.<place>_next_change` is a timestamp. Templates can calculate with it and format it as they like.

### Own format

```yaml
--8<-- "examples/dashboard.yaml:compute"
```

![Own format calculated from the timestamp](assets/screenshots/example-7-light.png#only-light){ width="480" }
![Own format calculated from the timestamp](assets/screenshots/example-7-dark.png#only-dark){ width="480" }

### Reminder on days a place opens

The template condition checks whether the next change is an opening later today.

```yaml
--8<-- "examples/automations.yaml:opens-today"
```

### Templates

```jinja
{# Minutes until the next change #}
{{ ((as_datetime(states('sensor.bakery_next_change')) - now()).total_seconds() / 60) | int }}

{# Time of the next change, e.g. 18:00 #}
{{ as_local(as_datetime(states('sensor.bakery_next_change'))).strftime('%H:%M') }}

{# Does the bakery open or close within the next two hours? #}
{{ as_datetime(states('sensor.bakery_next_change')) < now() + timedelta(hours=2) }}

{# Opening hours that are used #}
{{ state_attr('binary_sensor.bakery_operating_status', 'opening_hours') }}
```

## Voice output

The text sensors are complete sentences and can be spoken directly, e.g. with a text-to-speech action. Replace the TTS and media player entities with yours.

```yaml
--8<-- "examples/automations.yaml:speak"
```
