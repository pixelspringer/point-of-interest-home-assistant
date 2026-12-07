# Entities

Each place is a device with the entities below. Its entity IDs start with the name of the place at setup and follow the language of Home Assistant: with English, the opening status of a bakery is `binary_sensor.bakery_operating_status`; with German, it is `binary_sensor.backerei_betriebsstatus`. The examples use the English IDs.

![Device page of a place](assets/screenshots/device-light.png#only-light)
![Device page of a place](assets/screenshots/device-dark.png#only-dark)

## Sensors

The sensors offer the same information for three purposes, see [Examples](examples.md) for each of them.

### To react: binary sensors

For automations, conditions and conditional cards.

| Entity | State | Description |
| --- | --- | --- |
| `binary_sensor.<place>_operating_status` | Open / Closed | `on` while open. Attributes: `opening_hours` (the expression used), `source`, `next_change` and the four [texts](#to-display-texts) `text_short_with_time`, `text_short_with_duration`, `text_long_with_time`, `text_long_with_duration`. |
| `binary_sensor.<place>_closing_soon` | On / Off | `on` from the advance notice before closing until closing. |
| `binary_sensor.<place>_opening_soon` | On / Off | `on` from the advance notice before opening until opening. |

### To compute: timestamp

| Entity | State | Description |
| --- | --- | --- |
| `sensor.<place>_next_change` | Timestamp, shown as "In 45 minutes" | Time of the next opening or closing. Use it in templates for your own formats, or let Home Assistant show it relative or as date and time. Unknown if there is no change in the next 14 days or the place is open around the clock. |

### To display: texts

Ready-made texts for cards, badges, notifications and voice output. Short texts only name the next change, long texts start with the current operating status ("Open." or "Closed."). Texts *with time* give the time of the change, texts *with duration* the time until it.

| Entity | Name | Example |
| --- | --- | --- |
| `sensor.<place>_text_short_with_time` | Text short with time | Closes today at 18:00 |
| `sensor.<place>_text_short_with_duration` | Text short with duration | Closes in 8 hours |
| `sensor.<place>_text_long_with_time` | Text long with time | Open. Closes today at 18:00. |
| `sensor.<place>_text_long_with_duration` | Text long with duration | Open. Closes in 8 hours. |

Texts with time name the day: "today", "tomorrow", the weekday up to six days ahead and the date after that. While *Opening soon* or *Closing soon* is on, the texts say "soon" instead, without a day: "Closes soon at 18:00" and "Closes soon, in 20 minutes".

#### All texts at a glance

What the four texts show at different times. The tests of the integration check every row of this table.

<!-- text-examples-start -->
| Opening hours | Advance notice | Time | Text short with time | Text short with duration | Text long with time | Text long with duration |
| --- | --- | --- | --- | --- | --- | --- |
| `Mo-Fr 08:00-18:00; Sa 09:00-13:00` | 30 min | Mon 07:00 | Opens today at 08:00 | Opens in 1 hour | Closed. Opens today at 08:00. | Closed. Opens in 1 hour. |
| `Mo-Fr 08:00-18:00; Sa 09:00-13:00` | 30 min | Mon 07:45 | Opens soon at 08:00 | Opens soon, in 15 minutes | Closed. Opens soon at 08:00. | Closed. Opens soon, in 15 minutes. |
| `Mo-Fr 08:00-18:00; Sa 09:00-13:00` | 30 min | Mon 10:00 | Closes today at 18:00 | Closes in 8 hours | Open. Closes today at 18:00. | Open. Closes in 8 hours. |
| `Mo-Fr 08:00-18:00; Sa 09:00-13:00` | 30 min | Mon 17:40 | Closes soon at 18:00 | Closes soon, in 20 minutes | Open. Closes soon at 18:00. | Open. Closes soon, in 20 minutes. |
| `Mo-Fr 08:00-18:00; Sa 09:00-13:00` | 30 min | Mon 18:30 | Opens tomorrow at 08:00 | Opens in 14 hours | Closed. Opens tomorrow at 08:00. | Closed. Opens in 14 hours. |
| `Mo-Fr 08:00-18:00; Sa 09:00-13:00` | 30 min | Sat 14:00 | Opens on Monday at 08:00 | Opens in 2 days | Closed. Opens on Monday at 08:00. | Closed. Opens in 2 days. |
| `Mo-Fr 08:00-18:00; Sa 09:00-13:00` | 780 min | Mon 19:00 | Opens soon at 08:00 | Opens soon, in 13 hours | Closed. Opens soon at 08:00. | Closed. Opens soon, in 13 hours. |
| `Mo-Fr 08:00-18:00; Sa 09:00-13:00; Dec 24-Jan 01 off` | 30 min | Wed 12/23 19:00 | Opens on 01/02 at 09:00 | Opens in 10 days | Closed. Opens on 01/02 at 09:00. | Closed. Opens in 10 days. |
| `Mo-Fr 08:00-18:00; Sa 09:00-13:00; Dec 24-Jan 10 off` | 30 min | Wed 12/23 19:00 | No opening in the next 14 days | No opening in the next 14 days | Closed. No opening in the next 14 days. | Closed. No opening in the next 14 days. |
| `Mo-Su 18:00-00:30` | 60 min | Mon 23:45 | Closes soon at 00:30 | Closes soon, in 45 minutes | Open. Closes soon at 00:30. | Open. Closes soon, in 45 minutes. |
| `24/7` | 30 min | any | Open 24/7 | Open 24/7 | Open. Around the clock. | Open. Around the clock. |
| *(empty)* | 30 min | any | No opening hours | No opening hours | Closed. No opening hours. | Closed. No opening hours. |
<!-- text-examples-end -->

The texts follow the language of Home Assistant: English, German, French, Spanish, Italian or Dutch. Other languages get English texts.

## Configuration

| Entity | Name | Description |
| --- | --- | --- |
| `select.<place>_opening_hours_source` | Opening hours source | *Automatic: OpenStreetMap (OSM)*, *Manual: weekday schedule* or *Manual: OSM format*, see [Setup](setup.md#sources-of-the-opening-hours). |
| `number.<place>_advance_notice_for_soon` | Advance notice for "soon" | Minutes before a change in which *Closing soon* and *Opening soon* are on, 0 to 1440 (default 30). |
| `text.<place>_osm_search_search_text` | OSM search: Search text | Search text for *Automatic: OpenStreetMap (OSM)*. A changed text is searched right away. |
| `button.<place>_osm_search_search_now` | OSM search: Search now | Searches OpenStreetMap immediately. Shows an error message if the search fails. |
| `text.<place>_osm_format_opening_hours` | OSM format: Opening hours | Opening hours for *Manual: OSM format*, see [Opening hours format](opening-hours.md). |
| `select.<place>_weekday_schedule_first_day` | Weekday schedule: First day | Weekday that is *Day 1* of the weekday schedule. |
| `time.<place>_weekday_schedule_day_1_from` … `_day_7_until` | Weekday schedule: Day 1 from … Day 7 until | Opening and closing time of each day for *Manual: weekday schedule*. |

## Diagnostic

| Entity | Name | Description |
| --- | --- | --- |
| `sensor.<place>_osm_search_result` | OSM search: Result | Result of the last search: not searched yet, no search text, found, not found or error. Attributes: `place`, `queried_at`, `error`. |
| `sensor.<place>_osm_search_found_opening_hours` | OSM search: Found opening hours | Opening hours found on OpenStreetMap. Disabled by default (can be enabled on the device page). Longer texts are shortened to 255 characters, the attribute `full_text` has all of it. |
| `sensor.<place>_weekday_schedule_as_osm_format` | Weekday schedule: As OSM format | The weekday schedule in the OpenStreetMap format, e.g. `Mo-Fr 08:00-18:00`. |

## Updates

The status is calculated locally every 30 seconds and right after every change of the configuration.
