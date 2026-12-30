# blood_datetime_human

Human-friendly time on top of `std.time`: relative timestamps, compact duration strings, and a
parser for everyday phrases. UTC only, English only.

Tested against the 0.0.27 toolchain. Pre-alpha, unaudited.

## Install

```sh
blood pkg add github:SamiAhmed7777/blood_datetime_human@v0.1.0
```

```blood
let now = std.time.Timestamp { ns: 1798632000000000000i64 }
assert blood_datetime_human.humanize(now, now) == "just now"
assert blood_datetime_human.format_duration(7500000000000i64) == "2h 5m"
let t = blood_datetime_human.parse_rel("3 days ago", now)?
```

## API

```blood
pub fn humanize(ts: std.time.Timestamp, now: std.time.Timestamp) -> str
pub fn format_duration(ns: i64) -> str
pub fn parse_rel(phrase: str, now: std.time.Timestamp) -> std.time.Timestamp fails { ParseError }

pub fn start_of_day(t: std.time.Timestamp) -> std.time.Timestamp
pub fn start_of_week(t: std.time.Timestamp) -> std.time.Timestamp   // Monday 00:00 UTC
pub fn start_of_month(t: std.time.Timestamp) -> std.time.Timestamp

pub enum ParseError { Empty, Unknown, BadNumber, MissingUnit, Overflow }
```

### Behaviour

- **humanize**: `< 5s` -> `just now`; then floors to seconds, minutes, hours, days, weeks
  (7 days), months (30 days), years (365 days). Past reads `3 days ago`, future reads
  `in 2 hours`; singular units drop the `s`. Thresholds: 60s, 60m, 24h, 7d, 30d, 365d.
- **format_duration**: takes nanoseconds; prints the two largest non-zero units among
  `d`, `h`, `m`, `s` (`2h 5m`, `1d 3h`, `45s`, `0s`). Negative input gets a leading `-`.
- **parse_rel**: trims, lowercases, splits on whitespace. Accepts `now`, `today`, `tomorrow`,
  `yesterday`, `next <weekday>`, `last <weekday>`, `in N <unit>`, `N <unit> ago`. Units:
  `s/sec/second(s)`, `m/min/minute(s)`, `h/hr/hour(s)`, `d/day(s)`, `w/week(s)`,
  `mo/month(s)`, `y/year(s)` (months are 30 days, years 365). Weekday names are full or
  3-letter (`mon`, `monday`, ...). `next`/`last <weekday>` land at 00:00 UTC and are strict:
  from a Wednesday, `next wednesday` is 7 days later and `last wednesday` is 7 days earlier.
  `today`/`tomorrow`/`yesterday` are 00:00 UTC. Counts above 200 fail `Overflow`; a non-digit
  count fails `BadNumber`; an unknown unit fails `MissingUnit`; any other shape fails `Unknown`;
  blank input fails `Empty`.
- `start_of_day`/`start_of_week`/`start_of_month` are UTC boundaries for a `Timestamp`.

## Honest scope

- No timezones: everything is UTC (`std.time.utc`). Local-time offsets are the job of the
  registry `time` package. No DST handling.
- No locales or translated units: English only, ASCII lowercase matching only.
- No clock access: callers pass `now` explicitly; this package never reads the system clock.
- Relative humanize thresholds are fixed (month = 30 days, year = 365 days); calendar-aware
  "last month on the same day" math is not done. `parse_rel` does not parse calendar dates
  (`2026-12-30`) or RFC 3339 strings (use `std.time.parse_rfc3339`), and does not understand
  "this", "this week", "end of month", "2 hours 30 minutes", or compound phrases.
- `format_duration` truncates below one second (no milliseconds) and shows at most two units.
