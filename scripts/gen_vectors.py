#!/usr/bin/env python3
"""Independent reference implementation and vector generator for blood_datetime_human.

Run: python3 scripts/gen_vectors.py
Recomputes the UTC vectors used in datetime_human_tests.blood with separate Python
code (datetime/calendar, no shared code with the Blood library) and asserts them.
"""
from datetime import datetime, timezone

DAY = 86400 * 10**9
NOW_NS = 1798632000000000000
NOW_DT = datetime.fromtimestamp(NOW_NS / 1e9, tz=timezone.utc)

def humanize(ts, now):
    diff = now - ts
    fut = diff < 0
    a = abs(diff)
    if a < 5 * 10**9:
        return "just now"
    def unit(n, name):
        u = name if n == 1 else name + "s"
        return f"in {n} {u}" if fut else f"{n} {u} ago"
    if a < 60 * 10**9: return unit(a // 10**9, "second")
    if a < 3600 * 10**9: return unit(a // (60 * 10**9), "minute")
    if a < 86400 * 10**9: return unit(a // (3600 * 10**9), "hour")
    if a < 7 * DAY: return unit(a // DAY, "day")
    if a < 30 * DAY: return unit(a // (7 * DAY), "week")
    if a < 365 * DAY: return unit(a // (30 * DAY), "month")
    return unit(a // (365 * DAY), "year")

def fmt_dur(ns):
    sign = "-" if ns < 0 else ""
    a = abs(ns)
    d = a // DAY; h = (a % DAY) // (3600 * 10**9); m = (a % (3600 * 10**9)) // (60 * 10**9); s = a // 10**9
    if d > 0:
        r = f"{d}d"
        if h > 0: r += f" {h}h"
    elif h > 0:
        r = f"{h}h"
        if m > 0: r += f" {m}m"
    elif m > 0:
        r = f"{m}m"
        if s % 60 > 0: r += f" {s % 60}s"
    else:
        r = f"{s}s"
    return sign + r

UNITS = {'s': 1, 'sec': 1, 'second': 1, 'secs': 1, 'seconds': 1,
         'm': 60, 'min': 60, 'minute': 60, 'mins': 60, 'minutes': 60,
         'h': 3600, 'hr': 3600, 'hour': 3600, 'hrs': 3600, 'hours': 3600,
         'd': 86400, 'day': 86400, 'days': 86400,
         'w': 7 * 86400, 'week': 7 * 86400, 'weeks': 7 * 86400,
         'mo': 30 * 86400, 'month': 30 * 86400, 'months': 30 * 86400,
         'y': 365 * 86400, 'year': 365 * 86400, 'years': 365 * 86400}
WD = {'mon': 0, 'monday': 0, 'tue': 1, 'tues': 1, 'tuesday': 1, 'wed': 2, 'wednesday': 2,
      'thu': 3, 'thur': 3, 'thurs': 3, 'thursday': 3, 'fri': 4, 'friday': 4,
      'sat': 5, 'saturday': 5, 'sun': 6, 'sunday': 6}

def parse_rel(phrase, now):
    t = phrase.strip().lower().split()
    if not t: return None
    if len(t) == 1:
        if t[0] == 'now': return now
        if t[0] == 'today': return now - now % DAY
        if t[0] == 'tomorrow': return now - now % DAY + DAY
        if t[0] == 'yesterday': return now - now % DAY - DAY
        return None
    if len(t) == 2 and t[0] in ('next', 'last') and t[1] in WD:
        today = (now - now % DAY) // 10**9 // 86400
        today_idx = (today + 3) % 7  # 1970-01-01 was Thursday; Mon=0
        delta = WD[t[1]] - today_idx
        if t[0] == 'next':
            if delta <= 0: delta += 7
        else:
            if delta >= 0: delta -= 7
        return now - now % DAY + delta * DAY
    if len(t) == 3:
        if t[0] == 'in' and t[2] in UNITS and t[1].isdigit():
            return now + int(t[1]) * UNITS[t[2]] * 10**9
        if t[2] == 'ago' and t[1] in UNITS and t[0].isdigit():
            return now - int(t[0]) * UNITS[t[1]] * 10**9
    return None

HVEC = [(0, "just now"), (-3, "just now"), (3, "just now"), (-5, "5 seconds ago"), (5, "in 5 seconds"),
 (-44, "44 seconds ago"), (44, "in 44 seconds"), (-59, "59 seconds ago"), (59, "in 59 seconds"),
 (-60, "1 minute ago"), (60, "in 1 minute"), (-89, "1 minute ago"), (89, "in 1 minute"),
 (-120, "2 minutes ago"), (120, "in 2 minutes"), (-3599, "59 minutes ago"), (3599, "in 59 minutes"),
 (-3600, "1 hour ago"), (3600, "in 1 hour"), (-7200, "2 hours ago"), (7200, "in 2 hours"),
 (-86399, "23 hours ago"), (86399, "in 23 hours"), (-86400, "1 day ago"), (86400, "in 1 day"),
 (-172800, "2 days ago"), (172800, "in 2 days"), (-518400, "6 days ago"), (518400, "in 6 days"),
 (-604800, "1 week ago"), (604800, "in 1 week"), (-1123200, "1 week ago"), (1123200, "in 1 week"),
 (-2505600, "4 weeks ago"), (2505600, "in 4 weeks"), (-2592000, "1 month ago"), (2592000, "in 1 month"),
 (-5097600, "1 month ago"), (5097600, "in 1 month"), (-5184000, "2 months ago"), (5184000, "in 2 months"),
 (-31449600, "12 months ago"), (31449600, "in 12 months"), (-31536000, "1 year ago"), (31536000, "in 1 year"),
 (-63072000, "2 years ago"), (63072000, "in 2 years"), (-315360000, "10 years ago"), (315360000, "in 10 years")]
DVEC = [(0, "0s"), (45000000000, "45s"), (125000000000, "2m 5s"), (7500000000000, "2h 5m"),
 (90000000000000, "1d 1h"), (86400000000000, "1d"), (97200000000000, "1d 3h"),
 (259200000000000, "3d"), (61000000000, "1m 1s"), (-7500000000000, "-2h 5m"),
 (999999999, "0s"), (30000000000, "30s")]
PVEC = [("now", 1798632000000000000), ("today", 1798588800000000000), ("tomorrow", 1798675200000000000),
 ("yesterday", 1798502400000000000), ("next monday", 1799020800000000000), ("last friday", 1798156800000000000),
 ("next wednesday", 1799193600000000000), ("last wednesday", 1797984000000000000),
 ("next sunday", 1798934400000000000), ("last sunday", 1798329600000000000),
 ("in 2 hours", 1798639200000000000), ("in 3 days", 1798891200000000000),
 ("5 minutes ago", 1798631700000000000), ("1 week ago", 1798027200000000000),
 ("2 months ago", 1793448000000000000), ("in 1 year", 1830168000000000000),
 ("In 2 Hours", 1798639200000000000), ("in 30 seconds", 1798632030000000000),
 ("2 years ago", 1735560000000000000), ("next mon", 1799020800000000000), ("last fri", 1798156800000000000)]

def main():
    assert datetime.fromtimestamp(NOW_NS / 1e9, tz=timezone.utc).strftime('%A') == 'Wednesday'
    for d, want in HVEC:
        got = humanize(NOW_NS + d * 10**9, NOW_NS)
        assert got == want, (d, got, want)
    for ns, want in DVEC:
        got = fmt_dur(ns)
        assert got == want, (ns, got, want)
    for p, want in PVEC:
        got = parse_rel(p, NOW_NS)
        assert got == want, (p, got, want)
    assert parse_rel("", NOW_NS) is None and parse_rel("soon", NOW_NS) is None
    assert parse_rel("in 201 years", NOW_NS) == NOW_NS + 201 * 365 * DAY
    print(f"humanize={len(HVEC)} duration={len(DVEC)} parse_rel={len(PVEC)} all_match=True")

if __name__ == "__main__":
    main()
