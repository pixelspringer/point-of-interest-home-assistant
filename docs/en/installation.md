# Installation and removal

## HACS

[![Open your Home Assistant instance and open this repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=pixelspringer&repository=point-of-interest-home-assistant&category=integration)

Or manually in HACS:

1. Add `https://github.com/pixelspringer/point-of-interest-home-assistant` as a custom repository of type "Integration".
2. Download "Point of Interest".
3. Restart Home Assistant.

## Manual

Copy the folder `custom_components/point_of_interest` from the [latest release](https://github.com/pixelspringer/point-of-interest-home-assistant/releases) to `config/custom_components/point_of_interest` and restart Home Assistant. Home Assistant installs the required [holidays](https://pypi.org/project/holidays/) library on the next start.

## Add a place

[![Open your Home Assistant instance and start setting up Point of Interest.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=point_of_interest)

Or go to *Settings → Devices & services → Add integration → Point of Interest*. Each place is its own entry; add the integration again for every further place. See [Setup](setup.md).

![Integration page with three places](assets/screenshots/integration-light.png#only-light)
![Integration page with three places](assets/screenshots/integration-dark.png#only-dark)

## Removal

**Remove a place:** go to *Settings → Devices & services → Point of Interest*, open the three-dot menu of the place and choose *Delete*. Its device and entities are removed.

**Remove the integration:**

1. Delete all places as described above.
2. With HACS: open Point of Interest in HACS, choose *Remove* from the three-dot menu and restart Home Assistant. Without HACS: delete `config/custom_components/point_of_interest` and restart.

What stays behind and has to be cleaned up by hand if you no longer need it:

- dashboard cards, automations and scripts that use the entities,
- the `logger` entry for `custom_components.point_of_interest`, if you added one to `configuration.yaml`,
- the recorded history of the entities, until the recorder purges it.
