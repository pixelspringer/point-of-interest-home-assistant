# Privacy

Point of Interest calculates the status of every place locally in Home Assistant. Public holidays come from the [holidays](https://pypi.org/project/holidays/) library, which works offline.

## OpenStreetMap

Only places with the source **Automatic: OpenStreetMap (OSM)** contact an external service: the public [Nominatim](https://nominatim.org/) search of the OpenStreetMap Foundation.

**What is sent:** the search text (e.g. "EDEKA Musterstadt"), the language of Home Assistant and a user agent with the name and version of the integration. Like every internet request, it reveals your public IP address to the service. No coordinates, entities or other data of your Home Assistant are sent. The [privacy policy of the OpenStreetMap Foundation](https://osmfoundation.org/wiki/Privacy_Policy) applies.

**When:** after setup and after a change of the search text, when *OSM search: Search now* is pressed, every 7 days and one hour after a failed search. All places share one rate limit of one request per second, as the [Nominatim usage policy](https://operations.osmfoundation.org/policies/nominatim/) requires. A single search can need several requests if shorter variants of the search text are tried.

Places with *Manual: weekday schedule* or *Manual: OSM format* never contact any service.

## Diagnostics and logs

- **Diagnostics** (*⋮ → Download diagnostics* on the device page) redact the name, the search text and the place found, because they can reveal a doctor or another personal place. The opening hours, the source, the holiday region and the calculated status stay visible for troubleshooting.
- **Debug logs** contain search texts and the opening hours found. Review them before sharing them publicly.
