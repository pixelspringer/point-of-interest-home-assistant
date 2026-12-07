# Point of Interest for Home Assistant

**Opening hours of shops, doctors and public facilities as entities in Home Assistant.**

Ever driven to the pharmacy, the recycling center or the supermarket only to find it closed five minutes ago? Point of Interest knows the opening hours of the places you care about and tells Home Assistant whether they are open, when they open or close next, and when that is about to happen—on a dashboard, in a notification or in any automation.

![Overview of three places](assets/screenshots/example-1-light.png#only-light){ width="480" }
![Overview of three places](assets/screenshots/example-1-dark.png#only-dark){ width="480" }

## Where do the opening hours come from?

For each place you choose one of three sources:

- **[Automatic: OpenStreetMap (OSM)](setup.md#automatic-openstreetmap-osm)** – the opening hours are looked up on [OpenStreetMap](https://www.openstreetmap.org/) with a search text such as "EDEKA Musterstadt" and updated weekly.
- **[Manual: OSM format](setup.md#manual-osm-format)** – you write the opening hours yourself in the [OpenStreetMap opening hours format](opening-hours.md), e.g. `Mo-Fr 08:00-12:00,14:00-18:00; Sa 09:00-13:00; PH off`. This also covers lunch breaks, public holidays and special days.
- **[Manual: weekday schedule](setup.md#manual-weekday-schedule)** – you set an opening and a closing time per weekday on the device page, no formula needed.

You can switch the source at any time.

## Features

- **One device per place** with its status, the next opening or closing as timestamp and as ready-made texts with time ("Closes today at 18:00") or duration ("Opens in 2 hours").
- **Badge and card for dashboards:** a badge and an overview card with traffic light colors, added like any other card, with a visual editor. See [Examples](examples.md#badge-and-card-of-the-integration).
- **Closing soon and opening soon:** binary sensors that switch on a configurable number of minutes before the next change, ready for notifications.
- **Public holidays:** `PH` rules use the public holidays of the country set in Home Assistant, optionally with those of a state or region.
- **Opening hours past midnight**, lunch breaks, dates such as `Dec 24`, month ranges and "first Sunday of the month" are supported.
- **Calculated locally:** the status is updated every 30 seconds without any internet access. OpenStreetMap is only searched when needed and again once a week.
- **Texts in six languages:** English, German, French, Spanish, Italian and Dutch.

## Requirements

- Home Assistant **2026.3** or newer.
- For *Automatic: OpenStreetMap (OSM)*: internet access to `nominatim.openstreetmap.org`. See [Privacy](privacy.md).

## Next steps

1. [Install](installation.md) the integration.
2. [Set up](setup.md) your first place.
3. Put it on a dashboard or into an automation with the [examples](examples.md).

Something does not work? See [Troubleshooting](troubleshooting.md) and [Limitations and languages](limitations.md).

!!! info "Always up to date"
    Every screenshot on this site is taken automatically from the current Home Assistant release with the examples of the repository. If an example breaks, the build fails before the site is published.

## Support and contributing

- Questions, bug reports and feature requests: [issue forms](https://github.com/pixelspringer/point-of-interest-home-assistant/issues/new/choose), see also [SUPPORT.md](https://github.com/pixelspringer/point-of-interest-home-assistant/blob/main/SUPPORT.md).
- Security vulnerabilities: [SECURITY.md](https://github.com/pixelspringer/point-of-interest-home-assistant/blob/main/SECURITY.md).
- Contributing code, documentation or translations: [CONTRIBUTING.md](https://github.com/pixelspringer/point-of-interest-home-assistant/blob/main/CONTRIBUTING.md).
- Release notes: [GitHub Releases](https://github.com/pixelspringer/point-of-interest-home-assistant/releases).
