# <img src="custom_components/point_of_interest/brand/icon.png" alt="" width="36" align="absmiddle" /> Point of Interest for Home Assistant

[![CI](https://github.com/pixelspringer/point-of-interest-home-assistant/actions/workflows/ci.yaml/badge.svg)](https://github.com/pixelspringer/point-of-interest-home-assistant/actions/workflows/ci.yaml)
[![Validate](https://github.com/pixelspringer/point-of-interest-home-assistant/actions/workflows/validate.yaml/badge.svg)](https://github.com/pixelspringer/point-of-interest-home-assistant/actions/workflows/validate.yaml)
[![Release](https://img.shields.io/github/v/release/pixelspringer/point-of-interest-home-assistant)](https://github.com/pixelspringer/point-of-interest-home-assistant/releases)
[![HACS Default](https://img.shields.io/badge/HACS-Default-41BDF5.svg)](https://hacs.xyz/)
![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2026.3%2B-41BDF5)
[![License](https://img.shields.io/github/license/pixelspringer/point-of-interest-home-assistant)](https://github.com/pixelspringer/point-of-interest-home-assistant/blob/main/LICENSE)

**Opening hours of shops, doctors and public facilities as entities in Home Assistant.**

Ever driven to the pharmacy, the recycling center or the supermarket only to find it closed five minutes ago? Point of Interest knows the opening hours of the places you care about and tells Home Assistant whether they are open, when they open or close next, and when that is about to happen—on a dashboard, in a notification or in any automation.

<img alt="Point of Interest badges on a Home Assistant dashboard" src="https://pixelspringer.com/point-of-interest-home-assistant/assets/screenshots/badges-dark.png" width="480">

**Documentation:** [English](https://pixelspringer.com/point-of-interest-home-assistant/) · [Deutsch](https://pixelspringer.com/point-of-interest-home-assistant/de/)

## Where do the opening hours come from?

For each place you choose one of three sources:

- **Automatic: OpenStreetMap (OSM)** – looked up on [OpenStreetMap](https://www.openstreetmap.org/) with a search text such as "EDEKA Musterstadt" and updated weekly.
- **Manual: OSM format** – written by you in the [OpenStreetMap opening hours format](https://pixelspringer.com/point-of-interest-home-assistant/opening-hours/), e.g. `Mo-Fr 08:00-12:00,14:00-18:00; Sa 09:00-13:00; PH off`, also for lunch breaks, public holidays and special days.
- **Manual: weekday schedule** – an opening and a closing time per weekday, set on the device page.

## Features

- **One device per place** with its status, the next opening or closing as timestamp and as ready-made texts with time ("Closes today at 18:00") or duration ("Opens in 2 hours").
- **Badge and card for dashboards:** a badge and an overview card with traffic light colors, added like any other card, with a visual editor.
- **Closing soon and opening soon:** binary sensors that switch on a configurable number of minutes before the next change.
- **Public holidays** of your country and, optionally, of your state or region (`PH`).
- **Opening hours past midnight**, lunch breaks, dates, month ranges and "first Sunday of the month".
- **Calculated locally** every 30 seconds; OpenStreetMap is only searched when needed and once a week.
- **Six languages:** English, German, French, Spanish, Italian and Dutch.

## Requirements

- Home Assistant **2026.3** or newer.
- For *Automatic: OpenStreetMap (OSM)*: internet access to `nominatim.openstreetmap.org`.

## Installation

### HACS (recommended)

Point of Interest is in the HACS default catalog. Search for "Point of Interest" in HACS, download it and restart Home Assistant.

Or open it in HACS directly:

[![Open your Home Assistant instance and open this repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=pixelspringer&repository=point-of-interest-home-assistant&category=integration)

### Manual

Copy `custom_components/point_of_interest` from the [latest release](https://github.com/pixelspringer/point-of-interest-home-assistant/releases) to `config/custom_components/point_of_interest` and restart Home Assistant.

## Quick start

1. Add a place:

   [![Open your Home Assistant instance and start setting up Point of Interest.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=point_of_interest)

   or *Settings → Devices & services → Add integration → Point of Interest*. Enter a name, choose the source (*Automatic: OpenStreetMap (OSM)*, *Manual: weekday schedule* or *Manual: OSM format*) and enter either an OpenStreetMap search text or the opening hours, e.g. `Mo-Fr 08:00-18:00; Sa 09:00-13:00; PH off`.
2. Use the entities, e.g. `binary_sensor.bakery_operating_status` (open or closed), `sensor.bakery_text_short_with_duration` ("Closes in 2 hours") or `binary_sensor.bakery_closing_soon` in a notification:

   ```yaml
   triggers:
     - trigger: state
       entity_id: binary_sensor.bakery_closing_soon
       to: "on"
   actions:
     - action: notify.notify
       data:
         message: "{{ states('sensor.bakery_text_short_with_duration') }}"
   ```

   More cards and automations are in [`examples/`](https://github.com/pixelspringer/point-of-interest-home-assistant/tree/main/examples) and in the [documentation](https://pixelspringer.com/point-of-interest-home-assistant/examples/).

## Privacy

The status is calculated locally. Only places with the source *Automatic: OpenStreetMap (OSM)* send their search text to the public Nominatim search of OpenStreetMap, at most once per second for all places. Details: [Privacy](https://pixelspringer.com/point-of-interest-home-assistant/privacy/).

## Documentation

| Page | Content |
| --- | --- |
| [Installation and removal](https://pixelspringer.com/point-of-interest-home-assistant/installation/) | HACS, manual, removing the integration |
| [Setup](https://pixelspringer.com/point-of-interest-home-assistant/setup/) | sources, weekday schedule, advance notice, public holidays |
| [Opening hours format](https://pixelspringer.com/point-of-interest-home-assistant/opening-hours/) | rules, times, days, examples |
| [Entities](https://pixelspringer.com/point-of-interest-home-assistant/entities/) | entity IDs, states, attributes |
| [Examples](https://pixelspringer.com/point-of-interest-home-assistant/examples/) | dashboard cards, notifications, templates |
| [Privacy](https://pixelspringer.com/point-of-interest-home-assistant/privacy/) | OpenStreetMap requests, diagnostics |
| [Troubleshooting](https://pixelspringer.com/point-of-interest-home-assistant/troubleshooting/) | debug log, diagnostics, common problems |
| [Limitations and languages](https://pixelspringer.com/point-of-interest-home-assistant/limitations/) | known limitations, supported languages |

## Support and contributing

- Questions and bug reports: [SUPPORT.md](https://github.com/pixelspringer/point-of-interest-home-assistant/blob/main/SUPPORT.md) and the [issue forms](https://github.com/pixelspringer/point-of-interest-home-assistant/issues/new/choose).
- Security vulnerabilities: [SECURITY.md](https://github.com/pixelspringer/point-of-interest-home-assistant/blob/main/SECURITY.md).
- Code, documentation and translations: [CONTRIBUTING.md](https://github.com/pixelspringer/point-of-interest-home-assistant/blob/main/CONTRIBUTING.md). Everyone taking part agrees to the [Code of Conduct](https://github.com/pixelspringer/point-of-interest-home-assistant/blob/main/CODE_OF_CONDUCT.md).
- Release notes: [GitHub Releases](https://github.com/pixelspringer/point-of-interest-home-assistant/releases).

Opening hours found on OpenStreetMap are © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under the Open Database License.

## License

[MIT](https://github.com/pixelspringer/point-of-interest-home-assistant/blob/main/LICENSE)
