# Consumer verification for blood_datetime_human

Throwaway consumer at /tmp/consumer-blood_datetime_human/consumer, created with `blood new consumer --lib`,
then `blood pkg add github:SamiAhmed7777/blood_datetime_human@v0.1.0`.

## package.blood after add
```blood
Package {
    name: "consumer"
    version: "0.1.0"
    deps: [Dep { name: "blood_datetime_human", source: .Git { url: "https://github.com/SamiAhmed7777/blood_datetime_human.git", tag: "v0.1.0" } }]
}
```

## consumer test source (lib.blood)
```blood
namespace consumer

test "consumer calls blood_datetime_human through its namespace" {
    let now = std.time.Timestamp { ns: 1798632000000000000i64 }
    assert blood_datetime_human.humanize(now, now) == "just now"
    let three_days = std.time.Timestamp { ns: 1798632000000000000i64 - 3i64 * 86400000000000i64 }
    assert blood_datetime_human.humanize(three_days, now) == "3 days ago"
    assert blood_datetime_human.format_duration(7500000000000i64) == "2h 5m"
    assert blood_datetime_human.format_duration(97200000000000i64) == "1d 3h"
    let t = blood_datetime_human.parse_rel("3 days ago", now)?
    assert t.ns == three_days.ns
    let f = blood_datetime_human.parse_rel("in 2 hours", now)?
    assert f.ns == now.ns + 2i64 * 3600000000000i64
    assert blood_datetime_human.start_of_day(now).ns == 1798588800000000000i64
    let bad = try { let _t = blood_datetime_human.parse_rel("soon", now)?; false }
        catch {
            blood_datetime_human.ParseError.Empty => false,
            blood_datetime_human.ParseError.Unknown => true,
            blood_datetime_human.ParseError.BadNumber => false,
            blood_datetime_human.ParseError.MissingUnit => false,
            blood_datetime_human.ParseError.Overflow => false,
        }
    assert bad
}
```

## blood test output
```text
ok listed=0 picked=1 executed=0 passed=1 failed=0 skipped=0 refused=0 cached=1
```
