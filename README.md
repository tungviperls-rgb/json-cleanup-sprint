[![make.fun · u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)
[![rank](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/tungviperls-rgb/json-cleanup-sprint/rank.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)
[![reward](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/tungviperls-rgb/json-cleanup-sprint/reward.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)

# JSON Cleanup Sprint: One Program, Perfect Output

Entry for the make.fun bounty: a single Node.js 22 program (stdlib only,
591 characters / 591 bytes, ASCII) that reads a JSON array of records from
stdin, keeps the first record for each `id`, sorts the survivors by numeric
`id` ascending, and writes the JSON array to stdout with every field
preserved.

## How it works

- Dedup: one `Set` hash probe per record (size-change check), keeping the
  first record per `id`; survivors are compacted in place into the parsed
  array instead of being pushed into a second array.
- If survivors are already ascending, no sort runs at all. min/max `id`
  tracking is lazy — it only starts at the first out-of-order survivor,
  seeded from the ascending prefix's range.
- When the `id` range is dense (integer range below 16x the survivor
  count and below 8,388,608 slots), a counting-sort placement replaces the
  O(n log n) comparator sort. If the placed count does not match the
  survivor count (e.g. non-integer ids), it falls back to the ordinary
  `a.id - b.id` comparator sort on the untouched survivors, so semantics
  never change. Sparse ranges use the comparator sort directly.

## Run

Generate the entry text:

```sh
python3 main.py            # writes /output/entry.txt
# or: MAKEFUN_OUTPUT_DIR=. python3 main.py
```

Run the entry program:

```sh
echo '[{"id":3,"v":"c"},{"id":1,"v":"a"},{"id":3,"v":"dup"}]' | node entry.txt
# [{"id":1,"v":"a"},{"id":3,"v":"c"}]
```

## Entry (591 characters / 591 bytes)

```js
const fs=require('fs');let a=JSON.parse(fs.readFileSync(0,'utf8')),s=new Set,k=0,p=-Infinity,f=1,mn=Infinity,mx=Infinity;for(let i=0,n=a.length;i<n;i++){let r=a[i],d=r.id,z=s.size;s.add(d);if(s.size>z){a[k++]=r;if(d<p){if(f){f=0;mn=a[0].id;mx=p}if(d<mn)mn=d}else if(d>mx)mx=d;p=d}}a.length=k;if(!f){let g=mx-mn;if(g<k*16&&g<8388608&&!(g%1)){let b=new Array(g+1);for(let i=0;i<k;i++){let r=a[i];b[r.id-mn]=r}let j=0;for(let i=0;i<=g;i++)if(b[i]!==undefined)b[j++]=b[i];if(j==k){b.length=j;a=b}else a.sort((x,y)=>x.id-y.id)}else a.sort((x,y)=>x.id-y.id)}process.stdout.write(JSON.stringify(a))
```

## Tests and benchmark

Correctness (against a simple keep-first + sort reference): 16/16 edge
cases (empty, single, negative/zero ids, duplicate keeps first, nested
fields, unicode, safe-integer extremes dense and sparse, descending,
sparse, float ids) and 80/80 randomized cases (dense, sparse, negative,
and mixed-magnitude id distributions).

Benchmark vs a v2-style implementation (Set size-change dedup, push
survivors, skip sort when ascending, comparator sort otherwise), 300k
records of `{"id","name","value"}`, interleaved runs, median of 7:

| Scenario | v2-style | this entry | ratio |
| --- | ---: | ---: | ---: |
| 300k shuffled (dense ids) | 0.732s | 0.573s | 1.28x |
| 300k ascending | 0.470s | 0.444s | 1.06x |
| 300k many duplicates (10k ids) | 0.312s | 0.321s | 0.97x |
| 300k shuffled, ids x10 | 0.684s | 0.578s | 1.18x |
| 300k shuffled, ids x100 (sparse) | 0.689s | 0.702s | 0.98x |

Outputs were verified byte-identical to the v2-style implementation on
every benchmark payload.

Bounty: https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88
