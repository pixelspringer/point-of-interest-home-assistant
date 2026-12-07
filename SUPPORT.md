# Support

## Documentation first

Most questions are answered in the [documentation](https://pixelspringer.com/point-of-interest-home-assistant/) ([Deutsch](https://pixelspringer.com/point-of-interest-home-assistant/de/)): installation, setup, the opening hours format, entities and examples. Start with [Troubleshooting](https://pixelspringer.com/point-of-interest-home-assistant/troubleshooting/) if something does not work, and check the [known limitations](https://pixelspringer.com/point-of-interest-home-assistant/limitations/) before requesting a feature.

## Where to ask

| Topic | Where |
| --- | --- |
| Question about using Point of Interest | [Issue: Question](https://github.com/pixelspringer/point-of-interest-home-assistant/issues/new?template=question.yml) |
| Something does not work as documented | [Issue: Bug report](https://github.com/pixelspringer/point-of-interest-home-assistant/issues/new?template=bug_report.yml) |
| Idea or new feature | [Issue: Feature request](https://github.com/pixelspringer/point-of-interest-home-assistant/issues/new?template=feature_request.yml) |
| Wrong or missing opening hours on OpenStreetMap | Correct them on [OpenStreetMap](https://www.openstreetmap.org/fixthemap), they are maintained there |
| Security vulnerability | Privately, see [SECURITY.md](SECURITY.md) |
| Home Assistant in general | [Home Assistant Community](https://community.home-assistant.io/) |

Please search [existing issues](https://github.com/pixelspringer/point-of-interest-home-assistant/issues?q=is%3Aissue) first and write in English so others can find the answer, too.

## What to include in a bug report

1. **Versions:** Home Assistant (*Settings → About*) and Point of Interest (*HACS* or `manifest.json`). Please update to the latest release first.
2. **Opening hours:** the `opening_hours` attribute of the *Operating status* entity and the date and time at which the status was wrong.
3. **Diagnostics:** *Settings → Devices & services → Point of Interest*, open the device of the place, then *⋮ → Download diagnostics*. Name and search text are redacted (see [SECURITY.md](SECURITY.md#sharing-diagnostics-and-logs)).
4. **Debug log** for problems with OpenStreetMap: enable debug logging, press *OSM search: Search now* and attach the relevant lines:

   ```yaml
   logger:
     logs:
       custom_components.point_of_interest: debug
   ```

5. **Steps to reproduce** and what you expected instead.

This is a volunteer project; responses may take a few days.
