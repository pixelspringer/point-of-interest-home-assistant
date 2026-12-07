# Limitations and languages

## Limitations

- **Opening hours format:** school holidays, week numbers, years, easter, sun times and open ends are not supported, see [Opening hours format](opening-hours.md#not-supported).
- **Lookahead:** the next opening or closing is searched within 14 days.
- **OpenStreetMap:** only the public Nominatim service is used, with at most one request per second for all places. The first match with opening hours is taken; there is no selection among several matches.
- **Weekday schedule:** one time span per day, no public holidays. Use *Manual: OSM format* for lunch breaks and holidays.
- **Public holidays:** those of the country set in Home Assistant and optionally one region. Holidays of another country cannot be chosen per place.
- **Time zone:** all places use the time zone of Home Assistant.
- **States:** limited to 255 characters by Home Assistant; longer opening hours are in the attribute `full_text`.
- **Device class `opening`:** `binary_sensor.<place>_operating_status` uses the `opening` device class so Home Assistant shows *Open* / *Closed*. As a result, Home Assistant area summaries or Assist queries for open doors or openings may include open places if they are assigned to an area.

## Languages

The user interface (setup, options, entity names) is available in English, German, French, Spanish, Italian and Dutch. The status texts are available in the same languages; other system languages get English texts.

Translations are welcome, see [CONTRIBUTING.md](https://github.com/pixelspringer/point-of-interest-home-assistant/blob/main/CONTRIBUTING.md#translations).
