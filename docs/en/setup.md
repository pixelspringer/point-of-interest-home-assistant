# Setup

## Add a place

*Settings → Devices & services → Add integration → Point of Interest* asks for:

| Field | Description |
| --- | --- |
| **Name** | Name of the place, e.g. "Bakery" or "Recycling center". It becomes the device name and the start of the entity IDs, e.g. `binary_sensor.bakery_operating_status`. Each name can only be used once. |
| **Symbol** | Optional, e.g. `mdi:food-croissant` for a bakery or `mdi:pill` for a pharmacy. Shown for the operating status and the texts in all dashboards, also in the badge and card of the integration. Empty: shop symbols that show the status (open, closes soon, opens soon, closed). With your own symbol, only the color shows the status. |
| **Opening hours source** | Where the opening hours come from, see below. |

Depending on the chosen source and your country, a second step asks for:

| Field | Description |
| --- | --- |
| **OSM search: Search text** | Name and town of the place, e.g. "EDEKA Musterstadt". Shown for *Automatic: OpenStreetMap (OSM)*. |
| **OSM format: Opening hours** | Opening hours in the OpenStreetMap format, e.g. `Mo-Fr 08:00-12:00,14:00-18:00; Sa 09:00-13:00; PH off`. Shown for *Manual: OSM format*. |
| **Region for public holidays** | Optional state or region with additional public holidays, e.g. `BY` or `NW`. Shown if the country set in Home Assistant has regional holidays. |

![Dialog for adding a place](assets/screenshots/config-flow-light.png#only-light)
![Dialog for adding a place](assets/screenshots/config-flow-dark.png#only-dark)

Everything can be changed later, either on the device page of the place or with *Configure* on the integration page.

## Sources of the opening hours

| Source | Opening hours come from |
| --- | --- |
| **Automatic: OpenStreetMap (OSM)** | OpenStreetMap, looked up with the search text and updated weekly |
| **Manual: weekday schedule** | the times you set per day in the *Configuration* section of the device page |
| **Manual: OSM format** | the text field *OSM format: Opening hours*, also for breaks, public holidays and special days |

### Automatic: OpenStreetMap (OSM)

The opening hours are looked up on OpenStreetMap with the search text. If nothing is found, shorter variants are tried, e.g. "EDEKA Musterstadt" for "EDEKA Schneider Main Street Musterstadt". The first match with opening hours is used.

- The search runs right after setup, whenever the search text changes, and again every 7 days to pick up changed opening hours. After a failed search (e.g. no internet) it is retried after one hour.
- **OSM search: Search now** on the device page searches immediately.
- The sensor *OSM search: Result* shows the result (*Found*, *Not found*, *Error*) and, as attributes, the place that was found, the time of the search and the last error. Check the attribute `place` to make sure the right shop was found.
- The sensor *OSM search: Found opening hours* shows the opening hours found (disabled by default; enable it on the device page if needed).

!!! tip "Wrong or missing opening hours?"
    OpenStreetMap is maintained by volunteers. If the opening hours of a place are missing or outdated, you can [correct them on OpenStreetMap](https://www.openstreetmap.org/fixthemap), or enter the opening hours manually instead.

### Manual: weekday schedule

An opening and a closing time per day, set with the 14 time entities *Weekday schedule: Day 1 from* to *Weekday schedule: Day 7 until* in the *Configuration* section of the device page.

- **Weekday schedule: First day** decides which weekday *Day 1* is. With *Monday*, Day 1 is Monday and Day 7 Sunday; with *Sunday*, Day 1 is Sunday.
- A day is open as soon as its two times differ. To close a day again, set both times to the same value, e.g. 00:00.
- A closing time of 00:00 means midnight; a closing time before the opening time means the place is open past midnight, e.g. 22:00 to 02:00.
- The sensor *Weekday schedule: As OSM format* shows the schedule in the OpenStreetMap format, e.g. `Mo-Fr 08:00-18:00; Sa 09:00-13:00`. Copy it to *OSM format: Opening hours* and switch to *Manual: OSM format* if you want to add a lunch break or holidays later.

Public holidays are not considered by the weekday schedule. Use *Manual: OSM format* with `PH off` for that.

### Manual: OSM format

The opening hours in the text field *OSM format: Opening hours*, in the format OpenStreetMap uses. You find the field in the setup dialog, with *Configure* and in the *Configuration* section of the device page. It covers lunch breaks, public holidays, special days and seasons; see [Opening hours format](opening-hours.md). Invalid input is rejected with an error message.

## Advance notice

The number **Advance notice for "soon"** (default 30 minutes) decides when *Closing soon* and *Opening soon* switch on. With 30 minutes, *Closing soon* is on from 17:30 if the place closes at 18:00.

## Public holidays

`PH` in the opening hours stands for the public holidays of the country set in Home Assistant (*Settings → System → General*). Many countries have additional holidays in some states or regions, e.g. Epiphany in Bavaria. Choose the **Region for public holidays** during setup or later with *Configure* on the integration page; the list shows the regions of your country, e.g. `BY` for Bavaria or `NW` for North Rhine-Westphalia.

## Rename a place

Change the name with *Configure* on the integration page. The device is renamed, the entity IDs stay the same. Rename them under *Settings → Devices & services → Entities* if you want.
