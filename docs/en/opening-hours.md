# Opening hours format

The source *Manual: OSM format* and the opening hours found on OpenStreetMap use the [OpenStreetMap opening_hours format](https://wiki.openstreetmap.org/wiki/Key:opening_hours). Point of Interest understands the parts of it used by shops, doctors and public facilities.

## Rules

An expression consists of rules separated by `;`. Each rule selects days and sets the hours of these days. **A later rule replaces the hours of an earlier one** for the days it selects:

```text
Mo-Fr 08:00-18:00; Sa 09:00-13:00; PH off
```

Open Monday to Friday from 8 am to 6 pm, Saturday from 9 am to 1 pm, closed on public holidays—even if they fall on a weekday.

A rule after a `,` that follows a time span is an **additional rule**: it adds hours instead of replacing them.

```text
Mo-Fr 08:00-12:00, We 14:00-18:00
```

Open every weekday morning and additionally on Wednesday afternoon.

## Times

| Example | Meaning |
| --- | --- |
| `08:00-18:00` | from 8 am to 6 pm |
| `08:00-12:00,14:00-18:00` | with a lunch break |
| `18:00-24:00` | until midnight |
| `22:00-02:00` | past midnight, until 2 am the next day |
| `24/7` | always open |
| `off` or `closed` | closed |
| `open` without a time | open the whole day |

A rule without a time span and without `off`, `closed` or `open` is ignored.

## Days

| Example | Meaning |
| --- | --- |
| `Mo`, `Tu`, `We`, `Th`, `Fr`, `Sa`, `Su` | weekdays |
| `Mo-Fr`, `Fr-Mo` | ranges, also across the weekend |
| `Mo,We,Fr` | several days |
| `Su[1]`, `Sa[-1]` | first Sunday, last Saturday of the month |
| `PH` | public holidays, see [Setup](setup.md#public-holidays) |
| `Su,PH` | Sundays and public holidays |
| `Dec 24`, `Dec 24-26`, `Dec 24,Dec 31` | dates |
| `Dec 24-Jan 01` | dates across the turn of the year |
| `Nov-Mar`, `Dec` | months |
| `Nov-Mar Sa 10:00-14:00` | Saturdays in November to March |

A rule without days applies to every day.

## Examples

```text
Mo-Fr 07:30-12:30,14:30-18:30; Sa 08:00-12:00; PH off
```

Bakery with a lunch break, closed on public holidays.

```text
Mo-Sa 08:00-20:00; Su,PH 10:00-12:00; Dec 24,Dec 31 08:00-14:00; Dec 25-26 off
```

Supermarket with short hours on Sundays and holidays, shorter hours on Christmas Eve and New Year's Eve and closed on Christmas.

```text
Apr-Oct Tu-Sa 09:00-17:00; Nov-Mar We,Sa 10:00-14:00; PH off
```

Recycling center with summer and winter hours.

```text
Mo-Su 18:00-02:00
```

Restaurant open until 2 am.

## Not supported

School holidays (`SH`), week numbers (`week 01-10`), years (`2026 Dec 24`), easter, sunrise and sunset times and open ends (`18:00+`) are not supported. **Rules with them never match**, so the other rules decide. Comments in quotes, e.g. `"by appointment"`, are ignored.
