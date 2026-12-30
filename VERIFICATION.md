# Verification evidence for blood_datetime_human

Toolchain: blood 0.0.27 (#b574eb11, store vintage #b6a0044a)

## blood check
ok: check

## blood lint
ok: 0 lint findings

## blood test --release (fresh execution, cache bypassed)
ok listed=0 picked=6 executed=6 passed=6 failed=0 skipped=0 refused=0

## blood test --list
query-v2 test scope=workspace
blood_datetime_human.format duration vectors (depth 0, Direct)
blood_datetime_human.humanize round-trips through parse_rel (depth 0, Direct)
blood_datetime_human.humanize vectors (depth 0, Direct)
blood_datetime_human.parse_rel rejects bad phrases (depth 0, Direct)
blood_datetime_human.parse_rel vectors (depth 0, Direct)
blood_datetime_human.start_of helpers (depth 0, Direct)
ok listed=6 picked=6 executed=0 passed=0 failed=0 skipped=0 refused=0

## Independent vector generator (python3 scripts/gen_vectors.py)
humanize=49 duration=12 parse_rel=21 all_match=True
