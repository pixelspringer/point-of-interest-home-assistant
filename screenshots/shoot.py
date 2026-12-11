"""End-to-end check and screenshots of Point of Interest in a real Home Assistant.

    python screenshots/shoot.py prepare --language en --config /tmp/ha
    (start Home Assistant with /tmp/ha as config directory)
    python screenshots/shoot.py run --language en --out docs/en/assets/screenshots

"prepare" writes a config directory with the integration and the example
automations, in a time zone in which it is about 10 am. "run" completes the
onboarding, sets up three places like a user would (manual OSM format and
manual weekday schedule, no OpenStreetMap lookup), checks their status, loads every
example from examples/, fails if one of them is broken and takes the
screenshots.
"""

from __future__ import annotations

import argparse
import asyncio
from datetime import UTC, datetime
import json
from pathlib import Path
import re
import shutil
import sys
import time
from typing import Any

import aiohttp
from playwright.async_api import (
    Browser,
    Page,
    TimeoutError as PlaywrightTimeoutError,
    async_playwright,
)
import yaml

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = "point_of_interest"
DASHBOARD = "point-of-interest-examples"
USER = {"name": "Demo", "username": "demo", "password": "demo-password-1"}
THEMES = ("light", "dark")
LOCAL_HOUR = 10

# Text of an element including all shadow roots below it
DEEP_TEXT = """(element) => {
  const text = (node) => {
    if (node.nodeType === Node.TEXT_NODE) return node.textContent;
    const children = [...(node.shadowRoot ? node.shadowRoot.childNodes : []), ...node.childNodes];
    return children.map(text).join("");
  };
  return text(element);
}"""
# Whether an element draws a symbol somewhere inside its shadow roots
DEEP_HAS_ICON = """(element) => {
  const drawn = (node) =>
    (node.tagName === "path" && (node.getAttribute("d") || "").length > 0) ||
    [...(node.shadowRoot ? node.shadowRoot.children : []), ...node.children].some(drawn);
  return drawn(element);
}"""

# Per language: Home Assistant settings and the names of the places. The
# entity IDs keep the English names in every language, so the examples work
# unchanged.
LANGUAGES: dict[str, dict[str, Any]] = {
    "en": {
        "locale": "en-US",
        "core": {"name": "Home", "country": "US", "currency": "USD"},
        "places": {
            "bakery": "Bakery",
            "pharmacy": "Pharmacy",
            "recycling_center": "Recycling center",
        },
        "search": "Bakery Musterstadt",
    },
    "de": {
        "locale": "de-DE",
        "core": {"name": "Zuhause", "country": "DE", "currency": "EUR"},
        "places": {
            "bakery": "Bäckerei",
            "pharmacy": "Apotheke",
            "recycling_center": "Wertstoffhof",
        },
        "search": "Bäckerei Musterstadt",
    },
}

# Setup of the places. At about 10 am the bakery is open, the pharmacy
# closes soon and the recycling center opens later today. The recycling
# center keeps the shop symbols that show the status.
PLACES: dict[str, dict[str, Any]] = {
    "bakery": {
        "icon": "mdi:food-croissant",
        "source": "config_custom",
        "custom_opening_hours": "Mo-Su 07:00-18:00",
    },
    "pharmacy": {
        "icon": "mdi:pill",
        "source": "config_weekdays",
        "custom_opening_hours": "",
    },
    "recycling_center": {
        "source": "config_custom",
        "custom_opening_hours": "Mo-Su 13:00-17:00",
    },
}
PHARMACY_HOURS = ("08:00:00", "11:00:00")
PHARMACY_NOTICE = 90
EXPECTED = {
    "binary_sensor.bakery_operating_status": "on",
    "binary_sensor.pharmacy_closing_soon": "on",
    "binary_sensor.recycling_center_operating_status": "off",
}


def entity_suffixes() -> dict[str, str]:
    """English entity ID suffix per unique ID key, from the names in strings.json.

    Home Assistant builds the entity ID from the device and the entity name,
    so this matches the IDs of a place set up with English as language.
    """
    strings = json.loads(
        (ROOT / "custom_components" / DOMAIN / "strings.json").read_text(
            encoding="utf-8"
        )
    )["entity"]

    def slug(name: str) -> str:
        return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")

    suffixes = {
        key: slug(value["name"])
        for platform, entities in strings.items()
        if platform != "time"
        for key, value in entities.items()
    }
    for day in range(1, 8):
        for kind in ("open", "close"):
            name = strings["time"][f"schedule_{kind}"]["name"].replace(
                "{day}", str(day)
            )
            suffixes[f"{day}_{kind}"] = slug(name)
    return suffixes


def translation(language: str, path: tuple[str, ...]) -> Any:
    """Text of the translations of the integration, so labels match the language."""
    file = ROOT / "custom_components" / DOMAIN / "translations" / f"{language}.json"
    value = json.loads(file.read_text(encoding="utf-8"))
    for key in path:
        value = value[key]
    return value


def local_time_zone(now: datetime | None = None) -> str:
    """Time zone in which it is about 10 am right now.

    The opening hours of the places assume this time, so every run looks the
    same no matter when it starts.
    """
    now = now or datetime.now(UTC)
    offset = (LOCAL_HOUR - now.hour - (1 if now.minute >= 45 else 0)) % 24
    if offset > 14:
        offset -= 24
    # Etc/GMT zones have an inverted sign: Etc/GMT-2 is UTC+2
    return "Etc/GMT" if offset == 0 else f"Etc/GMT{-offset:+d}"


# --------------------------------------------------------------------- prepare
def prepare(language: str, config: Path) -> None:
    """Write a fresh Home Assistant config directory."""
    settings = LANGUAGES[language]
    if config.exists():
        shutil.rmtree(config)
    shutil.copytree(
        ROOT / "custom_components" / DOMAIN,
        config / "custom_components" / DOMAIN,
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    shutil.copy(ROOT / "examples" / "automations.yaml", config / "automations.yaml")

    core = {
        **settings["core"],
        "language": language,
        "time_zone": local_time_zone(),
        "unit_system": "metric",
        "latitude": 52.52,
        "longitude": 13.40,
        "elevation": 34,
    }
    configuration = {
        "homeassistant": core,
        "default_config": {},
        "logger": {
            "default": "warning",
            "logs": {f"custom_components.{DOMAIN}": "debug"},
        },
    }
    text = yaml.safe_dump(configuration, allow_unicode=True, sort_keys=False)
    text += "automation: !include automations.yaml\n"
    (config / "configuration.yaml").write_text(text, encoding="utf-8")
    print(f"Config for {language} written to {config} ({core['time_zone']})")


# ------------------------------------------------------------- Home Assistant
class HomeAssistant:
    """Minimal REST and WebSocket client."""

    def __init__(self, session: aiohttp.ClientSession, url: str) -> None:
        """Initialise."""
        self.session = session
        self.url = url.rstrip("/")
        self.tokens: dict[str, Any] = {}
        self._ws: aiohttp.ClientWebSocketResponse | None = None
        self._id = 0

    @property
    def client_id(self) -> str:
        """OAuth client ID, the same the frontend uses."""
        return f"{self.url}/"

    @property
    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.tokens['access_token']}"}

    async def wait_until_running(self, seconds: float = 600) -> None:
        """Wait until the HTTP server answers."""
        deadline = time.monotonic() + seconds
        while True:
            try:
                async with self.session.get(f"{self.url}/api/onboarding") as resp:
                    if resp.status == 200:
                        return
            except aiohttp.ClientError:
                pass
            if time.monotonic() > deadline:
                raise SystemExit(f"Home Assistant at {self.url} did not start")
            await asyncio.sleep(2)

    async def onboard(self, language: str) -> None:
        """Create the owner and finish the onboarding, or log in if done."""
        async with self.session.get(f"{self.url}/api/onboarding") as resp:
            done = {step["step"] for step in await resp.json() if step["done"]}
        if "user" in done:
            await self._token(await self._login())
            return
        async with self.session.post(
            f"{self.url}/api/onboarding/users",
            json={**USER, "client_id": self.client_id, "language": language},
        ) as resp:
            resp.raise_for_status()
            await self._token((await resp.json())["auth_code"])
        for step, body in (
            ("core_config", {}),
            ("analytics", {}),
            (
                "integration",
                {"client_id": self.client_id, "redirect_uri": self.client_id},
            ),
        ):
            await self.post(f"/api/onboarding/{step}", body)

    async def _login(self) -> str:
        """Log in with the demo user, returns an authorization code."""
        async with self.session.post(
            f"{self.url}/auth/login_flow",
            json={
                "client_id": self.client_id,
                "handler": ["homeassistant", None],
                "redirect_uri": self.client_id,
            },
        ) as resp:
            resp.raise_for_status()
            flow_id = (await resp.json())["flow_id"]
        async with self.session.post(
            f"{self.url}/auth/login_flow/{flow_id}",
            json={
                "client_id": self.client_id,
                "username": USER["username"],
                "password": USER["password"],
            },
        ) as resp:
            resp.raise_for_status()
            return (await resp.json())["result"]

    async def _token(self, code: str) -> None:
        """Exchange an authorization code for tokens."""
        async with self.session.post(
            f"{self.url}/auth/token",
            data={
                "client_id": self.client_id,
                "grant_type": "authorization_code",
                "code": code,
            },
        ) as resp:
            resp.raise_for_status()
            self.tokens = await resp.json()

    async def request(self, method: str, path: str, body: Any = None) -> Any:
        """Call the REST API and return the decoded answer."""
        async with self.session.request(
            method, f"{self.url}{path}", json=body, headers=self._headers
        ) as resp:
            if resp.status >= 400:
                raise SystemExit(f"{method} {path}: {resp.status} {await resp.text()}")
            if resp.content_type == "application/json":
                return await resp.json()
            return await resp.text()

    async def get(self, path: str) -> Any:
        """GET request."""
        return await self.request("GET", path)

    async def post(self, path: str, body: Any = None) -> Any:
        """POST request."""
        return await self.request("POST", path, body if body is not None else {})

    async def service(self, domain: str, service: str, **data: Any) -> None:
        """Call an action."""
        await self.post(f"/api/services/{domain}/{service}", data)

    async def _ws_connect(self) -> aiohttp.ClientWebSocketResponse:
        """Open and authenticate a WebSocket connection."""
        ws = await self.session.ws_connect(f"{self.url}/api/websocket")
        await ws.receive_json()
        await ws.send_json(
            {"type": "auth", "access_token": self.tokens["access_token"]}
        )
        if (await ws.receive_json())["type"] != "auth_ok":
            raise SystemExit("WebSocket authentication failed")
        return ws

    async def ws(self, message_type: str, **data: Any) -> Any:
        """Send a WebSocket command and return its result."""
        if self._ws is None or self._ws.closed:
            self._ws = await self._ws_connect()
        self._id += 1
        command = {"id": self._id, "type": message_type, **data}
        try:
            await self._ws.send_json(command)
        except aiohttp.ClientConnectionResetError:
            # Home Assistant closes the connection when its heartbeat pings stay
            # unanswered, which happens while it is idle during the screenshots.
            self._ws = await self._ws_connect()
            await self._ws.send_json(command)
        while True:
            message = await self._ws.receive_json()
            if message.get("id") == self._id and message["type"] == "result":
                break
        if not message["success"]:
            raise SystemExit(f"{message_type}: {message['error']}")
        return message["result"]

    async def config_flow(
        self, handler: str, steps: list[dict[str, Any]]
    ) -> dict[str, Any]:
        """Run a config flow through one or more form steps."""
        result = await self.post(
            "/api/config/config_entries/flow", {"handler": handler}
        )
        for user_input in steps:
            if result["type"] != "form":
                raise SystemExit(f"Flow {handler} did not show a form: {result}")
            result = await self.post(
                f"/api/config/config_entries/flow/{result['flow_id']}", user_input
            )
            if result["type"] == "create_entry":
                return result["result"]
        raise SystemExit(f"Flow {handler} did not finish: {result}")

    async def wait_for_state(
        self, entity_id: str, seconds: float = 60, expected: str | None = None
    ) -> dict:
        """Wait until an entity has a usable or the expected state."""
        deadline = time.monotonic() + seconds
        state: dict = {}
        while True:
            async with self.session.get(
                f"{self.url}/api/states/{entity_id}", headers=self._headers
            ) as resp:
                if resp.status == 200:
                    state = await resp.json()
                    if expected is None and state["state"] not in (
                        "unavailable",
                        "unknown",
                    ):
                        return state
                    if expected is not None and state["state"] == expected:
                        return state
            if time.monotonic() > deadline:
                raise SystemExit(
                    f"{entity_id} is {state.get('state', 'missing')}, expected {expected or 'a state'}"
                )
            await asyncio.sleep(1)


# ----------------------------------------------------------------------- setup
async def set_up(ha: HomeAssistant, language: str) -> None:
    """Set up the three places like a user would."""
    settings = LANGUAGES[language]
    names = settings["places"]
    if await ha.get(f"/api/config/config_entries/entry?domain={DOMAIN}"):
        print("Point of Interest is already set up, skipping the setup")
        return
    entries = {}
    for slug, place in PLACES.items():
        step_one: dict[str, Any] = {
            "poi_name": names[slug],
            **({"icon": place["icon"]} if "icon" in place else {}),
            "source": place["source"],
        }
        step_two: dict[str, Any] = {}
        if place["source"] == "config_custom":
            step_two["custom_opening_hours"] = place["custom_opening_hours"]
        entry = await ha.config_flow(DOMAIN, [step_one, step_two])
        entries[entry["entry_id"]] = slug
    await rename_entities(ha, entries)

    opening, closing = PHARMACY_HOURS
    for day in range(1, 8):
        await ha.service(
            "time",
            "set_value",
            entity_id=f"time.pharmacy_weekday_schedule_day_{day}_from",
            time=opening,
        )
        await ha.service(
            "time",
            "set_value",
            entity_id=f"time.pharmacy_weekday_schedule_day_{day}_until",
            time=closing,
        )
    await ha.service(
        "number",
        "set_value",
        entity_id="number.pharmacy_advance_notice_for_soon",
        value=PHARMACY_NOTICE,
    )


async def rename_entities(ha: HomeAssistant, entries: dict[str, str]) -> None:
    """Give every entity the English ID the examples use."""
    suffixes = entity_suffixes()
    for entity in await ha.ws("config/entity_registry/list"):
        if entity["platform"] != DOMAIN:
            continue
        entry_id, _, key = entity["unique_id"].partition("_")
        domain = entity["entity_id"].split(".")[0]
        target = f"{domain}.{entries[entry_id]}_{suffixes[key]}"
        if entity["entity_id"] != target:
            await ha.ws(
                "config/entity_registry/update",
                entity_id=entity["entity_id"],
                new_entity_id=target,
            )
    for slug in PLACES:
        await ha.wait_for_state(f"binary_sensor.{slug}_operating_status")


# ---------------------------------------------------------------------- checks
async def check_states(ha: HomeAssistant) -> None:
    """The places have the status the opening hours give at 10 am."""
    for entity_id, expected in EXPECTED.items():
        await ha.wait_for_state(entity_id, 60, expected)
    schedule = await ha.wait_for_state("sensor.pharmacy_weekday_schedule_as_osm_format")
    if schedule["state"] != "Mo-Su 08:00-11:00":
        raise SystemExit(f"Unexpected weekday schedule: {schedule['state']}")
    for slug in PLACES:
        state = await ha.wait_for_state(f"sensor.{slug}_text_long_with_time")
        print(f"{slug}: {state['state']}")


def dashboard_examples() -> list[dict[str, Any]]:
    """Cards of examples/dashboard.yaml."""
    with (ROOT / "examples" / "dashboard.yaml").open(encoding="utf-8") as file:
        return [card for card in yaml.safe_load_all(file) if card]


def badge_examples() -> list[dict[str, Any]]:
    """Badges of examples/badges.yaml."""
    with (ROOT / "examples" / "badges.yaml").open(encoding="utf-8") as file:
        return yaml.safe_load(file)


async def check_automations(ha: HomeAssistant) -> None:
    """Every automation of examples/automations.yaml is loaded and enabled."""
    with (ROOT / "examples" / "automations.yaml").open(encoding="utf-8") as file:
        aliases = {automation["alias"] for automation in yaml.safe_load(file)}
    states = {
        state["attributes"].get("friendly_name"): state["state"]
        for state in await ha.get("/api/states")
        if state["entity_id"].startswith("automation.")
    }
    broken = {
        alias: states.get(alias) for alias in aliases if states.get(alias) != "on"
    }
    if broken:
        raise SystemExit(f"Example automations not loaded: {broken}")


async def create_dashboard(
    ha: HomeAssistant, cards: list[dict[str, Any]], badges: list[dict[str, Any]]
) -> None:
    """One view per example card and one with all badges."""
    dashboards = await ha.ws("lovelace/dashboards/list")
    if all(d["url_path"] != DASHBOARD for d in dashboards):
        await ha.ws(
            "lovelace/dashboards/create",
            url_path=DASHBOARD,
            title="Point of Interest",
            mode="storage",
            show_in_sidebar=False,
            require_admin=False,
        )
    views = [
        {"title": f"Example {i}", "path": f"example-{i}", "cards": [card]}
        for i, card in enumerate(cards, start=1)
    ]
    views.append({"title": "Badges", "path": "badges", "badges": badges, "cards": []})
    await ha.ws("lovelace/config/save", url_path=DASHBOARD, config={"views": views})


async def check_log(ha: HomeAssistant) -> None:
    """No errors of Point of Interest in the log, list open notifications."""
    for notification in await ha.ws("persistent_notification/get"):
        print(
            f"Notification: {notification.get('title')}: {notification.get('message')}"
        )
    log = await ha.get("/api/error_log")
    errors = [
        line
        for line in log.splitlines()
        if DOMAIN in line and (" ERROR " in line or " CRITICAL " in line)
    ]
    if errors:
        raise SystemExit("Errors in the log:\n" + "\n".join(errors))


# ----------------------------------------------------------------- screenshots
class Shooter:
    """Takes screenshots in one language and theme."""

    def __init__(
        self, browser: Browser, ha: HomeAssistant, language: str, theme: str, out: Path
    ) -> None:
        """Initialise."""
        self.browser = browser
        self.ha = ha
        self.language = language
        self.theme = theme
        self.out = out
        self.zone = ""

    async def page(self, width: int, height: int) -> Page:
        """Logged in browser page."""
        context = await self.browser.new_context(
            viewport={"width": width, "height": height},
            device_scale_factor=2,
            locale=LANGUAGES[self.language]["locale"],
            timezone_id=self.zone,
            color_scheme=self.theme,  # type: ignore[arg-type]
        )
        tokens = {
            **self.ha.tokens,
            "hassUrl": self.ha.url,
            "clientId": self.ha.client_id,
        }
        await context.add_init_script(
            f"""
            const tokens = {json.dumps(tokens)};
            tokens.expires = Date.now() + tokens.expires_in * 1000;
            localStorage.setItem("hassTokens", JSON.stringify(tokens));
            localStorage.setItem("selectedLanguage", JSON.stringify("{self.language}"));
            """
        )
        return await context.new_page()

    def path(self, name: str) -> Path:
        """File name of a screenshot."""
        return self.out / f"{name}-{self.theme}.png"

    async def settle(self, page: Page) -> None:
        """Wait until the frontend has rendered."""
        await page.wait_for_load_state("networkidle")
        await page.wait_for_timeout(1500)

    async def fail(self, page: Page, name: str, message: str) -> None:
        """Keep a screenshot of the broken page for the workflow artifacts."""
        await page.screenshot(path=self.out / f"error-{name}-{self.theme}.png")
        raise SystemExit(message)

    async def example(self, page: Page, number: int) -> None:
        """Screenshot of one example card, fails if the card shows an error."""
        name = f"example-{number}"
        await page.goto(f"{self.ha.url}/{DASHBOARD}/{name}")
        card = page.locator("hui-card").first
        await card.wait_for()
        await self.settle(page)
        # Without the toolbar the margin around the card shows only background
        await page.locator("hui-root .header").evaluate_all(
            "(headers) => headers.forEach((h) => (h.style.display = 'none'))"
        )
        await page.wait_for_timeout(300)
        if await page.locator("hui-error-card").count():
            await self.fail(page, name, f"Example {number} shows an error card")
        for element in await page.locator(
            "hui-markdown-card, point-of-interest-card"
        ).all():
            if not (await element.evaluate(DEEP_TEXT)).strip():
                await self.fail(page, name, f"Example {number} is empty")

        box = await card.bounding_box()
        if box is None or box["height"] < 10:
            await self.fail(page, name, f"Example {number} is not visible")
            return
        margin = 16
        await page.screenshot(
            path=self.path(name),
            clip={
                "x": max(box["x"] - margin, 0),
                "y": max(box["y"] - margin, 0),
                "width": box["width"] + 2 * margin,
                "height": box["height"] + 2 * margin,
            },
        )

    async def badges(self, page: Page, count: int) -> None:
        """Screenshot of the badges view, fails if a badge is missing or broken."""
        await page.goto(f"{self.ha.url}/{DASHBOARD}/badges")
        area = page.locator("hui-view-badges").first
        try:
            await area.wait_for(timeout=30000)
        except PlaywrightTimeoutError:
            await self.fail(page, "badges", "The badges view did not load")
        await self.settle(page)
        await page.locator("hui-root .header").evaluate_all(
            "(headers) => headers.forEach((h) => (h.style.display = 'none'))"
        )
        await page.wait_for_timeout(300)
        if await page.locator("hui-error-badge, hui-error-card").count():
            await self.fail(page, "badges", "A badge shows an error")
        shown = await page.locator("point-of-interest-badge").all()
        texts = [(await badge.evaluate(DEEP_TEXT)).strip() for badge in shown]
        if len(texts) != count or not all(texts):
            await self.fail(page, "badges", f"Badges not shown correctly: {texts}")
        names = await page.locator("point-of-interest-badge").evaluate_all(
            "(badges) => badges.map((badge) => JSON.parse(badge._key || '{}').name || '')"
        )
        if not all(names) or any(n.split(" ")[-1][:1].isupper() for n in names):
            await self.fail(page, "badges", f"Status not in lowercase: {names}")
        if not all([await badge.evaluate(DEEP_HAS_ICON) for badge in shown]):
            await self.fail(page, "badges", "A badge shows no symbol")
        print(f"Badges: {texts}")
        registered = await page.evaluate(
            "() => [...(window.customCards || []), ...(window.customBadges || [])]"
            ".map((element) => element.type)"
        )
        if not {"point-of-interest-card", "point-of-interest-badge"} <= set(registered):
            await self.fail(page, "badges", f"Not in the card picker: {registered}")
        box = await area.bounding_box()
        if box is None:
            await self.fail(page, "badges", "The badges are not visible")
            return
        margin = 16
        await page.screenshot(
            path=self.path("badges"),
            clip={
                "x": max(box["x"] - margin, 0),
                "y": max(box["y"] - margin, 0),
                "width": box["width"] + 2 * margin,
                "height": box["height"] + 2 * margin,
            },
        )

    async def badge_editor(self, page: Page) -> None:
        """Visual editor of the badge of the integration."""
        await page.goto(f"{self.ha.url}/{DASHBOARD}/badges?edit=1")
        badge = page.locator("hui-badge-edit-mode").first
        dialog = page.locator("hui-dialog-edit-badge")
        editor = page.locator("point-of-interest-badge-editor ha-form")
        try:
            await badge.wait_for(timeout=30000)
            await self.settle(page)
            await badge.click()
            await dialog.wait_for(state="attached", timeout=30000)
        except PlaywrightTimeoutError:
            await self.fail(page, "badge-editor", "The badge dialog did not open")
        try:
            await editor.wait_for(timeout=30000)
        except PlaywrightTimeoutError:
            await self.fail(page, "badge-editor", "The badge editor did not load")
        await self.settle(page)
        await page.screenshot(path=self.path("badge-editor"))
        await page.keyboard.press("Escape")

    async def device(self, page: Page, device_id: str) -> None:
        """Device page of the pharmacy."""
        await page.goto(f"{self.ha.url}/config/devices/device/{device_id}")
        await page.locator("ha-config-device-page").wait_for()
        await self.settle(page)
        await page.screenshot(path=self.path("device"))

    async def integration(self, page: Page) -> None:
        """Integration page with the three places."""
        await page.goto(f"{self.ha.url}/config/integrations/integration/{DOMAIN}")
        bakery = LANGUAGES[self.language]["places"]["bakery"]
        try:
            await page.get_by_text(bakery, exact=True).first.wait_for(timeout=30000)
        except PlaywrightTimeoutError:
            await self.fail(
                page, "integration", "The integration page does not list the places"
            )
        await self.settle(page)
        await page.screenshot(path=self.path("integration"))

    async def config_flow(self, page: Page) -> None:
        """Dialog of adding a place."""
        await page.goto(
            f"{self.ha.url}/config/integrations/dashboard/add?domain={DOMAIN}"
        )
        title = translation(self.language, ("config", "step", "user", "title"))
        # The frontend asks first whether to set up the integration
        confirm = page.get_by_role("button", name="OK", exact=True)
        try:
            await confirm.wait_for(timeout=30000)
            await confirm.click()
            await page.get_by_text(title, exact=True).first.wait_for(timeout=30000)
        except PlaywrightTimeoutError:
            await self.fail(page, "config-flow", "The config flow did not open")
        await self.settle(page)
        await page.screenshot(path=self.path("config-flow"))
        await page.keyboard.press("Escape")


async def device_id(ha: HomeAssistant, name: str) -> str:
    """ID of the device of a place."""
    for device in await ha.ws("config/device_registry/list"):
        if device["name"] == name:
            return device["id"]
    raise SystemExit(f"Device of {name} not found")


async def shoot(
    ha: HomeAssistant, language: str, out: Path, count: int, badges: int
) -> None:
    """Take all screenshots in light and dark mode."""
    zone = (await ha.get("/api/config"))["time_zone"]
    pharmacy = await device_id(ha, LANGUAGES[language]["places"]["pharmacy"])
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        for theme in THEMES:
            shooter = Shooter(browser, ha, language, theme, out)
            shooter.zone = zone
            page = await shooter.page(480, 1200)
            for number in range(1, count + 1):
                await shooter.example(page, number)
            await shooter.badges(page, badges)
            page = await shooter.page(1280, 860)
            await shooter.device(page, pharmacy)
            await shooter.badge_editor(page)
            await shooter.integration(page)
            await shooter.config_flow(page)
        await browser.close()


# ------------------------------------------------------------------------ main
async def run(language: str, url: str, out: Path) -> None:
    """Set up Home Assistant, check the examples and take the screenshots."""
    async with aiohttp.ClientSession() as session:
        ha = HomeAssistant(session, url)
        await ha.wait_until_running()
        await ha.onboard(language)
        await set_up(ha, language)
        await check_states(ha)
        await check_automations(ha)
        cards = dashboard_examples()
        badges = badge_examples()
        await create_dashboard(ha, cards, badges)
        ours = sum(
            badge["type"] == "custom:point-of-interest-badge" for badge in badges
        )
        await shoot(ha, language, out, len(cards), ours)
        await check_log(ha)
    print("All examples work.")


def _args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    prep = commands.add_parser("prepare", help="write the config directory")
    prep.add_argument("--language", choices=LANGUAGES, required=True)
    prep.add_argument("--config", type=Path, required=True)
    shot = commands.add_parser("run", help="set up, check and take screenshots")
    shot.add_argument("--language", choices=LANGUAGES, required=True)
    shot.add_argument("--url", default="http://localhost:8123")
    shot.add_argument("--out", type=Path, required=True)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    """Command line entry point."""
    args = _args(sys.argv[1:] if argv is None else argv)
    if args.command == "prepare":
        prepare(args.language, args.config)
    else:
        args.out.mkdir(parents=True, exist_ok=True)
        asyncio.run(run(args.language, args.url, args.out))
        for path in sorted(args.out.glob("*.png")):
            print(f"Screenshot {path}")


if __name__ == "__main__":
    main()
