"""Texts of the status sensors in the language of Home Assistant.

Home Assistant translates entity names and fixed states, but not free texts
like "Closes today at 18:00", so they are built here.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from .opening_hours import OpeningStatus

DEFAULT_LANGUAGE = "en"

TRANSLATIONS: dict[str, dict[str, str]] = {
    "en": {
        "few_seconds": "a few seconds",
        "1_minute": "1 minute",
        "n_minutes": "{n} minutes",
        "1_hour": "1 hour",
        "n_hours": "{n} hours",
        "1_day": "1 day",
        "n_days": "{n} days",
        "date": "{month}/{day}",
        "open": "Open",
        "closed": "Closed",
        "closes_today_at": "Closes today at {time}",
        "closes_tomorrow_at": "Closes tomorrow at {time}",
        "closes_on_weekday_at": "Closes on {weekday} at {time}",
        "closes_on_date_at": "Closes on {date} at {time}",
        "opens_today_at": "Opens today at {time}",
        "opens_tomorrow_at": "Opens tomorrow at {time}",
        "opens_on_weekday_at": "Opens on {weekday} at {time}",
        "opens_on_date_at": "Opens on {date} at {time}",
        "closes_in": "Closes in {time}",
        "opens_in": "Opens in {time}",
        "closes_soon_at": "Closes soon at {time}",
        "opens_soon_at": "Opens soon at {time}",
        "closes_soon_in": "Closes soon, in {time}",
        "opens_soon_in": "Opens soon, in {time}",
        "around_the_clock": "Around the clock",
        "always_open": "Open 24/7",
        "no_upcoming_opening": "No opening in the next {days} days",
        "no_opening_hours": "No opening hours",
        "monday": "Monday",
        "tuesday": "Tuesday",
        "wednesday": "Wednesday",
        "thursday": "Thursday",
        "friday": "Friday",
        "saturday": "Saturday",
        "sunday": "Sunday",
    },
    "de": {
        "few_seconds": "wenigen Sekunden",
        "1_minute": "1 Minute",
        "n_minutes": "{n} Minuten",
        "1_hour": "1 Stunde",
        "n_hours": "{n} Stunden",
        "1_day": "1 Tag",
        "n_days": "{n} Tagen",
        "date": "{day}.{month}.",
        "open": "Geöffnet",
        "closed": "Geschlossen",
        "closes_today_at": "Schließt heute um {time}",
        "closes_tomorrow_at": "Schließt morgen um {time}",
        "closes_on_weekday_at": "Schließt am {weekday} um {time}",
        "closes_on_date_at": "Schließt am {date} um {time}",
        "opens_today_at": "Öffnet heute um {time}",
        "opens_tomorrow_at": "Öffnet morgen um {time}",
        "opens_on_weekday_at": "Öffnet am {weekday} um {time}",
        "opens_on_date_at": "Öffnet am {date} um {time}",
        "closes_in": "Schließt in {time}",
        "opens_in": "Öffnet in {time}",
        "closes_soon_at": "Schließt bald um {time}",
        "opens_soon_at": "Öffnet bald um {time}",
        "closes_soon_in": "Schließt bald, in {time}",
        "opens_soon_in": "Öffnet bald, in {time}",
        "around_the_clock": "Rund um die Uhr",
        "always_open": "Rund um die Uhr geöffnet",
        "no_upcoming_opening": "Keine Öffnung in den nächsten {days} Tagen",
        "no_opening_hours": "Keine Öffnungszeiten",
        "monday": "Montag",
        "tuesday": "Dienstag",
        "wednesday": "Mittwoch",
        "thursday": "Donnerstag",
        "friday": "Freitag",
        "saturday": "Samstag",
        "sunday": "Sonntag",
    },
    "fr": {
        "few_seconds": "quelques secondes",
        "1_minute": "1 minute",
        "n_minutes": "{n} minutes",
        "1_hour": "1 heure",
        "n_hours": "{n} heures",
        "1_day": "1 jour",
        "n_days": "{n} jours",
        "date": "{day}/{month}",
        "open": "Ouvert",
        "closed": "Fermé",
        "closes_today_at": "Ferme aujourd'hui à {time}",
        "closes_tomorrow_at": "Ferme demain à {time}",
        "closes_on_weekday_at": "Ferme {weekday} à {time}",
        "closes_on_date_at": "Ferme le {date} à {time}",
        "opens_today_at": "Ouvre aujourd'hui à {time}",
        "opens_tomorrow_at": "Ouvre demain à {time}",
        "opens_on_weekday_at": "Ouvre {weekday} à {time}",
        "opens_on_date_at": "Ouvre le {date} à {time}",
        "closes_in": "Ferme dans {time}",
        "opens_in": "Ouvre dans {time}",
        "closes_soon_at": "Ferme bientôt à {time}",
        "opens_soon_at": "Ouvre bientôt à {time}",
        "closes_soon_in": "Ferme bientôt, dans {time}",
        "opens_soon_in": "Ouvre bientôt, dans {time}",
        "around_the_clock": "24h/24, 7j/7",
        "always_open": "Ouvert 24h/24, 7j/7",
        "no_upcoming_opening": "Aucune ouverture dans les {days} prochains jours",
        "no_opening_hours": "Aucun horaire d'ouverture",
        "monday": "lundi",
        "tuesday": "mardi",
        "wednesday": "mercredi",
        "thursday": "jeudi",
        "friday": "vendredi",
        "saturday": "samedi",
        "sunday": "dimanche",
    },
    "es": {
        "few_seconds": "unos segundos",
        "1_minute": "1 minuto",
        "n_minutes": "{n} minutos",
        "1_hour": "1 hora",
        "n_hours": "{n} horas",
        "1_day": "1 día",
        "n_days": "{n} días",
        "date": "{day}/{month}",
        "open": "Abierto",
        "closed": "Cerrado",
        "closes_today_at": "Cierra hoy a las {time}",
        "closes_tomorrow_at": "Cierra mañana a las {time}",
        "closes_on_weekday_at": "Cierra el {weekday} a las {time}",
        "closes_on_date_at": "Cierra el {date} a las {time}",
        "opens_today_at": "Abre hoy a las {time}",
        "opens_tomorrow_at": "Abre mañana a las {time}",
        "opens_on_weekday_at": "Abre el {weekday} a las {time}",
        "opens_on_date_at": "Abre el {date} a las {time}",
        "closes_in": "Cierra en {time}",
        "opens_in": "Abre en {time}",
        "closes_soon_at": "Cierra pronto a las {time}",
        "opens_soon_at": "Abre pronto a las {time}",
        "closes_soon_in": "Cierra pronto, en {time}",
        "opens_soon_in": "Abre pronto, en {time}",
        "around_the_clock": "Las 24 horas",
        "always_open": "Abierto 24/7",
        "no_upcoming_opening": "Sin apertura en los próximos {days} días",
        "no_opening_hours": "Sin horario de apertura",
        "monday": "lunes",
        "tuesday": "martes",
        "wednesday": "miércoles",
        "thursday": "jueves",
        "friday": "viernes",
        "saturday": "sábado",
        "sunday": "domingo",
    },
    "it": {
        "few_seconds": "pochi secondi",
        "1_minute": "1 minuto",
        "n_minutes": "{n} minuti",
        "1_hour": "1 ora",
        "n_hours": "{n} ore",
        "1_day": "1 giorno",
        "n_days": "{n} giorni",
        "date": "{day}/{month}",
        "open": "Aperto",
        "closed": "Chiuso",
        "closes_today_at": "Chiude oggi alle {time}",
        "closes_tomorrow_at": "Chiude domani alle {time}",
        "closes_on_weekday_at": "Chiude {weekday} alle {time}",
        "closes_on_date_at": "Chiude il {date} alle {time}",
        "opens_today_at": "Apre oggi alle {time}",
        "opens_tomorrow_at": "Apre domani alle {time}",
        "opens_on_weekday_at": "Apre {weekday} alle {time}",
        "opens_on_date_at": "Apre il {date} alle {time}",
        "closes_in": "Chiude tra {time}",
        "opens_in": "Apre tra {time}",
        "closes_soon_at": "Chiude a breve alle {time}",
        "opens_soon_at": "Apre a breve alle {time}",
        "closes_soon_in": "Chiude a breve, tra {time}",
        "opens_soon_in": "Apre a breve, tra {time}",
        "around_the_clock": "24 ore su 24",
        "always_open": "Aperto 24/7",
        "no_upcoming_opening": "Nessuna apertura nei prossimi {days} giorni",
        "no_opening_hours": "Nessun orario di apertura",
        "monday": "lunedì",
        "tuesday": "martedì",
        "wednesday": "mercoledì",
        "thursday": "giovedì",
        "friday": "venerdì",
        "saturday": "sabato",
        "sunday": "domenica",
    },
    "nl": {
        "few_seconds": "een paar seconden",
        "1_minute": "1 minuut",
        "n_minutes": "{n} minuten",
        "1_hour": "1 uur",
        "n_hours": "{n} uur",
        "1_day": "1 dag",
        "n_days": "{n} dagen",
        "date": "{day}-{month}",
        "open": "Open",
        "closed": "Gesloten",
        "closes_today_at": "Sluit vandaag om {time}",
        "closes_tomorrow_at": "Sluit morgen om {time}",
        "closes_on_weekday_at": "Sluit op {weekday} om {time}",
        "closes_on_date_at": "Sluit op {date} om {time}",
        "opens_today_at": "Opent vandaag om {time}",
        "opens_tomorrow_at": "Opent morgen om {time}",
        "opens_on_weekday_at": "Opent op {weekday} om {time}",
        "opens_on_date_at": "Opent op {date} om {time}",
        "closes_in": "Sluit over {time}",
        "opens_in": "Opent over {time}",
        "closes_soon_at": "Sluit binnenkort om {time}",
        "opens_soon_at": "Opent binnenkort om {time}",
        "closes_soon_in": "Sluit binnenkort, over {time}",
        "opens_soon_in": "Opent binnenkort, over {time}",
        "around_the_clock": "Dag en nacht",
        "always_open": "24/7 geopend",
        "no_upcoming_opening": "Geen opening in de komende {days} dagen",
        "no_opening_hours": "Geen openingstijden",
        "monday": "maandag",
        "tuesday": "dinsdag",
        "wednesday": "woensdag",
        "thursday": "donderdag",
        "friday": "vrijdag",
        "saturday": "zaterdag",
        "sunday": "zondag",
    },
}

WEEKDAY_KEYS = (
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
    "sunday",
)


def normalize_language(language: str | None) -> str:
    """Supported language of a Home Assistant language code like "de-CH"."""
    code = (language or "").split("-")[0].split("_")[0].lower()
    return code if code in TRANSLATIONS else DEFAULT_LANGUAGE


def get_translation(language: str, key: str, **kwargs: object) -> str:
    """Translated text, English if the language or key is missing."""
    texts = TRANSLATIONS[normalize_language(language)]
    text = texts.get(key) or TRANSLATIONS[DEFAULT_LANGUAGE][key]
    return text.format(**kwargs) if kwargs else text


def format_relative_time(language: str, seconds: float) -> str:
    """Rounded duration like "2 hours"."""
    if seconds <= 60:
        return get_translation(language, "few_seconds")
    if seconds < 3600:
        minutes = round(seconds / 60)
        if minutes <= 1:
            return get_translation(language, "1_minute")
        if minutes < 60:
            return get_translation(language, "n_minutes", n=minutes)
    hours = round(seconds / 3600)
    if hours < 24:
        if hours <= 1:
            return get_translation(language, "1_hour")
        return get_translation(language, "n_hours", n=hours)
    days = round(seconds / 86400)
    if days <= 1:
        return get_translation(language, "1_day")
    return get_translation(language, "n_days", n=days)


@dataclass(frozen=True, slots=True)
class StatusTexts:
    """The four texts describing the current status.

    Short texts only name the next change, long texts start with the current operating status.
    Texts "with time" give the time of the change, texts "with duration" the
    time until it.
    """

    short_time: str
    short_duration: str
    long_time: str
    long_duration: str


def _with_time(
    language: str, change: datetime, now: datetime, *, closing: bool, soon: bool
) -> str:
    """Text like "Closes tomorrow at 18:00" or "Closes soon at 18:00"."""
    local = change.astimezone(now.tzinfo)
    time_text = local.strftime("%H:%M")
    day = local.date()
    if closing and time_text == "00:00":
        # Closing at midnight belongs to the day before
        time_text = "24:00"
        day -= timedelta(days=1)
    prefix = "closes" if closing else "opens"
    if soon:
        # "Soon" replaces the day, whatever the advance notice is
        return get_translation(language, f"{prefix}_soon_at", time=time_text)
    days = (day - now.date()).days
    if days <= 0:
        return get_translation(language, f"{prefix}_today_at", time=time_text)
    if days == 1:
        return get_translation(language, f"{prefix}_tomorrow_at", time=time_text)
    if days < 7:
        weekday = get_translation(language, WEEKDAY_KEYS[day.weekday()])
        return get_translation(
            language, f"{prefix}_on_weekday_at", weekday=weekday, time=time_text
        )
    date_text = get_translation(
        language, "date", day=f"{day.day:02d}", month=f"{day.month:02d}"
    )
    return get_translation(
        language, f"{prefix}_on_date_at", date=date_text, time=time_text
    )


def status_texts(
    language: str,
    status: OpeningStatus,
    now: datetime,
    *,
    soon: bool,
    has_opening_hours: bool,
    lookahead_days: int,
) -> StatusTexts:
    """Texts of a status at a time."""
    state = get_translation(language, "open" if status.is_open else "closed")
    if status.next_change is not None:
        with_time = _with_time(
            language, status.next_change, now, closing=status.is_open, soon=soon
        )
        duration = format_relative_time(
            language,
            (status.next_change.astimezone(UTC) - now.astimezone(UTC)).total_seconds(),
        )
        prefix = "closes" if status.is_open else "opens"
        with_duration = get_translation(
            language, f"{prefix}_soon_in" if soon else f"{prefix}_in", time=duration
        )
        return StatusTexts(
            short_time=with_time,
            short_duration=with_duration,
            long_time=f"{state}. {with_time}.",
            long_duration=f"{state}. {with_duration}.",
        )
    if status.is_open:
        short = get_translation(language, "always_open")
        long = f"{state}. {get_translation(language, 'around_the_clock')}."
    else:
        if has_opening_hours:
            short = get_translation(
                language, "no_upcoming_opening", days=lookahead_days
            )
        else:
            short = get_translation(language, "no_opening_hours")
        long = f"{state}. {short}."
    return StatusTexts(
        short_time=short, short_duration=short, long_time=long, long_duration=long
    )
