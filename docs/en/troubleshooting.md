# Troubleshooting

## First steps

1. **Check the opening hours that are used:** the attribute `opening_hours` of `binary_sensor.<place>_operating_status` shows the expression the status is calculated from, `source` where it comes from.
2. **For OpenStreetMap:** check the sensor *OSM search: Result* and its attributes `place` (the place that was found), `queried_at` and `error`.
3. **Enable debug logging**, either with *Enable debug logging* on the integration page (disabling it downloads the log) or in `configuration.yaml`:

    ```yaml
    logger:
      logs:
        custom_components.point_of_interest: debug
    ```

4. **Download diagnostics** from the three-dot menu of the device and attach it to a [bug report](https://github.com/pixelspringer/point-of-interest-home-assistant/issues/new?template=bug_report.yml).

## Common problems

**The status is wrong on a public holiday.**
Check that the country is set in *Settings → System → General*, and choose the region for public holidays with *Configure* on the integration page if your state has additional holidays. Only rules with `PH` consider holidays; the weekday schedule ignores them.

**"Not found" for OpenStreetMap.**
The place has no opening hours on OpenStreetMap, or the search text does not match its name. Try the name as it appears on [openstreetmap.org](https://www.openstreetmap.org/) together with the town, e.g. "Stadtapotheke Musterstadt". Missing opening hours can be added on OpenStreetMap by anyone.

**The wrong place was found.**
The attribute `place` of *OSM search: Result* shows which place was used. Make the search text more specific, e.g. add the street, or switch to *Manual: OSM format*.

**"Error" for OpenStreetMap or "Searching OpenStreetMap failed".**
Nominatim was not reachable or refused the request, e.g. because of missing internet access or too many requests. The last opening hours found are kept, the search is retried after one hour. The attribute `error` shows the reason.

**"The opening hours cannot be read."**
The text contains no rule with a time span, `24/7`, `off`, `closed` or `open`. See [Opening hours format](opening-hours.md).

**A rule is ignored.**
Rules with school holidays, week numbers, years or sunrise and sunset never match, see [not supported](opening-hours.md#not-supported). Also check the order: a later rule replaces the hours of an earlier one.

**The weekday schedule shows the wrong days.**
Check *Weekday schedule: First day*: Day 1 is the weekday selected there.

**A day of the weekday schedule cannot be closed again.**
Set its opening and closing time to the same value, e.g. 00:00.

**"No opening in the next 14 days".**
The place has opening hours, but none within the next 14 days, e.g. a seasonal facility in winter.
