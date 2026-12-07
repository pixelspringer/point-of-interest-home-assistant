# Security Policy

## Supported versions

Only the latest release of Point of Interest receives security fixes. Please update before reporting.

| Version | Supported |
| --- | --- |
| Latest release | Yes |
| Older releases | No |

Point of Interest requires Home Assistant 2026.3.0 or newer. Vulnerabilities in Home Assistant itself belong to the [Home Assistant project](https://www.home-assistant.io/security/).

## Reporting a vulnerability

Please do **not** open a public issue for security problems.

Report them privately via [GitHub Private Vulnerability Reporting](https://github.com/pixelspringer/point-of-interest-home-assistant/security/advisories/new) (*Security → Report a vulnerability*). Include:

- the affected version and Home Assistant version,
- a description of the problem and its impact,
- steps to reproduce or a proof of concept.

This is a volunteer project. You can expect an acknowledgement within a week. Once a fix is released, the advisory will be published and you will be credited unless you prefer otherwise.

## Data flow and privacy

Point of Interest calculates the status of a place locally in Home Assistant. The only external service it contacts is the public [Nominatim](https://nominatim.org/) search of OpenStreetMap, and only for places whose opening hours source is *Automatic: OpenStreetMap (OSM)*:

- The request contains the search text you entered (e.g. "EDEKA Musterstadt"), the language of Home Assistant and a user agent naming the integration and its version. No location, coordinates or other data of your Home Assistant are sent.
- A search runs when the search text changes, when the button *OSM search: Search now* is pressed, every 7 days to pick up changed opening hours and one hour after a failed search. All places share one rate limit of one request per second, as required by the [Nominatim usage policy](https://operations.osmfoundation.org/policies/nominatim/).
- Places with *Manual: weekday schedule* or *Manual: OSM format* never contact any service.

Public holidays are calculated locally with the [holidays](https://pypi.org/project/holidays/) library.

## Sharing diagnostics and logs

- **Diagnostics** (*Download diagnostics* on the device of a place) redact the name, the search text and the place found on OpenStreetMap, because they can reveal a doctor or another personal place. Opening hours, the source, the holiday region and the calculated status remain visible.
- **Debug logs** (`custom_components.point_of_interest: debug`) contain the search texts and the opening hours found. Review log excerpts before posting them publicly.
