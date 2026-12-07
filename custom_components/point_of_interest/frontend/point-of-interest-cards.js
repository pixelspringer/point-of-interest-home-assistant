/*
 * Dashboard badge and card of Point of Interest.
 *
 * Loaded by the integration on every page, so both appear in the dashboard
 * editor without adding a resource. Both are built from the elements of Home
 * Assistant itself: the badge wraps the entity badge, the card uses ha-card
 * and ha-icon with the colors of the theme.
 *
 *   type: custom:point-of-interest-badge
 *   entity: binary_sensor.bakery_operating_status
 *   variant: time        # or duration
 *
 *   type: custom:point-of-interest-card
 *   title: Shopping      # optional
 *   entities: []         # operating status of the places, empty: all
 *   variant: duration    # or time
 */

const DOMAIN = "point_of_interest";
const DOCS = "https://pixelspringer.com/point-of-interest-home-assistant/examples/";

// Traffic light per phase: color name of the theme and icon
const PHASES = {
  open: { color: "green", icon: "mdi:store-check" },
  closing: { color: "orange", icon: "mdi:store-alert" },
  opening: { color: "yellow", icon: "mdi:store-clock" },
  closed: { color: "red", icon: "mdi:store-remove" },
};

const LABELS = {
  en: {
    badge_name: "Point of Interest",
    badge_description: "Place with its operating status and the next opening or closing, colored like a traffic light.",
    card_name: "Point of Interest overview",
    card_description: "Places with their operating status and the next opening or closing, colored like a traffic light.",
    entity: "Place",
    entities: "Places (empty: all)",
    title: "Title",
    variant: "Text short",
    time: "With time",
    duration: "With duration",
    no_places: "No places set up yet.",
    missing: "Choose a place.",
  },
  de: {
    badge_name: "Point of Interest",
    badge_description: "Ort mit Betriebsstatus und nächster Öffnung oder Schließung, gefärbt wie eine Ampel.",
    card_name: "Point of Interest – Übersicht",
    card_description: "Orte mit Betriebsstatus und nächster Öffnung oder Schließung, gefärbt wie eine Ampel.",
    entity: "Ort",
    entities: "Orte (leer: alle)",
    title: "Titel",
    variant: "Text kurz",
    time: "Mit Uhrzeit",
    duration: "Mit Dauer",
    no_places: "Noch keine Orte eingerichtet.",
    missing: "Wähle einen Ort.",
  },
  fr: {
    badge_name: "Point of Interest",
    badge_description: "Lieu avec son état d'ouverture et la prochaine ouverture ou fermeture, coloré comme un feu tricolore.",
    card_name: "Point of Interest – Vue d'ensemble",
    card_description: "Lieux avec leur état d'ouverture et la prochaine ouverture ou fermeture, colorés comme un feu tricolore.",
    entity: "Lieu",
    entities: "Lieux (vide : tous)",
    title: "Titre",
    variant: "Texte court",
    time: "Avec heure",
    duration: "Avec durée",
    no_places: "Aucun lieu configuré.",
    missing: "Choisissez un lieu.",
  },
  es: {
    badge_name: "Point of Interest",
    badge_description: "Lugar con su estado de apertura y la próxima apertura o cierre, coloreado como un semáforo.",
    card_name: "Point of Interest – Resumen",
    card_description: "Lugares con su estado de apertura y la próxima apertura o cierre, coloreados como un semáforo.",
    entity: "Lugar",
    entities: "Lugares (vacío: todos)",
    title: "Título",
    variant: "Texto corto",
    time: "Con hora",
    duration: "Con duración",
    no_places: "Aún no hay lugares.",
    missing: "Elige un lugar.",
  },
  it: {
    badge_name: "Point of Interest",
    badge_description: "Luogo con il suo stato di apertura e la prossima apertura o chiusura, colorato come un semaforo.",
    card_name: "Point of Interest – Panoramica",
    card_description: "Luoghi con il loro stato di apertura e la prossima apertura o chiusura, colorati come un semaforo.",
    entity: "Luogo",
    entities: "Luoghi (vuoto: tutti)",
    title: "Titolo",
    variant: "Testo breve",
    time: "Con orario",
    duration: "Con durata",
    no_places: "Nessun luogo configurato.",
    missing: "Scegli un luogo.",
  },
  nl: {
    badge_name: "Point of Interest",
    badge_description: "Plaats met openingsstatus en de volgende opening of sluiting, gekleurd als een stoplicht.",
    card_name: "Point of Interest – Overzicht",
    card_description: "Plaatsen met hun openingsstatus en de volgende opening of sluiting, gekleurd als een stoplicht.",
    entity: "Plaats",
    entities: "Plaatsen (leeg: alle)",
    title: "Titel",
    variant: "Tekst kort",
    time: "Met tijd",
    duration: "Met duur",
    no_places: "Nog geen plaatsen ingesteld.",
    missing: "Kies een plaats.",
  },
};

function label(hass, key) {
  const language = (hass?.locale?.language || hass?.language || "en").split("-")[0];
  return (LABELS[language] || {})[key] || LABELS.en[key] || key;
}

const _entityIndexCache = new WeakMap();
const _EMPTY_INDEX = { statusIds: [], byDevice: new Map() };

function entityIndex(hass) {
  const entities = hass?.entities;
  if (!entities || typeof entities !== "object") return _EMPTY_INDEX;
  let cached = _entityIndexCache.get(entities);
  if (!cached) {
    const statusIds = [];
    const byDevice = new Map();
    for (const entry of Object.values(entities)) {
      if (entry.platform !== DOMAIN) continue;
      if (entry.translation_key === "operating_status") {
        statusIds.push(entry.entity_id);
      }
      if (entry.device_id && entry.translation_key) {
        let map = byDevice.get(entry.device_id);
        if (!map) {
          map = new Map();
          byDevice.set(entry.device_id, map);
        }
        map.set(entry.translation_key, entry.entity_id);
      }
    }
    cached = { statusIds, byDevice };
    _entityIndexCache.set(entities, cached);
  }
  return cached;
}

function sameDeps(prev, next) {
  if (!prev || prev.length !== next.length) return false;
  for (let i = 0; i < prev.length; i++) {
    if (prev[i] !== next[i]) return false;
  }
  return true;
}

/** Operating status entities of all places, sorted by name. */
function allPlaces(hass) {
  return [...entityIndex(hass).statusIds].sort((a, b) =>
    placeName(hass, a).localeCompare(placeName(hass, b))
  );
}

function sibling(hass, statusId, key) {
  const deviceId = hass.entities?.[statusId]?.device_id;
  if (!deviceId) return undefined;
  return entityIndex(hass).byDevice.get(deviceId)?.get(key);
}

function placeName(hass, statusId) {
  const device = hass.devices?.[hass.entities?.[statusId]?.device_id];
  return device?.name_by_user || device?.name || hass.states[statusId]?.attributes.friendly_name || statusId;
}

function phase(hass, statusId) {
  const isOn = (id) => id && hass.states[id]?.state === "on";
  if (isOn(sibling(hass, statusId, "closing_soon"))) return "closing";
  if (isOn(sibling(hass, statusId, "opening_soon"))) return "opening";
  return isOn(statusId) ? "open" : "closed";
}

function placeInfo(hass, statusId, variant) {
  const stateObj = hass.states[statusId];
  if (!stateObj) return undefined;
  const attribute = `text_short_with_${variant === "duration" ? "duration" : "time"}`;
  return {
    entity: statusId,
    // The text sensor is never "off", so the badge keeps the color when closed
    textEntity: sibling(hass, statusId, attribute),
    name: placeName(hass, statusId),
    status: hass.formatEntityState ? hass.formatEntityState(stateObj) : stateObj.state,
    text: stateObj.attributes[attribute] || "",
    attribute,
    ...PHASES[phase(hass, statusId)],
    // Symbol chosen for the place; the color still shows the traffic light
    ...(stateObj.attributes.icon ? { icon: stateObj.attributes.icon } : {}),
  };
}

function lowerFirst(text, language) {
  return text ? text.charAt(0).toLocaleLowerCase(language) + text.slice(1) : text;
}

function fire(node, type, detail) {
  node.dispatchEvent(new CustomEvent(type, { detail, bubbles: true, composed: true }));
}

/** Visual editor based on ha-form. */
class PoiEditor extends HTMLElement {
  setConfig(config) {
    this._config = config;
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  _schema() {
    return [];
  }

  _defaults() {
    return {};
  }

  _render() {
    if (!this._hass || !this._config) return;
    if (!this._form) {
      this._form = document.createElement("ha-form");
      this._form.computeLabel = (schema) => label(this._hass, schema.name);
      this._form.addEventListener("value-changed", (ev) => {
        ev.stopPropagation();
        fire(this, "config-changed", { config: { ...this._config, ...ev.detail.value } });
      });
      this.appendChild(this._form);
    }
    this._form.hass = this._hass;
    this._form.data = { ...this._defaults(), ...this._config };
    this._form.schema = this._schema();
  }

  _variantSchema() {
    return {
      name: "variant",
      selector: {
        select: {
          mode: "dropdown",
          options: ["time", "duration"].map((value) => ({ value, label: label(this._hass, value) })),
        },
      },
    };
  }
}

const PLACE_FILTER = { integration: DOMAIN, domain: "binary_sensor", device_class: "opening" };

class PoiBadgeEditor extends PoiEditor {
  _defaults() {
    return { variant: "time" };
  }

  _schema() {
    return [
      { name: "entity", required: true, selector: { entity: { filter: PLACE_FILTER } } },
      this._variantSchema(),
    ];
  }
}

class PoiCardEditor extends PoiEditor {
  _defaults() {
    return { variant: "duration" };
  }

  _schema() {
    return [
      { name: "title", selector: { text: {} } },
      { name: "entities", selector: { entity: { multiple: true, filter: PLACE_FILTER } } },
      this._variantSchema(),
    ];
  }
}

/**
 * Badge: "<place> <status>" above the next change, colored like a traffic
 * light. It is the entity badge of Home Assistant with a name, color and icon
 * that follow the status.
 */
class PoiBadge extends HTMLElement {
  static getConfigElement() {
    return document.createElement("point-of-interest-badge-editor");
  }

  static getStubConfig(hass) {
    return { type: "custom:point-of-interest-badge", entity: allPlaces(hass)[0] || "", variant: "time" };
  }

  setConfig(config) {
    this._config = { variant: "time", ...config };
    this._key = undefined;
    this._deps = undefined;
    this._update();
  }

  set hass(hass) {
    this._hass = hass;
    this._update();
  }

  _badgeDeps() {
    const hass = this._hass;
    const statusId = this._config.entity;
    const attribute = `text_short_with_${this._config.variant === "duration" ? "duration" : "time"}`;
    const deps = [hass.entities, hass.devices, hass.locale, hass.language];
    if (statusId) {
      const states = hass.states || {};
      const closingId = sibling(hass, statusId, "closing_soon");
      const openingId = sibling(hass, statusId, "opening_soon");
      const textId = sibling(hass, statusId, attribute);
      deps.push(
        states[statusId],
        closingId && states[closingId],
        openingId && states[openingId],
        textId && states[textId]
      );
    }
    return deps;
  }

  _buildConfig() {
    const info = this._config.entity && placeInfo(this._hass, this._config.entity, this._config.variant);
    return info
      ? {
          type: "entity",
          entity: info.textEntity || info.entity,
          // Read as a short sentence: "Bakery open"
          name: `${info.name} ${lowerFirst(info.status, this._hass.locale?.language)}`,
          icon: info.icon,
          color: info.color,
          show_name: true,
          show_state: true,
          show_icon: true,
          state_content: info.textEntity ? ["state"] : [info.attribute],
          tap_action: this._config.tap_action || { action: "more-info", entity: info.entity },
        }
      : { type: "entity", entity: this._config.entity || "", name: label(this._hass, "missing") };
  }

  async _update() {
    if (!this._hass || !this._config) return;
    const deps = this._badgeDeps();
    if (this._badge && sameDeps(this._deps, deps)) return;
    const seq = (this._updateSeq = (this._updateSeq || 0) + 1);
    if (!this._badge) {
      const initialConfig = this._buildConfig();
      const initialKey = JSON.stringify(initialConfig);
      this._creating ??= window
        .loadCardHelpers()
        .then((helpers) => helpers.createBadgeElement(initialConfig))
        .then((badge) => {
          this._badge = badge;
          this._key = initialKey;
          this.appendChild(badge);
        })
        .catch((err) => {
          this._creating = undefined;
          throw err;
        });
      await this._creating;
      if (seq !== this._updateSeq) return;
    }
    const config = this._buildConfig();
    const key = JSON.stringify(config);
    this._deps = this._badgeDeps();
    if (key !== this._key) {
      this._key = key;
      this._badge.setConfig(config);
    }
    this._badge.hass = this._hass;
  }
}

/** Card: one row per place with traffic light, operating status and next change. */
class PoiCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
  }

  static getConfigElement() {
    return document.createElement("point-of-interest-card-editor");
  }

  static getStubConfig() {
    return { type: "custom:point-of-interest-card", entities: [], variant: "duration" };
  }

  setConfig(config) {
    this._config = { variant: "duration", entities: [], ...config };
    this._key = undefined;
    this._deps = undefined;
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  getCardSize() {
    return 1 + (this._rows || 1);
  }

  getGridOptions() {
    return { columns: 12, min_columns: 4 };
  }

  _cardDeps(entities) {
    const hass = this._hass;
    const states = hass.states || {};
    const deps = [hass.entities, hass.devices, hass.locale, hass.language];
    for (const id of entities) {
      const closingId = sibling(hass, id, "closing_soon");
      const openingId = sibling(hass, id, "opening_soon");
      deps.push(
        states[id],
        closingId && states[closingId],
        openingId && states[openingId]
      );
    }
    return deps;
  }

  _render() {
    if (!this._hass || !this._config) return;
    const hasExplicitEntities = Boolean(this._config.entities?.length);
    const rawEntities = hasExplicitEntities
      ? this._config.entities
      : entityIndex(this._hass).statusIds;
    const deps = this._cardDeps(rawEntities);
    if (this._card && sameDeps(this._deps, deps)) return;
    this._deps = deps;

    const entities = hasExplicitEntities ? rawEntities : allPlaces(this._hass);
    const places = entities.map((id) => placeInfo(this._hass, id, this._config.variant)).filter(Boolean);
    const key = JSON.stringify([this._config.title, places]);
    if (key === this._key) return;
    this._key = key;
    this._rows = places.length;

    if (!this._card) {
      this._card = document.createElement("ha-card");
      const style = document.createElement("style");
      style.textContent = STYLE;
      this.shadowRoot.append(style, this._card);
    }
    this._card.header = this._config.title || undefined;
    const content = document.createElement("div");
    content.className = this._config.title ? "card-content with-header" : "card-content";
    if (!places.length) {
      const empty = document.createElement("div");
      empty.className = "secondary";
      empty.textContent = label(this._hass, "no_places");
      content.append(empty);
    }
    for (const place of places) {
      content.append(this._row(place));
    }
    this._card.replaceChildren(content);
  }

  _row(place) {
    const row = document.createElement("div");
    row.className = "row";
    row.tabIndex = 0;
    row.setAttribute("role", "button");
    row.addEventListener("click", () => fire(this, "hass-more-info", { entityId: place.entity }));
    row.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter" || ev.key === " ") {
        ev.preventDefault();
        fire(this, "hass-more-info", { entityId: place.entity });
      }
    });

    const icon = document.createElement("ha-icon");
    icon.icon = place.icon;
    icon.style.color = `var(--${place.color}-color)`;

    const info = document.createElement("div");
    info.className = "info";
    const name = document.createElement("div");
    name.className = "name";
    name.textContent = place.name;
    const status = document.createElement("div");
    status.className = "secondary";
    status.textContent = place.status;
    info.append(name, status);

    const value = document.createElement("div");
    value.className = "value";
    value.textContent = place.text;

    row.append(icon, info, value);
    return row;
  }
}

const STYLE = `
  :host {
    display: block;
  }
  .card-content {
    display: flex;
    flex-direction: column;
    gap: 8px;
    padding: 16px;
  }
  .card-content.with-header {
    padding-top: 0;
  }
  .row {
    display: flex;
    align-items: center;
    gap: 16px;
    min-height: 40px;
    cursor: pointer;
    border-radius: var(--ha-border-radius-md, 8px);
  }
  .row:focus-visible {
    outline: 2px solid var(--primary-color);
  }
  ha-icon {
    flex: none;
    width: 40px;
    display: flex;
    justify-content: center;
  }
  .info {
    flex: 1;
    min-width: 0;
  }
  .name {
    color: var(--primary-text-color);
    font-weight: var(--ha-font-weight-medium, 500);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .secondary {
    color: var(--secondary-text-color);
    font-size: var(--ha-font-size-s, 12px);
  }
  .value {
    color: var(--primary-text-color);
    text-align: end;
  }
`;

const ELEMENTS = {
  "point-of-interest-badge": PoiBadge,
  "point-of-interest-badge-editor": PoiBadgeEditor,
  "point-of-interest-card": PoiCard,
  "point-of-interest-card-editor": PoiCardEditor,
};
for (const [name, element] of Object.entries(ELEMENTS)) {
  if (!customElements.get(name)) customElements.define(name, element);
}

const language = (navigator.language || "en").split("-")[0];
const names = { ...LABELS.en, ...(LABELS[language] || {}) };
window.customBadges = window.customBadges || [];
if (!window.customBadges.some((b) => b.type === "point-of-interest-badge")) {
  window.customBadges.push({
    type: "point-of-interest-badge",
    name: names.badge_name,
    description: names.badge_description,
    preview: true,
    documentationURL: DOCS,
  });
}
window.customCards = window.customCards || [];
if (!window.customCards.some((c) => c.type === "point-of-interest-card")) {
  window.customCards.push({
    type: "point-of-interest-card",
    name: names.card_name,
    description: names.card_description,
    preview: true,
    documentationURL: DOCS,
  });
}
