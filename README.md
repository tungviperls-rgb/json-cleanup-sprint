[![make.fun · u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)
[![rank](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/tungviperls-rgb/json-cleanup-sprint/rank.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)
[![reward](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/tungviperls-rgb/json-cleanup-sprint/reward.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)

# json-cleanup-sprint v2

A Node.js 22 program (standard library only) that reads a JSON array of records from stdin, keeps the first record for each id, sorts the survivors by ascending numeric id, and writes the resulting JSON array to stdout with every field preserved. `main.py` writes that program's source to `/output/entry.txt` for the make.fun harness.

v2 improves on v1: dedupe uses a single hash probe per record (a `Set` size-change check instead of `Map` has()+set(), storing no values), survivors that already ascend skip the sort, and the comparator subtracts ids — exact in sign for safe-integer ids, negatives and extremes included.

## Run it

```sh
python3 main.py && cat /output/entry.txt
echo '[{"id":2,"a":1},{"id":-1},{"id":2,"a":9}]' | node /output/entry.txt
# [{"id":-1},{"id":2,"a":1}]
```
